#pragma once

#include "CoreMinimal.h"
#include "Kismet/BlueprintFunctionLibrary.h"
#include "WWSAssemblyTypes.h"
#include "WWSAssemblySolver.generated.h"

/** Pure, stateless assembly rules. The same input gives the same snapshot on a client preview and on the server. */
UCLASS()
class WWS_MODULARASSEMBLY_API UWWSAssemblySolver : public UBlueprintFunctionLibrary
{
	GENERATED_BODY()

public:
	/** Walks the graph from the root, places and scales every part, then checks the result against the limits. */
	UFUNCTION(BlueprintPure, Category = "WWS|Assembly")
	static FWWSResolvedPhysicalSnapshot ValidateAndResolve(const FWWSAssemblyGraph& Graph, const TArray<FWWSModularPartDef>& Catalog, const FWWSMassEnvelopeLimits& Limits);

	/** For consumers that place parts themselves: checks limits and derives mass, CoG, inertia, support and hash. */
	UFUNCTION(BlueprintPure, Category = "WWS|Assembly")
	static FWWSResolvedPhysicalSnapshot ResolvePlaced(const TArray<FWWSPlacedPart>& Parts, const FWWSMassEnvelopeLimits& Limits);
};
