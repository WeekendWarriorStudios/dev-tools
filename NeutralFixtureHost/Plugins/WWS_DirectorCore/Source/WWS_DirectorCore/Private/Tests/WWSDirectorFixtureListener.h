#pragma once

#include "CoreMinimal.h"
#include "WWSDirectorKernelComponent.h"
#include "WWSDirectorFixtureListener.generated.h"

/** Records what the kernel broadcasts. Dynamic delegates need a UObject to bind to. */
UCLASS(Transient, NotBlueprintable, HideDropdown)
class UWWSDirectorFixtureListener : public UObject
{
	GENERATED_BODY()

public:
	UFUNCTION() void HandleSpawn(const FWWSSpawnDirective& Directive) { Spawns.Add(Directive); }
	UFUNCTION() void HandleWaveCompleted(int32 RunId, int32 WaveIndex) { ++WavesCompleted; }
	UFUNCTION() void HandleEscalated(int32 RunId) { ++Escalations; }
	UFUNCTION() void HandleRunEnded(int32 RunId) { ++RunsEnded; }

	void Listen(UWWSDirectorKernelComponent& Kernel)
	{
		Kernel.OnSpawnDirective.AddDynamic(this, &UWWSDirectorFixtureListener::HandleSpawn);
		Kernel.OnWaveCompleted.AddDynamic(this, &UWWSDirectorFixtureListener::HandleWaveCompleted);
		Kernel.OnEscalated.AddDynamic(this, &UWWSDirectorFixtureListener::HandleEscalated);
		Kernel.OnRunEnded.AddDynamic(this, &UWWSDirectorFixtureListener::HandleRunEnded);
	}

	TArray<FWWSSpawnDirective> Spawns;
	int32 WavesCompleted = 0;
	int32 Escalations = 0;
	int32 RunsEnded = 0;
};
