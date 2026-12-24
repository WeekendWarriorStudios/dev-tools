#include "WWSDirectorKernelComponent.h"

#include "Components/StateTreeComponent.h"
#include "GameFramework/Actor.h"

namespace WWSDirectorTags
{
	UE_DEFINE_GAMEPLAY_TAG(Event_WaveStarted, "WWS.Director.Event.WaveStarted");
	UE_DEFINE_GAMEPLAY_TAG(Event_WaveCompleted, "WWS.Director.Event.WaveCompleted");
	UE_DEFINE_GAMEPLAY_TAG(Event_Escalated, "WWS.Director.Event.Escalated");
	UE_DEFINE_GAMEPLAY_TAG(Event_RunEnded, "WWS.Director.Event.RunEnded");
}

UWWSDirectorKernelComponent::UWWSDirectorKernelComponent()
{
	PrimaryComponentTick.bCanEverTick = true;
	PrimaryComponentTick.bStartWithTickEnabled = false;
}

int32 UWWSDirectorKernelComponent::BeginRun(int32 Seed)
{
	if (!GetOwner() || !GetOwner()->HasAuthority())
	{
		return 0;
	}
	EndRun();
	++CurrentRun;
	Phase = EWWSDirectorPhase::Recovery;
	Random.Initialize(Seed);
	SetComponentTickEnabled(true);
	return CurrentRun;
}

void UWWSDirectorKernelComponent::EndRun()
{
	if (Phase == EWWSDirectorPhase::Idle)
	{
		return;
	}
	Phase = EWWSDirectorPhase::Idle;
	Budget = FWWSDirectorBudget();
	Samples.Reset();
	ActiveUnits.Reset();
	Now = 0.0;
	WaveIndex = 0;
	LastUnitId = 0;
	bEscalated = false;
	SetComponentTickEnabled(false);
	SendToStateTree(WWSDirectorTags::Event_RunEnded);
	OnRunEnded.Broadcast(CurrentRun);
}

bool UWWSDirectorKernelComponent::BeginWave(FWWSDirectorBudget WaveBudget)
{
	if (Phase != EWWSDirectorPhase::Recovery || !FMath::IsFinite(WaveBudget.TotalPoints) || WaveBudget.ActiveUnitCap <= 0)
	{
		return false;
	}
	const FWWSDirectorBudget Previous = Budget;
	Budget = WaveBudget;
	Budget.SpentPoints = 0.0f;
	if (bEscalated)
	{
		Budget.TotalPoints *= FMath::Max(Budget.EscalationMultiplier, 0.0f);
	}
	if (!Config.SpawnOptions.ContainsByPredicate([this](const FWWSSpawnOption& Option) { return CanAfford(Option); }))
	{
		Budget = Previous;
		return false;
	}
	Phase = EWWSDirectorPhase::Wave;
	UntilSpawn = 0.0f;
	++WaveIndex;
	SendToStateTree(WWSDirectorTags::Event_WaveStarted);
	OnWaveStarted.Broadcast(CurrentRun, WaveIndex);
	return true;
}

void UWWSDirectorKernelComponent::ReportHeat(FWWSThreatHeatSample Sample)
{
	if (Phase != EWWSDirectorPhase::Idle && FMath::IsFinite(Sample.Intensity) && Sample.Intensity > 0.0f && !Sample.Location.ContainsNaN())
	{
		Sample.Timestamp = Now;
		Samples.Add(Sample);
	}
}

void UWWSDirectorKernelComponent::NotifyUnitRemoved(int32 RunId, int32 UnitId)
{
	if (RunId == CurrentRun)
	{
		ActiveUnits.Remove(UnitId);
	}
}

void UWWSDirectorKernelComponent::TriggerEscalation()
{
	if (Phase != EWWSDirectorPhase::Idle && !bEscalated)
	{
		bEscalated = true;
		SendToStateTree(WWSDirectorTags::Event_Escalated);
		OnEscalated.Broadcast(CurrentRun);
	}
}

double UWWSDirectorKernelComponent::Decayed(const FWWSThreatHeatSample& Sample) const
{
	return Sample.Intensity * FMath::Pow(0.5, (Now - Sample.Timestamp) / FMath::Max(Config.HeatHalfLifeSeconds, 0.1f));
}

float UWWSDirectorKernelComponent::GetHeat(FGameplayTag Channel) const
{
	double Heat = 0.0;
	for (const FWWSThreatHeatSample& Sample : Samples)
	{
		if (!Channel.IsValid() || Sample.ChannelTag.MatchesTag(Channel))
		{
			Heat += Decayed(Sample);
		}
	}
	return static_cast<float>(Heat);
}

bool UWWSDirectorKernelComponent::FindFocus(FVector& OutLocation) const
{
	double Heat = 0.0;
	FVector Sum = FVector::ZeroVector;
	for (const FWWSThreatHeatSample& Sample : Samples)
	{
		const double Weight = Decayed(Sample);
		Heat += Weight;
		Sum += Sample.Location * Weight;
	}
	if (Heat <= UE_SMALL_NUMBER)
	{
		return false;
	}
	OutLocation = Sum / Heat;
	return true;
}

bool UWWSDirectorKernelComponent::CanAfford(const FWWSSpawnOption& Option) const
{
	return Option.Cost > 0.0f && Option.Weight > 0.0f && Budget.SpentPoints + Option.Cost <= Budget.TotalPoints + UE_KINDA_SMALL_NUMBER;
}

const FWWSSpawnOption* UWWSDirectorKernelComponent::PickOption()
{
	float TotalWeight = 0.0f;
	const FWWSSpawnOption* Last = nullptr;
	for (const FWWSSpawnOption& Option : Config.SpawnOptions)
	{
		if (CanAfford(Option))
		{
			TotalWeight += Option.Weight;
			Last = &Option;
		}
	}
	if (!Last)
	{
		return nullptr;
	}
	float Roll = Random.FRand() * TotalWeight;
	for (const FWWSSpawnOption& Option : Config.SpawnOptions)
	{
		if (CanAfford(Option) && (Roll -= Option.Weight) < 0.0f)
		{
			return &Option;
		}
	}
	return Last;
}

void UWWSDirectorKernelComponent::SpawnOne(const FWWSSpawnOption& Option)
{
	Budget.SpentPoints += Option.Cost;
	FWWSSpawnDirective Directive;
	Directive.RunId = CurrentRun;
	Directive.UnitId = ++LastUnitId;
	Directive.WaveIndex = WaveIndex;
	Directive.UnitTag = Option.UnitTag;
	Directive.bHasFocus = FindFocus(Directive.FocusLocation);
	// Counted before the broadcast, because a consumer that fails to spawn reports the removal from inside it.
	ActiveUnits.Add(Directive.UnitId);
	OnSpawnDirective.Broadcast(Directive);
}

void UWWSDirectorKernelComponent::Advance(float DeltaTime)
{
	if (Phase == EWWSDirectorPhase::Idle || !(DeltaTime > 0.0f))
	{
		return;
	}
	Now += DeltaTime;
	Samples.RemoveAll([this](const FWWSThreatHeatSample& Sample) { return Decayed(Sample) < 0.01; });

	const float Heat = GetHeat(FGameplayTag());
	const int32 Run = CurrentRun;
	if (Config.EscalationHeat > 0.0f && Heat >= Config.EscalationHeat)
	{
		TriggerEscalation();
	}
	// Any broadcast may end or restart the run, so check again after each one.
	if (Phase != EWWSDirectorPhase::Wave || Run != CurrentRun)
	{
		return;
	}

	const float Interval = FMath::Max(0.05f, FMath::Lerp(Config.MaxSpawnInterval, Config.MinSpawnInterval, FMath::Clamp(Heat / FMath::Max(Config.PressureHeat, 0.01f), 0.0f, 1.0f)));
	UntilSpawn = FMath::Min(UntilSpawn, Interval) - DeltaTime;
	while (UntilSpawn <= 0.0f)
	{
		if (ActiveUnits.Num() >= Budget.ActiveUnitCap)
		{
			// Waiting for room must not save up a burst.
			UntilSpawn = 0.0f;
			break;
		}
		const FWWSSpawnOption* Option = PickOption();
		if (!Option)
		{
			UntilSpawn = 0.0f;
			break;
		}
		UntilSpawn += Interval;
		SpawnOne(FWWSSpawnOption(*Option));
		if (Phase != EWWSDirectorPhase::Wave || Run != CurrentRun)
		{
			return;
		}
	}

	if (ActiveUnits.IsEmpty() && !Config.SpawnOptions.ContainsByPredicate([this](const FWWSSpawnOption& Option) { return CanAfford(Option); }))
	{
		Phase = EWWSDirectorPhase::Recovery;
		SendToStateTree(WWSDirectorTags::Event_WaveCompleted);
		OnWaveCompleted.Broadcast(CurrentRun, WaveIndex);
	}
}

void UWWSDirectorKernelComponent::SendToStateTree(const FGameplayTag& Tag) const
{
	if (UStateTreeComponent* Tree = GetOwner() ? GetOwner()->FindComponentByClass<UStateTreeComponent>() : nullptr; Tree && Tree->IsRunning())
	{
		Tree->SendStateTreeEvent(Tag);
	}
}

void UWWSDirectorKernelComponent::TickComponent(float DeltaTime, ELevelTick TickType, FActorComponentTickFunction* ThisTickFunction)
{
	Super::TickComponent(DeltaTime, TickType, ThisTickFunction);
	Advance(DeltaTime);
}

void UWWSDirectorKernelComponent::EndPlay(const EEndPlayReason::Type EndPlayReason)
{
	EndRun();
	Super::EndPlay(EndPlayReason);
}
