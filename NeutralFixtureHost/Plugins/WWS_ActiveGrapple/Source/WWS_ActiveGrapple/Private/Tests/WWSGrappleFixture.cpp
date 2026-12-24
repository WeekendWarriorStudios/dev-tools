#if WITH_DEV_AUTOMATION_TESTS

#include "Components/BoxComponent.h"
#include "Engine/World.h"
#include "GameFramework/Actor.h"
#include "Misc/AutomationTest.h"
#include "Tests/AutomationCommon.h"
#include "WWSGrappleAuthorityComponent.h"
#include "WWSGripRegistrySubsystem.h"

// Neutral fixture (CR-GOV-095): two plain mass blocks in an empty world.
namespace WWSGrappleFixture
{
	constexpr EAutomationTestFlags Flags = EAutomationTestFlags::EditorContext | EAutomationTestFlags::EngineFilter;
	constexpr float Step = 1.0f / 60.0f;

	struct FBlocks
	{
		FTestWorldWrapper Wrapper;
		UBoxComponent* A = nullptr;
		UBoxComponent* B = nullptr;
		UWWSGrappleAuthorityComponent* Grapple = nullptr;

		UBoxComponent* AddBlock(const FVector& Location, float Mass)
		{
			AActor* Actor = Wrapper.GetTestWorld()->SpawnActor<AActor>();
			UBoxComponent* Box = NewObject<UBoxComponent>(Actor);
			Box->SetBoxExtent(FVector(50.0));
			Box->SetCollisionProfileName(TEXT("PhysicsActor"));
			Actor->SetRootComponent(Box);
			Box->SetWorldLocation(Location);
			Box->RegisterComponent();
			Box->SetEnableGravity(false);
			Box->SetSimulatePhysics(true);
			Box->SetMassOverrideInKg(NAME_None, Mass);
			return Box;
		}

		bool Start(FAutomationTestBase& Test, float MassA, float MassB)
		{
			if (!Wrapper.CreateTestWorld(EWorldType::Game) || !Wrapper.BeginPlayInTestWorld())
			{
				Wrapper.ForwardErrorMessages(&Test);
				return false;
			}
			A = AddBlock(FVector(-60, 0, 0), MassA);
			B = AddBlock(FVector(60, 0, 0), MassB);
			Grapple = NewObject<UWWSGrappleAuthorityComponent>(A->GetOwner());
			Grapple->RegisterComponent();
			Run(0.1f);
			return true;
		}

		EWWSGripRejection Grip() { return Grapple->TryBeginGrip(A, NAME_None, B, NAME_None, FVector::ZeroVector); }

		void Run(float Seconds)
		{
			for (int32 i = FMath::RoundToInt32(Seconds / Step); i > 0; --i)
			{
				Wrapper.TickTestWorld(Step);
			}
		}

		int32 Reserved() const { return Wrapper.GetTestWorld()->GetSubsystem<UWWSGripRegistrySubsystem>()->NumReservedAnchors(); }
		EWWSSafeReleaseReason Reason() const { return Grapple->GetReservation().ReleaseReason; }
	};
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FWWSGrappleRatioTest, "WWS.ActiveGrapple.MassRatioGate", WWSGrappleFixture::Flags)
bool FWWSGrappleRatioTest::RunTest(const FString&)
{
	using namespace WWSGrappleFixture;
	const TTuple<float, float, EWWSGripRejection> Cases[] = {
		MakeTuple(20.0f, 20.0f, EWWSGripRejection::Accepted),
		MakeTuple(20.0f, 80.0f, EWWSGripRejection::Accepted),
		MakeTuple(80.0f, 20.0f, EWWSGripRejection::Accepted),
		MakeTuple(20.0f, 100.0f, EWWSGripRejection::MassRatio),
		MakeTuple(100.0f, 20.0f, EWWSGripRejection::MassRatio) };
	for (const auto& [MassA, MassB, Expected] : Cases)
	{
		FBlocks Blocks;
		if (!Blocks.Start(*this, MassA, MassB))
		{
			return false;
		}
		TestEqual(FString::Printf(TEXT("%.0f vs %.0f"), MassA, MassB), Blocks.Grip(), Expected);
		TestEqual(TEXT("A refused grip leaves no reservation"), Blocks.Reserved(), Expected == EWWSGripRejection::Accepted ? 2 : 0);
	}
	return true;
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FWWSGrappleHoldTest, "WWS.ActiveGrapple.HoldsUnderLoad", WWSGrappleFixture::Flags)
bool FWWSGrappleHoldTest::RunTest(const FString&)
{
	using namespace WWSGrappleFixture;
	for (const float MassB : { 20.0f, 80.0f })
	{
		FBlocks Blocks;
		if (!Blocks.Start(*this, 20.0f, MassB))
		{
			return false;
		}
		TestEqual(TEXT("Bound"), Blocks.Grip(), EWWSGripRejection::Accepted);
		Blocks.A->SetPhysicsLinearVelocity(FVector(-300, 0, 200));
		float Worst = 0.0f;
		for (int32 i = 0; i < 180; ++i)
		{
			Blocks.Run(Step);
			Worst = FMath::Max(Worst, Blocks.Grapple->GetStretchCm());
		}
		AddInfo(FString::Printf(TEXT("20 vs %.0f: worst stretch %.1f cm, final %.2f cm"), MassB, Worst, Blocks.Grapple->GetStretchCm()));
		TestTrue(TEXT("Still gripping after a hard pull"), Blocks.Grapple->IsGripping());
		TestTrue(TEXT("The pull actually loaded the grip"), Worst > 1.0f);
		TestTrue(TEXT("Stretch stays inside the limit"), Worst < Blocks.Grapple->Config.MaxConstraintStretchCm);
		TestTrue(TEXT("The drive pulls the anchors back together"), Blocks.Grapple->GetStretchCm() < 5.0f);
		TestTrue(TEXT("The other body was dragged along"), Blocks.B->GetPhysicsLinearVelocity().X < -10.0);
	}
	return true;
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FWWSGrappleStretchTest, "WWS.ActiveGrapple.TeleportReleasesSafely", WWSGrappleFixture::Flags)
bool FWWSGrappleStretchTest::RunTest(const FString&)
{
	using namespace WWSGrappleFixture;
	FBlocks Blocks;
	if (!Blocks.Start(*this, 20.0f, 20.0f))
	{
		return false;
	}
	Blocks.Grip();
	// Far enough that the capped drive cannot close the gap inside the grace time.
	Blocks.B->SetWorldLocation(FVector(10000, 0, 0), false, nullptr, ETeleportType::TeleportPhysics);
	Blocks.Run(0.1f);
	TestTrue(TEXT("Held during the grace time"), Blocks.Grapple->IsGripping());
	TestTrue(TEXT("Stretch is seen"), Blocks.Grapple->GetStretchCm() > 150.0f);
	Blocks.Run(0.3f);
	TestEqual(TEXT("Released for divergence"), Blocks.Reason(), EWWSSafeReleaseReason::StretchDivergence);
	TestEqual(TEXT("Anchors are free again"), Blocks.Reserved(), 0);

	const FWWSGrappleConstraintConfig& Config = Blocks.Grapple->Config;
	const double MaxSpeed = Config.MaxLinearDriveForce / 20.0 * (Config.DivergenceGraceSeconds + 0.1);
	const double Speed = Blocks.B->GetPhysicsLinearVelocity().Size();
	AddInfo(FString::Printf(TEXT("Speed after release %.0f cm/s (force cap allows %.0f)"), Speed, MaxSpeed));
	TestTrue(TEXT("The force cap bounds the speed"), Speed <= MaxSpeed);
	Blocks.Run(0.2f);
	TestTrue(TEXT("Nothing pulls after release"), FMath::IsNearlyEqual(Blocks.B->GetPhysicsLinearVelocity().Size(), Speed, Speed * 0.05 + 1.0));
	return true;
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FWWSGrappleBriefStretchTest, "WWS.ActiveGrapple.BriefStretchIsForgiven", WWSGrappleFixture::Flags)
bool FWWSGrappleBriefStretchTest::RunTest(const FString&)
{
	using namespace WWSGrappleFixture;
	FBlocks Blocks;
	if (!Blocks.Start(*this, 20.0f, 20.0f))
	{
		return false;
	}
	Blocks.Grip();
	for (int32 i = 0; i < 4; ++i)
	{
		Blocks.B->SetWorldLocation(FVector(10000, 0, 0), false, nullptr, ETeleportType::TeleportPhysics);
		Blocks.Run(0.1f);
		TestTrue(TEXT("The spike is over the limit"), Blocks.Grapple->GetStretchCm() > Blocks.Grapple->Config.MaxConstraintStretchCm);
		Blocks.A->SetPhysicsLinearVelocity(FVector::ZeroVector);
		Blocks.B->SetPhysicsLinearVelocity(FVector::ZeroVector);
		Blocks.B->SetWorldLocation(Blocks.A->GetComponentLocation() + FVector(120, 0, 0), false, nullptr, ETeleportType::TeleportPhysics);
		Blocks.Run(0.1f);
	}
	TestTrue(TEXT("Separate short spikes do not add up"), Blocks.Grapple->IsGripping());
	return true;
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FWWSGrappleLossTest, "WWS.ActiveGrapple.LostAnchorsAndLinks", WWSGrappleFixture::Flags)
bool FWWSGrappleLossTest::RunTest(const FString&)
{
	using namespace WWSGrappleFixture;
	auto Expect = [this](const TCHAR* What, EWWSSafeReleaseReason Reason, TFunctionRef<void(FBlocks&)> Break)
	{
		FBlocks Blocks;
		if (!Blocks.Start(*this, 20.0f, 20.0f))
		{
			return;
		}
		Blocks.Grip();
		Blocks.Run(0.1f);
		Break(Blocks);
		Blocks.Run(0.05f);
		TestEqual(What, Blocks.Reason(), Reason);
		TestEqual(TEXT("Both anchors are free"), Blocks.Reserved(), 0);
		TestEqual(TEXT("Bind and release each raise the revision"), Blocks.Grapple->GetReservation().Revision, 2);
	};
	Expect(TEXT("Severed"), EWWSSafeReleaseReason::AnchorLost, [](FBlocks& X) { X.Grapple->NotifyAnchorSevered(X.B, NAME_None); });
	Expect(TEXT("Body deleted mid-grip"), EWWSSafeReleaseReason::AnchorLost, [](FBlocks& X) { X.B->DestroyComponent(); });
	Expect(TEXT("Physics switched off"), EWWSSafeReleaseReason::AnchorLost, [](FBlocks& X) { X.B->SetSimulatePhysics(false); });
	Expect(TEXT("Target actor destroyed"), EWWSSafeReleaseReason::ParticipantLost, [](FBlocks& X) { X.B->GetOwner()->Destroy(); });
	Expect(TEXT("Packet loss"), EWWSSafeReleaseReason::PacketLoss, [](FBlocks& X) { X.Grapple->ReportPacketLoss(0.1f); X.Grapple->ReportPacketLoss(0.5f); });
	Expect(TEXT("Disconnect"), EWWSSafeReleaseReason::Disconnected, [](FBlocks& X) { X.Grapple->ReleaseGrip(EWWSSafeReleaseReason::Disconnected); });
	return true;
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FWWSGrappleReserveTest, "WWS.ActiveGrapple.AnchorsAreExclusive", WWSGrappleFixture::Flags)
bool FWWSGrappleReserveTest::RunTest(const FString&)
{
	using namespace WWSGrappleFixture;
	FBlocks Blocks;
	if (!Blocks.Start(*this, 20.0f, 20.0f))
	{
		return false;
	}
	UBoxComponent* C = Blocks.AddBlock(FVector(60, 120, 0), 20.0f);
	UWWSGrappleAuthorityComponent* Rival = NewObject<UWWSGrappleAuthorityComponent>(C->GetOwner());
	Rival->RegisterComponent();
	Blocks.Run(0.05f);

	TestEqual(TEXT("Out of reach"), Blocks.Grapple->TryBeginGrip(Blocks.A, NAME_None, Blocks.B, NAME_None, FVector(0, 0, 900)), EWWSGripRejection::OutOfReach);
	TestEqual(TEXT("First grip"), Blocks.Grip(), EWWSGripRejection::Accepted);
	TestEqual(TEXT("One grip at a time"), Blocks.Grip(), EWWSGripRejection::AlreadyGripping);
	TestEqual(TEXT("Rival cannot take a held anchor"), Rival->TryBeginGrip(C, NAME_None, Blocks.B, NAME_None, FVector(60, 60, 0)), EWWSGripRejection::AnchorReserved);
	Blocks.Grapple->ReleaseGrip();
	TestEqual(TEXT("Rival can once it is free"), Rival->TryBeginGrip(C, NAME_None, Blocks.B, NAME_None, FVector(60, 60, 0)), EWWSGripRejection::Accepted);
	return true;
}

#endif
