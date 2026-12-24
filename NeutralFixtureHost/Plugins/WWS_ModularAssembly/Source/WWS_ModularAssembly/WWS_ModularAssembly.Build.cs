using UnrealBuildTool;

// CR-GOV-095: neutral module. Never add Colossus*, GF_*, UMG or CommonUI here.
public class WWS_ModularAssembly : ModuleRules
{
	public WWS_ModularAssembly(ReadOnlyTargetRules Target) : base(Target)
	{
		PCHUsage = PCHUsageMode.UseExplicitOrSharedPCHs;

		PublicDependencyModuleNames.AddRange(new string[]
		{
			"Core",
			"CoreUObject",
			"Engine",
			"GameplayTags"
		});
	}
}
