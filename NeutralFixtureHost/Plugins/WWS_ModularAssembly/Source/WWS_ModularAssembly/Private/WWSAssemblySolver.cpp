#include "WWSAssemblySolver.h"

namespace WWSAssemblyPrivate
{
	/** 64-bit FNV-1a over quantised values, so the hash does not depend on FName indices or memory layout. */
	struct FCanonicalHash
	{
		uint64 Value = 14695981039346656037ull;

		void Bytes(const void* Data, int32 Num)
		{
			const uint8* Byte = static_cast<const uint8*>(Data);
			for (int32 i = 0; i < Num; ++i)
			{
				Value = (Value ^ Byte[i]) * 1099511628211ull;
			}
		}
		void Int(int64 V) { Bytes(&V, sizeof(V)); }
		void Real(double V, double Step) { Int(FMath::RoundToInt64(V / Step)); }
		void Vector(const FVector& V, double Step) { Real(V.X, Step); Real(V.Y, Step); Real(V.Z, Step); }
		void Name(FName N)
		{
			const FString Lower = N.ToString().ToLower();
			const FTCHARToUTF8 Utf8(*Lower);
			Int(Utf8.Length());
			Bytes(Utf8.Get(), Utf8.Length());
		}
		void Transform(const FTransform& T)
		{
			// Axes rather than the quaternion, because Q and -Q are the same rotation.
			Vector(T.GetLocation(), 0.01);
			Vector(T.GetUnitAxis(EAxis::X), 0.0001);
			Vector(T.GetUnitAxis(EAxis::Z), 0.0001);
			Real(T.GetScale3D().X, 0.0001);
		}
	};

	bool HasUniformPositiveScale(const FTransform& T)
	{
		const FVector Scale = T.GetScale3D();
		return Scale.X > UE_KINDA_SMALL_NUMBER && FMath::IsNearlyEqual(Scale.X, Scale.Y, 0.0001) && FMath::IsNearlyEqual(Scale.X, Scale.Z, 0.0001);
	}

	double Cross2D(const FVector2D& O, const FVector2D& A, const FVector2D& B)
	{
		return (A.X - O.X) * (B.Y - O.Y) - (A.Y - O.Y) * (B.X - O.X);
	}

	/** Counter-clockwise hull without collinear points. */
	TArray<FVector2D> ConvexHull(TArray<FVector2D> Points)
	{
		Points.Sort([](const FVector2D& A, const FVector2D& B) { return A.X != B.X ? A.X < B.X : A.Y < B.Y; });
		TArray<FVector2D> Hull;
		auto Build = [&Hull](const FVector2D& P, int32 Floor)
		{
			while (Hull.Num() >= Floor + 2 && Cross2D(Hull[Hull.Num() - 2], Hull.Last(), P) <= 0.0)
			{
				Hull.Pop();
			}
			Hull.Add(P);
		};
		for (const FVector2D& P : Points)
		{
			Build(P, 0);
		}
		const int32 Upper = Hull.Num() - 1;
		for (int32 i = Points.Num() - 2; i >= 0; --i)
		{
			Build(Points[i], Upper);
		}
		if (Hull.Num() > 1)
		{
			Hull.Pop();
		}
		return Hull;
	}

	/** Distance to the nearest edge line: positive inside, negative outside. */
	double EdgeDistance(const TArray<FVector2D>& Hull, const FVector2D& P)
	{
		double Distance = TNumericLimits<double>::Max();
		for (int32 i = 0; i < Hull.Num(); ++i)
		{
			const FVector2D& A = Hull[i];
			const FVector2D& B = Hull[(i + 1) % Hull.Num()];
			Distance = FMath::Min(Distance, Cross2D(A, B, P) / FVector2D::Distance(A, B));
		}
		return Distance;
	}

	FVector2D Centroid(const TArray<FVector2D>& Hull)
	{
		double Area = 0.0;
		FVector2D Sum = FVector2D::ZeroVector;
		for (int32 i = 1; i + 1 < Hull.Num(); ++i)
		{
			const double Triangle = Cross2D(Hull[0], Hull[i], Hull[i + 1]);
			Area += Triangle;
			Sum += (Hull[0] + Hull[i] + Hull[i + 1]) * (Triangle / 3.0);
		}
		return Area > UE_SMALL_NUMBER ? Sum / Area : Hull[0];
	}

	FWWSPlacedPart Place(const FWWSModularPartDef& Def, FName InstanceId, const FTransform& Transform, bool bMirrored, const FWWSMassEnvelopeLimits& Limits)
	{
		FWWSPlacedPart Part;
		Part.InstanceId = InstanceId;
		Part.PartId = Def.PartId;
		Part.DefinitionVersion = Def.DefinitionVersion;
		Part.LocalCoGCm = Def.LocalCoGCm;
		Part.BoxExtentCm = Def.BoxExtentCm;
		Part.SupportPointsCm = Def.SupportPointsCm;
		Part.Transform = Transform;
		if (bMirrored)
		{
			Part.LocalCoGCm.Y *= -1.0;
			for (FVector& Point : Part.SupportPointsCm)
			{
				Point.Y *= -1.0;
			}
		}
		const double Scale = Transform.GetScale3D().X;
		Part.MassKg = static_cast<float>(Def.MassKg * Scale * Scale * Scale);
		if (Def.MassKg >= Limits.MinPartMassKg)
		{
			// The minimum keeps a solver stable, so a sound part shrunk by a small socket is held at it, not refused.
			Part.MassKg = FMath::Max(Part.MassKg, Limits.MinPartMassKg);
		}
		return Part;
	}
}

FWWSResolvedPhysicalSnapshot UWWSAssemblySolver::ValidateAndResolve(const FWWSAssemblyGraph& Graph, const TArray<FWWSModularPartDef>& Catalog, const FWWSMassEnvelopeLimits& Limits)
{
	using namespace WWSAssemblyPrivate;

	FWWSResolvedPhysicalSnapshot Failed;
	if (Graph.SchemaVersion != WWSAssembly::SchemaVersion)
	{
		Failed.HardErrors.Add(FString::Printf(TEXT("Graph schema %d is not the supported schema %d."), Graph.SchemaVersion, WWSAssembly::SchemaVersion));
		return Failed;
	}

	TMap<FName, const FWWSModularPartDef*> Defs;
	for (const FWWSModularPartDef& Def : Catalog)
	{
		Defs.Add(Def.PartId, &Def);
	}
	const FWWSModularPartDef* RootDef = Defs.FindRef(Graph.RootPartId);
	if (!RootDef)
	{
		Failed.HardErrors.Add(FString::Printf(TEXT("Root part '%s' is not in the catalog."), *Graph.RootPartId.ToString()));
		return Failed;
	}

	// Canonical order first, so that errors, sums and the hash never depend on edge order.
	TArray<FWWSAssemblyEdge> Edges = Graph.Edges;
	Edges.StableSort([](const FWWSAssemblyEdge& A, const FWWSAssemblyEdge& B) { return A.InstanceId.LexicalLess(B.InstanceId); });

	struct FPlacedRef
	{
		const FWWSModularPartDef* Def;
		FTransform Transform;
	};
	TArray<FString> Errors;
	TArray<FWWSPlacedPart> Parts;
	TMap<FName, FPlacedRef> Placed;
	TSet<TPair<FName, FName>> UsedSockets;
	TSet<FName> SeenInstances = { WWSAssembly::RootInstance };

	Parts.Add(Place(*RootDef, WWSAssembly::RootInstance, FTransform::Identity, false, Limits));
	Parts[0].bRoot = true;
	Placed.Add(WWSAssembly::RootInstance, { RootDef, FTransform::Identity });

	TArray<const FWWSAssemblyEdge*> Pending;
	for (const FWWSAssemblyEdge& Edge : Edges)
	{
		bool bDuplicate = false;
		SeenInstances.Add(Edge.InstanceId, &bDuplicate);
		if (Edge.InstanceId.IsNone() || bDuplicate)
		{
			Errors.Add(FString::Printf(TEXT("Instance name '%s' is empty or used more than once."), *Edge.InstanceId.ToString()));
			continue;
		}
		Pending.Add(&Edge);
	}

	// Each pass places the edges whose parent is ready. What is left over has a missing parent or sits in a cycle.
	for (bool bProgress = true; bProgress && Pending.Num() > 0;)
	{
		bProgress = false;
		TArray<const FWWSAssemblyEdge*> Waiting;
		for (const FWWSAssemblyEdge* Edge : Pending)
		{
			const FPlacedRef* ParentRef = Placed.Find(Edge->ParentInstanceId);
			if (!ParentRef)
			{
				Waiting.Add(Edge);
				continue;
			}
			bProgress = true;
			const FPlacedRef Parent = *ParentRef;
			const FString Id = Edge->InstanceId.ToString();

			const FWWSModularPartDef* Def = Defs.FindRef(Edge->PartId);
			if (!Def)
			{
				Errors.Add(FString::Printf(TEXT("'%s': part '%s' is not in the catalog."), *Id, *Edge->PartId.ToString()));
				continue;
			}
			const FWWSModularSocketDef* Socket = Parent.Def->Sockets.FindByPredicate([Edge](const FWWSModularSocketDef& S) { return S.SocketName == Edge->SocketName; });
			if (!Socket)
			{
				Errors.Add(FString::Printf(TEXT("'%s': '%s' has no socket '%s'."), *Id, *Edge->ParentInstanceId.ToString(), *Edge->SocketName.ToString()));
				continue;
			}
			bool bSocketUsed = false;
			UsedSockets.Add({ Edge->ParentInstanceId, Edge->SocketName }, &bSocketUsed);
			if (bSocketUsed)
			{
				Errors.Add(FString::Printf(TEXT("'%s': socket '%s' is used more than once."), *Id, *Edge->SocketName.ToString()));
				continue;
			}
			const FTransform* Pose = Socket->RolePoses.Find(Edge->RoleTag);
			if (!Edge->RoleTag.IsValid() || !Pose || !Socket->AcceptedRoleTags.HasTag(Edge->RoleTag) || !Def->RoleTags.HasTag(Edge->RoleTag))
			{
				Errors.Add(FString::Printf(TEXT("'%s': role '%s' does not fit part '%s' on socket '%s'."), *Id, *Edge->RoleTag.ToString(), *Edge->PartId.ToString(), *Edge->SocketName.ToString()));
				continue;
			}
			if (!(Socket->CollarRadiusCm > 0.0f) || !(Def->CollarRadiusCm > 0.0f) || !FMath::IsFinite(Socket->CollarRadiusCm) || !FMath::IsFinite(Def->CollarRadiusCm))
			{
				Errors.Add(FString::Printf(TEXT("'%s': invalid collar size."), *Id));
				continue;
			}

			FTransform Local = *Pose;
			Local.SetScale3D(FVector(Socket->CollarRadiusCm / Def->CollarRadiusCm));
			const FTransform Transform = Local * Parent.Transform;
			Parts.Add(Place(*Def, Edge->InstanceId, Transform, Socket->bMirroredVariant, Limits));
			Placed.Add(Edge->InstanceId, { Def, Transform });
		}
		Pending = MoveTemp(Waiting);
	}
	for (const FWWSAssemblyEdge* Edge : Pending)
	{
		Errors.Add(FString::Printf(TEXT("'%s' is not connected to the root through '%s'."), *Edge->InstanceId.ToString(), *Edge->ParentInstanceId.ToString()));
	}

	FWWSResolvedPhysicalSnapshot Snapshot = ResolvePlaced(Parts, Limits);
	Snapshot.HardErrors.Insert(Errors, 0);
	Snapshot.bIsValid = Snapshot.HardErrors.IsEmpty();
	if (!Snapshot.bIsValid)
	{
		Snapshot.CanonicalHash = 0;
	}
	return Snapshot;
}

FWWSResolvedPhysicalSnapshot UWWSAssemblySolver::ResolvePlaced(const TArray<FWWSPlacedPart>& InParts, const FWWSMassEnvelopeLimits& Limits)
{
	using namespace WWSAssemblyPrivate;

	FWWSResolvedPhysicalSnapshot Out;
	if (InParts.IsEmpty())
	{
		Out.HardErrors.Add(TEXT("Assembly contains no parts."));
		return Out;
	}
	Out.Parts = InParts;
	Out.Parts.StableSort([](const FWWSPlacedPart& A, const FWWSPlacedPart& B)
	{
		return A.bRoot != B.bRoot ? A.bRoot : A.InstanceId.LexicalLess(B.InstanceId);
	});

	if (Out.Parts.Num() > Limits.MaxActiveModules)
	{
		Out.HardErrors.Add(FString::Printf(TEXT("Module count %d exceeds maximum %d."), Out.Parts.Num(), Limits.MaxActiveModules));
	}

	int32 NumRoots = 0;
	double RootMass = 0.0;
	double HeaviestPart = 0.0;
	double TotalMass = 0.0;
	FVector WeightedSum = FVector::ZeroVector;
	bool bAllBoxed = true;
	TArray<const FWWSPlacedPart*> Sound;
	for (const FWWSPlacedPart& Part : Out.Parts)
	{
		const FString Id = Part.PartId.ToString();
		if (!FMath::IsFinite(Part.MassKg) || Part.MassKg <= 0.0f)
		{
			Out.HardErrors.Add(FString::Printf(TEXT("Part '%s' has invalid non-positive or non-finite mass."), *Id));
			continue;
		}
		bool bFinite = !Part.Transform.ContainsNaN() && !Part.LocalCoGCm.ContainsNaN() && !Part.BoxExtentCm.ContainsNaN();
		for (const FVector& Point : Part.SupportPointsCm)
		{
			bFinite &= !Point.ContainsNaN();
		}
		if (!bFinite)
		{
			Out.HardErrors.Add(FString::Printf(TEXT("Part '%s' has non-finite transform/CoG."), *Id));
			continue;
		}
		if (!HasUniformPositiveScale(Part.Transform))
		{
			Out.HardErrors.Add(FString::Printf(TEXT("Part '%s' must have a uniform, positive scale."), *Id));
			continue;
		}
		if (Part.MassKg < Limits.MinPartMassKg || Part.MassKg > Limits.MaxPartMassKg)
		{
			Out.HardErrors.Add(FString::Printf(TEXT("Part '%s' mass %.0f kg outside allowed range [%.0f, %.0f]."), *Id, Part.MassKg, Limits.MinPartMassKg, Limits.MaxPartMassKg));
		}
		if (Part.bRoot)
		{
			++NumRoots;
			RootMass += Part.MassKg;
		}
		else
		{
			HeaviestPart = FMath::Max<double>(HeaviestPart, Part.MassKg);
		}
		TotalMass += Part.MassKg;
		WeightedSum += Part.Transform.TransformPosition(Part.LocalCoGCm) * Part.MassKg;
		bAllBoxed &= Part.BoxExtentCm.GetMin() > 0.0;
		Sound.Add(&Part);
	}

	if (NumRoots != 1)
	{
		Out.HardErrors.Add(FString::Printf(TEXT("Assembly must contain exactly 1 root module (found %d)."), NumRoots));
	}
	Out.TotalMassKg = static_cast<float>(TotalMass);
	if (Out.TotalMassKg < Limits.MinTotalMassKg || Out.TotalMassKg > Limits.MaxTotalMassKg)
	{
		Out.HardErrors.Add(FString::Printf(TEXT("Total mass %.0f kg outside allowed range [%.0f, %.0f]."), Out.TotalMassKg, Limits.MinTotalMassKg, Limits.MaxTotalMassKg));
	}
	if (RootMass > 0.0 && HeaviestPart > RootMass * Limits.MaxPartToRootMassRatio)
	{
		Out.HardErrors.Add(FString::Printf(TEXT("Part-to-root mass ratio exceeds maximum %.1f:1."), Limits.MaxPartToRootMassRatio));
	}
	if (TotalMass <= 0.0)
	{
		return Out;
	}
	Out.CenterOfGravityCm = WeightedSum / TotalMass;

	FBox Envelope(ForceInit);
	TArray<FVector2D> Support;
	for (const FWWSPlacedPart* Part : Sound)
	{
		const FVector PartCoG = Part->Transform.TransformPosition(Part->LocalCoGCm);
		const FVector Offset = PartCoG - Out.CenterOfGravityCm;
		const FVector Half = Part->BoxExtentCm * Part->Transform.GetScale3D().X;

		// Box inertia about its own axes, rotated into assembly axes, then moved to the assembly CoG.
		const FVector Local = FVector(Half.Y * Half.Y + Half.Z * Half.Z, Half.X * Half.X + Half.Z * Half.Z, Half.X * Half.X + Half.Y * Half.Y) * (Part->MassKg / 3.0);
		const FVector X = Part->Transform.GetUnitAxis(EAxis::X);
		const FVector Y = Part->Transform.GetUnitAxis(EAxis::Y);
		const FVector Z = Part->Transform.GetUnitAxis(EAxis::Z);
		Out.InertiaDiagonal += X * X * Local.X + Y * Y * Local.Y + Z * Z * Local.Z;
		Out.InertiaDiagonal += FVector(Offset.SizeSquared()) * Part->MassKg - Offset * Offset * Part->MassKg;

		const FVector Reach = X.GetAbs() * Half.X + Y.GetAbs() * Half.Y + Z.GetAbs() * Half.Z;
		Envelope += FBox(PartCoG - Reach, PartCoG + Reach);
		for (const FVector& Point : Part->SupportPointsCm)
		{
			Support.Add(FVector2D(Part->Transform.TransformPosition(Point)));
		}
	}

	if (bAllBoxed)
	{
		Out.bEnvelopeChecked = true;
		Out.EnvelopeSizeCm = Envelope.GetSize();
		if (Out.EnvelopeSizeCm.Z < Limits.MinHeightCm || Out.EnvelopeSizeCm.Z > Limits.MaxHeightCm)
		{
			Out.HardErrors.Add(FString::Printf(TEXT("Height %.0f cm outside allowed range [%.0f, %.0f]."), Out.EnvelopeSizeCm.Z, Limits.MinHeightCm, Limits.MaxHeightCm));
		}
		if (FMath::Max(Out.EnvelopeSizeCm.X, Out.EnvelopeSizeCm.Y) > Limits.MaxFootprintCm)
		{
			Out.HardErrors.Add(FString::Printf(TEXT("Footprint %.0f x %.0f cm exceeds maximum %.0f."), Out.EnvelopeSizeCm.X, Out.EnvelopeSizeCm.Y, Limits.MaxFootprintCm));
		}
	}

	if (Support.Num() > 0)
	{
		Out.bHasSupport = true;
		const TArray<FVector2D> Hull = ConvexHull(Support);
		const double Best = Hull.Num() >= 3 ? EdgeDistance(Hull, Centroid(Hull)) : 0.0;
		if (Best > UE_KINDA_SMALL_NUMBER)
		{
			Out.SupportFraction = static_cast<float>(EdgeDistance(Hull, FVector2D(Out.CenterOfGravityCm)) / Best);
			if (Out.SupportFraction < 0.0f)
			{
				Out.Warnings.Add(TEXT("Centre of gravity is outside the support area. It will topple at rest."));
			}
			else if (Out.SupportFraction < Limits.CoGEdgeWarningFraction)
			{
				Out.Warnings.Add(TEXT("Centre of gravity is close to the edge of the support area."));
			}
		}
		else
		{
			Out.Warnings.Add(TEXT("Support contacts do not enclose an area, so balance needs active control."));
		}
	}

	Out.bIsValid = Out.HardErrors.IsEmpty();
	if (Out.bIsValid)
	{
		FCanonicalHash Hash;
		Hash.Int(WWSAssembly::SchemaVersion);
		Hash.Int(Out.Parts.Num());
		for (const FWWSPlacedPart& Part : Out.Parts)
		{
			Hash.Name(Part.InstanceId);
			Hash.Name(Part.PartId);
			Hash.Int(Part.DefinitionVersion);
			Hash.Int(Part.bRoot ? 1 : 0);
			Hash.Real(Part.MassKg, 0.1);
			Hash.Vector(Part.LocalCoGCm, 0.01);
			Hash.Vector(Part.BoxExtentCm, 0.01);
			Hash.Transform(Part.Transform);
			Hash.Int(Part.SupportPointsCm.Num());
			for (const FVector& Point : Part.SupportPointsCm)
			{
				Hash.Vector(Point, 0.01);
			}
		}
		Out.CanonicalHash = Hash.Value;
	}
	return Out;
}
