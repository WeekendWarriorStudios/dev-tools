#include "WWSDestructionModel.h"

void FWWSVoxelEditArray::PostReplicatedAdd(const TArrayView<int32>& Indices, int32 FinalSize)
{
	for (const int32 Index : Indices)
	{
		if (OnReceived)
		{
			OnReceived(Items[Index].Command);
		}
	}
}

void FWWSStructureStateArray::PostReplicatedAdd(const TArrayView<int32>& Indices, int32 FinalSize)
{
	PostReplicatedChange(Indices, FinalSize);
}

void FWWSStructureStateArray::PostReplicatedChange(const TArrayView<int32>& Indices, int32 FinalSize)
{
	for (const int32 Index : Indices)
	{
		if (OnReceived)
		{
			OnReceived(Items[Index].State);
		}
	}
}

void FWWSVoxelEditLog::Reset(int32 InEpoch)
{
	Epoch = InEpoch;
	Committed.Reset();
	Waiting.Reset();
}

const FWWSVoxelEditCommand& FWWSVoxelEditLog::Append(FWWSVoxelEditCommand Command)
{
	Command.Epoch = Epoch;
	Command.EditSequenceId = Committed.Num() + 1;
	return Committed.Add_GetRef(Command);
}

TArray<FWWSVoxelEditCommand> FWWSVoxelEditLog::Receive(const FWWSVoxelEditCommand& Command)
{
	TArray<FWWSVoxelEditCommand> Ready;
	if (Command.Epoch != Epoch || Command.EditSequenceId <= Committed.Num())
	{
		return Ready;
	}
	Waiting.Add(Command.EditSequenceId, Command);
	FWWSVoxelEditCommand Next;
	while (Waiting.RemoveAndCopyValue(Committed.Num() + 1, Next))
	{
		Committed.Add(Next);
		Ready.Add(Next);
	}
	return Ready;
}

void FWWSFoundationMonitor::Initialize(const FTransform& GroundTransform, const FVector2D& HalfExtentCm, const FWWSFoundationMonitorConfig& Config)
{
	*this = FWWSFoundationMonitor();
	FailRatio = Config.CollapseExcavationRatio;
	if (HalfExtentCm.GetMin() <= 0.0)
	{
		return;
	}
	const int32 Side = FMath::Clamp(Config.SamplesPerSide, 2, 64);
	for (int32 X = 0; X < Side; ++X)
	{
		for (int32 Y = 0; Y < Side; ++Y)
		{
			// Cell centres, so each sample stands for the same area.
			const FVector Local(((X + 0.5) / Side * 2.0 - 1.0) * HalfExtentCm.X, ((Y + 0.5) / Side * 2.0 - 1.0) * HalfExtentCm.Y, -Config.DepthThresholdCm);
			Bounds += Samples.Add_GetRef(GroundTransform.TransformPosition(Local));
		}
	}
	Excavated.Init(false, Samples.Num());
}

bool FWWSFoundationMonitor::Apply(const FWWSVoxelEditCommand& Command)
{
	const double RadiusSquared = FMath::Square(static_cast<double>(Command.RadiusCm));
	if (Samples.IsEmpty() || Bounds.ComputeSquaredDistanceToPoint(Command.WorldCenterCm) > RadiusSquared)
	{
		return false;
	}
	const bool bCarve = Command.Operation == EWWSVoxelEditOp::Carve;
	bool bChanged = false;
	for (int32 i = 0; i < Samples.Num(); ++i)
	{
		if (Excavated[i] != bCarve && FVector::DistSquared(Samples[i], Command.WorldCenterCm) <= RadiusSquared)
		{
			Excavated[i] = bCarve;
			NumExcavated += bCarve ? 1 : -1;
			bChanged = true;
		}
	}
	return bChanged;
}

double FWWSFoundationMonitor::GetExcavatedRatio() const
{
	return Samples.Num() > 0 ? static_cast<double>(NumExcavated) / Samples.Num() : 0.0;
}

bool FWWSSupportGraph::Initialize(const TArray<FWWSSupportGraphNode>& InNodes)
{
	*this = FWWSSupportGraph();
	TArray<bool> Supported;
	Supported.Init(false, InNodes.Num());
	for (int32 i = 0; i < InNodes.Num(); ++i)
	{
		for (const int32 Dependent : InNodes[i].DependentNodes)
		{
			if (!InNodes.IsValidIndex(Dependent) || Dependent == i)
			{
				return false;
			}
			Supported[Dependent] = true;
		}
	}
	for (int32 i = 0; i < InNodes.Num(); ++i)
	{
		if (!Supported[i])
		{
			Ground.Add(i);
		}
	}
	if (Ground.IsEmpty())
	{
		return false;
	}
	Nodes = InNodes;
	Failed.Init(false, Nodes.Num());

	// A ring that nothing on the ground reaches would "fail" at the first unrelated hit, so refuse it now.
	TArray<bool> Reached;
	Reached.Init(false, Nodes.Num());
	TArray<int32> Open = Ground;
	while (Open.Num() > 0)
	{
		const int32 Node = Open.Pop();
		if (!Reached[Node])
		{
			Reached[Node] = true;
			Open.Append(Nodes[Node].DependentNodes);
		}
	}
	if (Reached.Contains(false))
	{
		*this = FWWSSupportGraph();
		return false;
	}
	return true;
}

TArray<int32> FWWSSupportGraph::Damage(int32 Node, float HealthRatioLoss)
{
	if (!Nodes.IsValidIndex(Node) || Failed[Node] || Nodes[Node].bProtectedAnchor || !(HealthRatioLoss > 0.0f))
	{
		return {};
	}
	Nodes[Node].HealthRatio = FMath::Max(0.0f, Nodes[Node].HealthRatio - HealthRatioLoss);
	return Nodes[Node].HealthRatio <= UE_KINDA_SMALL_NUMBER ? FailAndPropagate({ Node }) : TArray<int32>();
}

TArray<int32> FWWSSupportGraph::FailFoundation()
{
	TArray<int32> Start;
	for (const int32 Node : Ground)
	{
		if (!Nodes[Node].bProtectedAnchor && !Failed[Node])
		{
			Start.Add(Node);
		}
	}
	return FailAndPropagate(Start);
}

TArray<int32> FWWSSupportGraph::FailAndPropagate(const TArray<int32>& Start)
{
	TArray<int32> NewlyFailed;
	if (Start.IsEmpty())
	{
		return NewlyFailed;
	}
	for (const int32 Node : Start)
	{
		Failed[Node] = true;
	}

	// Whatever the ground can no longer reach through standing nodes falls with them. Protected nodes stand by
	// themselves and go on carrying what rests on them.
	TArray<bool> Reached;
	Reached.Init(false, Nodes.Num());
	TArray<int32> Open = Ground;
	for (int32 i = 0; i < Nodes.Num(); ++i)
	{
		if (Nodes[i].bProtectedAnchor)
		{
			Open.Add(i);
		}
	}
	while (Open.Num() > 0)
	{
		const int32 Node = Open.Pop();
		if (!Reached[Node] && !Failed[Node])
		{
			Reached[Node] = true;
			Open.Append(Nodes[Node].DependentNodes);
		}
	}
	for (int32 i = 0; i < Nodes.Num(); ++i)
	{
		if (Start.Contains(i) || (!Reached[i] && !Failed[i]))
		{
			Failed[i] = true;
			Nodes[i].HealthRatio = 0.0f;
			NewlyFailed.Add(i);
		}
	}
	return NewlyFailed;
}

TArray<int32> FWWSSupportGraph::AdoptFailures(const TArray<int32>& FailedNodes)
{
	TArray<int32> NewlyFailed;
	for (const int32 Node : FailedNodes)
	{
		if (Nodes.IsValidIndex(Node) && !Failed[Node])
		{
			Failed[Node] = true;
			Nodes[Node].HealthRatio = 0.0f;
			NewlyFailed.Add(Node);
		}
	}
	return NewlyFailed;
}

TArray<int32> FWWSSupportGraph::GetFailedNodes() const
{
	TArray<int32> Out;
	for (int32 i = 0; i < Failed.Num(); ++i)
	{
		if (Failed[i])
		{
			Out.Add(i);
		}
	}
	return Out;
}

TArray<FBox> WWSRubble::BuildProxies(const TArray<FBox>& Pieces, double CellSizeCm, int32 MaxProxies)
{
	MaxProxies = FMath::Max(1, MaxProxies);
	// Rounding sends every piece to cell zero once cells are large enough, so this always ends.
	for (double Cell = FMath::Max(CellSizeCm, 1.0);; Cell *= 1.5)
	{
		TMap<FIntVector, FBox> Cells;
		for (const FBox& Piece : Pieces)
		{
			if (Piece.IsValid && !Piece.ContainsNaN())
			{
				const FVector Center = Piece.GetCenter() / Cell;
				Cells.FindOrAdd(FIntVector(FMath::RoundToInt32(Center.X), FMath::RoundToInt32(Center.Y), FMath::RoundToInt32(Center.Z)), FBox(ForceInit)) += Piece;
			}
		}
		if (Cells.Num() <= MaxProxies)
		{
			// Map order depends on insertion, so sort for a stable result.
			Cells.KeySort([](const FIntVector& A, const FIntVector& B)
			{
				return A.X != B.X ? A.X < B.X : A.Y != B.Y ? A.Y < B.Y : A.Z < B.Z;
			});
			TArray<FBox> Out;
			Cells.GenerateValueArray(Out);
			return Out;
		}
	}
}
