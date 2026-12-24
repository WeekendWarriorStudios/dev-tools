using UnrealBuildTool;

// CR-GOV-095: neutral module. Never add Colossus*, GF_*, UMG or CommonUI here.
public class WWS_DirectorCore : ModuleRules
{
	public WWS_DirectorCore(ReadOnlyTargetRules Target) : base(Target)
	{
		PCHUsage = PCHUsageMode.UseExplicitOrSharedPCHs;

		PublicDependencyModuleNames.AddRange(new string[]
		{
			"Core",
			"CoreUObject",
			"Engine",
			"GameplayTags"
		});

		PrivateDependencyModuleNames.AddRange(new string[]
		{
			"AIModule",
			"GameplayStateTreeModule",
			"GameplayTasks",
			"StateTreeModule"
		});
	}
}
