#pragma once

#include "CoreMinimal.h"
#include "Components/ActorComponent.h"
#include "WWSDestructionTypes.h"
#include "WWSVoxelEditSinkComponent.generated.h"

class AVoxelSculptVolume;

/**
 * Applies committed edits to a Voxel Plugin sculpt volume, on the server and on clients. Give it a volume of its own:
 * a reset clears everything sculpted there. Leave the volume's own replication off, because the edit log is the source.
 */
UCLASS(ClassGroup = WWS, meta = (BlueprintSpawnableComponent))
class WWS_STRUCTURALDESTRUCTION_API UWWSVoxelEditSinkComponent : public UActorComponent
{
	GENERATED_BODY()

public:
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Voxel")
	TObjectPtr<AVoxelSculptVolume> SculptVolume;

	/**
	 * True once every edit is sculpted and every voxel world has finished rebuilding, collision included.
	 * Do not let a body cross freshly dug ground before this.
	 */
	UFUNCTION(BlueprintPure, Category = "Voxel")
	bool IsTerrainReady() const;

	/** Keeps voxel collision generated around an actor. The actor is never allowed to outrun it. */
	UFUNCTION(BlueprintCallable, Category = "Voxel")
	static void AddCollisionInvoker(AActor* Actor, float RadiusCm = 6000.0f);

	virtual void BeginPlay() override;
	virtual void EndPlay(const EEndPlayReason::Type EndPlayReason) override;

private:
	struct FPending;

	void Apply(const FWWSVoxelEditCommand& Command);
	void Clear();

	TSharedPtr<FPending> Pending;
	FDelegateHandle CommittedHandle;
	FDelegateHandle ResetHandle;
};
