#pragma once

#include "CoreMinimal.h"
#include "GameplayTagContainer.h"
#include "NativeGameplayTags.h"
#include "WWSDirectorTypes.generated.h"

/** Sent to a StateTree on the same actor, so designers can author behaviour around the kernel. */
namespace WWSDirectorTags
{
	WWS_DIRECTORCORE_API UE_DECLARE_GAMEPLAY_TAG_EXTERN(Event_WaveStarted);
	WWS_DIRECTORCORE_API UE_DECLARE_GAMEPLAY_TAG_EXTERN(Event_WaveCompleted);
	WWS_DIRECTORCORE_API UE_DECLARE_GAMEPLAY_TAG_EXTERN(Event_Escalated);
	WWS_DIRECTORCORE_API UE_DECLARE_GAMEPLAY_TAG_EXTERN(Event_RunEnded);
}

UENUM(BlueprintType)
enum class EWWSDirectorPhase : uint8
{
	Idle,
	/** Between waves. */
	Recovery,
	Wave
};

USTRUCT(BlueprintType)
struct WWS_DIRECTORCORE_API FWWSDirectorBudget
{
	GENERATED_BODY()

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Budget")
	float TotalPoints = 0.0f;

	UPROPERTY(BlueprintReadOnly, Category = "Budget")
	float SpentPoints = 0.0f;

	/** Units alive at once. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Budget")
	int32 ActiveUnitCap = 0;

	/** Applied to TotalPoints of every wave that starts after escalation. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Budget")
	float EscalationMultiplier = 1.0f;
};

USTRUCT(BlueprintType)
struct WWS_DIRECTORCORE_API FWWSThreatHeatSample
{
	GENERATED_BODY()

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Heat")
	FGameplayTag ChannelTag;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Heat")
	float Intensity = 0.0f;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Heat")
	FVector Location = FVector::ZeroVector;

	/** Director time, filled in by the kernel. */
	UPROPERTY(BlueprintReadOnly, Category = "Heat")
	double Timestamp = 0.0;
};

/** Something the consumer knows how to spawn. The kernel sees only a tag, a price and a weight. */
USTRUCT(BlueprintType)
struct WWS_DIRECTORCORE_API FWWSSpawnOption
{
	GENERATED_BODY()

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Spawn")
	FGameplayTag UnitTag;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Spawn")
	float Cost = 1.0f;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Spawn")
	float Weight = 1.0f;
};

/** Request to spawn one unit. Report its end with NotifyUnitRemoved, or it holds its place in the cap forever. */
USTRUCT(BlueprintType)
struct WWS_DIRECTORCORE_API FWWSSpawnDirective
{
	GENERATED_BODY()

	/** Directives of an older run are stale: do not spawn for them. */
	UPROPERTY(BlueprintReadOnly, Category = "Spawn")
	int32 RunId = 0;

	UPROPERTY(BlueprintReadOnly, Category = "Spawn")
	int32 UnitId = 0;

	UPROPERTY(BlueprintReadOnly, Category = "Spawn")
	int32 WaveIndex = 0;

	UPROPERTY(BlueprintReadOnly, Category = "Spawn")
	FGameplayTag UnitTag;

	/** Where the pressure is: heat-weighted centre of recent samples. */
	UPROPERTY(BlueprintReadOnly, Category = "Spawn")
	FVector FocusLocation = FVector::ZeroVector;

	UPROPERTY(BlueprintReadOnly, Category = "Spawn")
	bool bHasFocus = false;
};

USTRUCT(BlueprintType)
struct WWS_DIRECTORCORE_API FWWSDirectorConfig
{
	GENERATED_BODY()

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Heat", meta = (ClampMin = "0.1"))
	float HeatHalfLifeSeconds = 10.0f;

	/** Total heat that escalates the run. Zero leaves escalation to TriggerEscalation. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Heat", meta = (ClampMin = "0.0"))
	float EscalationHeat = 0.0f;

	/** Time between spawns while calm; shrinks toward MinSpawnInterval as heat reaches PressureHeat. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Pacing", meta = (ClampMin = "0.05"))
	float MaxSpawnInterval = 3.0f;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Pacing", meta = (ClampMin = "0.05"))
	float MinSpawnInterval = 0.5f;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Pacing", meta = (ClampMin = "0.01"))
	float PressureHeat = 100.0f;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Spawn")
	TArray<FWWSSpawnOption> SpawnOptions;
};
