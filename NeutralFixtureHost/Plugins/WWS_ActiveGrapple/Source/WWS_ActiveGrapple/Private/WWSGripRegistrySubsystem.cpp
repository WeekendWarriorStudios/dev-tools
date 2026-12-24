#include "WWSGripRegistrySubsystem.h"
#include "Components/PrimitiveComponent.h"

bool UWWSGripRegistrySubsystem::Reserve(const FGuid& GripId, const UPrimitiveComponent* BodyA, FName AnchorA, const UPrimitiveComponent* BodyB, FName AnchorB)
{
	const TPair<TObjectKey<UPrimitiveComponent>, FName> A(BodyA, AnchorA);
	const TPair<TObjectKey<UPrimitiveComponent>, FName> B(BodyB, AnchorB);
	if (A == B || Anchors.Contains(A) || Anchors.Contains(B))
	{
		return false;
	}
	Anchors.Add(A, GripId);
	Anchors.Add(B, GripId);
	return true;
}

void UWWSGripRegistrySubsystem::Release(const FGuid& GripId)
{
	for (auto It = Anchors.CreateIterator(); It; ++It)
	{
		if (It.Value() == GripId)
		{
			It.RemoveCurrent();
		}
	}
}
