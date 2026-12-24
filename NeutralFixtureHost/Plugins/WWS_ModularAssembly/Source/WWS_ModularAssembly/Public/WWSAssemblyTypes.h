#pragma once

#include "CoreMinimal.h"
#include "GameplayTagContainer.h"
#include "WWSAssemblyTypes.generated.h"

namespace WWSAssembly
{
	/** Raise when the meaning of a graph or of the canonical hash changes. */
	inline constexpr int32 SchemaVersion = 1;

	/** Instance name of the root part in every graph. */
	inline const FName RootInstance(TEXT("Root"));
}

/** An attachment site on a part, in that part's space (cm). +X points away from the body, +Z is up. */
USTRUCT(BlueprintType)
struct WWS_MODULARASSEMBLY_API FWWSModularSocketDef
{
	GENERATED_BODY()

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Socket")
	FName SocketName = NAME_None;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Socket")
	FGameplayTagContainer AcceptedRoleTags;

	/** Bone of the owning part that carries the attached part. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Socket")
	FName ParentBone = NAME_None;

	/** Pose of the attached part for each role. A role with no pose cannot be attached. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Socket")
	TMap<FGameplayTag, FTransform> RolePoses;

	/** Parts scale uniformly by socket radius / part radius. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Socket")
	float CollarRadiusCm = 75.0f;

	/** The attached part uses its mirrored variant (Y negated). Mirroring is never a negative scale. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Socket")
	bool bMirroredVariant = false;
};

USTRUCT(BlueprintType)
struct WWS_MODULARASSEMBLY_API FWWSModularPartDef
{
	GENERATED_BODY()

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Part")
	FName PartId = NAME_None;

	/** Included in the canonical hash, so a patched definition never matches an old snapshot. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Part")
	int32 DefinitionVersion = 1;

	/** Roles this part can fill. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Part")
	FGameplayTagContainer RoleTags;

	/** Mass at authored size; scales with the cube of the collar fit. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Part")
	float MassKg = 0.0f;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Part")
	FVector LocalCoGCm = FVector::ZeroVector;

	/** Half-size of the box that stands in for the part, centred on its CoG. Zero means unknown. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Part")
	FVector BoxExtentCm = FVector::ZeroVector;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Part")
	float CollarRadiusCm = 75.0f;

	/** Ground contacts in part space. Empty for parts that do not bear weight. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Part")
	TArray<FVector> SupportPointsCm;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Part")
	TArray<FWWSModularSocketDef> Sockets;
};

USTRUCT(BlueprintType)
struct WWS_MODULARASSEMBLY_API FWWSAssemblyEdge
{
	GENERATED_BODY()

	/** Unique within the graph. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Graph")
	FName InstanceId = NAME_None;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Graph")
	FName ParentInstanceId = TEXT("Root");

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Graph")
	FName SocketName = NAME_None;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Graph")
	FName PartId = NAME_None;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Graph")
	FGameplayTag RoleTag;
};

/** Edge order carries no meaning: any permutation resolves to the same snapshot and hash. */
USTRUCT(BlueprintType)
struct WWS_MODULARASSEMBLY_API FWWSAssemblyGraph
{
	GENERATED_BODY()

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Graph")
	FName RootPartId = NAME_None;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Graph")
	TArray<FWWSAssemblyEdge> Edges;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Graph")
	int32 SchemaVersion = 1;
};

/** Working limits. A consumer supplies its own; none of the defaults is a title rule. */
USTRUCT(BlueprintType)
struct WWS_MODULARASSEMBLY_API FWWSMassEnvelopeLimits
{
	GENERATED_BODY()

	/** Height and footprint are checked only when every part supplies a box. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Envelope")
	float MinHeightCm = 0.0f;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Envelope")
	float MaxHeightCm = 100000.0f;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Envelope")
	float MaxFootprintCm = 100000.0f;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Envelope")
	int32 MaxActiveModules = 16;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Mass")
	float MinTotalMassKg = 0.0f;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Mass")
	float MaxTotalMassKg = 1000000.0f;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Mass")
	float MinPartMassKg = 0.0f;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Mass")
	float MaxPartMassKg = 1000000.0f;

	/** Heaviest attached part relative to the root. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Mass")
	float MaxPartToRootMassRatio = 4.0f;

	/** Kilograms to Chaos mass units, for the consumer that creates the bodies. Snapshots stay in kg. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Chaos")
	float ChaosMassScale = 0.001f;

	/** Warn when the CoG keeps less than this share of the best possible distance to the support edge. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Stability")
	float CoGEdgeWarningFraction = 0.15f;
};

/** A part already placed in assembly space, with its final mass. */
USTRUCT(BlueprintType)
struct WWS_MODULARASSEMBLY_API FWWSPlacedPart
{
	GENERATED_BODY()

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Placed")
	FName InstanceId = NAME_None;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Placed")
	FName PartId = NAME_None;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Placed")
	int32 DefinitionVersion = 1;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Placed")
	bool bRoot = false;

	/** Final mass, with any scaling already applied. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Placed")
	float MassKg = 0.0f;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Placed")
	FVector LocalCoGCm = FVector::ZeroVector;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Placed")
	FVector BoxExtentCm = FVector::ZeroVector;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Placed")
	TArray<FVector> SupportPointsCm;

	/** Assembly-space placement. Scale must be uniform and positive. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Placed")
	FTransform Transform = FTransform::Identity;
};

/** The result shared by a client preview and the server's own check. */
USTRUCT(BlueprintType)
struct WWS_MODULARASSEMBLY_API FWWSResolvedPhysicalSnapshot
{
	GENERATED_BODY()

	/** Identifies the canonical data. Equal hashes do not prove that two solvers move alike. Zero when invalid. */
	UPROPERTY()
	uint64 CanonicalHash = 0;

	UPROPERTY(BlueprintReadOnly, Category = "Snapshot")
	bool bIsValid = false;

	UPROPERTY(BlueprintReadOnly, Category = "Snapshot")
	float TotalMassKg = 0.0f;

	UPROPERTY(BlueprintReadOnly, Category = "Snapshot")
	FVector CenterOfGravityCm = FVector::ZeroVector;

	/** Diagonal of the inertia tensor about the CoG, in kg*cm^2, along assembly axes. */
	UPROPERTY(BlueprintReadOnly, Category = "Snapshot")
	FVector InertiaDiagonal = FVector::ZeroVector;

	/** False when some part has no box, in which case height and footprint were not checked. */
	UPROPERTY(BlueprintReadOnly, Category = "Snapshot")
	bool bEnvelopeChecked = false;

	UPROPERTY(BlueprintReadOnly, Category = "Snapshot")
	FVector EnvelopeSizeCm = FVector::ZeroVector;

	/** 1 at the best-supported point, 0 on the support edge, negative outside it. Meaningless without support. */
	UPROPERTY(BlueprintReadOnly, Category = "Snapshot")
	float SupportFraction = 0.0f;

	UPROPERTY(BlueprintReadOnly, Category = "Snapshot")
	bool bHasSupport = false;

	/** Canonical order: root first, then by instance name. */
	UPROPERTY(BlueprintReadOnly, Category = "Snapshot")
	TArray<FWWSPlacedPart> Parts;

	UPROPERTY(BlueprintReadOnly, Category = "Snapshot")
	TArray<FString> HardErrors;

	UPROPERTY(BlueprintReadOnly, Category = "Snapshot")
	TArray<FString> Warnings;
};
