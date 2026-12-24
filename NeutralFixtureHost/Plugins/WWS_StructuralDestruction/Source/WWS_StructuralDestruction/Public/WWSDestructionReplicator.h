#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Info.h"
#include "WWSDestructionTypes.h"
#include "WWSDestructionReplicator.generated.h"

/**
 * Carries committed destruction to clients. A client that joins late receives every edit and the newest state of each
 * structure through the same path as everyone else, so there is no separate snapshot format to keep in step.
 */
UCLASS(NotPlaceable)
class WWS_STRUCTURALDESTRUCTION_API AWWSDestructionReplicator : public AInfo
{
	GENERATED_BODY()

public:
	AWWSDestructionReplicator();

	void ResetEpoch(int32 NewEpoch);
	void AddEdit(const FWWSVoxelEditCommand& Command);
	void UpsertState(const FWWSStructureState& State);

	virtual void GetLifetimeReplicatedProps(TArray<FLifetimeProperty>& OutLifetimeProps) const override;
	virtual void PostInitializeComponents() override;

private:
	UFUNCTION()
	void OnRep_Epoch();

	UPROPERTY(ReplicatedUsing = OnRep_Epoch)
	int32 Epoch = 0;

	UPROPERTY(Replicated)
	FWWSVoxelEditArray Edits;

	UPROPERTY(Replicated)
	FWWSStructureStateArray States;
};
