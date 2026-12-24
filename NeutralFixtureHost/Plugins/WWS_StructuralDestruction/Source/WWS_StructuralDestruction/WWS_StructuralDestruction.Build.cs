using UnrealBuildTool;

// CR-GOV-095: neutral module. Never add Colossus*, GF_*, UMG or CommonUI here.
public class WWS_StructuralDestruction : ModuleRules
{
	public WWS_StructuralDestruction(ReadOnlyTargetRules Target) : base(Target)
	{
		PCHUsage = PCHUsageMode.UseExplicitOrSharedPCHs;

		PublicDependencyModuleNames.AddRange(new string[]
		{
			"Core",
			"CoreUObject",
			"Engine",
			"GameplayTags",
			"NetCore"
		});

		// Voxel headers stay in one .cpp, so consumers of this module never compile them.
		PrivateDependencyModuleNames.AddRange(new string[]
		{
			"Chaos",
			"GeometryCollectionEngine",
			"PhysicsCore",
			"Voxel",
			"VoxelCore",
			"VoxelGraph"
		});
	}
}
