#pragma once

#include "CoreMinimal.h"
#include "Components/ActorComponent.h"
#include "WWSGrappleTypes.h"
#include "WWSGrappleAuthorityComponent.generated.h"

class UPhysicsConstraintComponent;
class UPrimitiveComponent;

DECLARE_DYNAMIC_MULTICAST_DELEGATE_OneParam(FWWSGripChanged, const FWWSGripReservation&, Grip);

/**
 * One grip held by the owning actor. The server reserves the anchors, owns the constraint and decides when it ends;
 * clients only receive the reservation. Damage, throws and scoring belong to the consumer.
 */
UCLASS(ClassGroup = WWS, meta = (BlueprintSpawnableComponent))
class WWS_ACTIVEGRAPPLE_API UWWSGrappleAuthorityComponent : public UActorComponent
{
	GENERATED_BODY()

public:
	UWWSGrappleAuthorityComponent();

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Grapple")
	FWWSGrappleConstraintConfig Config;

	/** Fires on the server and, through replication, on clients. */
	UPROPERTY(BlueprintAssignable, Category = "Grapple")
	FWWSGripChanged OnGripBound;

	UPROPERTY(BlueprintAssignable, Category = "Grapple")
	FWWSGripChanged OnGripReleased;

	/** Both bodies must be simulating. The anchor is a bone, or None for a single body. */
	UFUNCTION(BlueprintAuthorityOnly, BlueprintCallable, Category = "Grapple")
	EWWSGripRejection TryBeginGrip(UPrimitiveComponent* InitiatorBody, FName InitiatorAnchor, UPrimitiveComponent* TargetBody, FName TargetAnchor, FVector GripPoint);

	UFUNCTION(BlueprintAuthorityOnly, BlueprintCallable, Category = "Grapple")
	void ReleaseGrip(EWWSSafeReleaseReason Reason = EWWSSafeReleaseReason::Requested);

	/** Call before severing a body part. Releases the grip if it holds that anchor. */
	UFUNCTION(BlueprintAuthorityOnly, BlueprintCallable, Category = "Grapple")
	void NotifyAnchorSevered(const UPrimitiveComponent* Body, FName Anchor);

	/** For transports that Unreal's own connection statistics do not cover. */
	UFUNCTION(BlueprintAuthorityOnly, BlueprintCallable, Category = "Grapple")
	void ReportPacketLoss(float LossFraction);

	UFUNCTION(BlueprintPure, Category = "Grapple")
	bool IsGripping() const { return Reservation.IsBound(); }

	UFUNCTION(BlueprintPure, Category = "Grapple")
	const FWWSGripReservation& GetReservation() const { return Reservation; }

	/** Distance between the two halves of the grip point. Server only. */
	UFUNCTION(BlueprintPure, Category = "Grapple")
	float GetStretchCm() const;

	virtual void GetLifetimeReplicatedProps(TArray<FLifetimeProperty>& OutLifetimeProps) const override;
	virtual void TickComponent(float DeltaTime, ELevelTick TickType, FActorComponentTickFunction* ThisTickFunction) override;
	virtual void EndPlay(const EEndPlayReason::Type EndPlayReason) override;

private:
	struct FAnchor
	{
		TWeakObjectPtr<UPrimitiveComponent> Body;
		FName Bone = NAME_None;
		/** Grip point in the space of the body, without scale. */
		FVector LocalPoint = FVector::ZeroVector;

		bool IsSimulating() const;
		FTransform BodyTransform() const;
		FVector WorldPoint() const { return BodyTransform().TransformPosition(LocalPoint); }
	};

	UFUNCTION()
	void OnRep_Reservation(const FWWSGripReservation& Previous);

	void CreateConstraint(const FVector& GripPoint);
	bool IsConnectionTooLossy() const;

	UPROPERTY(ReplicatedUsing = OnRep_Reservation)
	FWWSGripReservation Reservation;

	UPROPERTY(Transient)
	TObjectPtr<UPhysicsConstraintComponent> Constraint;

	FAnchor InitiatorGrip;
	FAnchor TargetGrip;
	float DivergedSeconds = 0.0f;
};
