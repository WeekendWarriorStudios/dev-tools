#if WITH_DEV_AUTOMATION_TESTS

#include "Misc/AutomationTest.h"
#include "NativeGameplayTags.h"
#include "WWSAssemblySolver.h"

// Neutral fixture (CR-GOV-095): crates and struts, no title parts or rules.
namespace WWSAssemblyFixture
{
	UE_DEFINE_GAMEPLAY_TAG_STATIC(Tag_Strut, "WWS.Fixture.Role.Strut");
	UE_DEFINE_GAMEPLAY_TAG_STATIC(Tag_Foot, "WWS.Fixture.Role.Foot");

	constexpr EAutomationTestFlags Flags = EAutomationTestFlags::EditorContext | EAutomationTestFlags::EngineFilter;

	FWWSModularSocketDef Socket(const TCHAR* Name, FGameplayTag Role, const FTransform& Pose, float Radius, bool bMirrored)
	{
		FWWSModularSocketDef S;
		S.SocketName = Name;
		S.AcceptedRoleTags.AddTag(Role);
		S.RolePoses.Add(Role, Pose);
		S.CollarRadiusCm = Radius;
		S.bMirroredVariant = bMirrored;
		return S;
	}

	/** A 2 x 2 x 1 m crate with a strut socket on each side, and a strut with a foot socket at its tip. */
	TArray<FWWSModularPartDef> Catalog(float SideRadius = 75.0f)
	{
		FWWSModularPartDef Crate;
		Crate.PartId = TEXT("Crate");
		Crate.MassKg = 10000.0f;
		Crate.BoxExtentCm = FVector(100, 100, 50);
		Crate.SupportPointsCm = { FVector(100, 100, -50), FVector(-100, 100, -50), FVector(-100, -100, -50), FVector(100, -100, -50) };
		Crate.Sockets.Add(Socket(TEXT("Left"), Tag_Strut, FTransform(FRotator(0, -90, 0), FVector(0, -100, 0)), SideRadius, false));
		Crate.Sockets.Add(Socket(TEXT("Right"), Tag_Strut, FTransform(FRotator(0, 90, 0), FVector(0, 100, 0)), SideRadius, true));

		FWWSModularPartDef Strut;
		Strut.PartId = TEXT("Strut");
		Strut.MassKg = 4000.0f;
		Strut.RoleTags.AddTag(Tag_Strut);
		Strut.LocalCoGCm = FVector(100, 20, 0);
		Strut.BoxExtentCm = FVector(100, 20, 20);
		Strut.Sockets.Add(Socket(TEXT("Tip"), Tag_Foot, FTransform(FVector(200, 0, 0)), 75.0f, false));

		FWWSModularPartDef Foot;
		Foot.PartId = TEXT("Foot");
		Foot.MassKg = 2000.0f;
		Foot.RoleTags.AddTag(Tag_Foot);
		Foot.BoxExtentCm = FVector(30, 30, 10);
		return { Crate, Strut, Foot };
	}

	FWWSAssemblyEdge Edge(const TCHAR* Id, const TCHAR* Parent, const TCHAR* SocketName, const TCHAR* Part, FGameplayTag Role)
	{
		FWWSAssemblyEdge E;
		E.InstanceId = Id;
		E.ParentInstanceId = Parent;
		E.SocketName = SocketName;
		E.PartId = Part;
		E.RoleTag = Role;
		return E;
	}

	FWWSAssemblyGraph Symmetric()
	{
		FWWSAssemblyGraph Graph;
		Graph.RootPartId = TEXT("Crate");
		Graph.Edges = {
			Edge(TEXT("A"), TEXT("Root"), TEXT("Left"), TEXT("Strut"), Tag_Strut),
			Edge(TEXT("B"), TEXT("Root"), TEXT("Right"), TEXT("Strut"), Tag_Strut),
			Edge(TEXT("C"), TEXT("A"), TEXT("Tip"), TEXT("Foot"), Tag_Foot),
			Edge(TEXT("D"), TEXT("B"), TEXT("Tip"), TEXT("Foot"), Tag_Foot) };
		return Graph;
	}
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FWWSAssemblyMirrorTest, "WWS.ModularAssembly.MirroredBuildBalances", WWSAssemblyFixture::Flags)
bool FWWSAssemblyMirrorTest::RunTest(const FString&)
{
	using namespace WWSAssemblyFixture;
	const FWWSResolvedPhysicalSnapshot S = UWWSAssemblySolver::ValidateAndResolve(Symmetric(), Catalog(), FWWSMassEnvelopeLimits());
	for (const FString& Error : S.HardErrors)
	{
		AddError(Error);
	}
	TestTrue(TEXT("Valid"), S.bIsValid);
	TestEqual(TEXT("Total mass"), S.TotalMassKg, 22000.0f);
	TestTrue(TEXT("Mirrored parts cancel to a centred CoG"), S.CenterOfGravityCm.Equals(FVector(S.CenterOfGravityCm.X, 0, 0), 0.01));
	TestNearlyEqual(TEXT("Both struts lean the same way"), S.CenterOfGravityCm.X, 20.0 * 8000.0 / 22000.0, 0.01);
	TestTrue(TEXT("Envelope measured"), S.bEnvelopeChecked);
	TestNearlyEqual(TEXT("Span: crate, two struts, two feet"), S.EnvelopeSizeCm.Y, 660.0, 0.1);
	return true;
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FWWSAssemblyInertiaTest, "WWS.ModularAssembly.InertiaMatchesTheory", WWSAssemblyFixture::Flags)
bool FWWSAssemblyInertiaTest::RunTest(const FString&)
{
	// Two half-boxes, one of them turned 90 degrees, must weigh in exactly like the single box they form.
	FWWSPlacedPart Whole;
	Whole.InstanceId = Whole.PartId = TEXT("Whole");
	Whole.bRoot = true;
	Whole.MassKg = 6000.0f;
	Whole.BoxExtentCm = FVector(200, 100, 50);

	FWWSPlacedPart Left = Whole;
	Left.InstanceId = TEXT("L");
	Left.MassKg = 3000.0f;
	Left.BoxExtentCm = FVector(100, 100, 50);
	Left.Transform = FTransform(FVector(-100, 0, 0));
	FWWSPlacedPart Right = Left;
	Right.InstanceId = TEXT("R");
	Right.bRoot = false;
	Right.BoxExtentCm = FVector(50, 100, 100);
	Right.Transform = FTransform(FRotator(90, 0, 0), FVector(100, 0, 0));

	const FWWSMassEnvelopeLimits Limits;
	const FVector A = UWWSAssemblySolver::ResolvePlaced({ Whole }, Limits).InertiaDiagonal;
	const FVector B = UWWSAssemblySolver::ResolvePlaced({ Left, Right }, Limits).InertiaDiagonal;
	TestTrue(TEXT("Closed form for one box"), A.Equals(FVector(12500, 42500, 50000) * 6000.0 / 3.0, 1.0));
	TestTrue(TEXT("Split box agrees"), B.Equals(A, 1.0));
	return true;
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FWWSAssemblyCollarTest, "WWS.ModularAssembly.CollarScaling", WWSAssemblyFixture::Flags)
bool FWWSAssemblyCollarTest::RunTest(const FString&)
{
	using namespace WWSAssemblyFixture;
	for (const float Radius : { 60.0f, 75.0f, 95.0f })
	{
		const double Fit = Radius / 75.0;
		const FWWSResolvedPhysicalSnapshot S = UWWSAssemblySolver::ValidateAndResolve(Symmetric(), Catalog(Radius), FWWSMassEnvelopeLimits());
		TestTrue(TEXT("Valid"), S.bIsValid);
		const FWWSPlacedPart* Strut = S.Parts.FindByPredicate([](const FWWSPlacedPart& P) { return P.InstanceId == TEXT("A"); });
		const FWWSPlacedPart* Foot = S.Parts.FindByPredicate([](const FWWSPlacedPart& P) { return P.InstanceId == TEXT("C"); });
		if (!TestNotNull(TEXT("Strut"), Strut) || !TestNotNull(TEXT("Foot"), Foot))
		{
			return false;
		}
		TestNearlyEqual(TEXT("Mass follows the cube of the fit"), Strut->MassKg, static_cast<float>(4000.0 * Fit * Fit * Fit), 0.5f);
		TestNearlyEqual(TEXT("Scale carries down the chain"), Foot->Transform.GetScale3D().X, Fit, 0.0001);
		TestNearlyEqual(TEXT("Foot sits at the scaled tip"), Foot->Transform.GetLocation().Y, -100.0 - 200.0 * Fit, 0.01);
	}
	FWWSMassEnvelopeLimits Held;
	Held.MinPartMassKg = 1500.0f;
	const FWWSResolvedPhysicalSnapshot S = UWWSAssemblySolver::ValidateAndResolve(Symmetric(), Catalog(40.0f), Held);
	TestTrue(TEXT("A sound part shrunk below the minimum is still accepted"), S.bIsValid);
	TestEqual(TEXT("and is held at the minimum"), S.Parts[1].MassKg, 1500.0f);
	return true;
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FWWSAssemblyInvalidTest, "WWS.ModularAssembly.InvalidGraphsRejected", WWSAssemblyFixture::Flags)
bool FWWSAssemblyInvalidTest::RunTest(const FString&)
{
	using namespace WWSAssemblyFixture;
	auto Expect = [this](const TCHAR* What, const FWWSAssemblyGraph& Graph, const TArray<FWWSModularPartDef>& Parts, const TCHAR* Fragment, const FWWSMassEnvelopeLimits& Limits = FWWSMassEnvelopeLimits())
	{
		const FWWSResolvedPhysicalSnapshot S = UWWSAssemblySolver::ValidateAndResolve(Graph, Parts, Limits);
		TestFalse(What, S.bIsValid);
		TestTrue(FString::Printf(TEXT("%s: has no hash"), What), S.CanonicalHash == 0);
		TestTrue(FString::Printf(TEXT("%s: explains itself (%s)"), What, *FString::Join(S.HardErrors, TEXT(" | "))), S.HardErrors.ContainsByPredicate([Fragment](const FString& E) { return E.Contains(Fragment); }));
	};

	FWWSAssemblyGraph G = Symmetric();
	G.RootPartId = TEXT("Missing");
	Expect(TEXT("Unknown root"), G, Catalog(), TEXT("not in the catalog"));

	G = Symmetric();
	G.SchemaVersion = 99;
	Expect(TEXT("Future schema"), G, Catalog(), TEXT("schema"));

	G = Symmetric();
	G.Edges[1].SocketName = TEXT("Left");
	Expect(TEXT("Shared socket"), G, Catalog(), TEXT("more than once"));

	G = Symmetric();
	G.Edges[0].ParentInstanceId = TEXT("C");
	Expect(TEXT("Cycle"), G, Catalog(), TEXT("not connected"));

	G = Symmetric();
	G.Edges[2].PartId = TEXT("Strut");
	Expect(TEXT("Wrong role"), G, Catalog(), TEXT("does not fit"));

	G = Symmetric();
	G.Edges[3].InstanceId = TEXT("C");
	Expect(TEXT("Duplicate instance"), G, Catalog(), TEXT("more than once"));

	TArray<FWWSModularPartDef> Bad = Catalog();
	Bad[1].MassKg = std::numeric_limits<float>::quiet_NaN();
	Expect(TEXT("NaN mass"), Symmetric(), Bad, TEXT("mass"));

	Bad = Catalog();
	Bad[1].LocalCoGCm.X = std::numeric_limits<double>::infinity();
	Expect(TEXT("Infinite CoG"), Symmetric(), Bad, TEXT("non-finite"));

	FWWSMassEnvelopeLimits Tight;
	Tight.MaxActiveModules = 4;
	Expect(TEXT("Too many modules"), Symmetric(), Catalog(), TEXT("Module count"), Tight);
	Tight = FWWSMassEnvelopeLimits();
	Tight.MaxFootprintCm = 600.0f;
	Expect(TEXT("Too wide"), Symmetric(), Catalog(), TEXT("Footprint"), Tight);

	FWWSPlacedPart Negative;
	Negative.InstanceId = Negative.PartId = TEXT("N");
	Negative.bRoot = true;
	Negative.MassKg = 100.0f;
	Negative.Transform.SetScale3D(FVector(1, -1, 1));
	TestFalse(TEXT("Negative scale"), UWWSAssemblySolver::ResolvePlaced({ Negative }, FWWSMassEnvelopeLimits()).bIsValid);
	return true;
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FWWSAssemblyRatioTest, "WWS.ModularAssembly.ExtremeMassRatios", WWSAssemblyFixture::Flags)
bool FWWSAssemblyRatioTest::RunTest(const FString&)
{
	using namespace WWSAssemblyFixture;
	TArray<FWWSModularPartDef> Parts = Catalog();
	Parts[1].MassKg = 40000.0f;
	TestTrue(TEXT("4:1 is the edge of valid"), UWWSAssemblySolver::ValidateAndResolve(Symmetric(), Parts, FWWSMassEnvelopeLimits()).bIsValid);
	Parts[1].MassKg = 40100.0f;
	TestFalse(TEXT("Past 4:1 is refused"), UWWSAssemblySolver::ValidateAndResolve(Symmetric(), Parts, FWWSMassEnvelopeLimits()).bIsValid);
	return true;
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FWWSAssemblyHashTest, "WWS.ModularAssembly.PreviewMatchesServer", WWSAssemblyFixture::Flags)
bool FWWSAssemblyHashTest::RunTest(const FString&)
{
	using namespace WWSAssemblyFixture;
	const FWWSMassEnvelopeLimits Limits;
	const FWWSResolvedPhysicalSnapshot Preview = UWWSAssemblySolver::ValidateAndResolve(Symmetric(), Catalog(), Limits);
	FRandomStream Random(11);
	for (int32 i = 0; i < 24; ++i)
	{
		FWWSAssemblyGraph Shuffled = Symmetric();
		TArray<FWWSModularPartDef> Parts = Catalog();
		for (int32 j = Shuffled.Edges.Num() - 1; j > 0; --j)
		{
			Shuffled.Edges.Swap(j, Random.RandHelper(j + 1));
		}
		Parts.Swap(0, Random.RandHelper(Parts.Num()));
		const FWWSResolvedPhysicalSnapshot Server = UWWSAssemblySolver::ValidateAndResolve(Shuffled, Parts, Limits);
		TestTrue(TEXT("Hash ignores order"), Server.CanonicalHash == Preview.CanonicalHash && Server.CanonicalHash != 0);
		TestTrue(TEXT("CoG is bit-identical"), Server.CenterOfGravityCm == Preview.CenterOfGravityCm);
	}

	TArray<FWWSModularPartDef> Patched = Catalog();
	Patched[1].DefinitionVersion = 2;
	TestTrue(TEXT("A patched part changes the hash"), UWWSAssemblySolver::ValidateAndResolve(Symmetric(), Patched, Limits).CanonicalHash != Preview.CanonicalHash);
	FWWSAssemblyGraph OneSided = Symmetric();
	OneSided.Edges.SetNum(1);
	TestTrue(TEXT("A different build changes the hash"), UWWSAssemblySolver::ValidateAndResolve(OneSided, Catalog(), Limits).CanonicalHash != Preview.CanonicalHash);
	return true;
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FWWSAssemblySupportTest, "WWS.ModularAssembly.SupportWarnings", WWSAssemblyFixture::Flags)
bool FWWSAssemblySupportTest::RunTest(const FString&)
{
	auto WithCoG = [](double X)
	{
		FWWSPlacedPart Block;
		Block.InstanceId = Block.PartId = TEXT("Block");
		Block.bRoot = true;
		Block.MassKg = 1000.0f;
		Block.LocalCoGCm = FVector(X, 0, 50);
		Block.SupportPointsCm = { FVector(100, 100, 0), FVector(-100, 100, 0), FVector(0, 100, 0), FVector(-100, -100, 0), FVector(100, -100, 0) };
		return UWWSAssemblySolver::ResolvePlaced({ Block }, FWWSMassEnvelopeLimits());
	};
	TestNearlyEqual(TEXT("Centred"), WithCoG(0).SupportFraction, 1.0f, 0.001f);
	TestEqual(TEXT("Centred has no warning"), WithCoG(0).Warnings.Num(), 0);
	TestNearlyEqual(TEXT("Near the edge"), WithCoG(90).SupportFraction, 0.1f, 0.001f);
	TestEqual(TEXT("Near the edge warns"), WithCoG(90).Warnings.Num(), 1);
	TestTrue(TEXT("Outside is negative"), WithCoG(150).SupportFraction < 0.0f);
	TestTrue(TEXT("A warning is not an error"), WithCoG(150).bIsValid);
	return true;
}

#endif
