#if WITH_DEV_AUTOMATION_TESTS

#include "Chaos/ErrorReporter.h"
#include "Collision/VoxelCollisionInvoker.h"
#include "Engine/World.h"
#include "GameFramework/Actor.h"
#include "GeometryCollection/GeometryCollection.h"
#include "GeometryCollection/GeometryCollectionClusteringUtility.h"
#include "GeometryCollection/GeometryCollectionComponent.h"
#include "GeometryCollection/GeometryCollectionObject.h"
#include "GeometryCollection/GeometryCollectionUtility.h"
#include "Misc/AutomationTest.h"
#include "PhysicsProxy/GeometryCollectionPhysicsProxy.h"
#include "Sculpt/Volume/VoxelSculptVolume.h"
#include "Tests/AutomationCommon.h"
#include "VoxelWorld.h"
#include "WWSDestructionAuthoritySubsystem.h"
#include "WWSVoxelEditSinkComponent.h"

// Neutral fixture (CR-GOV-095) for G10: real voxel ground, real collision and a real Geometry Collection.
namespace WWSDestructionPhysical
{
	const FGuid BlocksId(9, 9, 9, 9);
	constexpr float Step = 1.0f / 60.0f;
	constexpr double GroundRadius = 5000.0;
	constexpr double BlockSize = 300.0;
	/** Traces run beside the blocks. */
	constexpr double ProbeX = 700.0;
	const FVector NearCrater(2200, 0, 0);
	constexpr double NearRadius = 600.0;
	constexpr double UnderRadius = 900.0;

	enum class EStage : uint8 { Ground, NearCrater, Undermine, Settle, Done };

	struct FPhysicalScene
	{
		FTestWorldWrapper Wrapper;
		UWWSDestructionAuthoritySubsystem* Destruction = nullptr;
		UWWSVoxelEditSinkComponent* Sink = nullptr;
		UGeometryCollectionComponent* Blocks = nullptr;
		EStage Stage = EStage::Ground;
		int32 Frames = 0;
		int32 ReadyFrames = 0;
		double StageStart = 0.0;
		double StartTop = 0.0;

		UWorld* World() const { return Wrapper.GetTestWorld(); }

		TOptional<double> GroundHeight(double X, double Y) const
		{
			FHitResult Hit;
			FCollisionQueryParams Params;
			Params.AddIgnoredActor(Blocks ? Blocks->GetOwner() : nullptr);
			return World()->LineTraceSingleByChannel(Hit, FVector(X, Y, 2000), FVector(X, Y, -4000), ECC_Pawn, Params) ? TOptional<double>(Hit.ImpactPoint.Z) : TOptional<double>();
		}

		/** Highest and lowest block centre. */
		FVector2D BlockHeights() const
		{
			FVector2D Range(UE_BIG_NUMBER, -UE_BIG_NUMBER);
			const TSharedPtr<const FGeometryCollection> Rest = Blocks->GetRestCollection()->GetGeometryCollection();
			const TArray<FTransform3f>& Transforms = Blocks->GetComponentSpaceTransforms3f();
			for (int32 i = 0; i < Transforms.Num(); ++i)
			{
				if (Rest->TransformToGeometryIndex[i] != INDEX_NONE)
				{
					const double Z = (FTransform(Transforms[i]) * Blocks->GetComponentTransform()).GetLocation().Z;
					Range.X = FMath::Min(Range.X, Z);
					Range.Y = FMath::Max(Range.Y, Z);
				}
			}
			return Range;
		}

		void Next(EStage NewStage)
		{
			Stage = NewStage;
			StageStart = FPlatformTime::Seconds();
			Frames = 0;
			ReadyFrames = 0;
		}

		/** The new terrain needs a few frames to notice an edit, so one ready frame proves nothing. */
		bool TerrainSettled()
		{
			ReadyFrames = Sink->IsTerrainReady() ? ReadyFrames + 1 : 0;
			return ReadyFrames >= 20;
		}
	};

	/** 2 x 2 x 2 blocks in one cluster, standing on the origin and held in place until something releases them. */
	UGeometryCollectionComponent* AddBlocks(UWorld* World, bool bPairOneColumn = false)
	{
		TSharedPtr<FGeometryCollection> Collection;
		for (int32 i = 0; i < 8; ++i)
		{
			const FVector Center((i & 1 ? 0.5 : -0.5) * BlockSize, (i & 2 ? 0.5 : -0.5) * BlockSize, (i & 4 ? 1.5 : 0.5) * BlockSize);
			TSharedPtr<FGeometryCollection> Cube = GeometryCollection::MakeCubeElement(FTransform(Center), FVector(BlockSize * 0.98));
			if (Collection)
			{
				Collection->AppendGeometry(*Cube);
			}
			else
			{
				Collection = Cube;
			}
		}
		FGeometryCollectionClusteringUtility::ClusterAllBonesUnderNewRoot(Collection.Get());
		if (bPairOneColumn)
		{
			FGeometryCollectionClusteringUtility::ClusterBonesUnderNewNode(Collection.Get(), 1, { 1, 5 }, true);
		}

		UGeometryCollection* Asset = NewObject<UGeometryCollection>();
		Asset->SetGeometryCollection(Collection);
		Asset->bMassAsDensity = false;
		Asset->Mass = 80.0f;
		FGeometryCollectionCollisionTypeData& Shape = Asset->GetDefaultSizeSpecificData().CollisionShapes[0];
		Shape.CollisionType = ECollisionTypeEnum::Chaos_Volumetric;
		Shape.ImplicitType = EImplicitTypeEnum::Chaos_Implicit_Box;
		Asset->InvalidateCollection();
		// Built straight into the collection. CreateSimulationData would only fill the derived data cache.
		FSharedSimulationParameters Shared;
		Asset->GetSharedSimulationParams(Shared);
		Chaos::FErrorReporter Errors;
		BuildSimulationData(Errors, *Collection, Shared);

		AActor* Actor = World->SpawnActor<AActor>();
		UGeometryCollectionComponent* Component = NewObject<UGeometryCollectionComponent>(Actor);
		Actor->SetRootComponent(Component);
		Component->ObjectType = EObjectStateTypeEnum::Chaos_Object_Kinematic;
		Component->SetRestCollection(Asset);
		Component->SetCollisionProfileName(TEXT("Destructible"));
		Component->RegisterComponent();
		return Component;
	}

	bool Tick(FAutomationTestBase& Test, FPhysicalScene& Scene)
	{
		Scene.Wrapper.TickTestWorld(Step);
		++Scene.Frames;
		const double Elapsed = FPlatformTime::Seconds() - Scene.StageStart;
		if (Elapsed > 40.0)
		{
			Test.AddError(FString::Printf(TEXT("Stage %d did not finish in time"), static_cast<int32>(Scene.Stage)));
			return true;
		}
		// Ground that is a sphere of GroundRadius with its top at zero.
		const double Undisturbed = FMath::Sqrt(FMath::Square(GroundRadius) - FMath::Square(ProbeX)) - GroundRadius;

		switch (Scene.Stage)
		{
		case EStage::Ground:
		{
			if (!Scene.TerrainSettled())
			{
				return false;
			}
			const TOptional<double> Height = Scene.GroundHeight(ProbeX, 0);
			Test.AddInfo(FString::Printf(TEXT("Ground after %.1f s at %.0f cm, expected %.0f"), Elapsed, Height.Get(-99999.0), Undisturbed));
			if (!Test.TestTrue(TEXT("The filled ground has collision where it should"), Height.IsSet() && FMath::IsNearlyEqual(Height.GetValue(), Undisturbed, 60.0)))
			{
				return true;
			}
			Scene.Blocks = AddBlocks(Scene.World());
			FWWSStructureDesc Desc;
			Desc.StructureId = BlocksId;
			Desc.Nodes.SetNum(1);
			Desc.FoundationHalfExtentCm = FVector2D(BlockSize, BlockSize);
			Test.TestTrue(TEXT("Registered"), Scene.Destruction->RegisterStructure(Desc, Scene.Blocks));
			Scene.Destruction->SubmitVoxelEdit(NearCrater, NearRadius, EWWSVoxelEditOp::Carve);
			Scene.Next(EStage::NearCrater);
			return false;
		}
		case EStage::NearCrater:
		{
			if (!Scene.TerrainSettled() || Scene.Frames < 60)
			{
				return false;
			}
			const TOptional<double> Floor = Scene.GroundHeight(NearCrater.X, 0);
			const FVector2D Heights = Scene.BlockHeights();
			Test.AddInfo(FString::Printf(TEXT("Crater after %.1f s, floor %.0f cm, blocks %.0f to %.0f cm"), Elapsed, Floor.Get(-99999.0), Heights.X, Heights.Y));
			Test.TestTrue(TEXT("The crater has a real floor"), Floor.IsSet() && FMath::IsNearlyEqual(Floor.GetValue(), -NearRadius, 60.0));
			Test.TestTrue(TEXT("A crater beside the structure does not touch it"), !Scene.Destruction->FindState(BlocksId) && FMath::IsNearlyEqual(Heights.X, 0.5 * BlockSize, 2.0));
			Scene.StartTop = Heights.Y;
			Scene.Destruction->SubmitVoxelEdit(FVector::ZeroVector, UnderRadius, EWWSVoxelEditOp::Carve);
			const FWWSStructureState* State = Scene.Destruction->FindState(BlocksId);
			Test.TestTrue(TEXT("Digging under it fails the foundation"), State && State->bFoundationFailed);
			Scene.Next(EStage::Undermine);
			return false;
		}
		case EStage::Undermine:
		{
			if (!Scene.TerrainSettled())
			{
				return false;
			}
			const double Expected = -FMath::Sqrt(FMath::Square(UnderRadius) - FMath::Square(ProbeX));
			const TOptional<double> Height = Scene.GroundHeight(ProbeX, 0);
			Test.AddInfo(FString::Printf(TEXT("Excavation after %.1f s at %.0f cm, expected %.0f"), Elapsed, Height.Get(-99999.0), Expected));
			Test.TestTrue(TEXT("The excavation changed the collision"), Height.IsSet() && FMath::IsNearlyEqual(Height.GetValue(), Expected, 100.0));
			Scene.Next(EStage::Settle);
			return false;
		}
		case EStage::Settle:
		{
			const FWWSStructureState* State = Scene.Destruction->FindState(BlocksId);
			if (!State || State->Rubble.IsEmpty())
			{
				return false;
			}
			const FVector2D Heights = Scene.BlockHeights();
			double LowestBox = UE_BIG_NUMBER;
			for (const FWWSSettledRubbleProxy& Proxy : State->Rubble)
			{
				LowestBox = FMath::Min(LowestBox, Proxy.WorldTransform.GetLocation().Z - Proxy.BoundsExtentCm.Z);
			}
			Test.AddInfo(FString::Printf(TEXT("Settled after %d frames: blocks %.0f to %.0f cm, %d proxies down to %.0f cm"), Scene.Frames, Heights.X, Heights.Y, State->Rubble.Num(), LowestBox));
			Test.TestTrue(TEXT("The blocks fell into the hole"), Heights.X < -300.0 && Heights.Y < Scene.StartTop - 300.0);
			Test.TestTrue(TEXT("The voxel floor caught them"), LowestBox > -UnderRadius - 100.0);
			Scene.Next(EStage::Done);
			return true;
		}
		default:
			return true;
		}
	}
}

/** Part of a structure must be able to fall while the rest stands. No ground: whatever is released drops away. */
IMPLEMENT_SIMPLE_AUTOMATION_TEST(FWWSPartialCollapseTest, "WWS.StructuralDestruction.PhysicalPartialCollapse", EAutomationTestFlags::EditorContext | EAutomationTestFlags::EngineFilter)
bool FWWSPartialCollapseTest::RunTest(const FString&)
{
	using namespace WWSDestructionPhysical;
	FTestWorldWrapper Wrapper;
	if (!Wrapper.CreateTestWorld(EWorldType::Game) || !Wrapper.BeginPlayInTestWorld())
	{
		Wrapper.ForwardErrorMessages(this);
		return false;
	}
	UWWSDestructionAuthoritySubsystem* Destruction = Wrapper.GetTestWorld()->GetSubsystem<UWWSDestructionAuthoritySubsystem>();
	UGeometryCollectionComponent* Blocks = AddBlocks(Wrapper.GetTestWorld(), true);
	const TSharedPtr<const FGeometryCollection> Rest = Blocks->GetRestCollection()->GetGeometryCollection();
	const int32 Pair = Rest->Parent[1];
	TestTrue(TEXT("Blocks 1 and 5 share a cluster of their own"), Pair != INDEX_NONE && Pair == Rest->Parent[5] && Pair != Rest->Parent[0]);

	// Block 0 holds up block 4. The pair is one node. Blocks 2, 3, 6 and 7 are the rest.
	FWWSStructureDesc Desc;
	Desc.StructureId = BlocksId;
	Desc.Nodes.SetNum(4);
	Desc.Nodes[0].GeometryCollectionItem = 0;
	Desc.Nodes[0].DependentNodes = { 1 };
	Desc.Nodes[1].GeometryCollectionItem = 4;
	Desc.Nodes[2].GeometryCollectionItem = Pair;
	TestTrue(TEXT("Registered"), Destruction->RegisterStructure(Desc, Blocks));

	auto Height = [&](int32 Block) { return (FTransform(Blocks->GetComponentSpaceTransforms3f()[Block]) * Blocks->GetComponentTransform()).GetLocation().Z; };
	auto Run = [&] { for (int32 i = 0; i < 60; ++i) { Wrapper.TickTestWorld(Step); } };
	Run();
	const auto Check = [&](const TCHAR* When, TConstArrayView<int32> Fallen)
	{
		for (int32 Block = 0; Block < 8; ++Block)
		{
			const double Start = (Block & 4 ? 1.5 : 0.5) * BlockSize;
			const double Drop = Start - Height(Block);
			TestTrue(FString::Printf(TEXT("%s: block %d dropped %.0f cm"), When, Block, Drop), Fallen.Contains(Block) ? Drop > 100.0 : FMath::Abs(Drop) < 2.0);
		}
	};
	Check(TEXT("Untouched"), {});
	Destruction->DamageNode(BlocksId, 0, 1.0f);
	Run();
	Check(TEXT("One column down"), { 0, 4 });
	Destruction->DamageNode(BlocksId, 2, 1.0f);
	Run();
	Check(TEXT("The clustered column too"), { 0, 1, 4, 5 });
	Destruction->DamageNode(BlocksId, 3, 1.0f);
	Run();
	Check(TEXT("All down"), { 0, 1, 2, 3, 4, 5, 6, 7 });
	return true;
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FWWSPhysicalExcavationTest, "WWS.StructuralDestruction.PhysicalExcavationCollapse", EAutomationTestFlags::EditorContext | EAutomationTestFlags::EngineFilter)
bool FWWSPhysicalExcavationTest::RunTest(const FString&)
{
	using namespace WWSDestructionPhysical;
	TSharedRef<FPhysicalScene> Scene = MakeShared<FPhysicalScene>();
	if (!Scene->Wrapper.CreateTestWorld(EWorldType::Game) || !Scene->Wrapper.BeginPlayInTestWorld())
	{
		Scene->Wrapper.ForwardErrorMessages(this);
		return false;
	}
	UWorld* World = Scene->World();
	Scene->Destruction = World->GetSubsystem<UWWSDestructionAuthoritySubsystem>();

	AVoxelWorld* Terrain = World->SpawnActorDeferred<AVoxelWorld>(AVoxelWorld::StaticClass(), FTransform::Identity);
	Terrain->bUseCameraAsInvoker = false;
	Terrain->bEnableNavigation = false;
	Terrain->bWaitOnBeginPlay = false;
	Terrain->FinishSpawning(FTransform::Identity);

	AActor* Anchor = World->SpawnActor<AActor>();
	USceneComponent* Root = NewObject<USceneComponent>(Anchor);
	Anchor->SetRootComponent(Root);
	Root->RegisterComponent();
	UWWSVoxelEditSinkComponent::AddCollisionInvoker(Anchor, 3000.0f);
	Scene->Sink = NewObject<UWWSVoxelEditSinkComponent>(Anchor);
	Scene->Sink->SculptVolume = World->SpawnActor<AVoxelSculptVolume>();
	Scene->Sink->RegisterComponent();

	Scene->Destruction->SubmitVoxelEdit(FVector(0, 0, -GroundRadius), GroundRadius, EWWSVoxelEditOp::Fill);
	Scene->Next(EStage::Ground);
	// Latent, because voxel work finishes across engine frames.
	AddCommand(new FFunctionLatentCommand([this, Scene]() { return Tick(*this, *Scene); }));
	return true;
}

#endif
