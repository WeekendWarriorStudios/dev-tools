#include "WWSVoxelEditSinkComponent.h"
#include "WWSDestructionAuthoritySubsystem.h"

#include "Collision/VoxelCollisionInvoker.h"
#include "EngineUtils.h"
#include "Sculpt/Volume/VoxelSculptVolume.h"
#include "Sculpt/Volume/VoxelVolumeSculptBlueprintLibrary.h"
#include "VoxelWorld.h"

struct UWWSVoxelEditSinkComponent::FPending
{
	TArray<FVoxelFuture> Edits;
};

void UWWSVoxelEditSinkComponent::BeginPlay()
{
	Super::BeginPlay();
	Pending = MakeShared<FPending>();
	UWWSDestructionAuthoritySubsystem* Subsystem = GetWorld()->GetSubsystem<UWWSDestructionAuthoritySubsystem>();
	if (!Subsystem)
	{
		return;
	}
	for (const FWWSVoxelEditCommand& Command : Subsystem->GetEditLog().GetCommitted())
	{
		Apply(Command);
	}
	CommittedHandle = Subsystem->OnVoxelEditCommitted.AddUObject(this, &UWWSVoxelEditSinkComponent::Apply);
	ResetHandle = Subsystem->OnReset.AddUObject(this, &UWWSVoxelEditSinkComponent::Clear);
}

void UWWSVoxelEditSinkComponent::EndPlay(const EEndPlayReason::Type EndPlayReason)
{
	if (UWWSDestructionAuthoritySubsystem* Subsystem = GetWorld()->GetSubsystem<UWWSDestructionAuthoritySubsystem>())
	{
		Subsystem->OnVoxelEditCommitted.Remove(CommittedHandle);
		Subsystem->OnReset.Remove(ResetHandle);
	}
	Super::EndPlay(EndPlayReason);
}

void UWWSVoxelEditSinkComponent::Apply(const FWWSVoxelEditCommand& Command)
{
	if (SculptVolume)
	{
		Pending->Edits.RemoveAll([](const FVoxelFuture& Edit) { return Edit.IsComplete(); });
		Pending->Edits.Add(UVoxelVolumeSculptBlueprintLibrary::SculptSphere(
			SculptVolume, Command.WorldCenterCm, Command.RadiusCm,
			Command.Operation == EWWSVoxelEditOp::Carve ? EVoxelSculptMode::Remove : EVoxelSculptMode::Add));
	}
}

void UWWSVoxelEditSinkComponent::Clear()
{
	if (SculptVolume)
	{
		UVoxelVolumeSculptBlueprintLibrary::ClearSculptData(SculptVolume);
	}
}

bool UWWSVoxelEditSinkComponent::IsTerrainReady() const
{
	if (Pending && Pending->Edits.ContainsByPredicate([](const FVoxelFuture& Edit) { return !Edit.IsComplete(); }))
	{
		return false;
	}
	for (TActorIterator<AVoxelWorld> It(GetWorld()); It; ++It)
	{
		if (!It->IsVoxelWorldReady() || It->IsProcessingNewState())
		{
			return false;
		}
	}
	return true;
}

void UWWSVoxelEditSinkComponent::AddCollisionInvoker(AActor* Actor, float RadiusCm)
{
	if (Actor && !Actor->FindComponentByClass<UVoxelCollisionInvokerComponent>())
	{
		UVoxelCollisionInvokerComponent* Invoker = NewObject<UVoxelCollisionInvokerComponent>(Actor);
		Invoker->Radius = RadiusCm;
		Invoker->SetupAttachment(Actor->GetRootComponent());
		Invoker->RegisterComponent();
	}
}
