#pragma once

#include "CoreMinimal.h"
#include "WWSGrappleTypes.generated.h"

UENUM(BlueprintType)
enum class EWWSSafeReleaseReason : uint8
{
	/** The grip is still held. */
	None,
	/** The owner let go. */
	Requested,
	/** The anchors stayed too far apart for too long. */
	StretchDivergence,
	/** The solver produced a non-finite pose. */
	SolverFault,
	/** A gripped body was severed, removed or stopped simulating. */
	AnchorLost,
	/** One of the actors is gone. */
	ParticipantLost,
	/** Packet loss passed the limit. */
	PacketLoss,
	Disconnected
};

/** Why a grip was refused before any constraint existed. */
UENUM(BlueprintType)
enum class EWWSGripRejection : uint8
{
	Accepted,
	NotAuthority,
	InvalidBody,
	AlreadyGripping,
	AnchorReserved,
	OutOfReach,
	/** Too unequal to brawl. The consumer decides what happens instead, such as a knockback or a carry. */
	MassRatio
};

/** The server's record of one grip. Clients read it; only the authority component writes it. */
USTRUCT(BlueprintType)
struct WWS_ACTIVEGRAPPLE_API FWWSGripReservation
{
	GENERATED_BODY()

	/** Stays set after release, together with the reason, until the next grip. */
	UPROPERTY(BlueprintReadOnly, Category = "Grip")
	FGuid GripId;

	/** Rises on every bind and release. Ignore anything older than what you have. */
	UPROPERTY(BlueprintReadOnly, Category = "Grip")
	int32 Revision = 0;

	UPROPERTY(BlueprintReadOnly, Category = "Grip")
	TWeakObjectPtr<AActor> Initiator;

	UPROPERTY(BlueprintReadOnly, Category = "Grip")
	FName InitiatorAnchor = NAME_None;

	UPROPERTY(BlueprintReadOnly, Category = "Grip")
	TWeakObjectPtr<AActor> Target;

	UPROPERTY(BlueprintReadOnly, Category = "Grip")
	FName TargetAnchor = NAME_None;

	/** Server world time. */
	UPROPERTY(BlueprintReadOnly, Category = "Grip")
	double AuthorityStartTime = 0.0;

	UPROPERTY(BlueprintReadOnly, Category = "Grip")
	EWWSSafeReleaseReason ReleaseReason = EWWSSafeReleaseReason::None;

	bool IsBound() const { return GripId.IsValid() && ReleaseReason == EWWSSafeReleaseReason::None; }
};

/** Forces are in Chaos units: mass unit * cm / s^2, whatever the consumer's mass scale is. */
USTRUCT(BlueprintType)
struct WWS_ACTIVEGRAPPLE_API FWWSGrappleConstraintConfig
{
	GENERATED_BODY()

	/** Heavier body / lighter body. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Grapple", meta = (ClampMin = "1.0"))
	float MaxMassRatio = 4.0f;

	/** Farthest the grip point may be from either body when the grip starts. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Grapple", meta = (ClampMin = "0.0"))
	float MaxReachCm = 150.0f;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Safe release", meta = (ClampMin = "1.0"))
	float MaxConstraintStretchCm = 150.0f;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Safe release", meta = (ClampMin = "0.0"))
	float DivergenceGraceSeconds = 0.25f;

	/** Average packet loss, 0 to 1, that breaks the grip. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Safe release", meta = (ClampMin = "0.0", ClampMax = "1.0"))
	float MaxPacketLossFraction = 0.3f;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Drive", meta = (ClampMin = "0.0"))
	float LinearStiffness = 8000.0f;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Drive", meta = (ClampMin = "0.0"))
	float LinearDamping = 1200.0f;

	/** The drive never pulls harder than this, so a diverging body cannot be launched. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Drive", meta = (ClampMin = "1.0"))
	float MaxLinearDriveForce = 100000.0f;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Drive", meta = (ClampMin = "0.0"))
	float AngularStiffness = 2000000.0f;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Drive", meta = (ClampMin = "0.0"))
	float AngularDamping = 400000.0f;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Drive", meta = (ClampMin = "1.0"))
	float MaxAngularDriveTorque = 40000000.0f;
};
