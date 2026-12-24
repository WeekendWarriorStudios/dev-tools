#include "WWSGrappleAuthorityComponent.h"
#include "WWSGripRegistrySubsystem.h"

#include "Engine/NetConnection.h"
#include "Engine/World.h"
#include "GameFramework/Actor.h"
#include "Net/UnrealNetwork.h"
#include "PhysicsEngine/BodyInstance.h"
#include "PhysicsEngine/PhysicsConstraintComponent.h"

DEFINE_LOG_CATEGORY_STATIC(LogWWSGrapple, Log, All);

bool UWWSGrappleAuthorityComponent::FAnchor::IsSimulating() const
{
	const UPrimitiveComponent* Component = Body.Get();
	const FBodyInstance* Instance = Component ? Component->GetBodyInstance(Bone) : nullptr;
	return Instance && Instance->IsValidBodyInstance() && Instance->IsInstanceSimulatingPhysics();
}

FTransform UWWSGrappleAuthorityComponent::FAnchor::BodyTransform() const
{
	const UPrimitiveComponent* Component = Body.Get();
	const FBodyInstance* Instance = Component ? Component->GetBodyInstance(Bone) : nullptr;
	FTransform Transform = Instance ? Instance->GetUnrealWorldTransform() : FTransform::Identity;
	Transform.RemoveScaling();
	return Transform;
}

UWWSGrappleAuthorityComponent::UWWSGrappleAuthorityComponent()
{
	PrimaryComponentTick.bCanEverTick = true;
	PrimaryComponentTick.bStartWithTickEnabled = false;
	PrimaryComponentTick.TickGroup = TG_PostPhysics;
	SetIsReplicatedByDefault(true);
}

void UWWSGrappleAuthorityComponent::GetLifetimeReplicatedProps(TArray<FLifetimeProperty>& OutLifetimeProps) const
{
	Super::GetLifetimeReplicatedProps(OutLifetimeProps);
	DOREPLIFETIME(UWWSGrappleAuthorityComponent, Reservation);
}

EWWSGripRejection UWWSGrappleAuthorityComponent::TryBeginGrip(UPrimitiveComponent* InitiatorBody, FName InitiatorAnchor, UPrimitiveComponent* TargetBody, FName TargetAnchor, FVector GripPoint)
{
	AActor* Owner = GetOwner();
	if (!Owner || !Owner->HasAuthority())
	{
		return EWWSGripRejection::NotAuthority;
	}
	if (IsGripping())
	{
		return EWWSGripRejection::AlreadyGripping;
	}

	FAnchor Hand;
	Hand.Body = InitiatorBody;
	Hand.Bone = InitiatorAnchor;
	FAnchor Held;
	Held.Body = TargetBody;
	Held.Bone = TargetAnchor;
	if (GripPoint.ContainsNaN() || !Hand.IsSimulating() || !Held.IsSimulating()
		|| InitiatorBody->GetOwner() != Owner || TargetBody->GetOwner() == Owner || !TargetBody->GetOwner())
	{
		return EWWSGripRejection::InvalidBody;
	}

	// Whole bodies, not the gripped bones: a light hand can still carry a heavy arm behind it.
	const float MassA = InitiatorBody->GetMass();
	const float MassB = TargetBody->GetMass();
	if (!(MassA > 0.0f) || !(MassB > 0.0f))
	{
		return EWWSGripRejection::InvalidBody;
	}
	if (FMath::Max(MassA, MassB) > FMath::Min(MassA, MassB) * Config.MaxMassRatio * (1.0f + UE_KINDA_SMALL_NUMBER))
	{
		return EWWSGripRejection::MassRatio;
	}

	for (const UPrimitiveComponent* Body : { InitiatorBody, TargetBody })
	{
		if (Body->Bounds.GetBox().ComputeSquaredDistanceToPoint(GripPoint) > FMath::Square(static_cast<double>(Config.MaxReachCm)))
		{
			return EWWSGripRejection::OutOfReach;
		}
	}

	const FGuid GripId = FGuid::NewGuid();
	UWWSGripRegistrySubsystem* Registry = GetWorld()->GetSubsystem<UWWSGripRegistrySubsystem>();
	if (!Registry || !Registry->Reserve(GripId, InitiatorBody, InitiatorAnchor, TargetBody, TargetAnchor))
	{
		return EWWSGripRejection::AnchorReserved;
	}

	Hand.LocalPoint = Hand.BodyTransform().InverseTransformPosition(GripPoint);
	Held.LocalPoint = Held.BodyTransform().InverseTransformPosition(GripPoint);
	InitiatorGrip = Hand;
	TargetGrip = Held;
	DivergedSeconds = 0.0f;
	CreateConstraint(GripPoint);

	Reservation.GripId = GripId;
	++Reservation.Revision;
	Reservation.Initiator = Owner;
	Reservation.InitiatorAnchor = InitiatorAnchor;
	Reservation.Target = TargetBody->GetOwner();
	Reservation.TargetAnchor = TargetAnchor;
	Reservation.AuthorityStartTime = GetWorld()->GetTimeSeconds();
	Reservation.ReleaseReason = EWWSSafeReleaseReason::None;
	Owner->ForceNetUpdate();

	SetComponentTickEnabled(true);
	OnGripBound.Broadcast(Reservation);
	return EWWSGripRejection::Accepted;
}

void UWWSGrappleAuthorityComponent::CreateConstraint(const FVector& GripPoint)
{
	Constraint = NewObject<UPhysicsConstraintComponent>(GetOwner(), NAME_None, RF_Transient);
	Constraint->SetWorldLocation(GripPoint);

	// Motion stays free and only the capped drives act, so stretch can be measured and the pull is bounded.
	Constraint->SetLinearXLimit(LCM_Free, 0.0f);
	Constraint->SetLinearYLimit(LCM_Free, 0.0f);
	Constraint->SetLinearZLimit(LCM_Free, 0.0f);
	Constraint->SetAngularSwing1Limit(ACM_Free, 0.0f);
	Constraint->SetAngularSwing2Limit(ACM_Free, 0.0f);
	Constraint->SetAngularTwistLimit(ACM_Free, 0.0f);
	Constraint->SetProjectionEnabled(false);
	Constraint->SetDisableCollision(true);

	Constraint->SetLinearPositionDrive(true, true, true);
	Constraint->SetLinearVelocityDrive(true, true, true);
	Constraint->SetLinearDriveParams(Config.LinearStiffness, Config.LinearDamping, Config.MaxLinearDriveForce);
	Constraint->SetAngularDriveMode(EAngularDriveMode::SLERP);
	Constraint->SetOrientationDriveSLERP(true);
	Constraint->SetAngularVelocityDriveSLERP(true);
	Constraint->SetAngularDriveParams(Config.AngularStiffness, Config.AngularDamping, Config.MaxAngularDriveTorque);

	// The engine default is acceleration mode, which scales the caps by mass and so leaves the pull unbounded.
	Constraint->SetLinearDriveAccelerationMode(false);
	Constraint->SetAngularDriveAccelerationMode(false);

	Constraint->RegisterComponent();
	Constraint->SetConstrainedComponents(InitiatorGrip.Body.Get(), InitiatorGrip.Bone, TargetGrip.Body.Get(), TargetGrip.Bone);

	// A new joint does not wake resting bodies, and its drives do nothing while they sleep.
	InitiatorGrip.Body->WakeRigidBody(InitiatorGrip.Bone);
	TargetGrip.Body->WakeRigidBody(TargetGrip.Bone);
}

void UWWSGrappleAuthorityComponent::ReleaseGrip(EWWSSafeReleaseReason Reason)
{
	const AActor* Owner = GetOwner();
	if (!IsGripping() || !Owner || !Owner->HasAuthority())
	{
		return;
	}
	if (Constraint)
	{
		Constraint->BreakConstraint();
		Constraint->DestroyComponent();
		Constraint = nullptr;
	}
	if (const UWorld* World = GetWorld())
	{
		if (UWWSGripRegistrySubsystem* Registry = World->GetSubsystem<UWWSGripRegistrySubsystem>())
		{
			Registry->Release(Reservation.GripId);
		}
	}
	InitiatorGrip = FAnchor();
	TargetGrip = FAnchor();
	DivergedSeconds = 0.0f;
	SetComponentTickEnabled(false);

	// None would read as "still held".
	Reservation.ReleaseReason = Reason == EWWSSafeReleaseReason::None ? EWWSSafeReleaseReason::Requested : Reason;
	++Reservation.Revision;
	GetOwner()->ForceNetUpdate();
	UE_LOG(LogWWSGrapple, Verbose, TEXT("Grip %s released: %s"), *Reservation.GripId.ToString(), *UEnum::GetValueAsString(Reservation.ReleaseReason));
	OnGripReleased.Broadcast(Reservation);
}

void UWWSGrappleAuthorityComponent::NotifyAnchorSevered(const UPrimitiveComponent* Body, FName Anchor)
{
	auto Matches = [&](const FAnchor& Grip) { return Body && Grip.Body.Get() == Body && Grip.Bone == Anchor; };
	if (IsGripping() && (Matches(InitiatorGrip) || Matches(TargetGrip)))
	{
		ReleaseGrip(EWWSSafeReleaseReason::AnchorLost);
	}
}

void UWWSGrappleAuthorityComponent::ReportPacketLoss(float LossFraction)
{
	if (IsGripping() && LossFraction > Config.MaxPacketLossFraction)
	{
		ReleaseGrip(EWWSSafeReleaseReason::PacketLoss);
	}
}

float UWWSGrappleAuthorityComponent::GetStretchCm() const
{
	return InitiatorGrip.Body.IsValid() && TargetGrip.Body.IsValid()
		? static_cast<float>(FVector::Dist(InitiatorGrip.WorldPoint(), TargetGrip.WorldPoint())) : 0.0f;
}

bool UWWSGrappleAuthorityComponent::IsConnectionTooLossy() const
{
	for (const AActor* Actor : { Reservation.Initiator.Get(), Reservation.Target.Get() })
	{
		if (const UNetConnection* Connection = Actor ? Actor->GetNetConnection() : nullptr)
		{
			const float Loss = FMath::Max(Connection->GetInLossPercentage().GetAvgLossPercentage(), Connection->GetOutLossPercentage().GetAvgLossPercentage());
			if (Loss > Config.MaxPacketLossFraction)
			{
				return true;
			}
		}
	}
	return false;
}

void UWWSGrappleAuthorityComponent::TickComponent(float DeltaTime, ELevelTick TickType, FActorComponentTickFunction* ThisTickFunction)
{
	Super::TickComponent(DeltaTime, TickType, ThisTickFunction);
	if (!IsGripping() || !GetOwner()->HasAuthority())
	{
		return;
	}
	if (!Reservation.Target.IsValid())
	{
		ReleaseGrip(EWWSSafeReleaseReason::ParticipantLost);
		return;
	}
	if (!InitiatorGrip.IsSimulating() || !TargetGrip.IsSimulating())
	{
		ReleaseGrip(EWWSSafeReleaseReason::AnchorLost);
		return;
	}
	const float Stretch = GetStretchCm();
	if (!FMath::IsFinite(Stretch))
	{
		ReleaseGrip(EWWSSafeReleaseReason::SolverFault);
		return;
	}
	DivergedSeconds = Stretch > Config.MaxConstraintStretchCm ? DivergedSeconds + DeltaTime : 0.0f;
	if (DivergedSeconds > Config.DivergenceGraceSeconds)
	{
		ReleaseGrip(EWWSSafeReleaseReason::StretchDivergence);
		return;
	}
	if (IsConnectionTooLossy())
	{
		ReleaseGrip(EWWSSafeReleaseReason::PacketLoss);
	}
}

void UWWSGrappleAuthorityComponent::EndPlay(const EEndPlayReason::Type EndPlayReason)
{
	ReleaseGrip(EWWSSafeReleaseReason::ParticipantLost);
	Super::EndPlay(EndPlayReason);
}

void UWWSGrappleAuthorityComponent::OnRep_Reservation(const FWWSGripReservation& Previous)
{
	if (Reservation.Revision <= Previous.Revision)
	{
		return;
	}
	(Reservation.IsBound() ? OnGripBound : OnGripReleased).Broadcast(Reservation);
}
