#pragma once

#include "CoreMinimal.h"
#include "Subsystems/WorldSubsystem.h"
#include "WWSGripRegistrySubsystem.generated.h"

class UPrimitiveComponent;

/** World-wide list of held anchors, so two grips can never claim the same one. Used on the authority only. */
UCLASS()
class WWS_ACTIVEGRAPPLE_API UWWSGripRegistrySubsystem : public UWorldSubsystem
{
	GENERATED_BODY()

public:
	/** Claims both anchors or neither. */
	bool Reserve(const FGuid& GripId, const UPrimitiveComponent* BodyA, FName AnchorA, const UPrimitiveComponent* BodyB, FName AnchorB);

	void Release(const FGuid& GripId);

	int32 NumReservedAnchors() const { return Anchors.Num(); }

private:
	TMap<TPair<TObjectKey<UPrimitiveComponent>, FName>, FGuid> Anchors;
};
