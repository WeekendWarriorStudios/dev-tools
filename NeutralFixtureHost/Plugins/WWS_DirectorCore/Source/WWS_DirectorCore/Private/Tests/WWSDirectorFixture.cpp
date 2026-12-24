#include "WWSDirectorFixtureListener.h"

#if WITH_DEV_AUTOMATION_TESTS

#include "Engine/World.h"
#include "GameFramework/Actor.h"
#include "Misc/AutomationTest.h"
#include "Tests/AutomationCommon.h"

// Neutral fixture (CR-GOV-095): synthetic units with a price, no armies or creatures.
namespace WWSDirectorFixture
{
	UE_DEFINE_GAMEPLAY_TAG_STATIC(Tag_Small, "WWS.Fixture.Unit.Small");
	UE_DEFINE_GAMEPLAY_TAG_STATIC(Tag_Large, "WWS.Fixture.Unit.Large");
	UE_DEFINE_GAMEPLAY_TAG_STATIC(Tag_Heat, "WWS.Fixture.Heat");
	UE_DEFINE_GAMEPLAY_TAG_STATIC(Tag_Noise, "WWS.Fixture.Heat.Noise");
	UE_DEFINE_GAMEPLAY_TAG_STATIC(Tag_Damage, "WWS.Fixture.Heat.Damage");

	constexpr EAutomationTestFlags Flags = EAutomationTestFlags::EditorContext | EAutomationTestFlags::EngineFilter;

	struct FRig
	{
		FTestWorldWrapper Wrapper;
		UWWSDirectorKernelComponent* Kernel = nullptr;
		UWWSDirectorFixtureListener* Seen = nullptr;

		bool Start(FAutomationTestBase& Test)
		{
			if (!Wrapper.CreateTestWorld(EWorldType::Game) || !Wrapper.BeginPlayInTestWorld())
			{
				Wrapper.ForwardErrorMessages(&Test);
				return false;
			}
			AActor* Actor = Wrapper.GetTestWorld()->SpawnActor<AActor>();
			Kernel = NewObject<UWWSDirectorKernelComponent>(Actor);
			Kernel->RegisterComponent();
			Kernel->Config.SpawnOptions = { { Tag_Small, 10.0f, 3.0f }, { Tag_Large, 35.0f, 1.0f } };
			Seen = NewObject<UWWSDirectorFixtureListener>(Actor);
			Seen->Listen(*Kernel);
			return true;
		}

		void Run(float Seconds)
		{
			for (int32 i = FMath::RoundToInt32(Seconds * 30.0f); i > 0; --i)
			{
				Kernel->Advance(1.0f / 30.0f);
			}
		}

		void Heat(FGameplayTag Channel, float Intensity, FVector Location = FVector::ZeroVector)
		{
			FWWSThreatHeatSample Sample;
			Sample.ChannelTag = Channel;
			Sample.Intensity = Intensity;
			Sample.Location = Location;
			Kernel->ReportHeat(Sample);
		}
	};

	FWWSDirectorBudget Budget(float Points, int32 Cap, float Escalation = 1.0f)
	{
		FWWSDirectorBudget B;
		B.TotalPoints = Points;
		B.ActiveUnitCap = Cap;
		B.EscalationMultiplier = Escalation;
		return B;
	}
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FWWSDirectorBudgetTest, "WWS.DirectorCore.BudgetAndCap", WWSDirectorFixture::Flags)
bool FWWSDirectorBudgetTest::RunTest(const FString&)
{
	using namespace WWSDirectorFixture;
	FRig Rig;
	if (!Rig.Start(*this))
	{
		return false;
	}
	TestFalse(TEXT("No wave without a run"), Rig.Kernel->BeginWave(Budget(100, 3)));
	const int32 Run = Rig.Kernel->BeginRun(42);
	TestFalse(TEXT("A budget that buys nothing is refused"), Rig.Kernel->BeginWave(Budget(5, 3)));
	TestTrue(TEXT("Wave starts"), Rig.Kernel->BeginWave(Budget(100, 3)));
	TestFalse(TEXT("One wave at a time"), Rig.Kernel->BeginWave(Budget(100, 3)));

	Rig.Run(60.0f);
	TestEqual(TEXT("The cap holds"), Rig.Kernel->GetActiveUnits(), 3);
	TestEqual(TEXT("Nothing is requested past the cap"), Rig.Seen->Spawns.Num(), 3);

	int32 Removed = 0;
	for (int32 Guard = 0; Guard < 100 && Rig.Seen->WavesCompleted == 0; ++Guard)
	{
		if (Rig.Seen->Spawns.IsValidIndex(Removed))
		{
			Rig.Kernel->NotifyUnitRemoved(Run, Rig.Seen->Spawns[Removed++].UnitId);
		}
		Rig.Run(4.0f);
		TestTrue(TEXT("Never over the cap"), Rig.Kernel->GetActiveUnits() <= 3);
	}
	TestEqual(TEXT("Wave completes once"), Rig.Seen->WavesCompleted, 1);
	const float Spent = Rig.Kernel->GetBudget().SpentPoints;
	TestTrue(TEXT("Never overspent"), Spent <= 100.0f);
	TestTrue(TEXT("No affordable unit was left unspent"), Spent > 90.0f);
	Rig.Kernel->NotifyUnitRemoved(Run, 1);
	TestEqual(TEXT("Repeated removals are harmless"), Rig.Kernel->GetActiveUnits(), 0);
	return true;
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FWWSDirectorHeatTest, "WWS.DirectorCore.HeatDecayAndEscalation", WWSDirectorFixture::Flags)
bool FWWSDirectorHeatTest::RunTest(const FString&)
{
	using namespace WWSDirectorFixture;
	FRig Rig;
	if (!Rig.Start(*this))
	{
		return false;
	}
	Rig.Kernel->Config.EscalationHeat = 150.0f;
	Rig.Kernel->BeginRun(1);
	Rig.Heat(Tag_Noise, 80.0f);
	Rig.Heat(Tag_Damage, 40.0f);
	Rig.Heat(Tag_Damage, std::numeric_limits<float>::quiet_NaN());
	TestNearlyEqual(TEXT("Parent channel adds its children"), Rig.Kernel->GetHeat(Tag_Heat), 120.0f, 0.01f);
	TestNearlyEqual(TEXT("Channels stay apart"), Rig.Kernel->GetHeat(Tag_Damage), 40.0f, 0.01f);
	Rig.Run(10.0f);
	TestNearlyEqual(TEXT("Half is left after one half-life"), Rig.Kernel->GetHeat(Tag_Heat), 60.0f, 0.1f);
	TestEqual(TEXT("Not escalated yet"), Rig.Seen->Escalations, 0);

	Rig.Heat(Tag_Noise, 200.0f);
	Rig.Run(1.0f);
	Rig.Run(200.0f);
	Rig.Heat(Tag_Noise, 500.0f);
	Rig.Run(1.0f);
	Rig.Kernel->TriggerEscalation();
	TestEqual(TEXT("Escalates once per run"), Rig.Seen->Escalations, 1);
	Rig.Kernel->BeginWave(Budget(100, 5, 1.5f));
	TestEqual(TEXT("Later waves are larger"), Rig.Kernel->GetBudget().TotalPoints, 150.0f);

	Rig.Kernel->BeginRun(1);
	TestFalse(TEXT("The latch resets with the run"), Rig.Kernel->HasEscalated());
	return true;
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FWWSDirectorPacingTest, "WWS.DirectorCore.PressurePacesSpawns", WWSDirectorFixture::Flags)
bool FWWSDirectorPacingTest::RunTest(const FString&)
{
	using namespace WWSDirectorFixture;
	auto Count = [this](bool bHot)
	{
		FRig Rig;
		if (!Rig.Start(*this))
		{
			return 0;
		}
		Rig.Kernel->BeginRun(3);
		Rig.Kernel->BeginWave(Budget(100000, 1000));
		for (int32 i = 0; i < 15; ++i)
		{
			if (bHot)
			{
				Rig.Heat(Tag_Damage, 150.0f, FVector(500, 0, 0));
			}
			Rig.Run(1.0f);
		}
		if (bHot && TestTrue(TEXT("Spawned"), Rig.Seen->Spawns.Num() > 0))
		{
			TestTrue(TEXT("Directives point at the pressure"), Rig.Seen->Spawns.Last().bHasFocus && Rig.Seen->Spawns.Last().FocusLocation.Equals(FVector(500, 0, 0), 0.1));
		}
		return Rig.Seen->Spawns.Num();
	};
	const int32 Calm = Count(false);
	const int32 Hot = Count(true);
	TestTrue(FString::Printf(TEXT("Calm is one per 3 s (got %d)"), Calm), Calm >= 5 && Calm <= 6);
	TestTrue(FString::Printf(TEXT("Hot is one per 0.5 s (got %d)"), Hot), Hot >= 29 && Hot <= 32);
	return true;
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FWWSDirectorSeedTest, "WWS.DirectorCore.SameSeedSameWave", WWSDirectorFixture::Flags)
bool FWWSDirectorSeedTest::RunTest(const FString&)
{
	using namespace WWSDirectorFixture;
	auto Wave = [this](int32 Seed)
	{
		TArray<FGameplayTag> Units;
		FRig Rig;
		if (Rig.Start(*this))
		{
			Rig.Kernel->BeginRun(Seed);
			Rig.Kernel->BeginWave(Budget(600, 100));
			Rig.Run(120.0f);
			for (const FWWSSpawnDirective& Directive : Rig.Seen->Spawns)
			{
				Units.Add(Directive.UnitTag);
			}
		}
		return Units;
	};
	const TArray<FGameplayTag> First = Wave(7);
	TestTrue(TEXT("Both kinds appear"), First.Contains(Tag_Small.GetTag()) && First.Contains(Tag_Large.GetTag()));
	TestTrue(TEXT("Same seed repeats"), First == Wave(7));
	TestFalse(TEXT("Another seed differs"), First == Wave(8));
	return true;
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FWWSDirectorCancelTest, "WWS.DirectorCore.UnloadCancelsCleanly", WWSDirectorFixture::Flags)
bool FWWSDirectorCancelTest::RunTest(const FString&)
{
	using namespace WWSDirectorFixture;
	FRig Rig;
	if (!Rig.Start(*this))
	{
		return false;
	}
	const int32 First = Rig.Kernel->BeginRun(1);
	Rig.Kernel->BeginWave(Budget(1000, 50));
	Rig.Run(10.0f);
	const int32 Before = Rig.Seen->Spawns.Num();
	TestTrue(TEXT("Mid-wave"), Before > 0 && Rig.Kernel->GetActiveUnits() == Before);
	Rig.Kernel->EndRun();
	Rig.Run(10.0f);
	TestEqual(TEXT("Nothing spawns after the end"), Rig.Seen->Spawns.Num(), Before);
	TestEqual(TEXT("A cancelled wave does not count as completed"), Rig.Seen->WavesCompleted, 0);
	TestEqual(TEXT("One end event"), Rig.Seen->RunsEnded, 1);

	const int32 Second = Rig.Kernel->BeginRun(1);
	TestTrue(TEXT("New run id"), Second != First);
	Rig.Kernel->BeginWave(Budget(1000, 50));
	Rig.Run(1.0f);
	const int32 Active = Rig.Kernel->GetActiveUnits();
	Rig.Kernel->NotifyUnitRemoved(First, Rig.Seen->Spawns.Last().UnitId);
	TestEqual(TEXT("A death from the old run cannot touch the new one"), Rig.Kernel->GetActiveUnits(), Active);

	Rig.Kernel->DestroyComponent();
	TestEqual(TEXT("Unload ends the run"), Rig.Seen->RunsEnded, 2);
	return true;
}

#endif
