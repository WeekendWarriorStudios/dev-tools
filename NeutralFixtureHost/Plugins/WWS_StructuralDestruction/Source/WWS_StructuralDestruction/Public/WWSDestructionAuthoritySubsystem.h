#pragma once

#include "CoreMinimal.h"
#include "Subsystems/WorldSubsystem.h"
#include "WWSDestructionModel.h"
#include "WWSDestructionAuthoritySubsystem.generated.h"

class AWWSDestructionReplicator;
class UGeometryCollectionComponent;
class UPrimitiveComponent;

DECLARE_DYNAMIC_MULTICAST_DELEGATE_FourParams(FWWSStructureFailed, FGuid, StructureId, int32, Revision, const TArray<int32>&, FailedNodes, FVector, Location);
DECLARE_DYNAMIC_MULTICAST_DELEGATE_TwoParams(FWWSRubbleSettled, FGuid, StructureId, const TArray<FWWSSettledRubbleProxy>&, Rubble);
DECLARE_MULTICAST_DELEGATE_OneParam(FWWSVoxelEditCommitted, const FWWSVoxelEditCommand&);
DECLARE_MULTICAST_DELEGATE(FWWSDestructionReset);

/** Consumer rules for an edit, such as a radius cap, a floor or a protected area. May shrink the edit; false refuses it. */
DECLARE_DELEGATE_RetVal_OneParam(bool, FWWSVoxelEditPolicy, FWWSVoxelEditCommand&);

USTRUCT(BlueprintType)
struct WWS_STRUCTURALDESTRUCTION_API FWWSRubbleConfig
{
	GENERATED_BODY()

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Rubble")
	float CellSizeCm = 400.0f;

	/** More rubble than this becomes coarser boxes, never missing ones. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Rubble")
	int32 MaxProxiesPerStructure = 32;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Rubble")
	float SettledSpeedCmPerSecond = 20.0f;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Rubble")
	float SettledSeconds = 0.5f;

	/** Proxies are committed after this long even if something still moves, and again when it has stopped. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Rubble")
	float MaxSettleSeconds = 20.0f;
};

/**
 * Owner of destructible state in one world. The server commits edits, failures and rubble; clients replay the same
 * committed facts. Value, scoring and what a surface tag means belong to the consumer.
 */
UCLASS()
class WWS_STRUCTURALDESTRUCTION_API UWWSDestructionAuthoritySubsystem : public UTickableWorldSubsystem
{
	GENERATED_BODY()

public:
	UPROPERTY(BlueprintReadWrite, Category = "WWS|Destruction")
	FWWSRubbleConfig RubbleConfig;

	/** Server and clients, when nodes fail. */
	UPROPERTY(BlueprintAssignable, Category = "WWS|Destruction")
	FWWSStructureFailed OnStructureFailed;

	UPROPERTY(BlueprintAssignable, Category = "WWS|Destruction")
	FWWSRubbleSettled OnRubbleSettled;

	/** Server and clients, in sequence order. Terrain backends listen here. */
	FWWSVoxelEditCommitted OnVoxelEditCommitted;

	/** Everything returns to its undamaged state. */
	FWWSDestructionReset OnReset;

	FWWSVoxelEditPolicy VoxelEditPolicy;

	/** Both sides. GeometryCollection may be null for a structure that only needs the rules. */
	UFUNCTION(BlueprintCallable, Category = "WWS|Destruction")
	bool RegisterStructure(const FWWSStructureDesc& Desc, UGeometryCollectionComponent* GeometryCollection);

	UFUNCTION(BlueprintCallable, Category = "WWS|Destruction")
	void UnregisterStructure(FGuid StructureId);

	/** Extra simulated bodies that count as this structure's rubble. Server only. */
	UFUNCTION(BlueprintCallable, BlueprintAuthorityOnly, Category = "WWS|Destruction")
	void TrackDebris(FGuid StructureId, const TArray<UPrimitiveComponent*>& Bodies);

	/** Server only. False when the edit is malformed or the policy refuses it. */
	UFUNCTION(BlueprintCallable, BlueprintAuthorityOnly, Category = "WWS|Destruction")
	bool SubmitVoxelEdit(FVector WorldCenterCm, float RadiusCm, EWWSVoxelEditOp Operation, int32 Seed = 0);

	/** Server only. Returns the nodes that failed, including those that lost their support. */
	UFUNCTION(BlueprintCallable, BlueprintAuthorityOnly, Category = "WWS|Destruction")
	TArray<int32> DamageNode(FGuid StructureId, int32 Node, float HealthRatioLoss);

	/** Server only. New match or rapid restart: drops all damage and makes late messages from before it stale. */
	UFUNCTION(BlueprintCallable, BlueprintAuthorityOnly, Category = "WWS|Destruction")
	void ResetForNewEpoch();

	UFUNCTION(BlueprintPure, Category = "WWS|Destruction")
	float GetExcavatedRatio(FGuid StructureId) const;

	const FWWSStructureState* FindState(const FGuid& StructureId) const { return States.Find(StructureId); }
	const FWWSVoxelEditLog& GetEditLog() const { return EditLog; }

	/** Equal on every peer that has applied the same committed facts. */
	uint32 GetConvergenceHash() const;

	/** Client: false while an edit is missing, when terrain must not authorise movement or hits. */
	UFUNCTION(BlueprintPure, Category = "WWS|Destruction")
	bool IsInSync() const { return !EditLog.HasGap(); }

	// Replica input. The replicator calls these; a fixture may too.
	void ReceiveEpoch(int32 Epoch);
	void ReceiveVoxelEdit(const FWWSVoxelEditCommand& Command);
	void ReceiveStructureState(const FWWSStructureState& State);

	/** Makes this world behave as a client without a network connection, for fixtures and replays. */
	void ForceReplica() { bForceReplica = true; }
	bool IsAuthority() const;

	virtual void Tick(float DeltaTime) override;
	virtual TStatId GetStatId() const override;
	virtual bool DoesSupportWorldType(const EWorldType::Type WorldType) const override;
	virtual void Deinitialize() override;

private:
	struct FPiece
	{
		FBox Box = FBox(ForceInit);
		int32 Key = 0;
	};

	struct FStructure
	{
		FWWSStructureDesc Desc;
		FWWSSupportGraph Graph;
		FWWSFoundationMonitor Foundation;
		TWeakObjectPtr<UGeometryCollectionComponent> GeometryCollection;
		TArray<TWeakObjectPtr<UPrimitiveComponent>> Debris;

		bool bSettling = false;
		float SettlingSeconds = 0.0f;
		float QuietSeconds = 0.0f;
		TMap<int32, FVector> StartCenters;
		TMap<int32, FVector> LastCenters;

		TArray<FPiece> GatherPieces() const;
	};

	void ApplyCommitted(const FWWSVoxelEditCommand& Command);
	void CommitFailure(const FGuid& StructureId, FStructure& Structure, const TArray<int32>& NewlyFailed);
	void PresentFailure(FStructure& Structure, const TArray<int32>& NewlyFailed, int32 Revision);
	void UpdateSettling(const FGuid& StructureId, FStructure& Structure, float DeltaTime);
	void ShowRubble(const FWWSStructureState& State);
	void ClearAll(int32 Epoch);
	bool InitializeRuntime(FStructure& Structure) const;
	AWWSDestructionReplicator* GetReplicator();

	FWWSVoxelEditLog EditLog;
	TMap<FGuid, FStructure> Structures;
	/** Only structures that have been damaged. Holds states that arrive before their structure is registered. */
	TMap<FGuid, FWWSStructureState> States;

	UPROPERTY(Transient)
	TMap<FGuid, TObjectPtr<AActor>> RubbleActors;

	UPROPERTY(Transient)
	TObjectPtr<AWWSDestructionReplicator> Replicator;

	bool bForceReplica = false;
};
