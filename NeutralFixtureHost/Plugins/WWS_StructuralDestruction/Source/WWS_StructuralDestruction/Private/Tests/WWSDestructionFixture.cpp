#if WITH_DEV_AUTOMATION_TESTS

#include "Components/BoxComponent.h"
#include "Engine/World.h"
#include "GameFramework/Actor.h"
#include "Misc/AutomationTest.h"
#include "Tests/AutomationCommon.h"
#include "WWSDestructionAuthoritySubsystem.h"

// Neutral fixture (CR-GOV-095): abstract towers and slabs, no city, value or score.
namespace WWSDestructionFixture
{
	constexpr EAutomationTestFlags Flags = EAutomationTestFlags::EditorContext | EAutomationTestFlags::EngineFilter;
	const FGuid TowerId(1, 2, 3, 4);

	FWWSSupportGraphNode Node(std::initializer_list<int32> Dependents, bool bProtected = false)
	{
		FWWSSupportGraphNode N;
		N.DependentNodes = Dependents;
		N.bProtectedAnchor = bProtected;
		return N;
	}

	/** Two legs (0, 1) under a deck (2) that carries a mast (3). */
	TArray<FWWSSupportGraphNode> Table() { return { Node({ 2 }), Node({ 2 }), Node({ 3 }), Node({}) }; }

	FWWSStructureDesc Tower()
	{
		FWWSStructureDesc Desc;
		Desc.StructureId = TowerId;
		Desc.Nodes = Table();
		Desc.FoundationHalfExtentCm = FVector2D(1000, 1000);
		return Desc;
	}

	struct FWorld
	{
		FTestWorldWrapper Wrapper;
		UWWSDestructionAuthoritySubsystem* Destruction = nullptr;

		bool Start(FAutomationTestBase& Test, bool bReplica = false)
		{
			if (!Wrapper.CreateTestWorld(EWorldType::Game) || !Wrapper.BeginPlayInTestWorld())
			{
				Wrapper.ForwardErrorMessages(&Test);
				return false;
			}
			Destruction = Wrapper.GetTestWorld()->GetSubsystem<UWWSDestructionAuthoritySubsystem>();
			if (bReplica)
			{
				Destruction->ForceReplica();
			}
			return Test.TestNotNull(TEXT("Subsystem"), Destruction);
		}

		void Run(float Seconds)
		{
			for (int32 i = FMath::RoundToInt32(Seconds * 60.0f); i > 0; --i)
			{
				Wrapper.TickTestWorld(1.0f / 60.0f);
			}
		}

		UBoxComponent* AddBox(const FVector& Location, const FVector& Extent, bool bSimulate)
		{
			AActor* Actor = Wrapper.GetTestWorld()->SpawnActor<AActor>();
			UBoxComponent* Box = NewObject<UBoxComponent>(Actor);
			Box->SetBoxExtent(Extent);
			Box->SetCollisionProfileName(bSimulate ? TEXT("PhysicsActor") : TEXT("BlockAll"));
			Actor->SetRootComponent(Box);
			Box->SetWorldLocation(Location);
			Box->RegisterComponent();
			Box->SetSimulatePhysics(bSimulate);
			return Box;
		}
	};
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FWWSSupportGraphTest, "WWS.StructuralDestruction.SupportGraph", WWSDestructionFixture::Flags)
bool FWWSSupportGraphTest::RunTest(const FString&)
{
	using namespace WWSDestructionFixture;
	FWWSSupportGraph Graph;
	TestTrue(TEXT("Table is valid"), Graph.Initialize(Table()));
	TestEqual(TEXT("Damage below the limit fails nothing"), Graph.Damage(0, 0.6f).Num(), 0);
	TestEqual(TEXT("One leg goes alone"), Graph.Damage(0, 0.6f), TArray<int32>({ 0 }));
	TestEqual(TEXT("The second takes everything above it"), Graph.Damage(1, 1.0f), TArray<int32>({ 1, 2, 3 }));
	TestTrue(TEXT("Fully collapsed"), Graph.IsFullyCollapsed());
	TestEqual(TEXT("Rubble cannot fail again"), Graph.Damage(1, 1.0f).Num(), 0);

	Graph.Initialize(Table());
	TestEqual(TEXT("Foundation failure takes it all"), Graph.FailFoundation(), TArray<int32>({ 0, 1, 2, 3 }));

	Graph.Initialize({ Node({ 2 }), Node({ 2 }, true), Node({}) });
	TestEqual(TEXT("A protected leg takes no damage"), Graph.Damage(1, 5.0f).Num(), 0);
	TestEqual(TEXT("and keeps carrying the deck"), Graph.FailFoundation(), TArray<int32>({ 0 }));

	TestFalse(TEXT("Missing node refused"), Graph.Initialize({ Node({ 7 }) }));
	TestFalse(TEXT("No ground refused"), Graph.Initialize({ Node({ 1 }), Node({ 0 }) }));
	TestFalse(TEXT("Floating ring refused"), Graph.Initialize({ Node({}), Node({ 2 }), Node({ 1 }) }));

	// A 400-storey stack must fail in one finite cascade.
	TArray<FWWSSupportGraphNode> Stack;
	for (int32 i = 0; i < 400; ++i)
	{
		Stack.Add(i < 399 ? Node({ i + 1 }) : Node({}));
	}
	Graph.Initialize(Stack);
	TestEqual(TEXT("Everything above the cut falls"), Graph.Damage(100, 1.0f).Num(), 300);
	return true;
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FWWSFoundationTest, "WWS.StructuralDestruction.FoundationExcavation", WWSDestructionFixture::Flags)
bool FWWSFoundationTest::RunTest(const FString&)
{
	auto Carve = [](FVector Center, float Radius, EWWSVoxelEditOp Op = EWWSVoxelEditOp::Carve)
	{
		FWWSVoxelEditCommand C;
		C.WorldCenterCm = Center;
		C.RadiusCm = Radius;
		C.Operation = Op;
		return C;
	};
	FWWSFoundationMonitorConfig Config;
	Config.SamplesPerSide = 64;
	FWWSFoundationMonitor Monitor;
	Monitor.Initialize(FTransform::Identity, FVector2D(1000, 1000), Config);

	Monitor.Apply(Carve(FVector::ZeroVector, 290.0f));
	TestEqual(TEXT("Digging that stays above 3 m does not count"), Monitor.GetExcavatedRatio(), 0.0);
	Monitor.Apply(Carve(FVector::ZeroVector, 600.0f));
	const double OneCrater = UE_DOUBLE_PI * (600.0 * 600.0 - 300.0 * 300.0) / (2000.0 * 2000.0);
	TestNearlyEqual(TEXT("A 6 m crater opens a known circle at 3 m"), Monitor.GetExcavatedRatio(), OneCrater, 0.01);
	TestFalse(TEXT("21% is not enough"), Monitor.HasFailed());
	const double Before = Monitor.GetExcavatedRatio();
	Monitor.Apply(Carve(FVector::ZeroVector, 600.0f));
	TestEqual(TEXT("Digging the same hole twice adds nothing"), Monitor.GetExcavatedRatio(), Before);
	Monitor.Apply(Carve(FVector(700, 700, 0), 600.0f));
	Monitor.Apply(Carve(FVector(-700, -700, 0), 600.0f));
	TestTrue(TEXT("Past 40% the foundation fails"), Monitor.GetExcavatedRatio() >= 0.4 && Monitor.HasFailed());
	Monitor.Apply(Carve(FVector::ZeroVector, 3000.0f, EWWSVoxelEditOp::Fill));
	TestEqual(TEXT("Filling restores the ground"), Monitor.GetExcavatedRatio(), 0.0);

	// The threshold itself, on a footprint where one row is exactly 10%.
	Config.SamplesPerSide = 10;
	Monitor.Initialize(FTransform::Identity, FVector2D(1000, 1000), Config);
	auto DigRow = [&](int32 Row)
	{
		for (int32 Column = 0; Column < 10; ++Column)
		{
			Monitor.Apply(Carve(FVector(-900 + 200 * Row, -900 + 200 * Column, -300), 50.0f));
		}
	};
	DigRow(0); DigRow(1); DigRow(2);
	TestFalse(TEXT("30% stands"), Monitor.HasFailed());
	DigRow(3);
	TestNearlyEqual(TEXT("Four rows are 40%"), Monitor.GetExcavatedRatio(), 0.4, 0.0001);
	TestTrue(TEXT("Exactly 40% fails"), Monitor.HasFailed());
	return true;
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FWWSEditLogTest, "WWS.StructuralDestruction.EditLogOrdering", WWSDestructionFixture::Flags)
bool FWWSEditLogTest::RunTest(const FString&)
{
	FWWSVoxelEditLog Server;
	Server.Reset(3);
	for (int32 i = 0; i < 50; ++i)
	{
		FWWSVoxelEditCommand C;
		C.RadiusCm = 100.0f + i;
		Server.Append(C);
	}
	TArray<FWWSVoxelEditCommand> Mail = Server.GetCommitted();
	Mail.Append(Server.GetCommitted());
	FRandomStream Random(5);
	for (int32 i = Mail.Num() - 1; i > 0; --i)
	{
		Mail.Swap(i, Random.RandHelper(i + 1));
	}

	FWWSVoxelEditLog Client;
	Client.Reset(3);
	TArray<int32> Applied;
	bool bSawGap = false;
	for (const FWWSVoxelEditCommand& C : Mail)
	{
		for (const FWWSVoxelEditCommand& Ready : Client.Receive(C))
		{
			Applied.Add(Ready.EditSequenceId);
		}
		bSawGap |= Client.HasGap();
	}
	TestTrue(TEXT("The shuffle caused gaps"), bSawGap);
	TestFalse(TEXT("No gap remains"), Client.HasGap());
	TestEqual(TEXT("Each edit applied once"), Applied.Num(), 50);
	for (int32 i = 0; i < Applied.Num(); ++i)
	{
		TestEqual(TEXT("In order"), Applied[i], i + 1);
	}
	FWWSVoxelEditCommand Stale;
	Stale.EditSequenceId = 51;
	Stale.Epoch = 2;
	TestEqual(TEXT("Another epoch is ignored"), Client.Receive(Stale).Num(), 0);
	return true;
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FWWSRubbleMergeTest, "WWS.StructuralDestruction.RubbleNeverDisappears", WWSDestructionFixture::Flags)
bool FWWSRubbleMergeTest::RunTest(const FString&)
{
	FRandomStream Random(9);
	TArray<FBox> Pieces;
	for (int32 i = 0; i < 2000; ++i)
	{
		const FVector Center(Random.FRandRange(-9000, 9000), Random.FRandRange(-9000, 9000), Random.FRandRange(0, 900));
		Pieces.Add(FBox::BuildAABB(Center, FVector(Random.FRandRange(10, 90))));
	}
	for (const int32 Max : { 1, 8, 32, 500 })
	{
		const TArray<FBox> Proxies = WWSRubble::BuildProxies(Pieces, 400.0, Max);
		TestTrue(TEXT("Within the cap"), Proxies.Num() > 0 && Proxies.Num() <= Max);
		int32 Uncovered = 0;
		for (const FBox& Piece : Pieces)
		{
			Uncovered += Proxies.ContainsByPredicate([&Piece](const FBox& P) { return P.ExpandBy(0.01).IsInside(Piece); }) ? 0 : 1;
		}
		TestEqual(TEXT("Every piece is inside some proxy"), Uncovered, 0);
	}
	TestEqual(TEXT("Nothing in, nothing out"), WWSRubble::BuildProxies({}, 400.0, 32).Num(), 0);
	return true;
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FWWSSlowSettleTest, "WWS.StructuralDestruction.SlowRubbleIsCorrected", WWSDestructionFixture::Flags)
bool FWWSSlowSettleTest::RunTest(const FString&)
{
	using namespace WWSDestructionFixture;
	FWorld World;
	if (!World.Start(*this))
	{
		return false;
	}
	UWWSDestructionAuthoritySubsystem& Authority = *World.Destruction;
	Authority.RubbleConfig.MaxSettleSeconds = 0.25f;
	World.AddBox(FVector(0, 0, -50), FVector(3000, 3000, 50), false);
	UPrimitiveComponent* Block = World.AddBox(FVector(0, 0, 1500), FVector(40), true);
	Authority.RegisterStructure(Tower(), nullptr);
	Authority.TrackDebris(TowerId, { Block });
	Authority.DamageNode(TowerId, 0, 1.0f);
	Authority.DamageNode(TowerId, 1, 1.0f);
	World.Run(0.5f);
	TestTrue(TEXT("Out of time: committed in mid-air"), Authority.FindState(TowerId)->Rubble.Num() == 1 && Authority.FindState(TowerId)->Rubble[0].WorldTransform.GetLocation().Z > 500.0);
	World.Run(4.0f);
	const FWWSStructureState* State = Authority.FindState(TowerId);
	TestNearlyEqual(TEXT("Corrected once the block lies still"), State->Rubble[0].WorldTransform.GetLocation().Z, Block->GetComponentLocation().Z, 1.0);
	const int32 Revision = State->Revision;
	World.Run(1.0f);
	TestEqual(TEXT("and then left alone"), Authority.FindState(TowerId)->Revision, Revision);
	return true;
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FWWSLateJoinTest, "WWS.StructuralDestruction.LateJoinConverges", WWSDestructionFixture::Flags)
bool FWWSLateJoinTest::RunTest(const FString&)
{
	using namespace WWSDestructionFixture;
	FWorld Server;
	if (!Server.Start(*this))
	{
		return false;
	}
	UWWSDestructionAuthoritySubsystem& Authority = *Server.Destruction;
	TestTrue(TEXT("Registered"), Authority.RegisterStructure(Tower(), nullptr));
	TestFalse(TEXT("Duplicate id refused"), [&] { AddExpectedError(TEXT("refused"), EAutomationExpectedErrorFlags::Contains, 1); return Authority.RegisterStructure(Tower(), nullptr); }());

	// Real falling blocks stand in for the broken structure.
	Server.AddBox(FVector(0, 0, -50), FVector(3000, 3000, 50), false);
	TArray<UPrimitiveComponent*> Debris;
	for (int32 i = 0; i < 6; ++i)
	{
		Debris.Add(Server.AddBox(FVector(-500 + 200 * i, 0, 300 + 60 * i), FVector(40), true));
	}
	Authority.TrackDebris(TowerId, Debris);

	Authority.VoxelEditPolicy.BindLambda([](FWWSVoxelEditCommand& C) { C.RadiusCm = FMath::Min(C.RadiusCm, 600.0f); return C.WorldCenterCm.X < 5000.0; });
	TestFalse(TEXT("Policy refuses a protected area"), Authority.SubmitVoxelEdit(FVector(6000, 0, 0), 100.0f, EWWSVoxelEditOp::Carve));
	TestFalse(TEXT("Malformed edit refused"), Authority.SubmitVoxelEdit(FVector::ZeroVector, -1.0f, EWWSVoxelEditOp::Carve));
	TestEqual(TEXT("Refused edits are not logged"), Authority.GetEditLog().GetCommitted().Num(), 0);

	TestEqual(TEXT("A leg fails"), Authority.DamageNode(TowerId, 0, 1.0f).Num(), 1);
	Authority.SubmitVoxelEdit(FVector::ZeroVector, 5000.0f, EWWSVoxelEditOp::Carve);
	TestEqual(TEXT("Policy caps the radius"), Authority.GetEditLog().GetCommitted()[0].RadiusCm, 600.0f);
	TestFalse(TEXT("Still standing"), Authority.FindState(TowerId)->bFoundationFailed);
	Authority.SubmitVoxelEdit(FVector(700, 700, 0), 600.0f, EWWSVoxelEditOp::Carve);
	Authority.SubmitVoxelEdit(FVector(-700, -700, 0), 600.0f, EWWSVoxelEditOp::Carve);
	const FWWSStructureState* State = Authority.FindState(TowerId);
	TestTrue(TEXT("Undermined"), State->bFoundationFailed);
	TestEqual(TEXT("All nodes down"), State->FailedNodes.Num(), 4);
	const FWWSStructureState Early = *State;

	TestEqual(TEXT("No rubble while it falls"), State->Rubble.Num(), 0);
	Server.Run(4.0f);
	State = Authority.FindState(TowerId);
	TestTrue(TEXT("Rubble settled into proxies"), State->Rubble.Num() > 0);
	for (const UPrimitiveComponent* Body : Debris)
	{
		TestTrue(TEXT("Proxies cover the real debris"), State->Rubble.ContainsByPredicate([Body](const FWWSSettledRubbleProxy& P)
		{
			return FBox::BuildAABB(P.WorldTransform.GetLocation(), P.BoundsExtentCm).ExpandBy(1.0).IsInside(Body->GetComponentLocation());
		}));
	}

	// The late joiner gets edits newest-first, sees a stale state last, and only then streams the structure in.
	FWorld Joiner;
	if (!Joiner.Start(*this, true))
	{
		return false;
	}
	UWWSDestructionAuthoritySubsystem& Replica = *Joiner.Destruction;
	TestFalse(TEXT("A replica cannot commit edits"), Replica.SubmitVoxelEdit(FVector::ZeroVector, 100.0f, EWWSVoxelEditOp::Carve));
	const TArray<FWWSVoxelEditCommand>& Log = Authority.GetEditLog().GetCommitted();
	for (int32 i = Log.Num() - 1; i >= 0; --i)
	{
		TestTrue(TEXT("Not in sync until the first edit is here"), i == Log.Num() - 1 || !Replica.IsInSync());
		Replica.ReceiveVoxelEdit(Log[i]);
	}
	TestTrue(TEXT("In sync"), Replica.IsInSync());
	Replica.ReceiveStructureState(*State);
	Replica.ReceiveStructureState(Early);
	TestTrue(TEXT("Streamed in after the state"), Replica.RegisterStructure(Tower(), nullptr));
	TestEqual(TEXT("Peers agree"), Replica.GetConvergenceHash(), Authority.GetConvergenceHash());
	TestEqual(TEXT("Foundation agrees"), Replica.GetExcavatedRatio(TowerId), Authority.GetExcavatedRatio(TowerId));

	// Same blocking geometry: the same trace must hit the same height on both.
	for (const FWWSSettledRubbleProxy& Proxy : State->Rubble)
	{
		FHitResult Hits[2];
		const FVector At = Proxy.WorldTransform.GetLocation();
		int32 i = 0;
		for (FWorld* World : { &Server, &Joiner })
		{
			TestTrue(TEXT("Rubble blocks"), World->Wrapper.GetTestWorld()->LineTraceSingleByObjectType(Hits[i++], At + FVector(0, 0, 2000), At, FCollisionObjectQueryParams(ECC_WorldStatic)));
		}
		TestNearlyEqual(TEXT("Same surface on both peers"), Hits[0].ImpactPoint.Z, Hits[1].ImpactPoint.Z, 0.01);
	}

	// Rapid restart.
	Authority.ResetForNewEpoch();
	TestNull(TEXT("Damage is gone"), Authority.FindState(TowerId));
	TestEqual(TEXT("Ground is whole"), Authority.GetExcavatedRatio(TowerId), 0.0f);
	Replica.ReceiveEpoch(Authority.GetEditLog().GetEpoch());
	Replica.ReceiveStructureState(Early);
	TestNull(TEXT("A state from the last match cannot enter the new one"), Replica.FindState(TowerId));
	TestEqual(TEXT("Peers agree after restart"), Replica.GetConvergenceHash(), Authority.GetConvergenceHash());
	Authority.VoxelEditPolicy.Unbind();
	TestEqual(TEXT("It can be destroyed again"), Authority.DamageNode(TowerId, 0, 1.0f).Num(), 1);
	return true;
}

#endif
