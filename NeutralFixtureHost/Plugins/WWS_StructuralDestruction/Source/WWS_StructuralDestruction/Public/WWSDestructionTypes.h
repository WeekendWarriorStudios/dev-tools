#pragma once

#include "CoreMinimal.h"
#include "GameplayTagContainer.h"
#include "Net/Serialization/FastArraySerializer.h"
#include "WWSDestructionTypes.generated.h"

UENUM(BlueprintType)
enum class EWWSVoxelEditOp : uint8
{
	Carve,
	Fill
};

/** One terrain edit. Peers replay commands in sequence order instead of receiving voxel data. */
USTRUCT(BlueprintType)
struct WWS_STRUCTURALDESTRUCTION_API FWWSVoxelEditCommand
{
	GENERATED_BODY()

	/** Starts at 1 and has no gaps within an epoch. */
	UPROPERTY(BlueprintReadOnly, Category = "Edit")
	int32 EditSequenceId = 0;

	/** Match or round. Commands from another epoch are stale. */
	UPROPERTY(BlueprintReadOnly, Category = "Edit")
	int32 Epoch = 0;

	/** Server frame counter, for diagnostics and historical hit checks. */
	UPROPERTY(BlueprintReadOnly, Category = "Edit")
	int64 AuthorityTick = 0;

	UPROPERTY(BlueprintReadOnly, Category = "Edit")
	FVector WorldCenterCm = FVector::ZeroVector;

	UPROPERTY(BlueprintReadOnly, Category = "Edit")
	float RadiusCm = 0.0f;

	UPROPERTY(BlueprintReadOnly, Category = "Edit")
	EWWSVoxelEditOp Operation = EWWSVoxelEditOp::Carve;

	/** For cosmetic variation only. */
	UPROPERTY(BlueprintReadOnly, Category = "Edit")
	int32 Seed = 0;
};

/** One group of a structure's support graph. A node that no other node lists as a dependent stands on the ground. */
USTRUCT(BlueprintType)
struct WWS_STRUCTURALDESTRUCTION_API FWWSSupportGraphNode
{
	GENERATED_BODY()

	/** Nodes this one helps to hold up. A node stands while at least one path to the ground remains. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Support")
	TArray<int32> DependentNodes;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Support")
	float HealthRatio = 1.0f;

	/** Never takes damage and never loses its foundation. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Support")
	bool bProtectedAnchor = false;

	/** Geometry Collection cluster to crumble when this node fails, or INDEX_NONE. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Support")
	int32 GeometryCollectionItem = INDEX_NONE;
};

USTRUCT(BlueprintType)
struct WWS_STRUCTURALDESTRUCTION_API FWWSFoundationMonitorConfig
{
	GENERATED_BODY()

	/** A spot of the footprint counts as excavated once the ground this far below it is gone. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Foundation", meta = (ClampMin = "0.0"))
	float DepthThresholdCm = 300.0f;

	/** Share of the footprint that must be excavated for the foundation to fail. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Foundation", meta = (ClampMin = "0.01", ClampMax = "1.0"))
	float CollapseExcavationRatio = 0.4f;

	/** Collision around an active body must exist within this radius. Used by the voxel bridge. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Foundation", meta = (ClampMin = "0.0"))
	float ActiveInvokerRadiusCm = 6000.0f;

	/** Samples along each side of the footprint. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Foundation", meta = (ClampMin = "2", ClampMax = "64"))
	int32 SamplesPerSide = 24;
};

USTRUCT(BlueprintType)
struct WWS_STRUCTURALDESTRUCTION_API FWWSStructureDesc
{
	GENERATED_BODY()

	/** Must be the same on every machine, so author it or derive it from the level, never at random at runtime. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Structure")
	FGuid StructureId;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Structure")
	TArray<FWWSSupportGraphNode> Nodes;

	/** Footprint centre at ground level. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Structure")
	FTransform FoundationTransform = FTransform::Identity;

	/** Zero means the structure has no foundation to excavate. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Structure")
	FVector2D FoundationHalfExtentCm = FVector2D::ZeroVector;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Structure")
	FWWSFoundationMonitorConfig Foundation;

	/** Copied to every rubble proxy, for example cover, climb or slow. The meaning belongs to the consumer. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Structure")
	FGameplayTagContainer RubbleSurfaceTags;
};

/** Coarse blocking volume that stands in for settled pieces on every machine. */
USTRUCT(BlueprintType)
struct WWS_STRUCTURALDESTRUCTION_API FWWSSettledRubbleProxy
{
	GENERATED_BODY()

	UPROPERTY(BlueprintReadOnly, Category = "Rubble")
	FGuid StructureId;

	UPROPERTY(BlueprintReadOnly, Category = "Rubble")
	int32 Revision = 0;

	UPROPERTY(BlueprintReadOnly, Category = "Rubble")
	FTransform WorldTransform = FTransform::Identity;

	/** Half-size. */
	UPROPERTY(BlueprintReadOnly, Category = "Rubble")
	FVector BoundsExtentCm = FVector::ZeroVector;

	UPROPERTY(BlueprintReadOnly, Category = "Rubble")
	FGameplayTagContainer SurfaceTags;
};

/** Committed state of a damaged structure. Always the whole state, so only the newest revision matters. */
USTRUCT(BlueprintType)
struct WWS_STRUCTURALDESTRUCTION_API FWWSStructureState
{
	GENERATED_BODY()

	UPROPERTY(BlueprintReadOnly, Category = "Structure")
	FGuid StructureId;

	UPROPERTY(BlueprintReadOnly, Category = "Structure")
	int32 Epoch = 0;

	UPROPERTY(BlueprintReadOnly, Category = "Structure")
	int32 Revision = 0;

	/** Sorted. */
	UPROPERTY(BlueprintReadOnly, Category = "Structure")
	TArray<int32> FailedNodes;

	UPROPERTY(BlueprintReadOnly, Category = "Structure")
	bool bFoundationFailed = false;

	/** Empty until the rubble has settled. */
	UPROPERTY(BlueprintReadOnly, Category = "Structure")
	TArray<FWWSSettledRubbleProxy> Rubble;
};

struct FWWSVoxelEditArray;
struct FWWSStructureStateArray;

USTRUCT()
struct FWWSVoxelEditItem : public FFastArraySerializerItem
{
	GENERATED_BODY()

	UPROPERTY()
	FWWSVoxelEditCommand Command;
};

USTRUCT()
struct FWWSStructureStateItem : public FFastArraySerializerItem
{
	GENERATED_BODY()

	UPROPERTY()
	FWWSStructureState State;
};

USTRUCT()
struct FWWSVoxelEditArray : public FFastArraySerializer
{
	GENERATED_BODY()

	UPROPERTY()
	TArray<FWWSVoxelEditItem> Items;

	TFunction<void(const FWWSVoxelEditCommand&)> OnReceived;

	void PostReplicatedAdd(const TArrayView<int32>& Indices, int32 FinalSize);
	bool NetDeltaSerialize(FNetDeltaSerializeInfo& DeltaParams)
	{
		return FastArrayDeltaSerialize<FWWSVoxelEditItem, FWWSVoxelEditArray>(Items, DeltaParams, *this);
	}
};

template<>
struct TStructOpsTypeTraits<FWWSVoxelEditArray> : public TStructOpsTypeTraitsBase2<FWWSVoxelEditArray>
{
	enum { WithNetDeltaSerializer = true };
};

USTRUCT()
struct FWWSStructureStateArray : public FFastArraySerializer
{
	GENERATED_BODY()

	UPROPERTY()
	TArray<FWWSStructureStateItem> Items;

	TFunction<void(const FWWSStructureState&)> OnReceived;

	void PostReplicatedAdd(const TArrayView<int32>& Indices, int32 FinalSize);
	void PostReplicatedChange(const TArrayView<int32>& Indices, int32 FinalSize);
	bool NetDeltaSerialize(FNetDeltaSerializeInfo& DeltaParams)
	{
		return FastArrayDeltaSerialize<FWWSStructureStateItem, FWWSStructureStateArray>(Items, DeltaParams, *this);
	}
};

template<>
struct TStructOpsTypeTraits<FWWSStructureStateArray> : public TStructOpsTypeTraitsBase2<FWWSStructureStateArray>
{
	enum { WithNetDeltaSerializer = true };
};
