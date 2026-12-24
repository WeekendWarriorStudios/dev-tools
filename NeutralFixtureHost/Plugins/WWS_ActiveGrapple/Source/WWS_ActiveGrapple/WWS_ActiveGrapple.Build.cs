using UnrealBuildTool;

// CR-GOV-095: neutral module. Never add Colossus*, GF_*, UMG or CommonUI here.
public class WWS_ActiveGrapple : ModuleRules
{
	public WWS_ActiveGrapple(ReadOnlyTargetRules Target) : base(Target)
	{
		PCHUsage = PCHUsageMode.UseExplicitOrSharedPCHs;

		PublicDependencyModuleNames.AddRange(new string[]
		{
			"Core",
			"CoreUObject",
			"Engine",
			"NetCore",
			"PhysicsCore"
		});
	}
}
