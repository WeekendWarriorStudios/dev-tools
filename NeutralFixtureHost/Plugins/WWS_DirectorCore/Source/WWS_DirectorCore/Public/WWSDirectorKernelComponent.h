#pragma once

#include "CoreMinimal.h"
#include "Components/ActorComponent.h"
#include "WWSDirectorTypes.h"
#include "WWSDirectorKernelComponent.generated.h"

DECLARE_DYNAMIC_MULTICAST_DELEGATE_OneParam(FWWSDirectorSpawn, const FWWSSpawnDirective&, Directive);
DECLARE_DYNAMIC_MULTICAST_DELEGATE_TwoParams(FWWSDirectorWave, int32, RunId, int32, WaveIndex);
DECLARE_DYNAMIC_MULTICAST_DELEGATE_OneParam(FWWSDirectorRun, int32, RunId);

/**
 * Decides when pressure rises and how much it may cost. It never spawns anything itself: the consumer answers
 * OnSpawnDirective. The same seed, calls and time steps give the same directives. Runs on the server only.
 */
UCLASS(ClassGroup = WWS, meta = (BlueprintSpawnableComponent))
class WWS_DIRECTORCORE_API UWWSDirectorKernelComponent : public UActorComponent
{
	GENERATED_BODY()

public:
	UWWSDirectorKernelComponent();

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Director")
	FWWSDirectorConfig Config;

	UPROPERTY(BlueprintAssignable, Category = "Director")
	FWWSDirectorSpawn OnSpawnDirective;

	UPROPERTY(BlueprintAssignable, Category = "Director")
	FWWSDirectorWave OnWaveStarted;

	/** The budget is spent and every unit of it is gone. */
	UPROPERTY(BlueprintAssignable, Category = "Director")
	FWWSDirectorWave OnWaveCompleted;

	/** At most once per run. */
	UPROPERTY(BlueprintAssignable, Category = "Director")
	FWWSDirectorRun OnEscalated;

	UPROPERTY(BlueprintAssignable, Category = "Director")
	FWWSDirectorRun OnRunEnded;

	/** Ends any current run and starts a new one. Returns its id, or 0 without authority. */
	UFUNCTION(BlueprintCallable, BlueprintAuthorityOnly, Category = "Director")
	int32 BeginRun(int32 Seed);

	/** Cancels everything. Nothing from this run fires afterwards. */
	UFUNCTION(BlueprintCallable, BlueprintAuthorityOnly, Category = "Director")
	void EndRun();

	/** False unless a run is active, no wave is running, and the budget can buy at least one option. */
	UFUNCTION(BlueprintCallable, BlueprintAuthorityOnly, Category = "Director")
	bool BeginWave(FWWSDirectorBudget WaveBudget);

	UFUNCTION(BlueprintCallable, BlueprintAuthorityOnly, Category = "Director")
	void ReportHeat(FWWSThreatHeatSample Sample);

	/** Call when a unit dies, leaves or failed to spawn. Unknown, repeated and stale ids are ignored. */
	UFUNCTION(BlueprintCallable, BlueprintAuthorityOnly, Category = "Director")
	void NotifyUnitRemoved(int32 RunId, int32 UnitId);

	UFUNCTION(BlueprintCallable, BlueprintAuthorityOnly, Category = "Director")
	void TriggerEscalation();

	/** Current heat of a channel and its children, or of everything for an empty tag. */
	UFUNCTION(BlueprintPure, Category = "Director")
	float GetHeat(FGameplayTag Channel) const;

	UFUNCTION(BlueprintPure, Category = "Director")
	EWWSDirectorPhase GetPhase() const { return Phase; }

	UFUNCTION(BlueprintPure, Category = "Director")
	FWWSDirectorBudget GetBudget() const { return Budget; }

	UFUNCTION(BlueprintPure, Category = "Director")
	int32 GetActiveUnits() const { return ActiveUnits.Num(); }

	UFUNCTION(BlueprintPure, Category = "Director")
	bool HasEscalated() const { return bEscalated; }

	/** Advances the run. The component tick calls this; a fixture can drive it directly. */
	void Advance(float DeltaTime);

	virtual void TickComponent(float DeltaTime, ELevelTick TickType, FActorComponentTickFunction* ThisTickFunction) override;
	virtual void EndPlay(const EEndPlayReason::Type EndPlayReason) override;

private:
	double Decayed(const FWWSThreatHeatSample& Sample) const;
	bool FindFocus(FVector& OutLocation) const;
	/** Null when nothing is affordable. */
	const FWWSSpawnOption* PickOption();
	bool CanAfford(const FWWSSpawnOption& Option) const;
	void SpawnOne(const FWWSSpawnOption& Option);
	void SendToStateTree(const FGameplayTag& Tag) const;

	EWWSDirectorPhase Phase = EWWSDirectorPhase::Idle;
	FWWSDirectorBudget Budget;
	FRandomStream Random;
	TArray<FWWSThreatHeatSample> Samples;
	TSet<int32> ActiveUnits;
	double Now = 0.0;
	float UntilSpawn = 0.0f;
	int32 CurrentRun = 0;
	int32 WaveIndex = 0;
	int32 LastUnitId = 0;
	bool bEscalated = false;
};
