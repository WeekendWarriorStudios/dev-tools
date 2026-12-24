#include "WWSDestructionAuthoritySubsystem.h"
#include "WWSDestructionReplicator.h"

#include "Components/BoxComponent.h"
#include "Engine/World.h"
#include "GeometryCollection/GeometryCollection.h"
#include "GeometryCollection/GeometryCollectionComponent.h"
#include "GeometryCollection/GeometryCollectionObject.h"
#include "PBDRigidsSolver.h"
#include "PhysicsProxy/GeometryCollectionPhysicsProxy.h"

DEFINE_LOG_CATEGORY_STATIC(LogWWSDestruction, Log, All);

namespace WWSDestructionPrivate
{
	/** A piece that moved less than this since the failure is still part of the standing structure. */
	constexpr double MovedCm = 10.0;
	constexpr int32 DebrisKeyBase = 1 << 24;

	/**
	 * Frees one piece or cluster from whatever still holds it, then breaks it up. CrumbleCluster alone does nothing to a
	 * single piece, or to a cluster whose parent is still whole.
	 */
	void ReleaseItem(UGeometryCollectionComponent& Collection, int32 Item)
	{
		const UGeometryCollection* Asset = Collection.GetRestCollection();
		const TSharedPtr<const FGeometryCollection> Rest = Asset ? Asset->GetGeometryCollection() : nullptr;
		FGeometryCollectionPhysicsProxy* Proxy = Collection.GetPhysicsProxy();
		Chaos::FPhysicsSolver* Solver = Proxy ? Proxy->GetSolver<Chaos::FPhysicsSolver>() : nullptr;
		if (!Rest || !Solver || !Rest->Children.IsValidIndex(Item))
		{
			return;
		}
		TArray<int32> Open = { Item };
		while (Open.Num() > 0)
		{
			const int32 Index = Open.Pop();
			Collection.SetAnchoredByIndex(Index, false);
			Open.Append(Rest->Children[Index].Array());
		}
		Solver->EnqueueCommandImmediate([Proxy, Solver, Item]()
		{
			Chaos::FPBDRigidParticleHandle* Handle = Proxy->GetParticle_Internal(Item);
			if (Chaos::FPBDRigidClusteredParticleHandle* Particle = Handle ? Handle->CastToClustered() : nullptr)
			{
				Chaos::FRigidClustering& Clustering = Solver->GetEvolution()->GetRigidClustering();
				Clustering.ForceReleaseChildParticleAndParents(Particle, true);
				Clustering.BreakCluster(Particle);
			}
		});
	}
}

bool UWWSDestructionAuthoritySubsystem::DoesSupportWorldType(const EWorldType::Type WorldType) const
{
	return WorldType == EWorldType::Game || WorldType == EWorldType::PIE;
}

TStatId UWWSDestructionAuthoritySubsystem::GetStatId() const
{
	RETURN_QUICK_DECLARE_CYCLE_STAT(UWWSDestructionAuthoritySubsystem, STATGROUP_Tickables);
}

void UWWSDestructionAuthoritySubsystem::Deinitialize()
{
	Structures.Reset();
	States.Reset();
	OnVoxelEditCommitted.Clear();
	OnReset.Clear();
	VoxelEditPolicy.Unbind();
	Super::Deinitialize();
}

bool UWWSDestructionAuthoritySubsystem::IsAuthority() const
{
	return !bForceReplica && GetWorld() && GetWorld()->GetNetMode() != NM_Client;
}

AWWSDestructionReplicator* UWWSDestructionAuthoritySubsystem::GetReplicator()
{
	if (!Replicator && IsAuthority())
	{
		FActorSpawnParameters Params;
		Params.ObjectFlags |= RF_Transient;
		Replicator = GetWorld()->SpawnActor<AWWSDestructionReplicator>(Params);
	}
	return Replicator;
}

bool UWWSDestructionAuthoritySubsystem::InitializeRuntime(FStructure& Structure) const
{
	if (!Structure.Graph.Initialize(Structure.Desc.Nodes))
	{
		return false;
	}
	Structure.Foundation.Initialize(Structure.Desc.FoundationTransform, Structure.Desc.FoundationHalfExtentCm, Structure.Desc.Foundation);
	Structure.Debris.Reset();
	Structure.StartCenters.Reset();
	Structure.LastCenters.Reset();
	Structure.bSettling = false;
	return true;
}

bool UWWSDestructionAuthoritySubsystem::RegisterStructure(const FWWSStructureDesc& Desc, UGeometryCollectionComponent* GeometryCollection)
{
	FStructure Structure;
	Structure.Desc = Desc;
	Structure.GeometryCollection = GeometryCollection;
	if (!Desc.StructureId.IsValid() || Structures.Contains(Desc.StructureId) || !InitializeRuntime(Structure))
	{
		UE_LOG(LogWWSDestruction, Error, TEXT("Structure %s refused: its id is empty or taken, or its support graph is invalid."), *Desc.StructureId.ToString());
		return false;
	}
	FStructure& Added = Structures.Add(Desc.StructureId, MoveTemp(Structure));

	// Terrain may have been dug, or a state received, before this structure streamed in.
	for (const FWWSVoxelEditCommand& Command : EditLog.GetCommitted())
	{
		Added.Foundation.Apply(Command);
	}
	const FWWSStructureState* Known = States.Find(Desc.StructureId);
	const bool bFoundationCommitted = Known && Known->bFoundationFailed;
	if (Known)
	{
		PresentFailure(Added, Added.Graph.AdoptFailures(Known->FailedNodes), Known->Revision);
	}
	if (IsAuthority() && Added.Foundation.HasFailed() && !bFoundationCommitted)
	{
		CommitFailure(Desc.StructureId, Added, Added.Graph.FailFoundation());
	}
	return true;
}

void UWWSDestructionAuthoritySubsystem::UnregisterStructure(FGuid StructureId)
{
	// The committed state stays, so a structure that streams back in is still damaged.
	Structures.Remove(StructureId);
}

void UWWSDestructionAuthoritySubsystem::TrackDebris(FGuid StructureId, const TArray<UPrimitiveComponent*>& Bodies)
{
	if (FStructure* Structure = Structures.Find(StructureId))
	{
		for (UPrimitiveComponent* Body : Bodies)
		{
			if (Body)
			{
				Structure->Debris.AddUnique(Body);
			}
		}
	}
}

bool UWWSDestructionAuthoritySubsystem::SubmitVoxelEdit(FVector WorldCenterCm, float RadiusCm, EWWSVoxelEditOp Operation, int32 Seed)
{
	if (!IsAuthority())
	{
		return false;
	}
	FWWSVoxelEditCommand Command;
	Command.AuthorityTick = static_cast<int64>(GFrameCounter);
	Command.WorldCenterCm = WorldCenterCm;
	Command.RadiusCm = RadiusCm;
	Command.Operation = Operation;
	Command.Seed = Seed;
	if (VoxelEditPolicy.IsBound() && !VoxelEditPolicy.Execute(Command))
	{
		return false;
	}
	if (Command.WorldCenterCm.ContainsNaN() || !FMath::IsFinite(Command.RadiusCm) || Command.RadiusCm <= 0.0f)
	{
		return false;
	}
	Command = EditLog.Append(Command);
	if (AWWSDestructionReplicator* Channel = GetReplicator())
	{
		Channel->AddEdit(Command);
	}
	ApplyCommitted(Command);

	// Gather first: a failure broadcasts, and a listener may register or remove structures.
	TArray<FGuid> Undermined;
	for (const TPair<FGuid, FStructure>& Pair : Structures)
	{
		const FWWSStructureState* State = States.Find(Pair.Key);
		if (Pair.Value.Foundation.HasFailed() && !(State && State->bFoundationFailed))
		{
			Undermined.Add(Pair.Key);
		}
	}
	for (const FGuid& Id : Undermined)
	{
		if (FStructure* Structure = Structures.Find(Id))
		{
			FWWSStructureState& State = States.FindOrAdd(Id);
			State.bFoundationFailed = true;
			CommitFailure(Id, *Structure, Structure->Graph.FailFoundation());
		}
	}
	return true;
}

void UWWSDestructionAuthoritySubsystem::ApplyCommitted(const FWWSVoxelEditCommand& Command)
{
	for (TPair<FGuid, FStructure>& Pair : Structures)
	{
		Pair.Value.Foundation.Apply(Command);
	}
	OnVoxelEditCommitted.Broadcast(Command);
}

TArray<int32> UWWSDestructionAuthoritySubsystem::DamageNode(FGuid StructureId, int32 Node, float HealthRatioLoss)
{
	FStructure* Structure = IsAuthority() ? Structures.Find(StructureId) : nullptr;
	if (!Structure)
	{
		return {};
	}
	const TArray<int32> NewlyFailed = Structure->Graph.Damage(Node, HealthRatioLoss);
	if (NewlyFailed.Num() > 0)
	{
		CommitFailure(StructureId, *Structure, NewlyFailed);
	}
	return NewlyFailed;
}

void UWWSDestructionAuthoritySubsystem::CommitFailure(const FGuid& InStructureId, FStructure& Structure, const TArray<int32>& NewlyFailed)
{
	const FGuid StructureId = InStructureId;
	FWWSStructureState& State = States.FindOrAdd(StructureId);
	State.StructureId = StructureId;
	State.Epoch = EditLog.GetEpoch();
	State.bFoundationFailed |= Structure.Foundation.HasFailed();
	State.FailedNodes = Structure.Graph.GetFailedNodes();
	++State.Revision;
	const int32 Revision = State.Revision;
	if (AWWSDestructionReplicator* Channel = GetReplicator())
	{
		Channel->UpsertState(State);
	}
	if (NewlyFailed.IsEmpty())
	{
		return;
	}

	// Poses from before the first failure; a piece becomes rubble by leaving them. Later failures keep them, so
	// rubble from an earlier partial collapse stays in the list.
	if (Structure.StartCenters.IsEmpty())
	{
		for (const FPiece& Piece : Structure.GatherPieces())
		{
			Structure.StartCenters.Add(Piece.Key, Piece.Box.GetCenter());
		}
		Structure.LastCenters = Structure.StartCenters;
	}
	Structure.bSettling = true;
	Structure.SettlingSeconds = 0.0f;
	Structure.QuietSeconds = 0.0f;
	PresentFailure(Structure, NewlyFailed, Revision);
}

void UWWSDestructionAuthoritySubsystem::PresentFailure(FStructure& Structure, const TArray<int32>& NewlyFailed, int32 Revision)
{
	if (NewlyFailed.IsEmpty())
	{
		return;
	}
	if (UGeometryCollectionComponent* Collection = Structure.GeometryCollection.Get())
	{
		if (Structure.Graph.IsFullyCollapsed())
		{
			Collection->RemoveAllAnchors();
			Collection->CrumbleActiveClusters();
			// That only frees the outermost clusters. Each node has to break up as well, or it falls as one lump.
			for (const FWWSSupportGraphNode& Node : Structure.Graph.GetNodes())
			{
				if (Node.GeometryCollectionItem != INDEX_NONE)
				{
					WWSDestructionPrivate::ReleaseItem(*Collection, Node.GeometryCollectionItem);
				}
			}
			if (!IsAuthority())
			{
				// These pieces are decoration here. The server's proxies decide what blocks.
				Collection->SetCollisionResponseToChannel(ECC_Pawn, ECR_Ignore);
				Collection->SetCollisionResponseToChannel(ECC_Vehicle, ECR_Ignore);
			}
		}
		else
		{
			for (const int32 Node : NewlyFailed)
			{
				const int32 Item = Structure.Graph.GetNodes()[Node].GeometryCollectionItem;
				if (Item != INDEX_NONE)
				{
					WWSDestructionPrivate::ReleaseItem(*Collection, Item);
				}
			}
		}
	}
	const FGuid StructureId = Structure.Desc.StructureId;
	const FVector Location = Structure.Desc.FoundationTransform.GetLocation();
	OnStructureFailed.Broadcast(StructureId, Revision, NewlyFailed, Location);
}

TArray<UWWSDestructionAuthoritySubsystem::FPiece> UWWSDestructionAuthoritySubsystem::FStructure::GatherPieces() const
{
	TArray<FPiece> Pieces;
	if (UGeometryCollectionComponent* Component = GeometryCollection.Get())
	{
		const UGeometryCollection* Asset = Component->GetRestCollection();
		const TSharedPtr<const FGeometryCollection> Rest = Asset ? Asset->GetGeometryCollection() : nullptr;
		const TArray<FTransform3f>& Transforms = Component->GetComponentSpaceTransforms3f();
		for (int32 i = 0; Rest && i < Rest->TransformToGeometryIndex.Num() && i < Transforms.Num(); ++i)
		{
			const int32 Geometry = Rest->TransformToGeometryIndex[i];
			if (Geometry != INDEX_NONE)
			{
				Pieces.Add({ Rest->BoundingBox[Geometry].TransformBy(FTransform(Transforms[i]) * Component->GetComponentTransform()), i });
			}
		}
	}
	for (int32 i = 0; i < Debris.Num(); ++i)
	{
		if (const UPrimitiveComponent* Body = Debris[i].Get())
		{
			Pieces.Add({ Body->Bounds.GetBox(), WWSDestructionPrivate::DebrisKeyBase + i });
		}
	}
	return Pieces;
}

void UWWSDestructionAuthoritySubsystem::Tick(float DeltaTime)
{
	Super::Tick(DeltaTime);
	if (!IsAuthority() || DeltaTime <= 0.0f)
	{
		return;
	}
	TArray<FGuid> Settling;
	for (const TPair<FGuid, FStructure>& Pair : Structures)
	{
		if (Pair.Value.bSettling)
		{
			Settling.Add(Pair.Key);
		}
	}
	for (const FGuid& Id : Settling)
	{
		if (FStructure* Structure = Structures.Find(Id))
		{
			UpdateSettling(Id, *Structure, DeltaTime);
		}
	}
}

void UWWSDestructionAuthoritySubsystem::UpdateSettling(const FGuid& StructureId, FStructure& Structure, float DeltaTime)
{
	using namespace WWSDestructionPrivate;
	const TArray<FPiece> Pieces = Structure.GatherPieces();
	const double QuietDistance = RubbleConfig.SettledSpeedCmPerSecond * DeltaTime;
	bool bQuiet = true;
	for (const FPiece& Piece : Pieces)
	{
		const FVector Center = Piece.Box.GetCenter();
		FVector* Last = Structure.LastCenters.Find(Piece.Key);
		bQuiet &= Last && FVector::DistSquared(*Last, Center) <= FMath::Square(QuietDistance);
		Structure.LastCenters.Add(Piece.Key, Center);
	}
	Structure.SettlingSeconds += DeltaTime;
	Structure.QuietSeconds = bQuiet ? Structure.QuietSeconds + DeltaTime : 0.0f;
	if (Structure.QuietSeconds < RubbleConfig.SettledSeconds && Structure.SettlingSeconds < RubbleConfig.MaxSettleSeconds)
	{
		return;
	}
	// Out of patience, but something still moves: commit what there is, and again once it has come to rest.
	Structure.bSettling = Structure.QuietSeconds < RubbleConfig.SettledSeconds;
	Structure.SettlingSeconds = 0.0f;

	TArray<FBox> Moved;
	for (const FPiece& Piece : Pieces)
	{
		// Debris tracked after the failure has no start pose and is always rubble.
		const FVector* Start = Structure.StartCenters.Find(Piece.Key);
		if (!Start || FVector::Dist(*Start, Piece.Box.GetCenter()) > MovedCm)
		{
			Moved.Add(Piece.Box);
		}
	}
	FWWSStructureState& State = States.FindOrAdd(StructureId);
	++State.Revision;
	State.Rubble.Reset();
	for (const FBox& Box : WWSRubble::BuildProxies(Moved, RubbleConfig.CellSizeCm, RubbleConfig.MaxProxiesPerStructure))
	{
		FWWSSettledRubbleProxy& Proxy = State.Rubble.AddDefaulted_GetRef();
		Proxy.StructureId = StructureId;
		Proxy.Revision = State.Revision;
		Proxy.WorldTransform.SetLocation(Box.GetCenter());
		Proxy.BoundsExtentCm = Box.GetExtent();
		Proxy.SurfaceTags = Structure.Desc.RubbleSurfaceTags;
	}
	if (AWWSDestructionReplicator* Channel = GetReplicator())
	{
		Channel->UpsertState(State);
	}
	if (UGeometryCollectionComponent* Collection = Structure.GeometryCollection.Get(); Collection && Structure.Graph.IsFullyCollapsed())
	{
		// From here on the server walks on the same boxes as every client.
		Collection->SetCollisionResponseToChannel(ECC_Pawn, ECR_Ignore);
		Collection->SetCollisionResponseToChannel(ECC_Vehicle, ECR_Ignore);
	}
	ShowRubble(State);
}

void UWWSDestructionAuthoritySubsystem::ShowRubble(const FWWSStructureState& State)
{
	const FGuid StructureId = State.StructureId;
	const TArray<FWWSSettledRubbleProxy> Rubble = State.Rubble;
	TObjectPtr<AActor> Old;
	if (RubbleActors.RemoveAndCopyValue(StructureId, Old) && Old)
	{
		Old->Destroy();
	}
	if (Rubble.IsEmpty())
	{
		return;
	}
	FActorSpawnParameters Params;
	Params.ObjectFlags |= RF_Transient;
	AActor* Actor = GetWorld()->SpawnActor<AActor>(Params);
	for (const FWWSSettledRubbleProxy& Proxy : Rubble)
	{
		UBoxComponent* Box = NewObject<UBoxComponent>(Actor);
		Box->SetBoxExtent(Proxy.BoundsExtentCm, false);
		Box->SetCollisionEnabled(ECollisionEnabled::QueryAndPhysics);
		Box->SetCollisionObjectType(ECC_WorldStatic);
		Box->SetCollisionResponseToAllChannels(ECR_Block);
		// The pieces lie inside their own proxy and must not be pushed out of it.
		Box->SetCollisionResponseToChannel(ECC_PhysicsBody, ECR_Ignore);
		Box->SetCollisionResponseToChannel(ECC_Destructible, ECR_Ignore);
		Box->SetCanEverAffectNavigation(true);
		if (!Actor->GetRootComponent())
		{
			Actor->SetRootComponent(Box);
		}
		Box->SetWorldTransform(Proxy.WorldTransform);
		Box->RegisterComponent();
		for (const FGameplayTag& Tag : Proxy.SurfaceTags)
		{
			Box->ComponentTags.Add(Tag.GetTagName());
		}
	}
	RubbleActors.Add(StructureId, Actor);
	OnRubbleSettled.Broadcast(StructureId, Rubble);
}

void UWWSDestructionAuthoritySubsystem::ResetForNewEpoch()
{
	if (IsAuthority())
	{
		ClearAll(EditLog.GetEpoch() + 1);
		if (AWWSDestructionReplicator* Channel = GetReplicator())
		{
			Channel->ResetEpoch(EditLog.GetEpoch());
		}
	}
}

void UWWSDestructionAuthoritySubsystem::ClearAll(int32 Epoch)
{
	EditLog.Reset(Epoch);
	States.Reset();
	for (const TPair<FGuid, TObjectPtr<AActor>>& Pair : RubbleActors)
	{
		if (Pair.Value)
		{
			Pair.Value->Destroy();
		}
	}
	RubbleActors.Reset();
	for (TPair<FGuid, FStructure>& Pair : Structures)
	{
		InitializeRuntime(Pair.Value);
	}
	OnReset.Broadcast();
}

void UWWSDestructionAuthoritySubsystem::ReceiveEpoch(int32 Epoch)
{
	if (!IsAuthority() && Epoch > EditLog.GetEpoch())
	{
		ClearAll(Epoch);
	}
}

void UWWSDestructionAuthoritySubsystem::ReceiveVoxelEdit(const FWWSVoxelEditCommand& Command)
{
	if (IsAuthority())
	{
		return;
	}
	// An edit can arrive before the property that announces its epoch.
	ReceiveEpoch(Command.Epoch);
	for (const FWWSVoxelEditCommand& Ready : EditLog.Receive(Command))
	{
		ApplyCommitted(Ready);
	}
}

void UWWSDestructionAuthoritySubsystem::ReceiveStructureState(const FWWSStructureState& State)
{
	if (IsAuthority())
	{
		return;
	}
	ReceiveEpoch(State.Epoch);
	const FWWSStructureState* Known = States.Find(State.StructureId);
	if (State.Epoch != EditLog.GetEpoch() || (Known && Known->Revision >= State.Revision))
	{
		return;
	}
	States.Add(State.StructureId, State);
	if (FStructure* Structure = Structures.Find(State.StructureId))
	{
		PresentFailure(*Structure, Structure->Graph.AdoptFailures(State.FailedNodes), State.Revision);
	}
	if (State.Rubble.Num() > 0)
	{
		ShowRubble(State);
	}
}

float UWWSDestructionAuthoritySubsystem::GetExcavatedRatio(FGuid StructureId) const
{
	const FStructure* Structure = Structures.Find(StructureId);
	return Structure ? static_cast<float>(Structure->Foundation.GetExcavatedRatio()) : 0.0f;
}

uint32 UWWSDestructionAuthoritySubsystem::GetConvergenceHash() const
{
	uint32 Hash = HashCombine(GetTypeHash(EditLog.GetEpoch()), GetTypeHash(EditLog.GetCommitted().Num()));
	for (const FWWSVoxelEditCommand& Command : EditLog.GetCommitted())
	{
		Hash = HashCombine(Hash, GetTypeHash(Command.WorldCenterCm));
		Hash = HashCombine(Hash, GetTypeHash(Command.RadiusCm));
		Hash = HashCombine(Hash, GetTypeHash(static_cast<uint8>(Command.Operation)));
	}
	TArray<FGuid> Ids;
	States.GenerateKeyArray(Ids);
	Ids.Sort();
	for (const FGuid& Id : Ids)
	{
		const FWWSStructureState& State = States[Id];
		Hash = HashCombine(Hash, GetTypeHash(Id));
		Hash = HashCombine(Hash, GetTypeHash(State.Revision));
		Hash = HashCombine(Hash, GetTypeHash(State.bFoundationFailed));
		for (const int32 Node : State.FailedNodes)
		{
			Hash = HashCombine(Hash, GetTypeHash(Node));
		}
		for (const FWWSSettledRubbleProxy& Proxy : State.Rubble)
		{
			Hash = HashCombine(Hash, GetTypeHash(Proxy.WorldTransform.GetLocation()));
			Hash = HashCombine(Hash, GetTypeHash(Proxy.BoundsExtentCm));
		}
	}
	return Hash;
}
