#pragma once

#include "CoreMinimal.h"
#include "WWSDestructionTypes.h"

/** Ordered edits. The authority appends; a replica accepts them in any order and releases them in sequence. */
class WWS_STRUCTURALDESTRUCTION_API FWWSVoxelEditLog
{
public:
	/** Clears everything and starts a new epoch. */
	void Reset(int32 InEpoch);

	/** Authority: stamps the sequence and epoch. */
	const FWWSVoxelEditCommand& Append(FWWSVoxelEditCommand Command);

	/** Replica: returns the commands that are now ready, in order. Duplicates and other epochs give nothing. */
	TArray<FWWSVoxelEditCommand> Receive(const FWWSVoxelEditCommand& Command);

	/** True while a later edit is waiting for an earlier one. Geometry is not trustworthy until it arrives. */
	bool HasGap() const { return Waiting.Num() > 0; }

	int32 GetEpoch() const { return Epoch; }
	const TArray<FWWSVoxelEditCommand>& GetCommitted() const { return Committed; }

private:
	int32 Epoch = 0;
	TArray<FWWSVoxelEditCommand> Committed;
	TMap<int32, FWWSVoxelEditCommand> Waiting;
};

/** Which spots of a rectangular footprint have lost the ground beneath them. */
class WWS_STRUCTURALDESTRUCTION_API FWWSFoundationMonitor
{
public:
	void Initialize(const FTransform& GroundTransform, const FVector2D& HalfExtentCm, const FWWSFoundationMonitorConfig& Config);

	/** Returns true when the edit changed any sample. */
	bool Apply(const FWWSVoxelEditCommand& Command);

	double GetExcavatedRatio() const;
	bool HasFailed() const { return Samples.Num() > 0 && GetExcavatedRatio() >= FailRatio - UE_KINDA_SMALL_NUMBER; }

private:
	TArray<FVector> Samples;
	TBitArray<> Excavated;
	FBox Bounds = FBox(ForceInit);
	int32 NumExcavated = 0;
	double FailRatio = 1.0;
};

/** Support graph of one structure. Every change ends in a finite cascade: a node can fail only once. */
class WWS_STRUCTURALDESTRUCTION_API FWWSSupportGraph
{
public:
	/** False if a node refers to a missing node, or if no node stands on the ground. */
	bool Initialize(const TArray<FWWSSupportGraphNode>& InNodes);

	/** Returns every node that failed because of this, including the ones that lost their support. */
	TArray<int32> Damage(int32 Node, float HealthRatioLoss);
	TArray<int32> FailFoundation();

	/** Replica: adopts the failures committed by the authority and returns the new ones. */
	TArray<int32> AdoptFailures(const TArray<int32>& FailedNodes);

	TArray<int32> GetFailedNodes() const;
	bool IsFailed(int32 Node) const { return Failed.IsValidIndex(Node) && Failed[Node]; }
	bool IsFullyCollapsed() const { return Nodes.Num() > 0 && !Failed.Contains(false); }
	const TArray<FWWSSupportGraphNode>& GetNodes() const { return Nodes; }

private:
	TArray<int32> FailAndPropagate(const TArray<int32>& Start);

	TArray<FWWSSupportGraphNode> Nodes;
	TArray<int32> Ground;
	TArray<bool> Failed;
};

namespace WWSRubble
{
	/**
	 * Merges settled pieces into at most MaxProxies boxes by grouping them in cells. Cells grow until the count fits,
	 * so too much rubble becomes coarser and never disappears.
	 */
	WWS_STRUCTURALDESTRUCTION_API TArray<FBox> BuildProxies(const TArray<FBox>& Pieces, double CellSizeCm, int32 MaxProxies);
}
