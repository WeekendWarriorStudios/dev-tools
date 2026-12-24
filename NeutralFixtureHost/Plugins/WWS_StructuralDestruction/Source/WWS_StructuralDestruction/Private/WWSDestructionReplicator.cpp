#include "WWSDestructionReplicator.h"
#include "WWSDestructionAuthoritySubsystem.h"

#include "Engine/World.h"
#include "Net/UnrealNetwork.h"

AWWSDestructionReplicator::AWWSDestructionReplicator()
{
	bReplicates = true;
	bAlwaysRelevant = true;
	SetNetUpdateFrequency(30.0f);
	NetPriority = 3.0f;
}

void AWWSDestructionReplicator::GetLifetimeReplicatedProps(TArray<FLifetimeProperty>& OutLifetimeProps) const
{
	Super::GetLifetimeReplicatedProps(OutLifetimeProps);
	DOREPLIFETIME(AWWSDestructionReplicator, Epoch);
	DOREPLIFETIME(AWWSDestructionReplicator, Edits);
	DOREPLIFETIME(AWWSDestructionReplicator, States);
}

void AWWSDestructionReplicator::PostInitializeComponents()
{
	Super::PostInitializeComponents();
	TWeakObjectPtr<UWWSDestructionAuthoritySubsystem> Subsystem = GetWorld() ? GetWorld()->GetSubsystem<UWWSDestructionAuthoritySubsystem>() : nullptr;
	Edits.OnReceived = [Subsystem](const FWWSVoxelEditCommand& Command)
	{
		if (Subsystem.IsValid())
		{
			Subsystem->ReceiveVoxelEdit(Command);
		}
	};
	States.OnReceived = [Subsystem](const FWWSStructureState& State)
	{
		if (Subsystem.IsValid())
		{
			Subsystem->ReceiveStructureState(State);
		}
	};
}

void AWWSDestructionReplicator::OnRep_Epoch()
{
	if (UWWSDestructionAuthoritySubsystem* Subsystem = GetWorld()->GetSubsystem<UWWSDestructionAuthoritySubsystem>())
	{
		Subsystem->ReceiveEpoch(Epoch);
	}
}

void AWWSDestructionReplicator::ResetEpoch(int32 NewEpoch)
{
	Epoch = NewEpoch;
	Edits.Items.Reset();
	Edits.MarkArrayDirty();
	States.Items.Reset();
	States.MarkArrayDirty();
	ForceNetUpdate();
}

void AWWSDestructionReplicator::AddEdit(const FWWSVoxelEditCommand& Command)
{
	FWWSVoxelEditItem& Item = Edits.Items.AddDefaulted_GetRef();
	Item.Command = Command;
	Edits.MarkItemDirty(Item);
}

void AWWSDestructionReplicator::UpsertState(const FWWSStructureState& State)
{
	FWWSStructureStateItem* Item = States.Items.FindByPredicate([&State](const FWWSStructureStateItem& I) { return I.State.StructureId == State.StructureId; });
	if (!Item)
	{
		Item = &States.Items.AddDefaulted_GetRef();
	}
	Item->State = State;
	States.MarkItemDirty(*Item);
	ForceNetUpdate();
}
