# Available Unreal Engine Plugins

- **Generated:** 2026-12-05T12:29:00
- **Engine plugins path:** `A:\GE\UE_5.8\Engine\Plugins`
- **Total plugins:** 914
- **Enabled by default:** 187

## Categories

- [2D](#2d) (1)
- [Accessibility](#accessibility) (3)
- [Advertising](#advertising) (1)
- [AI](#ai) (11)
- [Analytics](#analytics) (4)
- [Android](#android) (3)
- [Android Background Service](#android-background-service) (1)
- [Animation](#animation) (84)
- [Audio](#audio) (33)
- [Augmented Reality](#augmented-reality) (5)
- [BackgroundHTTP](#backgroundhttp) (1)
- [BlendSpace](#blendspace) (1)
- [Blueprints](#blueprints) (5)
- [Build Distribution](#build-distribution) (4)
- [Cameras](#cameras) (3)
- [Cloth](#cloth) (1)
- [Codecs](#codecs) (6)
- [Compositing](#compositing) (7)
- [Compression](#compression) (2)
- [Computer Vision](#computer-vision) (1)
- [Content](#content) (1)
- [Content Browser](#content-browser) (4)
- [CustomizableObjects](#customizableobjects) (2)
- [Database](#database) (4)
- [Dataflow](#dataflow) (1)
- [Dataprep](#dataprep) (2)
- [Denoising](#denoising) (4)
- [Developer](#developer) (2)
- [Device Profile Selectors](#device-profile-selectors) (5)
- [Editor](#editor) (69)
- [Encoders](#encoders) (1)
- [Engine](#engine) (1)
- [Examples](#examples) (3)
- [Experimental](#experimental) (26)
- [Exporters](#exporters) (1)
- [Framework](#framework) (2)
- [FX](#fx) (10)
- [Gameplay](#gameplay) (29)
- [Gameplay Streaming](#gameplay-streaming) (1)
- [Geometry](#geometry) (11)
- [Graphics](#graphics) (4)
- [Importers](#importers) (22)
- [Input](#input) (2)
- [Input Devices](#input-devices) (10)
- [Insights](#insights) (13)
- [IOT](#iot) (1)
- [Landscape](#landscape) (1)
- [Learning](#learning) (2)
- [Loading Screen](#loading-screen) (1)
- [Localization](#localization) (2)
- [Media](#media) (2)
- [Media Players](#media-players) (41)
- [Mesh](#mesh) (1)
- [Mesh Partition](#mesh-partition) (4)
- [Messaging](#messaging) (15)
- [MetaHuman](#metahuman) (12)
- [Misc](#misc) (19)
- [Mixed Reality](#mixed-reality) (1)
- [ML](#ml) (5)
- [Mobile](#mobile) (6)
- [Movie Capture](#movie-capture) (1)
- [Movie Players](#movie-players) (1)
- [Mutable](#mutable) (1)
- [Networking](#networking) (19)
- [Online](#online) (1)
- [Online Platform](#online-platform) (36)
- [Other](#other) (81)
- [PCG](#pcg) (1)
- [Performance](#performance) (5)
- [Peripherals](#peripherals) (1)
- [Physics](#physics) (25)
- [Platform](#platform) (9)
- [PreLoadScreenMoviePlayer](#preloadscreenmovieplayer) (1)
- [Profiling](#profiling) (2)
- [Programming](#programming) (12)
- [Rendering](#rendering) (35)
- [Runtime](#runtime) (4)
- [Scripting](#scripting) (9)
- [Security](#security) (1)
- [Source Control](#source-control) (6)
- [Telemetry](#telemetry) (2)
- [Testing](#testing) (20)
- [Text](#text) (2)
- [UI](#ui) (12)
- [Uncategorized](#uncategorized) (15)
- [Virtual Production](#virtual-production) (73)
- [Virtual Reality](#virtual-reality) (12)
- [Water](#water) (4)
- [Web](#web) (2)
- [World Building](#world-building) (1)

## 2D

### Paper2D

Paper2D adds tools and assets to help create 2D games including animated sprite assets, tilesets (experimental), 2D level editing tools, and more.

- **Path:** `2D\Paper2D`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Status:** Enabled by default
- **Modules:** `Paper2D` (Runtime), `Paper2DEditor` (Editor), `PaperSpriteSheetImporter` (Editor), `PaperTiledImporter` (Editor), `SmartSnapping` (Editor)

## Accessibility

### ScreenReader

A plugin that contains accessibility classes and frameworks that can be extended to offer vision accessibility services.

- **Path:** `Experimental\ScreenReader`
- **Version:** 0.1
- **Created by:** Epic Games, Inc.
- **Modules:** `ScreenReader` (Runtime)
- **Depends on:** `TextToSpeech`

### SlateScreenReader

A screen reader that provides vision accessibility services for Slate.

- **Path:** `Experimental\SlateScreenReader`
- **Version:** 0.1
- **Created by:** Epic Games, Inc.
- **Modules:** `SlateScreenReader` (Runtime)
- **Depends on:** `ScreenReader`

### TextToSpeech

A text to speech system that can be used to make auditory speech announcements given input strings.

- **Path:** `Experimental\TextToSpeech`
- **Version:** 0.1
- **Created by:** Epic Games, Inc.
- **Modules:** `TextToSpeech` (Runtime)

## Advertising

### IOS TapJoy Advertising Provider (`IOSTapJoy`)

IOS TapJoy Provider

- **Path:** `Runtime\Advertising\IOSTapJoy`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Modules:** `IOSTapJoy` (Runtime)

## AI

### AIModuleToolset

Toolset for AIModule Systems

- **Path:** `Experimental\Toolsets\AIModuleToolset`
- **Version:** 1.0
- **Created by:** Epic Games
- **Status:** Experimental
- **Modules:** `AIModuleToolset` (Editor)
- **Depends on:** `ToolsetRegistry`

### AISupport

A simple plugin that makes sure your project loads AIModule and NavigationSystem at runtime

- **Path:** `AI\AISupport`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Status:** Enabled by default
- **Modules:** `AISupportModule` (Runtime)

### Environment Query Editor (`EnvironmentQueryEditor`)

Allows editing of Environment Query assets, which are used by the AI to collect data about the environment/world

- **Path:** `AI\EnvironmentQueryEditor`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Status:** Enabled by default
- **Modules:** `EnvironmentQueryEditor` (UncookedOnly)
- **Depends on:** `AISupport`

### HTN planner (`HTNPlanner`)

[EXPERIMENTAL] Adds experimental support for Hierarchical Task Network (HTN) planner to the UE4's AI module

- **Path:** `AI\HTNPlanner`
- **Version:** 0.01
- **Created by:** Epic Games, Inc.
- **Status:** Beta
- **Modules:** `HTNPlanner` (Runtime), `HTNTestSuite` (UncookedOnly)

### Learning Agents (`LearningAgents`)

Learning Agents is a machine learning library for AI character control in games. It simplifies the use of reinforcement and imitation learning in Unreal.

- **Path:** `Experimental\LearningAgents`
- **Version:** 0.2
- **Created by:** Epic Games, Inc.
- **Status:** Experimental
- **Modules:** `LearningAgents` (Runtime), `LearningAgentsTraining` (Runtime), `LearningAgentsTrainingEditor` (Editor), `LearningAgentsReplay` (Runtime)
- **Depends on:** `LearningCore`, `PythonMLPackages`, `NNERuntimeBasicCpu`

### Learning Core (`LearningCore`)

Learning Core is a machine learning library for Unreal Engine.

- **Path:** `Experimental\LearningCore`
- **Version:** 0.1
- **Created by:** Epic Games, Inc.
- **Status:** Experimental
- **Modules:** `Learning` (Runtime), `LearningTraining` (Runtime)
- **Depends on:** `PythonMLPackages`, `NNERuntimeBasicCpu`

### MassAI

AI-specific functionality extending MassGameplay

- **Path:** `AI\MassAI`
- **Version:** 0.4
- **Created by:** Epic Games, Inc.
- **Status:** Experimental
- **Modules:** `MassNavigation` (Runtime), `MassNavMeshNavigation` (Runtime), `MassZoneGraphNavigation` (Runtime), `MassNavigationEditor` (Editor), `MassAIBehavior` (Runtime), `MassAIBehaviorEditor` (Editor), `MassAIReplication` (Runtime), `MassAIDebug` (Runtime), `MassAITestSuite` (UncookedOnly)
- **Depends on:** `MassGameplay`, `ZoneGraph`, `ZoneGraphAnnotations`, `SmartObjects`, `StateTree`, `NavCorridor`

### MassCrowd

Spline based AI crowd system

- **Path:** `AI\MassCrowd`
- **Version:** 0.4
- **Created by:** Epic Games, Inc.
- **Status:** Experimental
- **Modules:** `MassCrowd` (Runtime)
- **Depends on:** `ZoneGraph`, `MassGameplay`, `MassAI`, `StateTree`

### ML Adapter (`MLAdapter`)

A framework for training and utilizing machine learning agents in games. Creates an RPC interface through which an external process can query game state and control in-game actors. Once trained, agents can be run in-engine via neural networks loaded from ONNX models.

- **Path:** `AI\MLAdapter`
- **Version:** 0.0.1
- **Created by:** Epic Games, Inc.
- **Status:** Experimental
- **Modules:** `MLAdapter` (Runtime), `MLAdapterTestSuite` (DeveloperTool)
- **Depends on:** `GameplayAbilities`, `EnhancedInput`

### ZoneGraph

Description missing.

- **Path:** `Runtime\ZoneGraph`
- **Version:** 0.5
- **Created by:** Epic Games, Inc.
- **Status:** Experimental
- **Modules:** `ZoneGraph` (Runtime), `ZoneGraphEditor` (Editor), `ZoneGraphTestSuite` (UncookedOnly), `ZoneGraphDebug` (Runtime)

### ZoneGraph Annotations (`ZoneGraphAnnotations`)

Annotations for Zone Graph

- **Path:** `Runtime\ZoneGraphAnnotations`
- **Version:** 0.5
- **Created by:** Epic Games, Inc.
- **Status:** Experimental
- **Modules:** `ZoneGraphAnnotations` (Runtime)
- **Depends on:** `ZoneGraph`

## Analytics

### Adjust Analytics Provider (`Adjust`)

Adjust Analytics Provider

- **Path:** `Runtime\Analytics\Adjust`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Docs:** https://docs.unrealengine.com/latest/INT/Gameplay/Analytics/index.html
- **Modules:** `AdjustEditor` (Editor), `AndroidAdjust` (Runtime), `IOSAdjust` (Runtime)

### Analytics Blueprint Library (`AnalyticsBlueprintLibrary`)

Blueprint Library for using an analytic event provider

- **Path:** `Runtime\Analytics\AnalyticsBlueprintLibrary`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Docs:** https://docs.unrealengine.com/latest/INT/Gameplay/Analytics/Blueprints/index.html
- **Modules:** `AnalyticsBlueprintLibrary` (Runtime)

### File Logging Analytics Provider (`FileLogging`)

Writes analytic API calls to local disk for debugging or local use

- **Path:** `Runtime\Analytics\FileLogging`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Modules:** `FileLogging` (Runtime)

### Multicast Analytics Provider (`AnalyticsMulticast`)

Forwards analytics API calls to a list of analytics providers to log data to multiple services at once

- **Path:** `Runtime\Analytics\AnalyticsMulticast`
- **Version:** 2.0
- **Created by:** Epic Games, Inc.
- **Docs:** https://docs.unrealengine.com/latest/INT/Gameplay/Analytics/index.html
- **Modules:** `AnalyticsMulticastEditor` (Editor), `AnalyticsMulticast` (Runtime)

## Android

### Android Runtime Permission (`AndroidPermission`)

Support for Android Runtime Permission

- **Path:** `Runtime\AndroidPermission`
- **Version:** 0.1
- **Created by:** Google
- **Status:** Enabled by default, Beta
- **Modules:** `AndroidPermission` (Runtime)

### AndroidFileServer

Adds support for remote file management to Android projects.

- **Path:** `Runtime\AndroidFileServer`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Status:** Enabled by default
- **Modules:** `AndroidFileServer` (Runtime), `AndroidFileServerEditor` (Editor)

### GooglePAD

Google Play Asset Delivery for Android.

- **Path:** `Runtime\GooglePAD`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Status:** Enabled by default
- **Modules:** `GooglePAD` (Runtime), `GooglePADEditor` (Editor)

## Android Background Service

### Android Background Service (`AndroidBackgroundService`)

Allows you to use AndroidX WorkManager to perform background work on Android

- **Path:** `Runtime\AndroidBackgroundService`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Platforms:** Android
- **Modules:** `AndroidBackgroundService` (RuntimeNoCommandlet)

## Animation

### Animation Budget Allocator (`AnimationBudgetAllocator`)

Constrains the time taken for animation to run by dynamically throttling skeletal mesh component ticking.

- **Path:** `Runtime\AnimationBudgetAllocator`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Modules:** `AnimationBudgetAllocator` (Runtime)

### Animation Compression Library (`ACLPlugin`)

Use the Animation Compression Library (ACL) to compress AnimSequences.

- **Path:** `Animation\ACLPlugin`
- **Version:** 3.1.0
- **Created by:** Epic Games, Inc.
- **Status:** Enabled by default
- **Modules:** `ACLPlugin` (Runtime), `ACLPluginEditor` (Editor)

### Animation Curve Expressions (`CurveExpression`)

Experimental Curve Remapper using Simple Math Expressions

- **Path:** `Experimental\Animation\CurveExpression`
- **Version:** 0.1
- **Created by:** Epic Games, Inc.
- **Status:** Experimental
- **Modules:** `CurveExpression` (Runtime), `CurveExpressionEditor` (UncookedOnly)

### Animation Data (`AnimationData`)

Animation Data

- **Path:** `Animation\AnimationData`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Status:** Enabled by default
- **Modules:** `AnimationData` (UncookedOnly)
- **Depends on:** `ControlRig`

### Animation Layering (`AnimationLayering`)

- **Path:** `Experimental\Animation\AnimationLayering`
- **Version:** 0.1
- **Created by:** Epic Games, Inc.
- **Status:** Experimental
- **Modules:** `AnimationLayering` (Runtime), `AnimationLayeringUncookedOnly` (UncookedOnly)
- **Depends on:** `PoseSearch`, `AnimationModifierLibrary`

### Animation Locomotion Library (`AnimationLocomotionLibrary`)

Collection of techniques for driving locomotion animations

- **Path:** `Animation\AnimationLocomotionLibrary`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Status:** Beta
- **Modules:** `AnimationLocomotionLibraryRuntime` (Runtime), `AnimationLocomotionLibraryEditor` (UncookedOnly)

### Animation Modifier Library (`AnimationModifierLibrary`)

Collection of Animation Modifiers

- **Path:** `Animation\AnimationModifierLibrary`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Status:** Enabled by default
- **Modules:** `AnimationModifierLibrary` (UncookedOnly)

### Animation Sharing (`AnimationSharing`)

Plugin to create Shared Animation systems using the Leader-Follower pose functionality

- **Path:** `Developer\AnimationSharing`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Status:** Enabled by default
- **Modules:** `AnimationSharing` (Runtime), `AnimationSharingEd` (Editor)
- **Depends on:** `SignificanceManager`

### Animation Warping (`AnimationWarping`)

Framework for animation and pose warping. This plugin includes Stride, Orientation, and Slope Warping alongside the Root Motion Delta animation attribute.

- **Path:** `Animation\AnimationWarping`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Modules:** `AnimationWarpingRuntime` (Runtime), `AnimationWarpingEditor` (UncookedOnly)
- **Depends on:** `AnimationModifierLibrary`

### Animator Kit (`AnimatorKit`)

Utilities for Animating in Unreal with Sequencer

- **Path:** `Animation\AnimatorKit`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Status:** Enabled by default, Beta
- **Modules:** `AnimatorKitSettings` (Editor)
- **Depends on:** `ControlRig`, `ControlRigSpline`, `ControlRigPhysics`, `RigVM`, `DeformerGraph`, `GizmoFramework`, `PhysicsControl`

### AnimDatabase

- **Path:** `Experimental\Animation\AnimDatabase`
- **Version:** 0.1
- **Created by:** Epic Games, Inc.
- **Status:** Experimental
- **Modules:** `AnimDatabase` (Runtime), `AnimDatabaseEditor` (Editor)
- **Depends on:** `AnimationWarping`, `LearningCore`, `DrawDebugLibrary`

### AnimGen

- **Path:** `Experimental\Animation\AnimGen`
- **Version:** 0.1
- **Created by:** Epic Games, Inc.
- **Status:** Experimental
- **Modules:** `AnimGen` (Runtime), `AnimGenEditor` (UncookedOnly)
- **Depends on:** `PythonFoundationPackages`, `PythonMLPackages`, `AnimationWarping`, `LearningCore`, `NNERuntimeBasicCpu`, `AnimDatabase`, `TensorBoard`, `DrawDebugLibrary`, `PoseSearch`, `UAF`, `UAFAnimGraph`, `UAFPoseSearch`

### AnimGen Example (`AnimGenExample`)

Content for AnimGen Example

- **Path:** `Marketplace\AnimGenExample`
- **Version:** 1.0
- **Created by:** Epic Games
- **Depends on:** `AnimGen`, `PoseSearch`, `Mover`

### AnimToTexture

Converts SkeletalMesh Animations into Textures

- **Path:** `Experimental\AnimToTexture`
- **Version:** 2.1
- **Created by:** Epic Games, Inc.
- **Status:** Experimental
- **Modules:** `AnimToTexture` (Runtime), `AnimToTextureEditor` (Editor)

### Blend Stack (`BlendStack`)

Blend Stack API

- **Path:** `Animation\BlendStack`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Modules:** `BlendStack` (Runtime), `BlendStackEditor` (UncookedOnly)

### Chaos Cloth Generator (`ChaosClothGenerator`)

Chaos Cloth Data Generator for ML Deformer

- **Path:** `Animation\MLDeformer\ChaosClothGenerator`
- **Version:** 0.0
- **Created by:** Epic Games, Inc.
- **Status:** Experimental
- **Modules:** `ChaosClothGenerator` (Editor)
- **Depends on:** `ChaosClothAsset`, `GeometryCache`, `MLDeformerFramework`

### Chaos Flesh Generator (`ChaosFleshGenerator`)

Chaos Flesh Data Generator for ML Deformer

- **Path:** `Animation\MLDeformer\ChaosFleshGenerator`
- **Version:** 0.0
- **Created by:** Epic Games, Inc.
- **Status:** Experimental
- **Modules:** `ChaosFleshGenerator` (Editor)
- **Depends on:** `ChaosFlesh`, `GeometryCache`, `MLDeformerFramework`

### Chooser

Use Chooser and Proxy Tables to build dynamic asset selection logic.

- **Path:** `Chooser`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Modules:** `Chooser` (Runtime), `ChooserUncooked` (UncookedOnly), `ChooserEditor` (Editor), `ProxyTable` (Runtime), `ProxyTableUncooked` (UncookedOnly), `ProxyTableEditor` (Editor)
- **Depends on:** `GameplayTagsEditor`, `BlendStack`, `GameplayInsights`

### Cinematic Sequence Navigator Bridge (`CinematicSequenceNavigator`)

Sequence Navigator Bridge for Cinematic Assemblies

- **Path:** `Experimental\CinematicSequenceNavigator`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Status:** Experimental
- **Platforms:** Win64, Linux, Mac
- **Modules:** `CinematicSequenceNavigator` (Editor)
- **Depends on:** `CinematicAssemblyTools`, `SequenceNavigator`

### ContextualAnimation

- **Path:** `Experimental\Animation\ContextualAnimation`
- **Version:** 0.1
- **Created by:** Epic Games, Inc.
- **Status:** Experimental
- **Modules:** `ContextualAnimation` (Runtime), `ContextualAnimationEditor` (Editor)
- **Depends on:** `MotionWarping`, `IKRig`

### Control Rig (`ControlRig`)

Framework for animation driven by user controls.

- **Path:** `Animation\ControlRig`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Status:** Enabled by default
- **Modules:** `ControlRig` (Runtime), `ControlRigDeveloper` (UncookedOnly), `ControlRigEditor` (Editor)
- **Depends on:** `RigVM`, `LevelSequenceEditor`, `PropertyAccessEditor`, `SequencerScripting`, `TweeningUtils`

### Control Rig Modules (`ControlRigModules`)

Modules for Control Rig

- **Path:** `Animation\ControlRigModules`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Status:** Enabled by default, Beta
- **Depends on:** `ControlRig`, `ControlRigSpline`, `RigVM`, `ControlRigPhysics`, `PhysicsControl`, `FullBodyIK`

### Control Rig Spline (`ControlRigSpline`)

Allows creation and use of splines for Control Rig

- **Path:** `Animation\ControlRigSpline`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Status:** Enabled by default, Beta
- **Modules:** `ControlRigSpline` (Runtime)
- **Depends on:** `ControlRig`, `RigVM`

### ControlRigDynamics

Support for simple dynamics/cosmetic simulation in control rig

- **Path:** `Experimental\ControlRigDynamics`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Status:** Experimental
- **Modules:** `ControlRigDynamics` (Runtime), `ControlRigDynamicsEditor` (Editor)
- **Depends on:** `ControlRig`, `PhysicsControl`

### ControlRigPhysics

Support for physics simulation in control rig

- **Path:** `Experimental\ControlRigPhysics`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Status:** Enabled by default, Beta
- **Modules:** `ControlRigPhysics` (Runtime), `ControlRigPhysicsEditor` (Editor)
- **Depends on:** `ControlRig`, `PhysicsControl`

### Deformer Graph (`DeformerGraph`)

Editor for creating GPU mesh deformation graphs

- **Path:** `Animation\DeformerGraph`
- **Version:** 0.9
- **Created by:** Epic Games, Inc.
- **Status:** Beta
- **Modules:** `OptimusSettings` (Runtime), `OptimusCore` (Runtime), `OptimusDeveloper` (UncookedOnly), `OptimusEditor` (Editor)
- **Depends on:** `ComputeFramework`, `ControlRig`

### Direct Mesh Control (`DirectMeshControl`)

Animate using click & drag and surface selection.

- **Path:** `Experimental\Animation\DirectMeshControl`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Status:** Experimental
- **Modules:** `DirectMeshControl` (Editor), `DirectMeshControlRig` (Editor)
- **Depends on:** `GeometryProcessing`, `MeshModelingToolset`, `ModelingToolsEditorMode`, `SkeletalMeshModelingTools`, `ControlRig`, `RigVM`, `ComputeFramework`, `DeformerGraph`

### DNACalib Plugin (`DNACalib`)

DNA Calibration tool plugin

- **Path:** `Animation\DNACalib`
- **Version:** 6.16.3
- **Created by:** Epic Games, Inc.
- **Modules:** `DNACalibLib` (Runtime), `DNACalibLibTest` (Runtime), `DNACalibModule` (Runtime)
- **Depends on:** `RigLogic`

### Ease Curve Tool (`EaseCurveTool`)

Sequencer / Curve Editor tool to ease tangents between keyframes using custom preset libraries

- **Path:** `Animation\EaseCurveTool`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Status:** Enabled by default, Beta
- **Modules:** `EaseCurveTool` (Editor)

### Evaluation Notifies (`EvaluationNotifies`)

A system for animation notifies which have animation evaluation time code.

- **Path:** `Experimental\EvaluationNotifies`
- **Version:** 0.1
- **Created by:** Epic Games, Inc.
- **Status:** Experimental
- **Modules:** `EvaluationNotifiesRuntime` (Runtime), `EvaluationNotifiesEditor` (UncookedOnly)
- **Depends on:** `AnimationWarping`, `RigVM`, `UAF`, `UAFAnimGraph`

### GeneSplicer Plugin (`GeneSplicer`)

GeneSplicer plugin for facial animation

- **Path:** `Animation\GeneSplicer`
- **Version:** 10.1.3
- **Created by:** Epic Games, Inc.
- **Modules:** `GeneSplicerLib` (Runtime), `GeneSplicerLibTest` (Runtime), `GeneSplicerModule` (Runtime)
- **Depends on:** `RigLogic`, `ControlRig`

### Hierarchy Table (`HierarchyTable`)

- **Path:** `Experimental\Animation\HierarchyTable`
- **Version:** 0.1
- **Created by:** Epic Games, Inc.
- **Status:** Experimental
- **Modules:** `HierarchyTableRuntime` (Runtime), `HierarchyTableEditor` (UncookedOnly)

### Hierarchy Table Animation (`HierarchyTableAnimation`)

Animation-specific type definitions for Hierarchy Tables

- **Path:** `Experimental\Animation\HierarchyTableAnimation`
- **Version:** 0.1
- **Created by:** Epic Games, Inc.
- **Status:** Experimental
- **Modules:** `HierarchyTableAnimationRuntime` (Runtime), `HierarchyTableAnimationEditor` (Editor), `HierarchyTableAnimationUncookedOnly` (UncookedOnly)
- **Depends on:** `HierarchyTable`

### IK Rig (`IKRig`)

- **Path:** `Animation\IKRig`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Status:** Enabled by default
- **Modules:** `IKRig` (Runtime), `IKRigDeveloper` (UncookedOnly), `IKRigEditor` (Editor), `IKRigUAF` (Runtime)
- **Depends on:** `ControlRig`, `FullBodyIK`, `UAF`, `UAFAnimGraph`

### Level Sequence Navigator Bridge (`LevelSequenceNavigatorBridge`)

Sequence Navigator Bridge for Level Sequences

- **Path:** `Experimental\LevelSequenceNavigatorBridge`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Status:** Enabled by default, Experimental
- **Modules:** `LevelSequenceNavigatorBridge` (Editor)
- **Depends on:** `LevelSequenceEditor`, `SequenceNavigator`

### Live Link (`LiveLink`)

LiveLink allows streaming of animated data into Unreal Engine

- **Path:** `Animation\LiveLink`
- **Version:** 2.0
- **Created by:** Epic Games, Inc.
- **Modules:** `LiveLink` (Runtime), `LiveLinkComponents` (Runtime), `LiveLinkEditor` (Editor), `LiveLinkGraphNode` (UncookedOnly), `LiveLinkMovieScene` (Runtime), `LiveLinkSequencer` (UncookedOnly), `LiveLinkMultiUser` (UncookedOnly)
- **Depends on:** `LiveLinkDevice`, `Takes`, `ConcertSyncClient`, `ContentBrowserAssetDataSource`

### Live Link Control Rig (`LiveLinkControlRig`)

Allows access to LiveLink Data through Control Rig

- **Path:** `Experimental\LiveLinkControlRig`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Status:** Beta
- **Modules:** `LiveLinkControlRig` (Runtime)
- **Depends on:** `ControlRig`

### Live Link Curve Debug UI (`LiveLinkCurveDebugUI`)

Allows Viewing LiveLink Curve Debug Information

- **Path:** `Animation\LiveLinkCurveDebugUI`
- **Version:** 0.1
- **Created by:** Epic Games, Inc.
- **Status:** Beta
- **Modules:** `LiveLinkCurveDebugUI` (Runtime)
- **Depends on:** `LiveLink`

### Live Link Device Framework (`LiveLinkDevice`)

Provides interfaces and base classes for implementing Live Link Hub devices

- **Path:** `Animation\LiveLinkDevice`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Status:** Experimental
- **Modules:** `LiveLinkDevice` (Editor)

### Live Link Hub (`LiveLinkHub`)

LiveLink Hub allows streaming of animated data into Unreal Engine or UEFN

- **Path:** `Animation\LiveLinkHub`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Status:** Beta
- **Modules:** `LiveLinkHub` (EditorAndProgram), `LiveLinkHubEditor` (Editor), `LiveLinkHubMessaging` (Runtime)
- **Depends on:** `LiveLink`, `NamingTokens`, `UdpMessaging`, `MessageBusTester`, `MediaProfile`

### Live Link Hub Example Device (`LiveLinkExampleDevice`)

An example device implementation using the Live Link Hub device interface

- **Path:** `Animation\LiveLinkExampleDevice`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Status:** Experimental
- **Modules:** `LiveLinkExampleDevice` (Editor)
- **Depends on:** `LiveLinkDevice`

### Live Link Hub Unreal Device (`LiveLinkUnrealDevice`)

Live Link Hub device providing Take Recorder automation. Must be enabled in both Live Link Hub and Unreal Editor.

- **Path:** `Animation\LiveLinkUnrealDevice`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Status:** Experimental
- **Modules:** `LiveLinkUnrealDevice` (Editor)
- **Depends on:** `LiveLinkDevice`, `LiveLinkHub`

### Locomotor

Procedural animation for Control Rig.

- **Path:** `Experimental\Animation\Locomotor`
- **Version:** 1.0
- **Created by:** Epic Games
- **Status:** Beta, Experimental
- **Modules:** `Locomotor` (Runtime)
- **Depends on:** `ControlRig`

### ML Deformer Detail Pose Model (`DetailPoseModel`)

Detail Pose Model for the ML Deformer Framework

- **Path:** `Experimental\Animation\MLDeformer\DetailPoseModel`
- **Version:** 0.1
- **Created by:** Epic Games, Inc.
- **Status:** Experimental
- **Docs:** https://docs.unrealengine.com/5.0/en-US/using-the-machine-learning-deformer-in-unreal-engine/
- **Modules:** `DetailPoseModel` (Runtime), `DetailPoseModelEditor` (Editor)
- **Depends on:** `NeuralMorphModel`

### ML Deformer Framework (`MLDeformerFramework`)

Machine Learning Mesh Deformer Framework

- **Path:** `Animation\MLDeformer\MLDeformerFramework`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Docs:** https://docs.unrealengine.com/5.0/en-US/using-the-machine-learning-deformer-in-unreal-engine/
- **Modules:** `MLDeformerFramework` (Runtime), `MLDeformerFrameworkEditor` (Editor)
- **Depends on:** `DeformerGraph`, `PythonMLPackages`, `GeometryCache`, `GameplayInsights`, `ModelingToolsEditorMode`, `SkeletalMeshModelingTools`

### ML Deformer Nearest Neighbor Model (DEPRECATED) (`NearestNeighborModel`)

Nearest Neighbor Model for the ML Deformer Framework. This model has been deprecated. Please use the Detail Pose Model instead.

- **Path:** `Animation\MLDeformer\NearestNeighborModel`
- **Version:** 0.3
- **Created by:** Epic Games, Inc.
- **Status:** Beta
- **Docs:** https://docs.unrealengine.com/5.0/en-US/using-the-machine-learning-deformer-in-unreal-engine/
- **Modules:** `NearestNeighborModel` (Runtime), `NearestNeighborModelEditor` (Editor)
- **Depends on:** `GeometryCache`, `ComputeFramework`, `DeformerGraph`, `PythonMLPackages`, `MLDeformerFramework`, `NNERuntimeBasicCpu`

### ML Deformer Neural Morph Model (`NeuralMorphModel`)

Neural Morph Model for the ML Deformer Framework

- **Path:** `Animation\MLDeformer\NeuralMorphModel`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Docs:** https://docs.unrealengine.com/5.0/en-US/using-the-machine-learning-deformer-in-unreal-engine/
- **Modules:** `NeuralMorphModel` (Runtime), `NeuralMorphModelEditor` (Editor)
- **Depends on:** `GeometryCache`, `DeformerGraph`, `PythonMLPackages`, `MLDeformerFramework`, `NNERuntimeBasicCpu`

### ML Deformer Vertex Delta Model (`VertexDeltaModel`)

Vertex Delta Model for the ML Deformer Framework

- **Path:** `Animation\MLDeformer\VertexDeltaModel`
- **Version:** 0.3
- **Created by:** Epic Games, Inc.
- **Status:** Beta
- **Platforms:** Win64, Linux, Mac
- **Docs:** https://docs.unrealengine.com/5.0/en-US/using-the-machine-learning-deformer-in-unreal-engine/
- **Modules:** `VertexDeltaModel` (Runtime), `VertexDeltaModelEditor` (Editor)
- **Depends on:** `GeometryCache`, `NNERuntimeORT`, `DeformerGraph`, `PythonMLPackages`, `MLDeformerFramework`

### Motion Design Sequence Navigator Bridge (`AvalancheSequenceNavigator`)

Sequence Navigator Bridge for embedded Motion Design Sequences

- **Path:** `Experimental\AvalancheSequenceNavigator`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Status:** Experimental
- **Platforms:** Win64, Linux, Mac
- **Modules:** `AvalancheSequenceNavigator` (Editor)
- **Depends on:** `Avalanche`, `SequenceNavigator`

### Motion Trajectory (`MotionTrajectory`)

Generate predictions and track history of character motion.

- **Path:** `Experimental\Animation\MotionTrajectory`
- **Version:** 0.1
- **Created by:** Epic Games, Inc.
- **Status:** Experimental
- **Modules:** `MotionTrajectory` (Runtime)
- **Depends on:** `PoseSearch`

### Motion Warping (`MotionWarping`)

- **Path:** `Animation\MotionWarping`
- **Version:** 0.1
- **Created by:** Epic Games, Inc.
- **Status:** Beta
- **Modules:** `MotionWarping` (Runtime)

### Movie Scene Pose Search Tracks (`MovieScenePoseSearchTracks`)

Sequencer pose search tracks using the Anim Mixer

- **Path:** `Experimental\MovieScenePoseSearchTracks`
- **Version:** 0.1
- **Created by:** Epic Games, Inc.
- **Status:** Experimental
- **Modules:** `MovieScenePoseSearchTracks` (Runtime), `MovieScenePoseSearchTracksEditor` (Editor)
- **Depends on:** `MovieSceneAnimMixer`, `UAFPoseSearch`

### Mutable Asset User Data (`MutableAssetUserData`)

Adds Asset User Data type and operations.

- **Path:** `Experimental\MutableAssetUserData`
- **Version:** 0.1
- **Created by:** Epic Games, Inc.
- **Status:** Enabled by default, Experimental
- **Modules:** `MutableAssetUserData` (Runtime)
- **Depends on:** `Mutable`

### Mutable Dataflow Extensions (`MutableDataflow`)

Adds Mutable functionality to work with Dataflow objects from the Dataflow plugin. WARNING: All nodes in this plugin are experimental and will be changed/deprecated in the future. The Dataflow system does not yet fully support mutable so the functionality of these nodes is currently quite limited and manual.

- **Path:** `Experimental\MutableDataflow`
- **Version:** 0.1
- **Created by:** Epic Games, Inc.
- **Status:** Experimental
- **Modules:** `MutableDataflowEditor` (UncookedOnly)
- **Depends on:** `Dataflow`, `Mutable`

### Mutable Extension Example (`MutableExtensionExample`)

Example plugin which adds new external operations to Mutable.

- **Path:** `Experimental\MutableExtensionExample`
- **Version:** 0.1
- **Created by:** Epic Games, Inc.
- **Status:** Experimental
- **Modules:** `MutableExtensionExample` (Runtime)
- **Depends on:** `Mutable`

### Mutable Groom Extensions (`HairStrandsMutable`)

Adds Mutable functionality to work with Grooms from the HairStrands plugin

- **Path:** `Experimental\HairStrandsMutable`
- **Version:** 0.1
- **Created by:** Epic Games, Inc.
- **Status:** Experimental
- **Modules:** `HairStrandsMutable` (Runtime), `HairStrandsMutableEditor` (UncookedOnly)
- **Depends on:** `HairStrands`, `Mutable`

### Optimus

Deprecated plugin now redirected to DeformerGraph

- **Path:** `Experimental\Animation\Optimus`
- **Version:** 0.1
- **Created by:** Epic Games, Inc.
- **Status:** Experimental
- **Depends on:** `DeformerGraph`

### Performance Capture Core (`PerformanceCaptureCore`)

Performance Capture Core Actor and Component Classes

- **Path:** `Animation\PerformanceCaptureCore`
- **Version:** 1.0
- **Created by:** Epic Games
- **Status:** Beta
- **Modules:** `PerformanceCaptureCore` (Runtime), `PerformanceCaptureCoreEditor` (Editor)
- **Depends on:** `IKRig`, `LiveLink`

### Performance Capture Workflow (`PerformanceCaptureWorkflow`)

Performance Capture In-Editor Workflow tools. Provides access to the Mocap Manager panel.

- **Path:** `VirtualProduction\PerformanceCaptureWorkflow`
- **Version:** 0.2
- **Created by:** Epic Games
- **Status:** Beta
- **Modules:** `PerformanceCaptureWorkflow` (Editor), `PerformanceCaptureWorkflowRuntime` (Runtime)
- **Depends on:** `MultiUserClient`, `LiveLink`, `PerformanceCaptureCore`, `GeometryScripting`, `CommonUI`, `SkeletalMeshModelingTools`, `EditorScriptingUtilities`, `ModelViewViewModel`, `EngineAssetDefinitions`, `Takes`, `DirectoryPlaceholder`, `NamingTokens`, `IKRig`, `LiveLinkUnrealDevice`, `CaptureManagerEditor`

### Pose Search (`PoseSearch`)

Framework for indexing and searching pose features. Used in techniques such as Motion Matching.

- **Path:** `Animation\PoseSearch`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Modules:** `PoseSearch` (Runtime), `PoseSearchEditor` (UncookedOnly)
- **Depends on:** `AnimationWarping`, `BlendStack`, `Chooser`, `GameplayInsights`, `MotionWarping`, `RigVM`

### Rig Mapper (`RigMapper`)

A set of animation remapping features

- **Path:** `Experimental\Animation\RigMapper`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Status:** Experimental
- **Modules:** `RigMapperEditor` (UncookedOnly), `RigMapper` (Runtime), `RigMapperDeveloper` (UncookedOnly)
- **Depends on:** `ControlRig`

### RigLogic for UAF (`RigLogicUAF`)

RigLogic for UAF

- **Path:** `Experimental\RigLogicUAF`
- **Version:** 1.0
- **Created by:** Epic Games Inc.
- **Status:** Experimental
- **Modules:** `RigLogicUAF` (Runtime), `RigLogicUAFUncookedOnly` (UncookedOnly)
- **Depends on:** `RigLogic`, `UAF`, `UAFAnimGraph`

### RigLogic Plugin (`RigLogic`)

RigLogic Plugin for Facial Animation

- **Path:** `Animation\RigLogic`
- **Version:** 13.2.5
- **Created by:** Epic Games, Inc.
- **Modules:** `RigLogicLib` (Runtime), `RigLogicLibTest` (UncookedOnly), `RigLogicModule` (Runtime), `RigLogicDeveloper` (UncookedOnly), `RigLogicEditor` (Editor)
- **Depends on:** `ControlRig`

### RigMapper Op (`RigMapperOp`)

Experimental Retarget Op for re-mapping curves using RigMapper Definitions

- **Path:** `Experimental\Animation\RigMapperOp`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Status:** Experimental
- **Modules:** `RigMapperOp` (Runtime)
- **Depends on:** `IKRig`, `RigMapper`

### Scribble

A user interface plugin providing scribble capabilities.

- **Path:** `Experimental\Animation\Scribble`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Modules:** `Scribble` (Runtime), `ScribbleEditor` (Editor)

### Sequence Navigator (`SequenceNavigator`)

An advanced sequence bread-crumbing tool with editing capabilities.

- **Path:** `Experimental\SequenceNavigator`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Status:** Enabled by default, Experimental
- **Modules:** `SequenceNavigator` (Editor)

### Sequencer Anim Mixer (`MovieSceneAnimMixer`)

System for mixing layered animation in sequences

- **Path:** `Experimental\MovieSceneAnimMixer`
- **Version:** 0.1
- **Created by:** Epic Games, Inc.
- **Status:** Experimental
- **Modules:** `MovieSceneAnimMixer` (Runtime), `MovieSceneAnimMixerEditor` (UncookedOnly), `MovieSceneAnimMixerScripting` (UncookedOnly)
- **Depends on:** `UAF`, `UAFAnimGraph`, `UAFMirroring`, `SequencerAnimTools`

### Sequencer Mixed Control Rig (`MovieSceneMixedControlRig`)

System for using the Anim Mixer to mix control rig tracks

- **Path:** `Experimental\MovieSceneMixedControlRig`
- **Version:** 0.1
- **Created by:** Epic Games, Inc.
- **Status:** Experimental
- **Modules:** `MovieSceneMixedControlRig` (Runtime), `MovieSceneMixedControlRigEditor` (Editor)
- **Depends on:** `MovieSceneAnimMixer`, `ControlRig`, `RigVM`, `UAF`, `UAFAnimGraph`, `UAFControlRig`

### Skeletal Mesh Editing Tools (`SkeletalMeshModelingTools`)

Create skeletons, paint skin weights and edit skeletal meshes.

- **Path:** `Animation\SkeletalMeshModelingTools`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Status:** Enabled by default
- **Modules:** `SkeletalMeshModelingTools` (Editor)
- **Depends on:** `ModelingToolsEditorMode`, `GeometryScripting`

### Skeletal Mesh Morph Target Editing Tools (`SkeletalMeshMorphTargetEditingTools`)

Tools to edit morph targets within the skeletal mesh editor.

- **Path:** `Experimental\Animation\SkeletalMeshMorphTargetEditingTools`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Status:** Experimental
- **Modules:** `SkeletalMeshMorphTargetEditingTools` (Editor)
- **Depends on:** `SkeletalMeshModelingTools`

### Spatially Aware Retarget Ops (`RelativeIKOp`)

A collection of Retarget Ops for preserving spatial relationships on retargeted animations

- **Path:** `Experimental\Animation\RelativeIKOp`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Status:** Experimental
- **Modules:** `RelativeIKOp` (Runtime), `RelativeBodyAnimInfo` (Runtime), `BodyIntersectIKOp` (Runtime), `RelativeBodyAnimUtils` (Editor), `PreviewPropOp` (Runtime)
- **Depends on:** `IKRig`, `GeometryProcessing`

### Streaming Audio Driven Animation (`StreamingADA`)

Streaming Audio Driven Animation

- **Path:** `Animation\AudioDrivenAnimation\StreamingADA`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Status:** Beta
- **Modules:** `SpeechAnimationSolver` (Runtime)
- **Depends on:** `NNERuntimeORT`, `NNERuntimeBasicCpu`

### Trajectory Tools (`TrajectoryTools`)

Workflows for gameplay trajectories, such as extracting them from recordings.

- **Path:** `Experimental\Animation\TrajectoryTools`
- **Version:** 0.1
- **Created by:** Epic Games, Inc.
- **Status:** Experimental
- **Modules:** `TrajectoryTools` (Editor)
- **Depends on:** `GameplayInsights`

### Tweening Utils (`TweeningUtils`)

Algorithms and widgets useful for inbetweening.

- **Path:** `Animation\TweeningUtils`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Status:** Enabled by default
- **Modules:** `TweeningUtils` (Runtime), `TweeningUtilsEditor` (Editor)

### UAF Anim Graph (`UAFAnimGraph`)

Framework for defining animation graphs.

- **Path:** `Experimental\UAF\UAFAnimGraph`
- **Version:** 0.1
- **Created by:** Epic Games, Inc.
- **Status:** Experimental
- **Modules:** `UAFAnimGraph` (Runtime), `UAFAnimGraphEditor` (Editor), `UAFAnimGraphUncookedOnly` (UncookedOnly)
- **Depends on:** `UAF`, `RigVM`

### UAF Anim Node (`UAFAnimNode`)

Nodes system for UAF.

- **Path:** `Experimental\UAF\UAFAnimNode`
- **Version:** 0.1
- **Created by:** Epic Games, Inc.
- **Status:** Experimental
- **Modules:** `UAFAnimNode` (Runtime), `UAFAnimNodeEditor` (Editor), `UAFAnimNodeUncookedOnly` (UncookedOnly)
- **Depends on:** `UAF`, `UAFAnimGraph`, `ControlRig`, `RigVM`

### UAF Chooser (`UAFChooser`)

Chooser integration for UAF.

- **Path:** `Experimental\UAF\UAFChooser`
- **Version:** 0.1
- **Created by:** Epic Games, Inc.
- **Status:** Experimental
- **Modules:** `UAFChooser` (Runtime), `UAFChooserEditor` (Editor), `UAFChooserUncookedOnly` (UncookedOnly)
- **Depends on:** `UAF`, `UAFAnimGraph`, `UAFAnimNode`, `Chooser`, `ControlRig`

### UAF Control Rig (`UAFControlRig`)

Control Rig integration for UAF.

- **Path:** `Experimental\UAF\UAFControlRig`
- **Version:** 0.1
- **Created by:** Epic Games, Inc.
- **Status:** Experimental
- **Modules:** `UAFControlRig` (Runtime), `UAFControlRigEditor` (Editor)
- **Depends on:** `ControlRig`, `UAF`, `UAFAnimGraph`

### UAF Layering (`UAFLayering`)

Framework to define a layering setup in UAF

- **Path:** `Experimental\UAF\UAFLayering`
- **Version:** 0.1
- **Created by:** Epic Games, Inc.
- **Status:** Experimental
- **Modules:** `UAFLayering` (Runtime), `UAFLayeringEditor` (Editor), `UAFLayeringUncookedOnly` (UncookedOnly)
- **Depends on:** `Workspace`, `UAF`, `UAFAnimGraph`

### UAF Mass (`UAFMass`)

Mass integration for UAF.

- **Path:** `Experimental\UAF\UAFMass`
- **Version:** 0.1
- **Created by:** Epic Games, Inc.
- **Status:** Experimental
- **Modules:** `UAFMass` (Runtime)
- **Depends on:** `MassGameplay`, `UAF`, `UAFAnimGraph`

### UAF Pose Search (`UAFPoseSearch`)

Pose Search integration for UAF.

- **Path:** `Experimental\UAF\UAFPoseSearch`
- **Version:** 0.1
- **Created by:** Epic Games, Inc.
- **Status:** Experimental
- **Modules:** `UAFPoseSearch` (Runtime), `UAFPoseSearchUncookedOnly` (UncookedOnly)
- **Depends on:** `Chooser`, `EvaluationNotifies`, `PoseSearch`, `UAF`, `UAFAnimGraph`, `UAFAnimNode`

### UAF State Tree (`UAFStateTree`)

StateTree integration for UAF.

- **Path:** `Experimental\UAF\UAFStateTree`
- **Version:** 0.1
- **Created by:** Epic Games, Inc.
- **Status:** Experimental
- **Modules:** `UAFStateTree` (Runtime), `UAFStateTreeUncookedOnly` (UncookedOnly), `UAFStateTreeEditor` (Editor)
- **Depends on:** `StateTree`, `Workspace`, `UAF`, `UAFAnimGraph`, `UAFAnimNode`

### UAF Warping (`UAFWarping`)

Framework for animation and pose warping for UAF.

- **Path:** `Experimental\UAF\UAFWarping`
- **Version:** 0.1
- **Created by:** Epic Games, Inc.
- **Status:** Experimental
- **Modules:** `UAFWarping` (Runtime)
- **Depends on:** `UAF`, `UAFAnimGraph`, `UAFAnimNode`, `RigVM`

### Unreal Animation Framework (UAF) (`UAF`)

Framework for defining functional data flow for animation systems

- **Path:** `Experimental\UAF\UAF`
- **Version:** 0.1
- **Created by:** Epic Games, Inc.
- **Status:** Experimental
- **Modules:** `UAF` (Runtime), `UAFEditor` (Editor), `UAFUncookedOnly` (UncookedOnly), `UAFTestData` (DeveloperTool)
- **Depends on:** `RigVM`, `ContentBrowserAssetDataSource`, `ContentBrowserFileDataSource`, `PythonScriptPlugin`, `Workspace`, `EditorScriptingUtilities`, `HierarchyTable`, `HierarchyTableAnimation`, `GameplayInsights`, `PropertyBindingUtils`

## Audio

### Audio Capture (`AudioCapture`)

Plugin provides an interface for microphone input capture.

- **Path:** `Runtime\AudioCapture`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Status:** Enabled by default
- **Modules:** `AudioCapture` (Runtime), `AudioCaptureEditor` (UncookedOnly)

### Audio Definition Model (ADM) (`ADM`)

Currently only supports output spatialized using WASAPI aggregate output channels and spatial ADM information transmitted using Open Sound Control (OSC).

- **Path:** `Runtime\ADM`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Status:** Experimental
- **Modules:** `ADMSpatialization` (Runtime)
- **Depends on:** `OSC`

### Audio Insights (`AudioInsights`)

Suite of tools to profile, debug, and monitor aspects of audio in the Unreal Engine.

- **Path:** `AudioInsights`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Status:** Enabled by default
- **Modules:** `AudioInsights` (EditorAndProgram), `AudioInsightsEditor` (EditorNoCommandlet)
- **Depends on:** `AudioWidgets`

### Audio Insights Runtime (`AudioInsightsRuntime`)

Enable sending profiling and debugging data via Blueprints to the Audio Insights plugin.

- **Path:** `AudioInsightsRuntime`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Status:** Enabled by default
- **Modules:** `AudioInsightsRuntime` (Runtime)

### Audio Modulation (`AudioModulation`)

Default implementation of Audio Modulation in the Unreal Audio Engine.

- **Path:** `Runtime\AudioModulation`
- **Version:** 2.0
- **Created by:** Epic Games, Inc.
- **Modules:** `AudioModulation` (Runtime), `AudioModulationEditor` (Editor)
- **Depends on:** `MetaSound`, `WaveTable`

### Audio Modulation Insights (`AudioModulationInsights`)

Audio Modulation dashboards for Audio Insights.

- **Path:** `AudioModulationInsights`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Status:** Enabled by default
- **Modules:** `AudioModulationInsights` (EditorAndProgram)
- **Depends on:** `AudioInsights`

### Audio Motor Sim (`AudioMotorSim`)

Compositional method for simulating audio for vehicles.

- **Path:** `Runtime\AudioMotorSim`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Status:** Experimental
- **Modules:** `AudioMotorSim` (Runtime), `AudioMotorSimStandardComponents` (Runtime), `AudioMotorSimDebug` (Runtime)
- **Depends on:** `SlateIM`

### Audio Properties (`AudioProperties`)

Allows to define arbitrary derivable sets of properties to be injected in any audio asset

- **Path:** `Experimental\AudioProperties`
- **Version:** 0.0
- **Created by:** Epic Games, Inc.
- **Status:** Experimental
- **Modules:** `AudioProperties` (Editor), `AudioPropertiesEditor` (Editor)

### Audio Synesthesia (`AudioSynesthesia`)

A variety of offline analyzers for integrating exposing extracted audio metadata to blueprints.

- **Path:** `Runtime\AudioSynesthesia`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Status:** Beta
- **Modules:** `AudioSynesthesiaCore` (Runtime), `AudioSynesthesia` (Runtime), `AudioSynesthesiaEditor` (Editor)

### AudioGameplay

Core plugin for audio gameplay

- **Path:** `AudioGameplay`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Status:** Beta
- **Modules:** `AudioGameplay` (Runtime), `AudioGameplayTests` (Editor)

### AudioGameplayVolume

Audio Gameplay Volume Plugin

- **Path:** `AudioGameplayVolume`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Status:** Beta
- **Modules:** `AudioGameplayVolume` (Runtime), `AudioGameplayVolumeEditor` (Editor)
- **Depends on:** `AudioGameplay`

### AudioWidgets

Collection of widgets tailored to interacting with audio-related data and systems.

- **Path:** `Runtime\AudioWidgets`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Modules:** `AudioWidgetsCore` (RuntimeAndProgram), `AudioWidgets` (Runtime), `AudioWidgetsEditor` (Editor)
- **Depends on:** `AudioSynesthesia`

### Harmonix

A package of Harmonix music related audio functionality.

- **Path:** `Runtime\Harmonix`
- **Version:** 1.0
- **Created by:** Epic Games, Inc. - Harmonix GenTech
- **Status:** Experimental
- **Modules:** `Harmonix` (Runtime), `HarmonixEditor` (UncookedOnly), `HarmonixDsp` (Runtime), `HarmonixDspTests` (UncookedOnly), `HarmonixDspEditor` (UncookedOnly), `HarmonixMidi` (Runtime), `HarmonixMidiEditor` (UncookedOnly), `HarmonixMidiTests` (UncookedOnly), `HarmonixMetasound` (Runtime), `HarmonixMetasoundEditor` (UncookedOnly), `HarmonixMetasoundTests` (UncookedOnly)
- **Depends on:** `Metasound`, `MusicEnvironment`, `EditorScriptingUtilities`

### MetaSound (`Metasound`)

A high-performance audio system that enables sound designers to have complete control over audio DSP graph generation of sound sources, via sample-accurate control and modulation of sound using audio parameters and audio events from game data and Blueprints

- **Path:** `Runtime\Metasound`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Status:** Enabled by default
- **Modules:** `MetasoundGraphCore` (Runtime), `MetasoundGenerator` (Runtime), `MetasoundFrontend` (Runtime), `MetasoundStandardNodes` (Runtime), `MetasoundEngine` (Runtime), `MetasoundEngineTest` (UncookedOnly), `MetasoundEditor` (UncookedOnly)
- **Depends on:** `AudioWidgets`, `AudioSynesthesia`, `ContentBrowserAssetDataSource`, `WaveTable`, `ModelViewViewModel`

### Metasounds Experimental (`MetasoundExperimental`)

Metasound developmental plugin, for new features before they are ready for prime time

- **Path:** `Experimental\MetasoundExperimental`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Status:** Experimental
- **Modules:** `AudioExperimentalRuntime` (Runtime), `MetasoundExperimentalRuntime` (Runtime), `MetasoundExperimentalEngineRuntime` (Runtime), `MetasoundExperimentalEditor` (Editor)
- **Depends on:** `Metasound`

### MicrosoftSpatialSound (`MicroSoftSpatialSound`)

Audio spatialization plugin using Microsoft's SASAPI service.

- **Path:** `Runtime\MicrosoftSpatialAudio`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Platforms:** Win64
- **Modules:** `MicrosoftSpatialSound` (Runtime)

### MotorSimOutputMotoSynth

A MotorSim Output component using MotoSynth.

- **Path:** `Experimental\MotorSimOutputMotoSynth`
- **Version:** 1
- **Created by:** Epic Games, Inc.
- **Status:** Experimental
- **Modules:** `MotorSimOutputMotoSynth` (Runtime)
- **Depends on:** `AudioMotorSim`, `MotoSynth`

### MotoSynth

An experimental granular vehicle engine. Intended to explore and demonstrate potential capabilities. Not supported.

- **Path:** `Experimental\MotoSynth`
- **Version:** 1
- **Created by:** Epic Games, Inc.
- **Status:** Experimental
- **Modules:** `MotoSynth` (Runtime), `MotoSynthEditor` (Editor)

### Music Environment (`MusicEnvironment`)

A Project-Wide source of musical information (musically synchronized clocks, events, etc.)

- **Path:** `Runtime\MusicEnvironment`
- **Version:** 1.0
- **Created by:** Epic Games, Inc. - Harmonix GenTech
- **Status:** Beta, Experimental
- **Modules:** `MusicEnvironment` (Runtime), `MusicEnvironmentEditor` (Editor), `MusicEnvironmentTests` (UncookedOnly)

### Resonance Audio (`ResonanceAudio`)

3D audio spatialization and room acoustics simulation plugin by Google.

- **Path:** `Runtime\ResonanceAudio`
- **Version:** 1.0
- **Created by:** Google
- **Status:** Enabled by default, Beta
- **Docs:** https://developers.google.com/resonance-audio/develop/unreal/getting-started
- **Modules:** `ResonanceAudio` (Runtime), `ResonanceAudioEditor` (Editor)
- **Depends on:** `ProceduralMeshComponent`

### Sound Cue Templates (`SoundCueTemplates`)

Collection of SoundCue Templates, which provide rapid design of common audio design workflows.

- **Path:** `Runtime\SoundCueTemplates`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Status:** Beta
- **Modules:** `SoundCueTemplates` (Runtime), `SoundCueTemplatesEditor` (Editor)

### Sound Module Plugin (`SoundMod`)

Supports playback of ProTracker (MOD),  Scream Tracker 3 (S3M), Fast Tracker II (XM), and Impulse Tracker (IT) files.

- **Path:** `Runtime\SoundMod`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Modules:** `SoundMod` (Runtime), `SoundModImporter` (Editor)

### Sound Utilities (`SoundUtilities`)

A variety of BP functions, objects, and utilities for audio.

- **Path:** `Runtime\SoundUtilities`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Status:** Beta
- **Modules:** `SoundUtilities` (Runtime), `SoundUtilitiesEditor` (Editor)

### SoundFields

Plugin featuring a variety of basic audio SoundFields solutions.

- **Path:** `Runtime\SoundFields`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Status:** Enabled by default, Beta
- **Modules:** `SoundFields` (Runtime)

### Soundscape Plugin (`Soundscape`)

A Dynamic Ambient Sound System

- **Path:** `Runtime\Soundscape`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Status:** Beta
- **Modules:** `Soundscape` (Runtime), `SoundscapeEditor` (Editor)

### Spatialization

Plugin featuring a variety of basic audio spatialization solutions.

- **Path:** `Runtime\Spatialization`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Modules:** `Spatialization` (Runtime), `SpatializationEditor` (Editor)

### Steam Audio (Deprecated) (`SteamAudio`)

This plugin is deprecated and will be removed in a future engine release. Please use the plugin from Valve's website.

- **Path:** `Runtime\Steam\SteamAudio`
- **Version:** 2.0-beta.17
- **Created by:** Valve Corporation
- **Status:** Beta
- **Modules:** `SteamAudio` (Runtime)

### Subsonic

Subsonic is a high-level audio authoring and playback system. This plugin is experimental and as such there is no guarantee of backward compatibility.

- **Path:** `Experimental\Subsonic`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Status:** Experimental
- **Modules:** `SubsonicCore` (Runtime), `SubsonicEngine` (Runtime), `SubsonicEditor` (UncookedOnly), `SubsonicEngineTest` (UncookedOnly)
- **Depends on:** `AudioWidgets`, `GameplayTagsEditor`, `PropertyBindingUtils`, `Metasound`

### Subtitles and Closed Captions (`SubtitlesAndClosedCaptions`)

Standalone plugin for displaying Subtitles and Closed Captions

- **Path:** `SubtitlesAndClosedCaptions`
- **Version:** 1.0.0.0
- **Created by:** Epic Games, Inc.
- **Status:** Beta
- **Modules:** `SubtitlesAndClosedCaptions` (Runtime), `SubtitlesAndClosedCaptionsEditor` (UncookedOnly)
- **Depends on:** `ViewportWidgetOverlay`

### Synthesis and DSP Effects (`Synthesis`)

A variety of realtime synthesizers and DSP source and submix effects.

- **Path:** `Runtime\Synthesis`
- **Version:** 1.1
- **Created by:** Epic Games, Inc.
- **Status:** Enabled by default
- **Modules:** `Synthesis` (Runtime), `SynthesisEditor` (Editor)
- **Depends on:** `AudioSynesthesia`

### TechAudioTools

A collection of audio-related tools and utilities.

- **Path:** `Experimental\TechAudioTools`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Status:** Beta, Experimental
- **Modules:** `TechAudioTools` (Runtime), `TechAudioToolsMetaSound` (Runtime), `TechAudioToolsMetaSoundEditor` (Editor)
- **Depends on:** `Metasound`, `ModelViewViewModel`

### Wave Tables (`WaveTable`)

Default implementation of WaveTable support within the Unreal Audio Engine.

- **Path:** `Runtime\WaveTable`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Status:** Beta
- **Modules:** `WaveTable` (Runtime), `WaveTableEditor` (Editor)

### Waveform Editor (`WaveformEditor`)

Editor tool for waveforms

- **Path:** `Editor\WaveformEditor`
- **Version:** 0.1
- **Created by:** Epic Games, Inc.
- **Status:** Beta
- **Modules:** `WaveformEditor` (Editor), `WaveformEditorWidgets` (Editor), `WaveformTransformations` (Editor), `WaveformTransformationsWidgets` (Editor)
- **Depends on:** `AudioSynesthesia`, `AudioWidgets`, `EditorScriptingUtilities`

## Augmented Reality

### Apple ARKit (`AppleARKit`)

Support for Apple's ARKit augmented reality system

- **Path:** `Runtime\AR\AppleAR\AppleARKit`
- **Version:** 0.1
- **Created by:** Epic Games, Inc.
- **Platforms:** IOS, Win64, Mac, Linux, Android
- **Modules:** `AppleARKit` (Runtime), `AppleARKitPoseTrackingLiveLink` (Runtime)
- **Depends on:** `XRBase`, `AppleImageUtils`, `ARUtilities`

### Apple ARKit Face Support (`AppleARKitFaceSupport`)

Support for Apple's face tracking features

- **Path:** `Runtime\AR\AppleAR\AppleARKitFaceSupport`
- **Version:** 0.1
- **Created by:** Epic Games, Inc.
- **Platforms:** IOS, Win64, Mac, Linux, Android
- **Modules:** `AppleARKitFaceSupport` (Runtime)
- **Depends on:** `AppleARKit`, `ProceduralMeshComponent`, `AppleImageUtils`

### AR Utilities (`ARUtilities`)

Utility code and content for AR systems

- **Path:** `Runtime\AR\ARUtilities`
- **Version:** 0.1
- **Created by:** Epic Games, Inc.
- **Modules:** `ARUtilities` (Runtime)
- **Depends on:** `LiveLink`

### Google ARCore (`GoogleARCore`)

Support for Google's AR platform.

- **Path:** `Runtime\AR\Google\GoogleARCore`
- **Version:** 1.18.0
- **Created by:** Google
- **Platforms:** Android
- **Modules:** `GoogleARCoreBase` (Runtime), `GoogleARCoreRendering` (Runtime)
- **Depends on:** `XRBase`, `AndroidPermission`, `ProceduralMeshComponent`, `ARUtilities`

### Google ARCore Services (`GoogleARCoreServices`)

Provide functionality in Google cross-platform ARCore services.

- **Path:** `Runtime\AR\Google\GoogleARCoreServices`
- **Version:** 1.18.0
- **Created by:** Google
- **Modules:** `GoogleARCoreServices` (Runtime)
- **Depends on:** `XRBase`

## BackgroundHTTP

### Android Fetch Background Download (`AndroidFetchBackgroundDownload`)

An Android plugin for enabling BackgroundHTTP requests to work while the app is backgrounded through use of the Fetch API.

- **Path:** `Online\Android\AndroidFetchBackgroundDownload`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Platforms:** Android
- **Modules:** `AndroidFetchBackgroundDownload` (RuntimeNoCommandlet)
- **Depends on:** `AndroidBackgroundService`

## BlendSpace

### Blendspace Motion Analysis (`BlendSpaceMotionAnalysis`)

Allows analysis of locomotion/root motion properties in blend spaces

- **Path:** `Animation\BlendSpaceMotionAnalysis`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Status:** Enabled by default
- **Modules:** `BlendSpaceMotionAnalysis` (Editor)

## Blueprints

### Blueprint C++ Header Preview (`BlueprintHeaderView`)

A tool to help convert Blueprint Classes to Native C++.

- **Path:** `Editor\BlueprintHeaderView`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Status:** Enabled by default
- **Modules:** `BlueprintHeaderView` (Editor)

### Blueprint File Utilities (`BlueprintFileUtils`)

A Blueprint library that enables low-level file operations such as Move, Copy, Delete, and Find.

- **Path:** `BlueprintFileUtils`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Modules:** `BlueprintFileUtils` (Runtime)

### Blueprint Stats (`BlueprintStats`)

Blueprint Stats

- **Path:** `Experimental\BlueprintStats`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Modules:** `BlueprintStats` (Editor)

### Json Blueprint Utilities (`JsonBlueprintUtilities`)

Json functionality for Blueprint.

- **Path:** `JsonBlueprintUtilities`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Status:** Beta
- **Modules:** `JsonBlueprintUtilities` (Runtime), `JsonBlueprintGraph` (UncookedOnly)

### Property Access Node (`PropertyAccessNode`)

Blueprint node that allows access to properties via a property path

- **Path:** `Developer\PropertyAccessNode`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Status:** Enabled by default
- **Modules:** `PropertyAccessNode` (UncookedOnly)
- **Depends on:** `PropertyAccessEditor`

## Build Distribution

### Derived Data Build Controller (`DerivedDataBuildController`)

Adds support for shader compiling distribution using the Derived Data Build API

- **Path:** `DerivedDataBuildController`
- **Version:** 0.1
- **Created by:** Epic Games, Inc.
- **Status:** Enabled by default, Experimental
- **Platforms:** Win64, Mac, Linux
- **Modules:** `DerivedDataBuildController` (Editor)

### FastBuild Controller (`FastBuildController`)

Adds support for shader compiling distribution using FastBuild

- **Path:** `FastBuildController`
- **Version:** 0.1
- **Created by:** Epic Games, Inc.
- **Modules:** `FastBuildController` (UncookedOnly)

### UBA Controller (`UbaController`)

Adds support for shader compiling distribution using UnrealBuildAccelerator (UBA)

- **Path:** `UbaController`
- **Version:** 0.1
- **Created by:** Epic Games, Inc.
- **Status:** Enabled by default, Experimental
- **Platforms:** Win64, Mac, Linux
- **Modules:** `UbaController` (Editor)

### XGE Controller (`XGEController`)

Adds support for shader compiling distribution using XGE

- **Path:** `XGEController`
- **Version:** 0.1
- **Created by:** Epic Games, Inc.
- **Status:** Enabled by default
- **Modules:** `XGEController` (UncookedOnly)

## Cameras

### Camera Shake Previewer (`CameraShakePreviewer`)

Adds a new panel, accessible from the Level Editor, which lets the user preview camera shakes in editor viewports.

- **Path:** `Cameras\CameraShakePreviewer`
- **Version:** 0.1
- **Created by:** Epic Games, Inc.
- **Status:** Enabled by default, Beta
- **Modules:** `CameraShakePreviewer` (Editor)
- **Depends on:** `GameplayCameras`

### Engine Cameras (`EngineCameras`)

Default engine camera shakes and animations

- **Path:** `Cameras\EngineCameras`
- **Version:** 0.1
- **Created by:** Epic Games, Inc.
- **Status:** Enabled by default
- **Modules:** `EngineCameras` (Runtime)
- **Depends on:** `TemplateSequence`

### Gameplay Cameras (`GameplayCameras`)

A modular and data-driven camera system for Unreal

- **Path:** `Cameras\GameplayCameras`
- **Version:** 0.1
- **Created by:** Epic Games, Inc.
- **Status:** Enabled by default, Experimental
- **Modules:** `GameplayCameras` (Runtime), `GameplayCamerasUncookedOnly` (UncookedOnly), `GameplayCamerasEditor` (Editor)
- **Depends on:** `EnhancedInput`, `StateTree`, `TemplateSequence`

## Cloth

### ChaosClothAsset Toolset (`ChaosClothAssetToolset`)

AI agent tools for creating and assigning ChaosClothAsset clothing to skeletal meshes.

- **Path:** `Experimental\Toolsets\ChaosClothAssetToolset`
- **Version:** 1.0
- **Status:** Experimental
- **Modules:** `ChaosClothAssetToolset` (Editor)
- **Depends on:** `ToolsetRegistry`, `ChaosClothAsset`, `ChaosClothAssetEditorCore`

## Codecs

### AMFCodecs

Adds codecs from the AMD Advanced Media Framework SDK to AVCodecs

- **Path:** `Experimental\AVCodecs\AMFCodecs`
- **Version:** 0.1
- **Created by:** Epic Games, Inc.
- **Status:** Experimental
- **Platforms:** Win64
- **Modules:** `AMFCodecs` (Runtime), `AMFCodecsRHI` (Runtime)
- **Depends on:** `AVCodecsCore`

### AVCodecs Core (`AVCodecsCore`)

Core Plugin for various Audio/Video codecs

- **Path:** `Experimental\AVCodecs\AVCodecsCore`
- **Version:** 0.1
- **Created by:** Epic Games, Inc.
- **Status:** Experimental
- **Platforms:** Win64, Linux, Mac, Android, IOS
- **Modules:** `AVCodecsCore` (Runtime), `AVCodecsCoreRHI` (Runtime)

### LibVpxCodecs

Adds codecs from LibVpx to AVCodecs

- **Path:** `Experimental\AVCodecs\LibVpxCodecs`
- **Version:** 0.1
- **Created by:** Epic Games, Inc.
- **Status:** Experimental
- **Platforms:** Win64, Linux, Mac, Android, IOS
- **Modules:** `LibVpxCodecs` (Runtime)
- **Depends on:** `AVCodecsCore`

### NVCodecs

Adds codecs from the NVIDIA Media Codec SDK to AVCodecs

- **Path:** `Experimental\AVCodecs\NVCodecs`
- **Version:** 0.1
- **Created by:** Epic Games, Inc.
- **Status:** Experimental
- **Platforms:** Win64, Linux
- **Modules:** `NVCodecs` (Runtime), `NVCodecsRHI` (Runtime), `NVDEC` (Runtime), `NVENC` (Runtime)
- **Depends on:** `AVCodecsCore`

### VTCodecs

Adds codecs from the Apple Video Toolbox Framework to AVCodecs

- **Path:** `Experimental\AVCodecs\VTCodecs`
- **Version:** 0.1
- **Created by:** Epic Games, Inc.
- **Status:** Experimental
- **Platforms:** Mac, IOS
- **Modules:** `VTCodecs` (Runtime), `VTCodecsRHI` (Runtime)
- **Depends on:** `AVCodecsCore`

### WMFCodecs

Adds codecs from the Windows Media Foundation to AVCodecs

- **Path:** `Experimental\AVCodecs\WMFCodecs`
- **Version:** 0.1
- **Created by:** Epic Games, Inc.
- **Status:** Experimental
- **Platforms:** Win64
- **Modules:** `WMFCodecs` (Runtime)
- **Depends on:** `AVCodecsCore`

## Compositing

### CompositeCore

Extensible core plugin for real-time compositing, with a default (holdout) composite pipeline through post-processing.

- **Path:** `Compositing\CompositeCore`
- **Version:** 1.1
- **Created by:** Epic Games, Inc.
- **Status:** Beta
- **Modules:** `CompositeCore` (Runtime)

### Composure (`Composite`)

Modern system for real-time compositing. This plugin succeeds legacy Composure and extends CompositeCore.

- **Path:** `Compositing\Composite`
- **Version:** 1.1
- **Created by:** Epic Games, Inc.
- **Status:** Beta
- **Modules:** `Composite` (Runtime), `CompositeEditor` (Editor)
- **Depends on:** `CompositeCore`, `ComposureShared`, `OpenColorIO`, `CameraCalibrationCore`, `MediaFrameworkUtilities`, `ConcertSyncCore`, `ConcertSyncClient`, `MeshModelingToolset`, `ObjectMixer`, `ColorGrading`, `EditorScriptingUtilities`, `VPRoles`

### Composure Shared (`ComposureShared`)

Shared content assets (materials, textures, meshes) migrated from legacy Composure, accessible to both Composure and Composite plugins.

- **Path:** `Compositing\ComposureShared`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.

### HoldoutComposite

Deprecated plugin now redirected to CompositeCore

- **Path:** `Compositing\HoldoutComposite`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Status:** Experimental
- **Depends on:** `CompositeCore`

### Legacy Composure (`Composure`)

Legacy system for real-time compositing. This plugin is no longer developed. Use Composure going forward.

- **Path:** `Compositing\Composure`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Modules:** `Composure` (Runtime), `ComposureEditor` (Editor), `ComposureLayersEditor` (Editor)
- **Depends on:** `ComposureShared`, `CameraCalibrationCore`, `BlueprintMaterialTextureNodes`, `MediaIOFramework`, `OpenColorIO`, `ActorLayerUtilities`, `LensComponent`

### Lens Distortion (Deprecated) (`LensDistortion`)

This plugin has been deprecated and will be removed in a future engine version. Please update your project to use the features of the CameraCalibration plugin instead.
Plugin to generate UV displacement for lens distortion/undistortion on the GPU from standard camera model.

- **Path:** `Compositing\LensDistortion`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Modules:** `LensDistortion` (Runtime)

### OpenCV Lens Distortion (`OpenCVLensDistortion`)

Plugin to handle camera calibration and lens distortion/undistortion displacement map generation using OpenCV.

- **Path:** `Compositing\OpenCVLensDistortion`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Status:** Beta
- **Modules:** `OpenCVLensCalibration` (Runtime), `OpenCVLensDistortion` (Runtime)
- **Depends on:** `OpenCV`

## Compression

### Oodle Network (`OodleNetwork`)

Oodle Network plugin for packet compression.

- **Path:** `Compression\OodleNetwork`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Status:** Enabled by default
- **Modules:** `OodleNetworkHandlerComponent` (Runtime)

### Oodle Texture (`TextureFormatOodle`)

Deprecated Oodle Texture plugin, now built into Engine

- **Path:** `Developer\TextureFormatOodle`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.

## Computer Vision

### OpenCV

Plugin initializing OpenCV library to be used in engine.

- **Path:** `Runtime\OpenCV`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Status:** Beta
- **Modules:** `OpenCVHelper` (Runtime)
- **Depends on:** `PythonFoundationPackages`

## Content

### Pregen Content (`PregenContent`)

Shared content assets for USD Pregen, usable across multiple projects

- **Path:** `Experimental\USDPregen\Templates\PregenContent`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Platforms:** Win64, Linux, Mac
- **Depends on:** `USDPregen`

## Content Browser

### Content Browser - Alias Data Source (`ContentBrowserAliasDataSource`)

Data Source plugin providing allowing Content Browser items to appear in other directories other than their original location

- **Path:** `Editor\ContentBrowser\ContentBrowserAliasDataSource`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Status:** Beta
- **Modules:** `ContentBrowserAliasDataSource` (Editor)
- **Depends on:** `ContentBrowserAssetDataSource`

### Content Browser - Asset Data Source (`ContentBrowserAssetDataSource`)

Data Source plugin providing Asset Data to the Content Browser

- **Path:** `Editor\ContentBrowser\ContentBrowserAssetDataSource`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Status:** Enabled by default
- **Modules:** `ContentBrowserAssetDataSource` (Editor)

### Content Browser - Class Data Source (`ContentBrowserClassDataSource`)

Data Source plugin providing Class Data to the Content Browser

- **Path:** `Editor\ContentBrowser\ContentBrowserClassDataSource`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Status:** Enabled by default
- **Modules:** `ContentBrowserClassDataSource` (Editor)

### Content Browser - File Data Source (`ContentBrowserFileDataSource`)

Data Source plugin providing loose file support for the Content Browser

- **Path:** `Editor\ContentBrowser\ContentBrowserFileDataSource`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Modules:** `ContentBrowserFileDataSource` (EditorAndProgram)

## CustomizableObjects

### Mutable

Mutable adds the tools and runtime to create customizable objects for your games.

- **Path:** `Mutable`
- **Version:** 1.8.0
- **Created by:** Epic Games, Inc.
- **Status:** Beta
- **Modules:** `MutableRuntime` (Runtime), `CustomizableObject` (Runtime), `MutableTools` (UncookedOnly), `MutableValidation` (Editor), `CustomizableObjectEditor` (UncookedOnly)
- **Depends on:** `SkeletalMerging`, `DataValidation`

### MutablePopulation

Extend the Mutable plugin to support Population assets.

- **Path:** `Experimental\MutablePopulation`
- **Version:** 1.8.0
- **Created by:** Epic Games, Inc.
- **Status:** Experimental
- **Modules:** `CustomizableObjectPopulation` (Runtime), `CustomizableObjectPopulationEditor` (Editor)
- **Depends on:** `Mutable`

## Database

### Database Support (`DatabaseSupport`)

Abstract Database Support

- **Path:** `Runtime\Database\DatabaseSupport`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Modules:** `DatabaseSupport` (Runtime)

### Remote Database Support (`RemoteDatabaseSupport`)

Remote Database Support

- **Path:** `Runtime\Database\RemoteDatabaseSupport`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Modules:** `RemoteDatabaseSupport` (Runtime)
- **Depends on:** `DatabaseSupport`

### SQLite (`SQLiteCore`)

Provides a lightweight C++ wrapper for creating and manipulating SQLite databases. It uses the sqlite C library please refer to Engine/Source/ThirdParty/Licenses/SQLite_v3.47.1.license for license details.

- **Path:** `Runtime\Database\SQLiteCore`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Modules:** `SQLiteCore` (Runtime)

### SQLite Support (`SQLiteSupport`)

SQLite Database Support

- **Path:** `Runtime\Database\SQLiteSupport`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Modules:** `SQLiteSupport` (Runtime)
- **Depends on:** `DatabaseSupport`, `SQLiteCore`

## Dataflow

### DataflowVolumetric (`DataflowVolumetricPlugin`)

Adds volumetric support to Dataflow

- **Path:** `DataflowVolumetricPlugin`
- **Version:** 0.1
- **Created by:** Epic Games, Inc.
- **Modules:** `DataflowVolumeCore` (Editor), `DataflowVolumeNodes` (Editor)
- **Depends on:** `Dataflow`

## Dataprep

### Dataprep Editor (`DataprepEditor`)

A tool to simplify creation and execution of data preparation pipelines from within the Unreal Editor.

- **Path:** `Enterprise\DataprepEditor`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Modules:** `DataprepEditor` (Editor), `DataprepCore` (Editor), `DataprepLibraries` (Editor), `DataprepEditorScriptingUtilities` (Editor)
- **Depends on:** `DatasmithContent`, `EditorScriptingUtilities`, `VariantManagerContent`, `Interchange`

### Dataprep Geometry Operations (`DataprepGeometryOperations`)

Experimental geometry processing operations usable in the Dataprep Editor.

- **Path:** `Experimental\Enterprise\DataprepGeometryOperations`
- **Version:** 0.1
- **Created by:** Epic Games, Inc.
- **Status:** Beta
- **Modules:** `DataprepGeometryOperations` (Editor)
- **Depends on:** `DataprepEditor`, `EditorScriptingUtilities`, `MeshModelingToolset`, `MeshModelingToolsetExp`, `GeometryProcessing`, `ProxyLODPlugin`

## Denoising

### NFORDenoise

Spatial-temporal denoising engine for the Unreal Path Tracer (mainly used with MRQ). It denoises each pixel based on the surrounding patches in space and time in all directions. The algorithm is mainly inspired by Nonlinearly Weighted First-order Regression (NFOR) for Denoising Monte Carlo Renderings.

- **Path:** `Experimental\NFORDenoise`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Status:** Enabled by default, Experimental
- **Platforms:** Win64, Linux
- **Modules:** `NFORDenoise` (RuntimeAndProgram)

### NNEDenoiser

Neural denoiser for the Unreal Path Tracer based on the Neural Network Engine (NNE).

- **Path:** `NNE\NNEDenoiser`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Status:** Enabled by default, Beta
- **Platforms:** Win64, Linux, Mac
- **Modules:** `NNEDenoiser` (Runtime), `NNEDenoiserShaders` (Runtime)
- **Depends on:** `NNERuntimeORT`

### OpenImageDenoise

Denoising engine for the Unreal Path Tracer based on Intel's OpenImageDenoise library.

- **Path:** `Experimental\OpenImageDenoise`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Modules:** `OpenImageDenoise` (ClientOnly)

### OptiXDenoise

Denoising engine for the Unreal Path Tracer based on NVIDIA's OptiX AI-Accelerated Denoiser library.

- **Path:** `Experimental\OptiXDenoise`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Status:** Experimental
- **Modules:** `OptiXDenoise` (RuntimeAndProgram)

## Developer

### File Sandbox (`FileSandbox`)

Core functionality for sandboxing files in the editor.

- **Path:** `Developer\Sandbox\FileSandbox`
- **Version:** 0.1
- **Created by:** Epic Games, Inc.
- **Status:** Beta
- **Modules:** `FileSandboxCore` (UncookedOnly), `FileSandboxUI` (Editor)

### Sandboxes (`SandboxedEditing`)

Allows editing of files in sandbox enviroments. Edited files can be persisted into your main project files.

- **Path:** `Developer\Sandbox\SandboxedEditing`
- **Version:** 0.1
- **Created by:** Epic Games, Inc.
- **Status:** Experimental
- **Modules:** `SandboxedEditing` (Editor)
- **Depends on:** `FileSandbox`, `NamingTokens`

## Device Profile Selectors

### Android Device Profile Selector (`AndroidDeviceProfileSelector`)

Android Device Profile Selector used show selection of device profiles on hardware

- **Path:** `Runtime\AndroidDeviceProfileSelector`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Status:** Enabled by default
- **Modules:** `AndroidDeviceProfileSelector` (Editor), `AndroidDeviceProfileCommandlets` (Editor), `AndroidDeviceProfileSelectorRuntime` (RuntimeNoCommandlet)

### Example Device Profile Selector (`ExampleDeviceProfileSelector`)

Example Device Profile Selector used show selection of device profiles on hardware

- **Path:** `Runtime\ExampleDeviceProfileSelector`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Status:** Enabled by default
- **Modules:** `ExampleDeviceProfileSelector` (RuntimeNoCommandlet)

### IOS Device Profile Selector (`IOSDeviceProfileSelector`)

IOS Device Profile Selector used show selection of device profiles on hardware

- **Path:** `Runtime\IOSDeviceProfileSelector`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Status:** Enabled by default
- **Modules:** `IOSPreviewDeviceProfileSelector` (Editor), `IOSDeviceProfileSelector` (RuntimeNoCommandlet)

### Linux Device Profile Selector (`LinuxDeviceProfileSelector`)

Linux Device Profile Selector

- **Path:** `Runtime\LinuxDeviceProfileSelector`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Status:** Enabled by default
- **Modules:** `LinuxDeviceProfileSelector` (RuntimeNoCommandlet)

### Windows Device Profile Selector (`WindowsDeviceProfileSelector`)

Windows Device Profile Selector used to determine the system settings for windows platforms

- **Path:** `Runtime\WindowsDeviceProfileSelector`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Status:** Enabled by default
- **Modules:** `WindowsDeviceProfileSelector` (RuntimeNoCommandlet)

## Editor

### Actor Layer Utilities (`ActorLayerUtilities`)

Utilites for interacting with actor layers from blueprints

- **Path:** `Runtime\ActorLayerUtilities`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Status:** Enabled by default
- **Modules:** `ActorLayerUtilities` (Runtime), `ActorLayerUtilitiesEditor` (Editor)

### Actor Sequence (Experimental) (`ActorSequence`)

Runtime for embedded actor sequences

- **Path:** `MovieScene\ActorSequence`
- **Version:** 0.1
- **Created by:** Epic Games, Inc.
- **Status:** Enabled by default, Beta
- **Modules:** `ActorSequence` (Runtime), `ActorSequenceEditor` (Editor)

### Asset Manager Editor (`AssetManagerEditor`)

Editor UI and utilities for managing and auditing Assets on disk

- **Path:** `Editor\AssetManagerEditor`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Status:** Enabled by default
- **Modules:** `AssetManagerEditor` (UncookedOnly)
- **Depends on:** `ContentBrowserAssetDataSource`

### Asset Referencing Restrictions (`AssetReferenceRestrictions`)

Apply project-specific restrictions to how content in different folders or plugins can be referenced

- **Path:** `Editor\AssetReferenceRestrictions`
- **Version:** 1
- **Created by:** Epic Games, Inc.
- **Modules:** `AssetReferenceRestrictions` (Editor)
- **Depends on:** `DataValidation`

### Asset Registry Export (`AssetRegistryExport`)

- **Path:** `Editor\AssetRegistryExport`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Modules:** `AssetRegistryExport` (Editor)
- **Depends on:** `SQLiteCore`

### Asset Search (`AssetSearch`)

- **Path:** `Editor\AssetSearch`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Status:** Beta
- **Modules:** `AssetSearch` (EditorNoCommandlet)
- **Depends on:** `SQLiteCore`

### Bridge

Megascans Link for Quixel Bridge.

- **Path:** `Bridge`
- **Version:** 2025.0.1
- **Created by:** Quixel
- **Status:** Enabled by default
- **Docs:** https://help.quixel.com/hc/en-us/sections/360005846137-Quixel-Bridge-for-Unreal-Engine-5
- **Modules:** `Bridge` (Editor), `MegascansPlugin` (Editor)
- **Depends on:** `EditorScriptingUtilities`, `MetaHumanSDK`

### ChaosEditor

Destruction Tools

- **Path:** `Experimental\ChaosEditor`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Status:** Enabled by default, Beta
- **Modules:** `FractureEditor` (Editor)
- **Depends on:** `PlanarCut`, `GeometryCollectionPlugin`, `MeshModelingToolsetExp`, `EditorScriptingUtilities`, `Fracture`

### ChaosUserDataPT

Custom per-particle userdata. Write-only on game thread, read-only on physics thread.

- **Path:** `Experimental\ChaosUserDataPT`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Status:** Enabled by default, Beta
- **Modules:** `ChaosUserDataPT` (Runtime)

### Curve Editor Tools (`CurveEditorTools`)

This provides a default set of editing tools for the Curve Editor.

- **Path:** `Editor\CurveEditorTools`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Status:** Enabled by default
- **Modules:** `CurveEditorTools` (Editor)
- **Depends on:** `TweeningUtils`

### Data Validation (`DataValidation`)

Editor UI and utilities for running data validation

- **Path:** `Editor\DataValidation`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Status:** Enabled by default
- **Modules:** `DataValidation` (Editor)

### Editor DataflowGraph (`Dataflow`)

Editor Dataflow Graph

- **Path:** `Dataflow`
- **Version:** 0.1
- **Created by:** Epic Games, Inc.
- **Status:** Enabled by default
- **Modules:** `DataflowEditor` (Editor), `DataflowEnginePlugin` (Runtime), `DataflowNodes` (Runtime)
- **Depends on:** `BaseCharacterFXEditor`, `ProceduralMeshComponent`, `GeometryProcessing`, `MeshModelingToolsetExp`, `ModelingToolsEditorMode`, `ChaosCaching`, `GeometryCache`, `EditorDataStorage`, `EditorDataStorageFeatures`, `MeshModelingToolset`, `SkeletalMeshModelingTools`

### Facial Animation Bulk Importer (`FacialAnimation`)

Bulk importer for facial animation curves and audio. Imports facial animation curve tables (from FBX) into sound waves.

- **Path:** `Editor\FacialAnimation`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Status:** Enabled by default, Beta
- **Modules:** `FacialAnimation` (Runtime), `FacialAnimationEditor` (Editor)

### Flow Production Tracking (`Shotgrid`)

Flow Production Tracking (formerly known as Shotgun and/or ShotGrid) integration for the Unreal Editor.

- **Path:** `Experimental\Shotgrid`
- **Version:** 0.10
- **Created by:** Epic Games, Inc.
- **Status:** Beta
- **Modules:** `Shotgrid` (Editor)
- **Depends on:** `PythonScriptPlugin`, `EditorScriptingUtilities`

### GameplayTagsEditor

GameplayTagsEditor provides blueprint nodes and editor UI to enable the use of GameplayTags for tagging assets and objects

- **Path:** `Editor\GameplayTagsEditor`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Status:** Enabled by default
- **Modules:** `GameplayTagsEditor` (UncookedOnly)

### GeometryMode

Geometry and BSP editing

- **Path:** `Editor\GeometryMode`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Status:** Enabled by default
- **Modules:** `GeometryMode` (Editor), `BspMode` (Editor), `TextureAlignMode` (Editor)

### GPU Lightmass (`GPULightmass`)

Static lighting building & previewing system using DXR

- **Path:** `Experimental\GPULightmass`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Status:** Beta
- **Modules:** `GPULightmass` (UncookedOnly), `GPULightmassEditor` (Editor)

### InstanceDataObject Fixup Tool (`InstanceDataObjectFixupTool`)

Editor tool for redirecting loose InstanceDataObject properties

- **Path:** `Experimental\InstanceDataObjectFixupTool`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Status:** Experimental
- **Modules:** `InstanceDataObjectFixupTool` (Editor)
- **Depends on:** `EditorDataStorageFeatures`

### Landscape Patch (`LandscapePatch`)

Support for adding landscape patches- components that can be attached to meshes to affect the landscape as the mesh is repositioned.

- **Path:** `Editor\LandscapePatch`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Modules:** `LandscapePatch` (Runtime), `LandscapePatchEditorOnly` (Editor)

### Level Sequence Editor (`LevelSequenceEditor`)

Content Editor for LevelSequence Assets.

- **Path:** `MovieScene\LevelSequenceEditor`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Status:** Enabled by default
- **Modules:** `LevelSequenceEditor` (Editor)
- **Depends on:** `SequencerScripting`

### Light Mixer (`LightMixer`)

Edit any properties of scene lights in a spreadsheet format!

- **Path:** `Editor\ObjectMixer\LightMixer`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Status:** Enabled by default, Beta
- **Modules:** `LightMixer` (Editor)
- **Depends on:** `ObjectMixer`

### Material Analyzer (`MaterialAnalyzer`)

Analyzer to discover possible memory savings in material shaders.

- **Path:** `Editor\MaterialAnalyzer`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Status:** Enabled by default
- **Modules:** `MaterialAnalyzer` (Editor)
- **Depends on:** `AssetManagerEditor`

### Material Asset Wizard (`MaterialAssetWizard`)

Enables new factories for Materials and Material Instances.
Requires setting Tagged Asset Browser Configuration properties under Editor Preferences -> Material Editor Settings.

- **Path:** `Editor\MaterialAssetWizard`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Status:** Enabled by default
- **Modules:** `MaterialAssetWizard` (Editor)

### Material Validation (`MaterialValidation`)

Additional validation options for materials.

- **Path:** `Editor\MaterialValidation`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Status:** Beta
- **Modules:** `MaterialValidation` (Editor)
- **Depends on:** `DataValidation`

### Media Player Editor (`MediaPlayerEditor`)

Content Editor for MediaPlayer Assets.

- **Path:** `Media\MediaPlayerEditor`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Status:** Enabled by default
- **Docs:** https://forums.unrealengine.com/showthread.php?46879-Media-Framework-Documentation-for-4-5-Preview
- **Modules:** `MediaPlayerEditor` (Editor)

### Mesh Painting (`MeshPainting`)

System for painting data onto meshes.

- **Path:** `MeshPainting`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Status:** Enabled by default
- **Modules:** `MeshPaintEditorMode` (Editor), `MeshPaintingToolset` (Editor)
- **Depends on:** `GeometryProcessing`, `InterchangeEditor`

### Mesh Resizing (`MeshResizing`)

Mesh Resizing

- **Path:** `Experimental\MeshResizing`
- **Version:** 0.1
- **Created by:** Epic Games, Inc.
- **Status:** Experimental
- **Modules:** `MeshResizingCore` (Runtime), `MeshResizingDataflowNodes` (Runtime), `MeshResizingEditorTools` (Editor)
- **Depends on:** `Dataflow`, `GeometryCollectionPlugin`, `GeometryProcessing`, `HairStrands`

### Modeling Tools Editor Mode (`ModelingToolsEditorMode`)

Modeling Tools Mode includes a suite of interactive tools for creating and editing meshes in the Editor

- **Path:** `Editor\ModelingToolsEditorMode`
- **Version:** 0.1
- **Created by:** Epic Games, Inc.
- **Status:** Beta
- **Modules:** `ModelingToolsEditorMode` (Editor)
- **Depends on:** `MeshModelingToolset`, `MeshModelingToolsetExp`, `MeshLODToolset`, `ToolPresets`, `StylusInput`

### Multi-User Editing (`MultiUserClient`)

Allow collaborative multi-users sessions in the Editor

- **Path:** `Developer\Concert\ConcertApp\MultiUserClient`
- **Version:** 0.2
- **Created by:** Epic Games, Inc.
- **Status:** Beta
- **Modules:** `MultiUserClient` (UncookedOnly), `MultiUserClientLibrary` (Runtime), `MultiUserReplicationEditor` (Editor)
- **Depends on:** `ConcertClientSharedSlate`, `ConcertReplicationScripting`, `ConcertSharedSlate`, `ConcertSyncClient`, `MultiUserTakes`

### NamingTokens

Define tokens which can be recognized during string evaluation.

- **Path:** `Developer\NamingTokens`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Status:** Experimental
- **Modules:** `NamingTokens` (Runtime), `NamingTokensUI` (Runtime), `NamingTokensUncookedOnly` (UncookedOnly), `NamingTokensEditor` (Editor)
- **Depends on:** `EngineAssetDefinitions`

### Object Mixer (`ObjectMixer`)

Edit any properties of scene objects in a spreadsheet format!

- **Path:** `Editor\ObjectMixer\ObjectMixer`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Status:** Enabled by default, Beta
- **Modules:** `ObjectMixerEditor` (Editor)
- **Depends on:** `EngineAssetDefinitions`

### Plugin Audit (`PluginAudit`)

Editor plugin for auditing plugin connectivity.

- **Path:** `Experimental\PluginAudit`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Status:** Beta
- **Modules:** `PluginAudit` (Editor)
- **Depends on:** `GameFeatures`, `AssetManagerEditor`, `PluginReferenceViewer`

### Plugin Browser (`PluginBrowser`)

User interface for managing installed plugins and creating new ones.

- **Path:** `Editor\PluginBrowser`
- **Version:** 1.0
- **Created by:** Epic Games, Inc. and Karol Szyszka
- **Status:** Enabled by default
- **Modules:** `PluginBrowser` (Editor)
- **Depends on:** `PluginUtils`

### Plugin Reference Viewer (`PluginReferenceViewer`)

Editor plugin for viewing plugin references.

- **Path:** `Experimental\PluginReferenceViewer`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Status:** Beta
- **Modules:** `PluginReferenceViewer` (Editor)
- **Depends on:** `AssetManagerEditor`, `PluginUtils`, `PluginBrowser`

### Plugin Template Tool (`PluginTemplateTool`)

Editor plugin for managing plugin template content folders.

- **Path:** `Experimental\PluginTemplateTool`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Status:** Beta
- **Modules:** `PluginTemplateTool` (Editor)
- **Depends on:** `PluginBrowser`

### Procedural Content Generation Framework (PCG) (`PCG`)

Visual scripting framework for procedurally populating worlds with content in editor and/or at run-time.

- **Path:** `PCG`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Status:** Enabled by default
- **Docs:** https://docs.unrealengine.com/latest/en-US/procedural-content-generation--framework-in-unreal-engine/
- **Modules:** `PCG` (Runtime), `PCGEditor` (Editor), `PCGCompute` (Runtime)
- **Depends on:** `EditorScriptingUtilities`, `ComputeFramework`, `GeometryProcessing`, `MeshModelingToolset`

### Procedural Content Generation Framework (PCG) External Data Interop (`PCGExternalDataInterop`)

Extra plugin for Procedural Content Generation Framework interacting with external data formats.

- **Path:** `PCGInterops\PCGExternalDataInterop`
- **Version:** 0.2
- **Created by:** Epic Games, Inc.
- **Status:** Beta
- **Docs:** https://docs.unrealengine.com/latest/en-US/procedural-content-generation--framework-in-unreal-engine/
- **Modules:** `PCGExternalDataInterop` (Runtime), `PCGExternalDataInteropEditor` (Editor)
- **Depends on:** `PCG`, `AlembicImporter`

### Procedural Content Generation Framework (PCG) FastGeo Interop (`PCGFastGeoInterop`)

Extra plugin for Procedural Content Generation Framework which enables runtime spawning of primitives using FastGeo components.

- **Path:** `Experimental\PCGInterops\PCGFastGeoInterop`
- **Version:** 0.1
- **Created by:** Epic Games, Inc.
- **Status:** Experimental
- **Docs:** https://docs.unrealengine.com/latest/en-US/procedural-content-generation--framework-in-unreal-engine/
- **Modules:** `PCGFastGeoInterop` (Runtime)
- **Depends on:** `PCG`, `FastGeoStreaming`

### Procedural Content Generation Framework (PCG) Geometry Script Interop (`PCGGeometryScriptInterop`)

Extra plugin for Procedural Content Generation Framework interacting with Geometry Scripts.

- **Path:** `PCGInterops\PCGGeometryScriptInterop`
- **Version:** 0.2
- **Created by:** Epic Games, Inc.
- **Status:** Beta
- **Docs:** https://docs.unrealengine.com/latest/en-US/procedural-content-generation--framework-in-unreal-engine/
- **Modules:** `PCGGeometryScriptInterop` (Runtime)
- **Depends on:** `PCG`, `GeometryScripting`

### Procedural Content Generation Framework (PCG) Instanced Actors Interop (`PCGInstancedActorsInterop`)

Extra plugin for Procedural Content Generation Framework interacting with Instanced Actors plugin.

- **Path:** `Experimental\PCGInterops\PCGInstancedActorsInterop`
- **Version:** 0.1
- **Created by:** Epic Games, Inc.
- **Status:** Experimental
- **Docs:** https://docs.unrealengine.com/latest/en-US/procedural-content-generation--framework-in-unreal-engine/
- **Modules:** `PCGInstancedActorsInterop` (Runtime)
- **Depends on:** `PCG`, `InstancedActors`

### Procedural Content Generation Framework (PCG) Nanite Assemblies Interop (`PCGNaniteAssembliesInterop`)

Extra plugin for Procedural Content Generation Framework interacting with Nanite Assemblies.

- **Path:** `Experimental\PCGInterops\PCGNaniteAssembliesInterop`
- **Version:** 0.1
- **Created by:** Epic Games, Inc.
- **Status:** Experimental
- **Docs:** https://docs.unrealengine.com/latest/en-US/procedural-content-generation--framework-in-unreal-engine/
- **Modules:** `PCGNaniteAssembliesInterop` (Editor)
- **Depends on:** `PCG`, `NaniteAssemblyEditorUtils`

### Procedural Content Generation Framework (PCG) Niagara Interop (`PCGNiagaraInterop`)

Extra plugin for Procedural Content Generation Framework interacting with the Niagara system.

- **Path:** `Experimental\PCGInterops\PCGNiagaraInterop`
- **Version:** 0.1
- **Created by:** Epic Games, Inc.
- **Status:** Experimental
- **Docs:** https://docs.unrealengine.com/latest/en-US/procedural-content-generation--framework-in-unreal-engine/
- **Modules:** `PCGNiagaraInterop` (Runtime)
- **Depends on:** `PCG`, `Niagara`

### Procedural Content Generation Framework (PCG) Python Interop (`PCGPythonInterop`)

Extra plugin for Procedural Content Generation Framework interacting with the Editor Python Interpreter.

- **Path:** `PCGInterops\PCGPythonInterop`
- **Version:** 0.1
- **Created by:** Epic Games, Inc.
- **Status:** Beta
- **Docs:** https://docs.unrealengine.com/latest/en-US/procedural-content-generation--framework-in-unreal-engine/
- **Modules:** `PCGPythonInteropEditor` (Editor)
- **Depends on:** `PCG`, `PythonScriptPlugin`

### Procedural Content Generation Framework (PCG) Water Interop (`PCGWaterInterop`)

Extra plugin for Procedural Content Generation Framework interacting with the Water system.

- **Path:** `Experimental\PCGInterops\PCGWaterInterop`
- **Version:** 0.1
- **Created by:** Epic Games, Inc.
- **Status:** Experimental
- **Docs:** https://docs.unrealengine.com/latest/en-US/procedural-content-generation--framework-in-unreal-engine/
- **Modules:** `PCGWaterInterop` (Runtime)
- **Depends on:** `PCG`, `Water`

### Proxy LOD Plugin (Experimental) (`ProxyLODPlugin`)

A plugin to generate Proxy LOD systems.

- **Path:** `Editor\ProxyLODPlugin`
- **Version:** 0.1
- **Created by:** Epic Games, Inc.
- **Status:** Beta
- **Modules:** `ProxyLODMeshReduction` (Editor)

### Recovery Hub (`DisasterRecoveryClient`)

Track changes in the Editor to allow recovery in the event of a crash

- **Path:** `Developer\Concert\ConcertApp\DisasterRecoveryClient`
- **Version:** 0.2
- **Created by:** Epic Games, Inc.
- **Status:** Beta
- **Modules:** `DisasterRecoveryClient` (EditorNoCommandlet)
- **Depends on:** `ConcertSyncClient`, `ConcertSharedSlate`

### Replay Tracks (Experimental) (`ReplayTracks`)

Sequence tracks for playing recorded gameplay

- **Path:** `MovieScene\ReplayTracks`
- **Version:** 0.1
- **Created by:** Epic Games, Inc.
- **Status:** Beta
- **Modules:** `ReplayTracks` (Runtime), `ReplayTracksEditor` (Editor)

### Sample Tools Editor Mode (`SampleToolsEditorMode`)

Sample Tools Mode includes a set of sample Tools demonstrating capabilities of the Interactive Tools Framework

- **Path:** `Editor\SampleToolsEditorMode`
- **Version:** 0.1
- **Created by:** Epic Games, Inc.
- **Status:** Beta
- **Modules:** `SampleToolsEditorMode` (Editor)

### Scriptable Tools Editor Mode (`ScriptableToolsEditorMode`)

Editor Mode for Scriptable Tools

- **Path:** `Editor\ScriptableToolsEditorMode`
- **Version:** 0.1
- **Created by:** Epic Games, Inc.
- **Status:** Beta
- **Modules:** `ScriptableToolsEditorMode` (Editor)
- **Depends on:** `ScriptableToolsFramework`, `MeshModelingToolset`

### Scriptable Tools Framework (`ScriptableToolsFramework`)

Blueprint-Scriptable extension to the Interactive Tools Framework

- **Path:** `Runtime\ScriptableToolsFramework`
- **Version:** 0.1
- **Created by:** Epic Games, Inc.
- **Status:** Beta
- **Modules:** `ScriptableToolsFramework` (Runtime), `EditorScriptableToolsFramework` (Editor)
- **Depends on:** `MeshModelingToolset`, `MeshModelingToolsetExp`

### Sequence Validator (`SequenceValidator`)

A tool that provides validation rules for detecting common errors in sequences

- **Path:** `MovieScene\SequenceValidator`
- **Version:** 0.1
- **Created by:** Epic Games, Inc.
- **Status:** Enabled by default, Experimental
- **Modules:** `SequenceValidator` (Editor)
- **Depends on:** `LevelSequenceEditor`

### Sequencer Anim Tools (`SequencerAnimTools`)

Animation Tools For Sequencer and Control Rig

- **Path:** `Editor\SequencerAnimTools`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Status:** Enabled by default
- **Modules:** `SequencerAnimTools` (Editor)
- **Depends on:** `ControlRig`, `LevelSequenceEditor`, `SequencerScripting`

### Shader Toolkit (`ShaderToolkit`)

A suite of tools to analyze your projects build and shaders to help reduce shader and material permutations.

- **Path:** `Developer\ShaderToolkit`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Status:** Experimental
- **Modules:** `ShaderAuditCore` (EditorAndProgram), `ShaderAudit` (Editor)
- **Depends on:** `MaterialValidation`

### Skeletal Mesh Simplifier (Early Access) (`SkeletalReduction`)

A plugin to generate LOD for deforming meshes.

- **Path:** `Experimental\SkeletalReduction`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Status:** Enabled by default
- **Modules:** `SkeletalMeshReduction` (Editor)

### Static Mesh Editor Modeling Mode (`StaticMeshEditorModeling`)

Enable a Modeling Tools Tab in the Static Mesh Editor

- **Path:** `Editor\StaticMeshEditorModeling`
- **Version:** 0.1
- **Created by:** Epic Games, Inc.
- **Status:** Beta
- **Modules:** `StaticMeshEditorModeling` (Editor)
- **Depends on:** `MeshLODToolset`, `ModelingToolsEditorMode`

### Submit Tool Editor Override (`SubmitToolEditor`)

Sets up Submit Tool to be launched by the editor

- **Path:** `Experimental\SubmitToolEditor`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Status:** Experimental
- **Modules:** `SubmitToolEditor` (Editor)
- **Depends on:** `DataValidation`

### TEDS: Editor Data Storage (`EditorDataStorage`)

A central extendable data storage for editors and their corresponding data with support for viewing and editing through a collection of widgets.

- **Path:** `Experimental\EditorDataStorage`
- **Version:** 0.1
- **Created by:** Epic Games, Inc.
- **Status:** Enabled by default, Experimental
- **Modules:** `TedsCore` (UncookedOnly), `TedsUI` (Editor)

### TEDS: Editor Data Storage Features (`EditorDataStorageFeatures`)

Experimental UI Features for the Editor, built on TEDS: Editor Data Storage.

- **Path:** `Experimental\EditorDataStorageFeatures`
- **Version:** 0.1
- **Created by:** Epic Games, Inc.
- **Status:** Experimental
- **Modules:** `TedsActorCompatibility` (Editor), `TedsAlerts` (Editor), `TedsAssetData` (Editor), `TedsContentBrowser` (Editor), `TedsDebugger` (Editor), `TedsOutliner` (Editor), `TedsPropertyEditor` (Editor), `TedsQueryStack` (Editor), `TedsRevisionControl` (Editor), `TedsSettings` (Editor), `TedsTableViewer` (Editor), `TedsEverythingPicker` (Editor), `TedsTypeInfo` (Editor), `TedsTypedElementBridge` (Editor), `TedsEditorCompatibility` (Editor), `TedsOperations` (Editor), `UnifiedFavorites` (Editor)

### Template Sequence (`TemplateSequence`)

Runtime for template sequences

- **Path:** `MovieScene\TemplateSequence`
- **Version:** 0.1
- **Created by:** Epic Games, Inc.
- **Status:** Beta
- **Modules:** `TemplateSequence` (Runtime), `TemplateSequenceEditor` (Editor)
- **Depends on:** `LevelSequenceEditor`

### TextureGraph

Texture creation tool using graphs.

- **Path:** `TextureGraph`
- **Version:** 1.0 Beta
- **Created by:** Epic Games, Inc.
- **Modules:** `TextureGraphEngine` (Runtime), `TextureGraphInsight` (Editor), `TextureGraphInsightEditor` (Editor), `TextureGraph` (Runtime), `TextureGraphEditor` (Editor)
- **Depends on:** `ProceduralMeshComponent`, `Synthesis`, `Mutable`, `RenderDocPlugin`, `ImageWidgets`

### Tool Palette for the Widget Editor (`WidgetEditorToolPalette`)

A set of tools to enhance UMG creation UX

- **Path:** `Experimental\WidgetEditorToolPalette`
- **Version:** 0.1
- **Created by:** Epic Games, Inc.
- **Status:** Beta
- **Modules:** `WidgetEditorToolPalette` (Editor)

### Tool Presets (`ToolPresets`)

Adds support for saving and loading tool settings as presets.

- **Path:** `Experimental\ToolPresets`
- **Version:** 0.1
- **Created by:** Epic Games Inc
- **Status:** Enabled by default, Experimental
- **Modules:** `ToolPresetAsset` (Editor), `ToolPresetEditor` (Editor)

### UserToolBoxBasicCommand

Basic set of command to populate a custom editor tab

- **Path:** `Experimental\UserToolBoxBasicCommand`
- **Version:** 0.10
- **Created by:** Epic Games, Inc.
- **Status:** Experimental
- **Modules:** `UserToolBoxBasicCommand` (Editor)
- **Depends on:** `UserToolBoxCore`, `EditorScriptingUtilities`, `DatasmithContent`, `GeometryScripting`

### UserToolBoxCore

Core functionnality to create custom editor tab

- **Path:** `Experimental\UserToolBoxCore`
- **Version:** 0.10
- **Created by:** Epic Games, Inc.
- **Status:** Experimental
- **Modules:** `UserToolBoxCore` (Editor)
- **Depends on:** `SlateScripting`

### Variant Manager (`VariantManager`)

Manages scene actor variants

- **Path:** `Enterprise\VariantManager`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Status:** Beta
- **Docs:** https://docs.unrealengine.com/en-US/WorkingWithContent/Importing/Datasmith/
- **Modules:** `VariantManager` (Editor)
- **Depends on:** `VariantManagerContent`

### Variant Manager Content (`VariantManagerContent`)

Data classes and assets for the Variant Manager plugin

- **Path:** `Enterprise\VariantManagerContent`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Status:** Enabled by default, Beta
- **Docs:** https://docs.unrealengine.com/en-US/WorkingWithContent/Importing/Datasmith/
- **Modules:** `VariantManagerContent` (Runtime), `VariantManagerContentEditor` (Editor)

### Voxel Plugin Installer (`VoxelPluginInstaller`)

Install Voxel Plugin

- **Path:** `Marketplace\VoxelPlucfe420af57efV8`
- **Version:** 0ea55d4b2
- **Created by:** Voxel Plugin
- **Docs:** https://docs.voxelplugin.com
- **Modules:** `VoxelPluginInstaller` (Editor)

### Workspace

Editor framework allowing multiple assets to be edited in a unified workspace UI

- **Path:** `Experimental\Workspace`
- **Version:** 0.1
- **Created by:** Epic Games, Inc.
- **Status:** Experimental
- **Modules:** `WorkspaceEditor` (Editor)

### World Partition HLOD Utilities (`WorldPartitionHLODUtilities`)

Editor utility classes & HLOD layer asset types

- **Path:** `Editor\WorldPartitionHLODUtilities`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Status:** Enabled by default
- **Modules:** `WorldPartitionHLODUtilities` (Editor)

## Encoders

### HardwareEncoders

Adds support of hardware encoders to AVEncoder

- **Path:** `Media\HardwareEncoders`
- **Version:** 0.2
- **Created by:** Epic Games, Inc.
- **Status:** Beta
- **Modules:** `EncoderAMF` (Runtime), `EncoderNVENC` (Runtime)

## Engine

### MemoryUsageQueries

Memory Usage Queries, original contribution from The Coalition (Microsoft) https://thecoalitionstudio.com

- **Path:** `MemoryUsageQueries`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Modules:** `MemoryUsageQueries` (Runtime)

## Examples

### Blank Example Plugin (`BlankPlugin`)

An example of a minimal plugin.  This can be used as a starting point when creating your own plugin.

- **Path:** `Developer\BlankPlugin`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Modules:** `BlankPlugin` (Runtime)

### Script Plugin (`ScriptPlugin`)

An example of a script plugin. This can be used as a starting point when creating your own plugin.

- **Path:** `ScriptPlugin`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Modules:** `ScriptPlugin` (Runtime), `ScriptEditorPlugin` (Editor)

### UObject Example Plugin (`UObjectPlugin`)

An example of a plugin which declares its own UObject type.  This can be used as a starting point when creating your own plugin.

- **Path:** `Developer\UObjectPlugin`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Status:** Enabled by default
- **Modules:** `UObjectPlugin` (Runtime)

## Experimental

### Actor Palette (`ActorPalette`)

Allows creation of Actor Palettes based on existing levels to quickly select actors and drag them into the level editor

- **Path:** `Experimental\ActorPalette`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Status:** Beta
- **Modules:** `ActorPalette` (Editor)

### Animator Gizmos (`GizmoFramework`)

Toggle use of the new TRS Gizmos

- **Path:** `Experimental\GizmoFramework`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Status:** Experimental
- **Modules:** `GizmoSettings` (Editor)

### Apple Image Utils (`AppleImageUtils`)

Utilities that operate on CIImage, CVPixelBuffer, IOSurface, etc.

- **Path:** `Runtime\AppleImageUtils`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Status:** Enabled by default
- **Modules:** `AppleImageUtils` (Runtime), `AppleImageUtilsBlueprintSupport` (UncookedOnly)

### BackChannel

BackChannel is an experimental plugin that allows external tools and apps to query for and push data into a running Unreal session.

- **Path:** `Experimental\BackChannel`
- **Version:** 1
- **Created by:** Epic Games, Inc.
- **Status:** Enabled by default
- **Modules:** `BackChannel` (RuntimeNoCommandlet)

### Batch Renamer (`AdvancedRenamer`)

Rename multiple selected actors or assets, and standardize their prefixes and suffixes.

- **Path:** `Experimental\AdvancedRenamer`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Status:** Enabled by default, Experimental
- **Modules:** `AdvancedRenamer` (Editor)

### Blueprint Snap Nodes Prototype (`BlueprintSnapNodes`)

Prototype of an alternative way to lay out Blueprint nodes in a more compact manner

- **Path:** `Experimental\BlueprintSnapNodes`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Status:** Experimental
- **Modules:** `BlueprintSnapNodes` (UncookedOnly)

### Floating Properties (`FloatingProperties`)

Show floating properties from the details panel directly on the active viewport.

- **Path:** `Experimental\FloatingProperties`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Status:** Experimental
- **Modules:** `FloatingProperties` (Editor)

### Material Designer Media Stream Bridge (`DynamicMaterialMediaStreamBridge`)

Integrates the Media Stream plugin with the Material Designer.

- **Path:** `Experimental\DynamicMaterialMediaStreamBridge`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Status:** Experimental
- **Modules:** `DynamicMaterialMediaStreamBridge` (Runtime), `DynamicMaterialMediaStreamBridgeEditor` (Editor)
- **Depends on:** `DynamicMaterial`, `MediaStream`

### MCP Client Toolset (`MCPClientToolset`)

An adapter that allows toolset registry customers (like the EDA) to connect to local/private MCP servers.

- **Path:** `Experimental\Toolsets\MCPClientToolset`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Status:** Beta, Experimental
- **Modules:** `MCPClientToolset` (Editor)
- **Depends on:** `ToolsetRegistry`

### Media Stream (`MediaStream`)

Content/type agnostic chainable media proxy with media player integration.

- **Path:** `Experimental\MediaStream`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Status:** Experimental
- **Modules:** `MediaStream` (Runtime), `MediaStreamEditor` (Editor)
- **Depends on:** `LevelSequenceEditor`, `MediaCompositing`, `MediaPlayerEditor`

### Motion Design For nDisplay (`AvalancheDisplayCluster`)

Motion Design Synchronization extensions for nDisplay clustering

- **Path:** `Experimental\AvalancheDisplayCluster`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Status:** Experimental
- **Platforms:** Win64, Linux
- **Modules:** `AvalancheDisplayCluster` (Runtime)
- **Depends on:** `Avalanche`, `nDisplay`

### Motion Design Scene State (`SceneState`)

- **Path:** `VirtualProduction\SceneState`
- **Version:** 1.0
- **Status:** Beta
- **Modules:** `SceneState` (Runtime), `SceneStateBinding` (Runtime), `SceneStateEvent` (Runtime), `SceneStateTasks` (Runtime), `SceneStateGameplay` (Runtime), `SceneStateBlueprint` (UncookedOnly), `SceneStateEventGraph` (UncookedOnly), `SceneStateMachineGraph` (UncookedOnly), `SceneStateTransitionGraph` (UncookedOnly), `SceneStateBlueprintEditor` (Editor), `SceneStateEditor` (Editor), `SceneStateEventEditor` (Editor), `SceneStateMachineEditor` (Editor), `SceneStateGameplayEditor` (Editor)
- **Depends on:** `PropertyBindingUtils`

### Network Service Discovery (`NetworkServiceDiscovery`)

Cross-platform mDNS/DNS-SD service discovery using native platform APIs (NSNetServiceBrowser on Apple, NsdManager on Android, native DNS-SD via dnsapi on Windows)

- **Path:** `Experimental\NetworkServiceDiscovery`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Status:** Beta
- **Modules:** `NetworkServiceDiscovery` (Runtime)

### Neural Rendering (`NeuralRendering`)

Enable neural rendering features including: neural post processing

- **Path:** `Experimental\NeuralRendering`
- **Version:** 0.1
- **Created by:** Epic Games, Inc.
- **Status:** Experimental
- **Platforms:** Win64, Linux, Mac
- **Modules:** `NeuralPostProcessing` (RuntimeAndProgram)
- **Depends on:** `NNERuntimeORT`

### NNERuntimeBasicCpu

Performant, cross-platform, CPU runtime for the NNE plugin that supports basic models.

- **Path:** `Experimental\NNERuntimeBasicCpu`
- **Version:** 0.1
- **Created by:** Epic Games, Inc.
- **Status:** Experimental
- **Modules:** `NNERuntimeBasicCpu` (RuntimeAndProgram)

### PCGToolset

A collection of tools allowing the assistant to create and modify PCG graphs

- **Path:** `Experimental\Toolsets\PCGToolset`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Status:** Experimental
- **Modules:** `PCGToolset` (Editor)
- **Depends on:** `PCG`, `ToolsetRegistry`

### PlainProps

New Serialization Stack Prototype

- **Path:** `Experimental\PlainProps`
- **Created by:** Epic Games, Inc.
- **Status:** Experimental
- **Platforms:** Win64
- **Modules:** `PlainProps` (Runtime)

### PlainPropsEngine

New Serialization Stack Prototype - Engine Bindings

- **Path:** `Experimental\PlainPropsEngine`
- **Created by:** Epic Games, Inc.
- **Status:** Experimental
- **Platforms:** Win64
- **Modules:** `PlainPropsEngine` (Runtime)
- **Depends on:** `PlainProps`, `PlainPropsUObject`, `GameplayAbilities`, `Niagara`

### PlainPropsUObject

New Serialization Stack Prototype - CoreUObject Bindings

- **Path:** `Experimental\PlainPropsUObject`
- **Created by:** Epic Games, Inc.
- **Status:** Experimental
- **Platforms:** Win64
- **Modules:** `PlainPropsUObject` (Runtime)
- **Depends on:** `PlainProps`

### Remote Control Components (`RemoteControlComponents`)

- **Path:** `Experimental\RemoteControlComponents`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Status:** Experimental
- **Modules:** `RemoteControlComponents` (Runtime), `RemoteControlComponentsEditor` (Editor)
- **Depends on:** `RemoteControl`

### RemoteSession

A plugin for Unreal that allows one instance to act as a thin-client (rendering and input) to a second instance

- **Path:** `Experimental\RemoteSession`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Modules:** `RemoteSession` (Runtime), `RemoteSessionEditor` (Editor)
- **Depends on:** `BackChannel`, `AppleImageUtils`, `MediaIOFramework`, `XRBase`, `PixelStreaming2`

### Render Grid (`RenderGrid`)

Advanced pipeline for use in creating rendered cinematics.

- **Path:** `Experimental\RenderGrid`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Status:** Experimental
- **Modules:** `RenderGrid` (Editor), `RenderGridDeveloper` (Editor), `RenderGridEditor` (Editor)
- **Depends on:** `RemoteControl`, `LevelSequenceEditor`, `MovieRenderPipeline`

### Serialization Utils (`SerializationUtils`)

Utilities for serialization (xml, json, etc) with extended functionality.

- **Path:** `Experimental\SerializationUtils`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Status:** Experimental
- **Modules:** `JsonSerialization` (Runtime), `XmlSerialization` (Runtime)

### SVG Importer (`SVGImporter`)

Importing and handling SVG files

- **Path:** `VirtualProduction\SVGImporter`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Status:** Beta
- **Modules:** `SVGImporter` (Runtime), `SVGImporterEditor` (Editor)
- **Depends on:** `GeometryScripting`, `GeometryMask`

### Wave Function Collapse (Experimental) (`WaveFunctionCollapse`)

Wave Function Collapse tools for tile-based model synthesis

- **Path:** `Experimental\WaveFunctionCollapse`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Status:** Experimental
- **Modules:** `WaveFunctionCollapse` (Editor)

### Web Socket Messaging (`WebSocketMessaging`)

Adds a WebSocket based transport layer to the messaging sub-system for sending and receiving messages between networked computers and devices.

- **Path:** `Experimental\WebSocketMessaging`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Status:** Experimental
- **Modules:** `WebSocketMessaging` (Runtime)
- **Depends on:** `DiscoveryBeaconReceiver`, `WebSocketNetworking`

## Exporters

### glTF Exporter (`GLTFExporter`)

An exporter for Khronos glTF 2.0.

- **Path:** `Enterprise\GLTFExporter`
- **Version:** 1.3.1
- **Created by:** Epic Games, Inc.
- **Status:** Enabled by default
- **Modules:** `GLTFExporter` (Runtime)
- **Depends on:** `VariantManagerContent`, `Interchange`, `InterchangeAssets`

## Framework

### AsyncMessageSystem

Async Message System

- **Path:** `Experimental\AsyncMessageSystem`
- **Version:** 0.1
- **Created by:** Epic Games, Inc.
- **Status:** Experimental
- **Modules:** `AsyncMessageSystem` (Runtime)

### AsyncMessageSystemTests

Async Message System Tests

- **Path:** `Experimental\AsyncMessageSystemTests`
- **Version:** 0.1
- **Created by:** Epic Games, Inc.
- **Status:** Experimental
- **Modules:** `AsyncMessageSystemTests` (Runtime)
- **Depends on:** `AsyncMessageSystem`, `RuntimeTests`

## FX

### Cascade Editor (`Cascade`)

Editor for (legacy) Cascade effect systems. Cascade assets can still run in a game with this plugin disabled.

- **Path:** `FX\Cascade`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Status:** Enabled by default
- **Modules:** `Cascade` (Editor)

### Cascade To Niagara Converter (`CascadeToNiagaraConverter`)

Add support for scriptable conversion of Cascade Systems to Niagara Systems.

- **Path:** `FX\CascadeToNiagaraConverter`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Status:** Beta
- **Modules:** `CascadeToNiagaraConverter` (Editor)
- **Depends on:** `Niagara`, `PythonScriptPlugin`, `EditorScriptingUtilities`

### Niagara

Niagara effect systems.

- **Path:** `FX\Niagara`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Status:** Enabled by default
- **Modules:** `NiagaraCore` (Runtime), `Niagara` (Runtime), `NiagaraAnimNotifies` (Runtime), `NiagaraShader` (Runtime), `NiagaraVertexFactories` (Runtime), `NiagaraBlueprintNodes` (UncookedOnly), `NiagaraEditor` (Editor), `NiagaraEditorWidgets` (Editor)
- **Depends on:** `PythonScriptPlugin`

### Niagara MRQ Support (`NiagaraMRQ`)

Contains a data interface that can be used to read Movie Render Queue information in Niagara simulations.

- **Path:** `FX\NiagaraMRQ`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Status:** Beta
- **Modules:** `NiagaraMRQ` (Runtime)
- **Depends on:** `MovieRenderPipeline`, `Niagara`

### Niagara Nanite (`NiagaraNanite`)

Adds a new renderer for rendering Nanite geometry.

- **Path:** `FX\NiagaraNanite`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Status:** Experimental
- **Modules:** `NiagaraNaniteEditor` (Editor), `NiagaraNanite` (Runtime), `NiagaraNaniteShader` (Runtime)
- **Depends on:** `Niagara`

### Niagara Toolsets (`NiagaraToolsets`)

A collection of tool calls allowing an AI assistant the ability to interact with Niagara.

- **Path:** `Experimental\Toolsets\NiagaraToolsets`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Status:** Experimental
- **Modules:** `NiagaraToolsets` (Editor)
- **Depends on:** `Niagara`, `ToolsetRegistry`

### Niagara UI Renderer (`NiagaraUIRenderer`)

Renders Niagara CPU particle systems inside Slate/UMG widgets using a dedicated UI sprite renderer.

- **Path:** `FX\NiagaraUIRenderer`
- **Version:** 1.0
- **Created by:** Epic Games
- **Status:** Experimental
- **Modules:** `NiagaraUIRenderer` (Runtime), `NiagaraUIRendererEditor` (Editor)
- **Depends on:** `Niagara`

### NiagaraFluids

Fluid simulation toolkit for Niagara

- **Path:** `FX\NiagaraFluids`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Status:** Beta
- **Modules:** `NiagaraFluids` (Runtime)
- **Depends on:** `Niagara`

### NiagaraPreviewContent

Contains movie files used in Niagara

- **Path:** `FX\NiagaraPreviewContent`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Status:** Enabled by default
- **Modules:** `NiagaraPreviewContent` (Editor)

### NiagaraSimCaching

Adds support for recording and playing back Niagara simulations in sequencer via take recorder

- **Path:** `FX\NiagaraSimCaching`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Status:** Enabled by default
- **Docs:** https://dev.epicgames.com/community/learning/tutorials/Rk9v/unreal-engine-niagara-simulation-caching-in-sequencer
- **Modules:** `NiagaraSimCaching` (Runtime), `NiagaraSimCachingEditor` (Editor)
- **Depends on:** `Takes`, `Niagara`

## Gameplay

### AI Behaviors (`GameplayBehaviors`)

Encapsulated fire-and-forget behaviors for AI agents

- **Path:** `Experimental\GameplayBehaviors`
- **Version:** 0.1
- **Created by:** Epic Games, Inc.
- **Status:** Beta
- **Modules:** `GameplayBehaviorsModule` (Runtime), `GameplayBehaviorsModule` (UncookedOnly), `GameplayBehaviorsEditorModule` (Editor)
- **Depends on:** `GameplayAbilities`

### ArchVis Character (`ArchVisCharacter`)

A controllable character tuned for architectural applications

- **Path:** `Runtime\ArchVisCharacter`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Status:** Enabled by default
- **Modules:** `ArchVisCharacter` (Runtime)

### CharacterAI

Adds code and assets related to implementing AI in a character-based project.

- **Path:** `Experimental\CharacterAI`
- **Version:** 0.1
- **Created by:** Epic Games, Inc.
- **Status:** Enabled by default, Beta
- **Modules:** `CharacterAI` (Runtime)

### Common Conversation (`CommonConversation`)

An *experimental* plugin for authoring graph-based conversation trees

- **Path:** `Experimental\CommonConversation`
- **Version:** 0.1
- **Created by:** Epic Games, Inc.
- **Status:** Experimental
- **Modules:** `CommonConversationRuntime` (Runtime), `CommonConversationGraph` (UncookedOnly), `CommonConversationEditor` (Editor)
- **Depends on:** `GameFeatures`

### Data Registry (`DataRegistry`)

Adds Data Registry system that can be used as a generic interface for acquiring structure data from multiple sources at runtime

- **Path:** `Runtime\DataRegistry`
- **Version:** 0.1
- **Created by:** Epic Games, Inc.
- **Status:** Beta
- **Modules:** `DataRegistry` (Runtime), `DataRegistryEditor` (UncookedOnly)
- **Depends on:** `GameplayTagsEditor`

### Draw Debug Library (`DrawDebugLibrary`)

A library of common debug drawing functions.

- **Path:** `Experimental\DrawDebugLibrary`
- **Version:** 0.1
- **Created by:** Epic Games, Inc.
- **Status:** Experimental
- **Modules:** `DrawDebugLibrary` (Runtime)
- **Depends on:** `RigVM`

### Game Features (`GameFeatures`)

Support for modular Game Feature Plugins

- **Path:** `Runtime\GameFeatures`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Status:** Beta
- **Modules:** `GameFeatures` (Runtime), `GameFeaturesEditor` (Editor)
- **Depends on:** `ModularGameplay`, `DataRegistry`, `AssetReferenceRestrictions`, `PluginUtils`, `DataValidation`

### Gameplay Abilities (`GameplayAbilities`)

Adds GameplayEffect and GameplayAbility classes to handle complicated gameplay interactions.

- **Path:** `Runtime\GameplayAbilities`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Modules:** `GameplayAbilities` (Runtime), `GameplayAbilitiesEditor` (UncookedOnly)
- **Depends on:** `EngineAssetDefinitions`, `GameplayTagsEditor`, `Niagara`, `DataRegistry`

### Gameplay Abilities Game Feature Actions (`AbilitySystemGameFeatureActions`)

Game feature actions to support modular use of the gameplay abilities system

- **Path:** `Experimental\AbilitySystemGameFeatureActions`
- **Version:** 0.1
- **Created by:** Epic Games, Inc.
- **Status:** Beta
- **Modules:** `AbilitySystemGameFeatureActions` (Runtime)
- **Depends on:** `GameFeatures`, `GameplayAbilities`

### Gameplay Graph (`GameplayGraph`)

A graph representation model and common graph alogrithms that can be used for gameplay.

- **Path:** `Experimental\GameplayGraph`
- **Version:** 0.1
- **Created by:** Epic Games, Inc.
- **Status:** Experimental
- **Modules:** `GameplayGraph` (Runtime)

### GameplayInteractions

Player and NPC interactions

- **Path:** `Runtime\GameplayInteractions`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Status:** Experimental
- **Modules:** `GameplayInteractionsModule` (Runtime)
- **Depends on:** `StateTree`, `SmartObjects`, `ContextualAnimation`, `NavCorridor`, `GameplayStateTree`

### GameplayStateTree

StateTree for AI/Gameplay Behaviors

- **Path:** `Runtime\GameplayStateTree`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Modules:** `GameplayStateTreeModule` (Runtime)
- **Depends on:** `StateTree`

### InstancedActors

- **Path:** `Runtime\InstancedActors`
- **Version:** 0.1
- **Created by:** Epic Games, Inc.
- **Status:** Experimental
- **Modules:** `InstancedActors` (Runtime), `InstancedActorsTestSuite` (UncookedOnly), `InstancedActorsEditor` (Editor)
- **Depends on:** `MassGameplay`, `DataRegistry`, `GameFeatures`

### InteractionInterface

Interaction Interface

- **Path:** `Experimental\InteractionInterface`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Status:** Experimental
- **Modules:** `InteractableInterface` (Runtime)
- **Depends on:** `SmartObjects`, `GameplayAbilities`

### MassGameplay

Implementation of large-scale agent simulation based on MassEntity

- **Path:** `Runtime\MassGameplay`
- **Version:** 0.4
- **Created by:** Epic Games, Inc.
- **Status:** Experimental
- **Modules:** `MassCommon` (Runtime), `MassActors` (Runtime), `MassEQS` (Runtime), `MassSpawner` (Runtime), `MassSmartObjects` (Runtime), `MassSimulation` (Runtime), `MassLOD` (Runtime), `MassMovement` (Runtime), `MassCharacterTrajectory` (Runtime), `MassReplication` (Runtime), `MassRepresentation` (Runtime), `MassGameplayDebug` (Runtime), `MassGameplayEditor` (Editor), `MassMovementEditor` (Editor), `MassGameplayExternalTraits` (Runtime), `MassGameplayTestSuite` (UncookedOnly)
- **Depends on:** `ZoneGraph`, `PoseSearch`, `ZoneGraphAnnotations`, `SmartObjects`, `StateTree`, `DataValidation`

### Modular Gameplay (`ModularGameplay`)

Base classes and subsystems to support modular use of the gameplay framework

- **Path:** `Runtime\ModularGameplay`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Status:** Beta
- **Modules:** `ModularGameplay` (Runtime)

### Mover

Mover is an Unreal Engine plugin to support movement of actors with rollback networking.
Please refer to the README document for information about getting started, an overview of concepts, and known issues.

- **Path:** `Experimental\Mover`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Status:** Experimental
- **Modules:** `Mover` (Runtime), `MoverCVDData` (Runtime), `MoverEditor` (UncookedOnly), `MoverCVDEditor` (UncookedOnly)
- **Depends on:** `NetworkPrediction`, `MotionWarping`, `PoseSearch`, `Water`, `ChaosVD`

### Mover Examples (`MoverExamples`)

Non-essential classes and content for the Mover plugin. Includes sample code, test maps, etc to help developers start using the system. Not intended to be used directly in a shipping product. 
Please refer to the Mover plugin's README document for information about getting started, an overview of concepts, and known issues.

- **Path:** `Experimental\MoverExamples`
- **Version:** 0.1
- **Created by:** Epic Games, Inc.
- **Status:** Experimental
- **Modules:** `MoverExamples` (Runtime)
- **Depends on:** `Mover`, `ChaosMover`, `EnhancedInput`, `CableComponent`

### Mover UAF (`MoverAnimNext`)

This plugin adds UAF support for the Mover plugin.

- **Path:** `Experimental\MoverAnimNext`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Status:** Experimental
- **Modules:** `MoverAnimNext` (Runtime)
- **Depends on:** `Mover`, `UAF`

### MoverTests

Series of test content for the Mover system.

- **Path:** `Experimental\MoverTests`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Status:** Experimental
- **Modules:** `MoverTests` (Runtime)
- **Depends on:** `Mover`, `MoverExamples`, `RuntimeTests`

### NavCorridor

Experimental Navigation Corridor

- **Path:** `Runtime\NavCorridor`
- **Version:** 0.1
- **Created by:** Epic Games, Inc.
- **Status:** Experimental
- **Modules:** `NavCorridor` (Runtime)

### Network Prediction (`NetworkPrediction`)

Generalized framework for writing network prediction friendly gameplay systems

- **Path:** `Runtime\NetworkPrediction`
- **Version:** 0.1
- **Created by:** Epic Games, Inc.
- **Status:** Beta
- **Modules:** `NetworkPrediction` (Runtime)

### Network Prediction Extras (`NetworkPredictionExtras`)

Non essential classes for Network Prediction. Samples, test maps, etc intended to help developers start using the system. Not intended to be used directly in a shipping product.

- **Path:** `Runtime\NetworkPredictionExtras`
- **Version:** 0.1
- **Created by:** Epic Games, Inc.
- **Status:** Beta
- **Modules:** `NetworkPredictionExtras` (Runtime), `NetworkPredictionExtrasLatentLoad` (Runtime)
- **Depends on:** `NetworkPrediction`

### PropertyBindingUtils

Utility code for implementing property bindings

- **Path:** `Runtime\PropertyBindingUtils`
- **Version:** 0.1
- **Created by:** Epic Games, Inc.
- **Status:** Beta
- **Modules:** `PropertyBindingUtils` (Runtime), `PropertyBindingUtilsEditor` (Editor), `PropertyBindingUtilsTestSuite` (UncookedOnly)

### SmartObjects

Support for ambient life populating the game world

- **Path:** `Runtime\SmartObjects`
- **Version:** 0.1
- **Created by:** Epic Games, Inc.
- **Modules:** `SmartObjectsModule` (Runtime), `SmartObjectsTestSuite` (UncookedOnly), `SmartObjectsEditorModule` (Editor)
- **Depends on:** `GameplayAbilities`, `TargetingSystem`, `WorldConditions`, `PropertyAccessEditor`, `PropertyBindingUtils`

### StateTree

General purpose hierarchical state machine

- **Path:** `Runtime\StateTree`
- **Version:** 0.1
- **Created by:** Epic Games, Inc.
- **Modules:** `StateTreeModule` (Runtime), `StateTreeTestSuite` (UncookedOnly), `StateTreeDeveloper` (DeveloperTool), `StateTreeEditorModule` (UncookedOnly)
- **Depends on:** `GameplayInsights`, `PropertyAccessEditor`, `PropertyBindingUtils`

### Struct Utils (`StructUtils`)

Experimental Struct Utilities supplying InstancedStruct type

- **Path:** `Experimental\StructUtils`
- **Version:** 0.1
- **Created by:** Epic Games, Inc.
- **Status:** Experimental
- **Modules:** `StructUtils` (Runtime), `StructUtilsEngine` (Runtime)

### Targeting System (`TargetingSystem`)

Generic targeting system for use with gameplay abilities, aim assist, etc

- **Path:** `Experimental\GameplayTargetingSystem`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Status:** Beta
- **Modules:** `TargetingSystem` (Runtime)
- **Depends on:** `GameplayAbilities`

### World Conditions (`WorldConditions`)

General purpose cached conditions

- **Path:** `Runtime\WorldConditions`
- **Version:** 0.1
- **Created by:** Epic Games, Inc.
- **Status:** Experimental
- **Modules:** `WorldConditions` (Runtime), `WorldConditionsEditor` (Editor), `WorldConditionsTestSuite` (UncookedOnly)
- **Depends on:** `PropertyBindingUtils`

## Gameplay Streaming

### NVidia GeForce NOW Wrapper (`GeForceNOWWrapper`)

NVidia GeForce NOW Wrapper

- **Path:** `Runtime\Nvidia\GeForceNOWWrapper`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Modules:** `GeForceNOWWrapper` (ClientOnlyNoCommandlet)
- **Depends on:** `CommonUI`

## Geometry

### Alembic Groom Importer (`AlembicHairImporter`)

Import Hair Strands from Alembic file

- **Path:** `Importers\AlembicHairImporter`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Modules:** `AlembicHairTranslatorModule` (Editor)
- **Depends on:** `HairStrands`

### Field System (`FieldSystemPlugin`)

Analytic Field

- **Path:** `Experimental\FieldSystemPlugin`
- **Version:** 0.1
- **Created by:** Epic Games, Inc.
- **Status:** Beta
- **Modules:** `FieldSystemEditor` (Editor)

### Geometry (`GeometryCollectionPlugin`)

Adds Geometry Collection Container.

- **Path:** `Experimental\GeometryCollectionPlugin`
- **Version:** 0.1
- **Created by:** Epic Games, Inc.
- **Status:** Beta
- **Modules:** `GeometryCollectionEditor` (Editor), `GeometryCollectionTracks` (Runtime), `GeometryCollectionSequencer` (Editor), `GeometryCollectionNodes` (Runtime), `GeometryCollectionDepNodes` (Runtime)
- **Depends on:** `ProceduralMeshComponent`, `ChaosSolverPlugin`, `Dataflow`, `PlanarCut`, `GeometryProcessing`, `GeometryDataflow`, `Fracture`, `EditorScriptingUtilities`

### Geometry Dataflow Nodes (`GeometryDataflow`)

Geometry Processing in Dataflow.

- **Path:** `Experimental\GeometryDataflow`
- **Version:** 0.1
- **Created by:** Epic Games, Inc.
- **Modules:** `GeometryDataflowNodes` (Runtime), `DataflowMedialSkeleton` (Runtime)
- **Depends on:** `Dataflow`, `GeometryProcessing`

### Geometry Processing (`GeometryProcessing`)

Data Structures and Algorithms for Processing 2D and 3D Geometry

- **Path:** `Runtime\GeometryProcessing`
- **Version:** 0.1
- **Created by:** Epic Games, Inc.
- **Status:** Beta
- **Modules:** `GeometryAlgorithms` (Runtime), `DynamicMesh` (Runtime), `MeshFileUtils` (DeveloperTool)

### Geometry Script (`GeometryScripting`)

Geometry Script provides a library of functions for creating and editing Meshes in Blueprints and Python

- **Path:** `Runtime\GeometryScripting`
- **Version:** 0.1
- **Created by:** Epic Games, Inc.
- **Modules:** `GeometryScriptingCore` (Runtime), `GeometryScriptingEditor` (Editor)
- **Depends on:** `GeometryProcessing`, `MeshModelingToolset`, `PlanarCut`

### GeometryFlow

Geometry DataFlow Graph

- **Path:** `Experimental\GeometryFlow`
- **Version:** 0.1
- **Created by:** Epic Games, Inc.
- **Status:** Experimental
- **Modules:** `GeometryFlowCore` (Runtime), `GeometryFlowMeshProcessing` (Runtime), `GeometryFlowMeshProcessingEditor` (Editor)
- **Depends on:** `GeometryProcessing`, `MeshModelingToolsetExp`

### Groom (`HairStrands`)

Rendering and simulation of grooms

- **Path:** `Runtime\HairStrands`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Modules:** `HairStrandsCore` (Runtime), `HairStrandsDeformer` (Runtime), `HairStrandsRuntime` (Runtime), `HairStrandsEditor` (Editor), `HairCardGeneratorFramework` (Editor), `HairStrandsDataflow` (Editor), `HairStrandsSolver` (Runtime)
- **Depends on:** `Niagara`, `GeometryCache`, `DeformerGraph`, `Dataflow`, `ComputeFramework`

### Hair Card Generator (`HairCardGenerator`)

Procedurally generate hair cards from hair strands

- **Path:** `Experimental\HairCardGenerator`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Status:** Experimental
- **Modules:** `HairCardGeneratorEditor` (Editor), `HairCardGeneratorDataflow` (Editor)
- **Depends on:** `HairStrands`, `PythonMLPackages`, `Dataflow`

### Hair Modeling Toolset (`HairModelingToolset`)

Adds a set of tools for Groom/Hair Modeling to Modeling Tools Mode

- **Path:** `Experimental\HairModelingToolset`
- **Version:** 0.1
- **Created by:** Epic Games, Inc.
- **Status:** Experimental
- **Modules:** `HairModelingToolset` (Editor)
- **Depends on:** `GeometryProcessing`, `MeshModelingToolset`, `ModelingToolsEditorMode`, `HairStrands`

### VEUV - Volume Encoded UV Maps (`VEUV`)

Volume encoded UV parameterization

- **Path:** `Experimental\VEUV`
- **Version:** 0.1
- **Created by:** Epic Games, Inc.
- **Status:** Experimental
- **Modules:** `VEUVCore` (Runtime), `VEUVEditor` (Editor)

## Graphics

### Pixel Capture (`PixelCapture`)

Framework for capturing pixel buffers in other formats while allowing for disconnected produce/consume rates.

- **Path:** `Media\PixelCapture`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Status:** Beta
- **Docs:** https://docs.unrealengine.com/en-US/Platforms/PixelStreaming/index.html
- **Modules:** `PixelCapture` (Runtime), `PixelCaptureShaders` (Runtime)
- **Depends on:** `MediaIOFramework`

### Pixel Streaming (`PixelStreaming`)

Streaming of Unreal Engine audio and rendering to WebRTC-compatible media players such as a web browsers.

- **Path:** `Media\PixelStreaming`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Docs:** https://docs.unrealengine.com/en-US/Platforms/PixelStreaming/index.html
- **Modules:** `PixelStreaming` (Runtime), `PixelStreamingServers` (Runtime), `PixelStreamingEditor` (UncookedOnly), `PixelStreamingBlueprint` (Runtime), `PixelStreamingBlueprintEditor` (Editor), `PixelStreamingHMD` (Runtime), `PixelStreamingInput` (Runtime)
- **Depends on:** `PixelCapture`, `WmfMedia`, `AVCodecsCore`, `NVCodecs`, `AMFCodecs`, `VTCodecs`, `WebSocketNetworking`, `XRBase`, `MediaIOFramework`

### Pixel Streaming 2 (`PixelStreaming2`)

Streaming of Unreal Engine audio and rendering to WebRTC-compatible media players such as a web browsers.

- **Path:** `Media\PixelStreaming2`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Docs:** https://docs.unrealengine.com/en-US/Platforms/PixelStreaming/index.html
- **Modules:** `PixelStreaming2Core` (Runtime), `PixelStreaming2` (Runtime), `PixelStreaming2Settings` (Runtime), `PixelStreaming2RTC` (Runtime), `PixelStreaming2Servers` (Runtime), `PixelStreaming2Editor` (Editor), `PixelStreaming2HMD` (Runtime), `PixelStreaming2Input` (Runtime)
- **Depends on:** `PixelCapture`, `WmfMedia`, `AVCodecsCore`, `NVCodecs`, `AMFCodecs`, `VTCodecs`, `LibVpxCodecs`, `WebSocketNetworking`, `XRBase`, `MediaIOFramework`

### Pixel Streaming Player (`PixelStreamingPlayer`)

Support for receiving a pixel streaming stream and displaying it in game.

- **Path:** `Experimental\PixelStreamingPlayer`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Status:** Beta
- **Docs:** https://docs.unrealengine.com/en-US/Platforms/PixelStreaming/index.html
- **Modules:** `PixelStreamingPlayer` (Runtime), `PixelStreamingPlayerEditor` (Editor)
- **Depends on:** `PixelStreaming`

## Importers

### Alembic Importer (`AlembicImporter`)

Support importing Alembic files

- **Path:** `Importers\AlembicImporter`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Status:** Enabled by default
- **Docs:** https://docs.unrealengine.com/en-US/WorkingWithContent/Importing/AlembicImporter/
- **Modules:** `AlembicImporter` (Editor), `AlembicLibrary` (Editor)
- **Depends on:** `GeometryCache`

### AxF Importer (`AxFImporter`)

Importer for AxF material files.

- **Path:** `Enterprise\AxFImporter`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Status:** Beta
- **Platforms:** Win64
- **Modules:** `AxFImporter` (Editor)

### Chaos Caching USD (`ChaosCachingUSD`)

Adds support for using USD files for caching Chaos flesh simulations

- **Path:** `Experimental\ChaosCachingUSD`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Status:** Experimental
- **Platforms:** Win64
- **Modules:** `ChaosCachingUSD` (Editor)
- **Depends on:** `ChaosCaching`, `USDImporter`

### Datasmith C4D Importer (`DatasmithC4DImporter`)

Adds support for importing content from Cinema4D applications into Unreal Engine

- **Path:** `Enterprise\DatasmithC4DImporter`
- **Version:** 1.1
- **Created by:** Epic Games, Inc.
- **Platforms:** Win64, Mac
- **Docs:** https://docs.unrealengine.com/en-US/WorkingWithContent/Importing/Datasmith/
- **Modules:** `DatasmithC4DTranslator` (Runtime)
- **Depends on:** `DatasmithImporter`

### Datasmith CAD Importer (`DatasmithCADImporter`)

Collection of tools to work with CAD files.

- **Path:** `Enterprise\DatasmithCADImporter`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Platforms:** Win64, Linux
- **Docs:** https://docs.unrealengine.com/en-US/WorkingWithContent/Importing/Datasmith/
- **Modules:** `CADLibrary` (Runtime), `DatasmithCADTranslator` (Runtime), `DatasmithOpenNurbsTranslator` (Editor), `DatasmithDispatcher` (Runtime), `CADInterfaces` (Runtime), `CADTools` (Runtime), `DatasmithWireTranslator` (Editor), `WireInterface2020` (Editor), `WireInterface2021_3` (Editor), `WireInterface2022` (Editor), `WireInterface2022_1` (Editor), `WireInterface2022_2` (Editor), `WireInterface2023_0` (Editor), `WireInterface2023_1` (Editor), `WireInterface2024_1` (Editor), `WireInterface2025_0` (Editor), `WireInterface2026_0` (Editor), `ParametricSurfaceExtension` (Editor), `ParametricSurface` (Runtime), `CADKernelSurface` (Runtime), `DatasmithPLMXMLTranslator` (Editor)
- **Depends on:** `DatasmithImporter`, `GeometryProcessing`

### Datasmith Content (`DatasmithContent`)

Content for Datasmith Importer.

- **Path:** `Enterprise\DatasmithContent`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Status:** Enabled by default
- **Docs:** https://docs.unrealengine.com/en-US/WorkingWithContent/Importing/Datasmith/
- **Modules:** `DatasmithContent` (Runtime), `DatasmithContentEditor` (Editor)
- **Depends on:** `VariantManagerContent`

### Datasmith FBX Importer (`DatasmithFBXImporter`)

Adds support for importing content from DeltaGen and VRED into Unreal Engine

- **Path:** `Enterprise\DatasmithFBXImporter`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Modules:** `DatasmithVREDTranslator` (Editor), `DatasmithDeltaGenTranslator` (Editor), `DatasmithFBXTranslator` (Editor)
- **Depends on:** `DatasmithImporter`, `DatasmithContent`

### Datasmith Importer (`DatasmithImporter`)

Importer for Datasmith files.

- **Path:** `Enterprise\DatasmithImporter`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Docs:** https://docs.unrealengine.com/en-US/WorkingWithContent/Importing/Datasmith/
- **Modules:** `DatasmithExternalSource` (Runtime), `DatasmithImporter` (Editor), `DatasmithTranslator` (Runtime), `DatasmithNativeTranslator` (Runtime), `DirectLinkExtension` (Runtime), `DirectLinkExtensionEditor` (Editor), `ExternalSource` (Runtime), `DirectLinkTest` (Runtime)
- **Depends on:** `DatasmithContent`, `EditorScriptingUtilities`, `DataPrepEditor`, `InterchangeEditor`, `VariantManagerContent`, `VariantManager`, `UdpMessaging`

### Geometry Cache (`GeometryCache`)

Support for distilled Geometry animations

- **Path:** `Runtime\GeometryCache`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Status:** Enabled by default
- **Docs:** https://docs.unrealengine.com/en-US/WorkingWithContent/Importing/AlembicImporter/#importasgeometrycache
- **Modules:** `GeometryCacheEd` (Editor), `GeometryCacheSequencer` (Editor), `GeometryCacheStreamer` (Editor), `GeometryCache` (Runtime), `GeometryCacheTracks` (Runtime)
- **Depends on:** `Niagara`

### Interchange Chaos Cloth Asset (`InterchangeChaosClothAsset`)

Contains the classes and objects required to allow Interchange to produce Chaos Cloth Assets

- **Path:** `Interchange\Extensions\ChaosClothAsset`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Status:** Experimental
- **Platforms:** Win64, Linux, Mac
- **Modules:** `InterchangeChaosClothAssetImport` (Editor)
- **Depends on:** `Interchange`, `ChaosClothAsset`, `ChaosClothAssetDataflowNodes`

### Interchange Datasmith (`DatasmithInterchange`)

Interchange Importer for Datasmith.

- **Path:** `Experimental\Enterprise\DatasmithInterchange`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Status:** Experimental
- **Modules:** `DatasmithInterchange` (Runtime)
- **Depends on:** `DatasmithImporter`, `DatasmithContent`, `DatasmithCADImporter`, `DatasmithC4DImporter`, `Interchange`

### Interchange Editor (`InterchangeEditor`)

The Interchange Editor plugin exposes the Interchange import framework and pipelines to Unreal Editor.

- **Path:** `Interchange\Editor`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Status:** Enabled by default
- **Platforms:** Win64, Linux, Mac
- **Modules:** `InterchangeEditor` (Editor), `InterchangeEditorPipelines` (Editor), `InterchangeEditorUtilities` (Editor)
- **Depends on:** `Interchange`

### Interchange Framework (`Interchange`)

The Interchange Framework plugin offers a customizable import and export system, with an extensible set of pipelines for handling common file types.

- **Path:** `Interchange\Runtime`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Status:** Enabled by default, Hidden
- **Platforms:** Win64, Linux, Mac
- **Modules:** `GLTFCore` (Runtime), `InterchangeNodes` (Runtime), `InterchangeFactoryNodes` (Runtime), `InterchangeImport` (Runtime), `InterchangeMessages` (Runtime), `InterchangeExport` (Runtime), `InterchangePipelines` (Runtime), `InterchangeDispatcher` (Runtime), `InterchangeCommon` (Runtime), `InterchangeAnalytics` (Runtime), `InterchangeCommonParser` (Runtime), `InterchangeFbxParser` (Runtime)
- **Depends on:** `HairStrands`, `GeometryCache`, `GeometryProcessing`, `VariantManagerContent`, `VariantManager`, `InterchangeAssets`

### Interchange Framework Assets (`InterchangeAssets`)

The Interchange Framework Assets plugin exposes the assets used by the Interchange import framework.

- **Path:** `Interchange\Assets`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Status:** Enabled by default
- **Modules:** `InterchangeAssets` (Runtime)
- **Depends on:** `BaseMaterial`

### Interchange OpenUSD (`InterchangeOpenUSD`)

Allows translation of OpenUSD files via the Interchange framework

- **Path:** `Interchange\Extensions\OpenUSD`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Status:** Experimental
- **Platforms:** Win64, Linux, Mac
- **Modules:** `InterchangeOpenUSDImport` (Runtime), `InterchangeOpenUSDEditor` (Editor)
- **Depends on:** `Interchange`, `InterchangeEditor`, `InterchangeOpenVDB`, `USDCore`

### Interchange OpenUSD Chaos Cloth Asset (`InterchangeOpenUSDChaosClothAsset`)

Allows translation of OpenUSD files with Chaos Cloth Asset schemas via Interchange

- **Path:** `Interchange\Extensions\OpenUSDChaosClothAsset`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Status:** Experimental
- **Platforms:** Win64, Linux, Mac
- **Modules:** `InterchangeOpenUSDChaosClothAssetImport` (Editor)
- **Depends on:** `Interchange`, `InterchangeEditor`, `InterchangeChaosClothAsset`, `InterchangeOpenUSD`, `USDCore`

### Interchange OpenVDB (`InterchangeOpenVDB`)

Allows translation of OpenVDB files via the Interchange framework

- **Path:** `Interchange\Extensions\OpenVDB`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Status:** Experimental
- **Platforms:** Win64, Linux
- **Modules:** `InterchangeOpenVDBImport` (Editor)
- **Depends on:** `Interchange`

### MDL Importer (`MDLImporter`)

Importer for MDL material files.

- **Path:** `Enterprise\MDLImporter`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Status:** Beta
- **Platforms:** Win64, Mac, Linux
- **Modules:** `MDLImporter` (Editor)

### SpeedTree Importer (`SpeedTreeImporter`)

An importer for SpeedTree runtime files.

- **Path:** `Editor\SpeedTreeImporter`
- **Version:** 1.0
- **Created by:** IDV, Inc.
- **Status:** Enabled by default
- **Modules:** `SpeedTreeImporter` (Editor)

### USD Importer (`USDImporter`)

Adds support for importing the USD file format into Unreal Engine

- **Path:** `Importers\USDImporter`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Status:** Beta
- **Modules:** `USDSchemas` (Runtime), `USDStage` (Runtime), `USDStageEditor` (Editor), `USDStageImporter` (Editor), `USDStageEditorViewModels` (Editor), `USDExporter` (Editor), `USDClassesEditor` (Editor), `GeometryCacheUSD` (Editor), `USDTests` (Editor)
- **Depends on:** `USDCore`, `AnalyticsBlueprintLibrary`, `ControlRig`, `EditorScriptingUtilities`, `GeometryCache`, `Interchange`, `LevelSequenceEditor`, `LiveLink`, `PythonScriptPlugin`, `SequencerScripting`, `HairStrands`

### USD Importer MDL integration (`USDImporterMDL`)

Allows importing USD files that reference MDL files, via the USD Stage Actor and USD import

- **Path:** `Importers\USDImporterMDL`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Status:** Beta
- **Platforms:** Win64, Mac, Linux
- **Modules:** `USDImporterMDL` (Editor)
- **Depends on:** `USDCore`, `USDImporter`, `MDLImporter`

### USD Multi-User synchronization (`USDMultiUser`)

Enables opt-in multi-user synchronization for the USD Importer plugin.

- **Path:** `Importers\USDMultiUser`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Status:** Beta
- **Platforms:** Win64, Mac, Linux
- **Modules:** `USDMultiUser` (UncookedOnly)
- **Depends on:** `MultiUserClient`, `USDImporter`

## Input

### Enhanced Input (`EnhancedInput`)

Input handling that allows for contextual and dynamic mappings.

- **Path:** `EnhancedInput`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Status:** Enabled by default
- **Docs:** https://docs.unrealengine.com/en-US/enhanced-input-in-unreal-engine/
- **Modules:** `EnhancedInput` (Runtime), `InputBlueprintNodes` (UncookedOnly), `InputEditor` (Editor)
- **Depends on:** `DataValidation`

### Input Debugging (`InputDebugging`)

Input debugging and visualization.

- **Path:** `Runtime\InputDebugging`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Status:** Enabled by default
- **Modules:** `InputDebugging` (Runtime), `InputDebuggingEditor` (Editor)

## Input Devices

### Game Input (Windows) (`GameInputWindows`)

GameInput is a next-generation input API that exposes input devices of all kinds through a single consistent interface.

- **Path:** `GameInputWindows`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Status:** Beta
- **Platforms:** Win64
- **Modules:** `GameInputWindows` (RuntimeNoCommandlet)
- **Depends on:** `GameInput`

### Game Input Base (`GameInput`)

GameInput is a next-generation input API that exposes input devices of all kinds through a single consistent interface.

- **Path:** `Runtime\GameInput`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Platforms:** Win64
- **Modules:** `GameInputBase` (Runtime), `GameInputBaseEditor` (Editor)

### MIDI Device Support (`MIDIDevice`)

Allows you to send and receive MIDI events through a simple API in either C++ or Blueprints

- **Path:** `Runtime\MIDIDevice`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Status:** Beta
- **Modules:** `MIDIDevice` (Runtime)

### OSC (Open Sound Control) (`OSC`)

Implements the OSC 1.0 specification, allowing users to send and receive OSC messages and bundles between remote clients or applications.

- **Path:** `Runtime\OSC`
- **Version:** 2.0
- **Created by:** Epic Games, Inc.
- **Modules:** `OSC` (Runtime)

### Steam Controller Plugin (`SteamController`)

InputDevice plugin for Steam controller

- **Path:** `Runtime\Steam\SteamController`
- **Version:** 1.1
- **Created by:** Epic Games, Inc.
- **Modules:** `SteamController` (Runtime)
- **Depends on:** `SteamShared`

### Stylus & Tablet Plugin (`StylusInput`)

Support for advanced stylus and tablet inputs such as pressure, stylus and tablet buttons, and pen angles.

- **Path:** `Editor\StylusInput`
- **Version:** 2.0
- **Created by:** Epic Games, Inc.
- **Status:** Beta
- **Modules:** `StylusInput` (Editor), `StylusInputDebugWidget` (EditorNoCommandlet), `StylusInputMac` (EditorNoCommandlet), `StylusInputRealTimeStylus` (EditorNoCommandlet), `StylusInputWintab` (EditorNoCommandlet)

### Windows DualShock (`WinDualShock`)

InputDevice plugin for the PS4 DualShock controller in Windows

- **Path:** `Runtime\Windows\WinDualShock`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Platforms:** Win64
- **Modules:** `WinDualShock` (RuntimeNoCommandlet)

### Windows RawInput (`RawInput`)

RawInput provides an interface to receive input from  Flight Sticks, Steering Wheels, and other non-XInput supported devices in Windows.

- **Path:** `Experimental\RawInput`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Modules:** `RawInput` (Runtime)

### Windows Virtual Keyboard (`WinVirtualKeyboard`)

Virtual Keyboard support for Windows. Requires Windows 11 26100.5061 or later

- **Path:** `Runtime\Windows\WinVirtualKeyboard`
- **Version:** 0.1
- **Created by:** Epic Games, Inc.
- **Status:** Beta
- **Platforms:** Win64
- **Modules:** `WinVirtualKeyboard` (RuntimeNoCommandlet)

### XInput Device (`XInputDevice`)

XInput is a Game Controller API for Windows.

- **Path:** `Runtime\Windows\XInputDevice`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Status:** Enabled by default
- **Platforms:** Win64
- **Modules:** `XInputDevice` (Runtime)

## Insights

### Animation Insights (`GameplayInsights`)

Allows debugging of animation systems via Unreal Insights

- **Path:** `Animation\GameplayInsights`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Modules:** `GameplayInsights` (EditorAndProgram), `GameplayInsightsEditor` (Editor), `RewindDebugger` (Editor), `RewindDebuggerVLog` (Editor), `RewindDebuggerRuntime` (Runtime), `RewindDebuggerVLogRuntime` (Runtime)

### Chaos Insights (`ChaosInsights`)

Plugin to gather insights into Chaos

- **Path:** `ChaosInsights`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Status:** Enabled by default, Beta
- **Modules:** `ChaosInsightsAnalysis` (EditorAndProgram), `ChaosInsightsUI` (EditorAndProgram)

### HTTP Insights (`HttpInsights`)

Allows capturing HTTP traffic

- **Path:** `Experimental\HttpInsights`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Status:** Enabled by default
- **Modules:** `HttpInsights` (EditorAndProgram)

### Insights Data Source Filters (`TraceSourceFilters`)

Source data filtering for Unreal Insights.

- **Path:** `Developer\TraceSourceFiltering`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Modules:** `SourceFilteringTrace` (Runtime), `SourceFilteringCore` (Runtime), `SourceFilteringEditor` (Editor)
- **Depends on:** `GameplayInsights`

### IoStore Insights (`IoStoreInsights`)

Allows capturing IoStore activity via Unreal Insights

- **Path:** `IoStoreInsights`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Status:** Enabled by default
- **Modules:** `IoStoreInsights` (EditorAndProgram)

### Mass Insights (`MassInsights`)

Plugin to gather insights into Mass execution

- **Path:** `MassInsights`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Status:** Enabled by default, Beta
- **Modules:** `MassInsightsAnalysis` (EditorAndProgram), `MassInsightsUI` (EditorAndProgram)

### Message Bus Insights (`MessagingInsights`)

Allows debugging of Message Bus via Unreal Insights

- **Path:** `Messaging\MessagingInsights`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Modules:** `UdpMessagingInsights` (EditorAndProgram)
- **Depends on:** `UdpMessaging`

### Network Prediction Insights (`NetworkPredictionInsights`)

Allows debugging of NetworkPrediction via Unreal Insights

- **Path:** `Runtime\NetworkPredictionInsights`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Modules:** `NetworkPredictionInsights` (EditorAndProgram)

### Niagara Insights (`NiagaraInsights`)

Niagara Unreal Insights Debugging and Performance

- **Path:** `FX\NiagaraInsights`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Status:** Enabled by default
- **Modules:** `NiagaraInsights` (EditorAndProgram)

### RDG Insights (`RenderGraphInsights`)

Allows debugging of RDG via Unreal Insights

- **Path:** `RenderGraphInsights`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Status:** Enabled by default
- **Modules:** `RenderGraphInsights` (EditorAndProgram)

### RenderTrace Insights (`RenderTraceInsights`)

Rendering debugging facilities in Unreal Insights

- **Path:** `RenderTraceInsights`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Status:** Enabled by default
- **Modules:** `RenderTraceInsights` (EditorAndProgram)

### Slate Insights (`SlateInsights`)

Allows debugging of Slate via Unreal Insights

- **Path:** `Slate\SlateInsights`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Modules:** `SlateInsights` (EditorAndProgram)

### World Streaming Insights (`WorldStreamingInsights`)

Suite of tools to profile, debug, and monitor aspects of world streaming in the Unreal Engine.

- **Path:** `WorldStreamingInsights`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Status:** Experimental
- **Modules:** `WorldStreamingInsights` (EditorAndProgram)

## IOT

### MQTT

MQTT broker and client

- **Path:** `Protocols\MQTT`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Status:** Experimental
- **Modules:** `MQTTCore` (Runtime), `MQTTCoreEditor` (Editor)
- **Depends on:** `JsonBlueprintUtilities`

## Landscape

### Voxel Plugin (`Voxel`)

State-of-the-art voxel technology for Unreal Engine

- **Path:** `Marketplace\Voxel`
- **Version:** dev-17763
- **Created by:** voxelplugin.com
- **Docs:** https://docs.voxelplugin.com
- **Modules:** `VoxelCore` (Runtime), `VoxelCoreEditor` (Editor), `VoxelGraph` (Runtime), `VoxelGraphEditor` (Editor), `Voxel` (Runtime), `VoxelEditor` (Editor), `VoxelBlueprint` (UncookedOnly), `VoxelBlueprintEditor` (Editor), `VoxelTests` (Runtime), `VoxelPCG` (Runtime), `VoxelPCGEditor` (Editor)
- **Depends on:** `PCG`

## Learning

### Guided Tutorials (`GuidedTutorials`)

Adds classes and content that support running guided tutorials within the editor UI.

- **Path:** `Editor\GuidedTutorials`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Modules:** `IntroTutorials` (Editor)

### In-Editor Documentation (`InEditorDocumentation`)

Navigate a configured tutorial within the Unreal Editor as you explore a project.

- **Path:** `Experimental\InEditorDocumentation`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Status:** Experimental
- **Modules:** `InEditorDocumentation` (Editor)
- **Depends on:** `WebBrowserWidget`

## Loading Screen

### Async Loading Screen (`AsyncLoadingScreen`)

Allows you to configure a Loading Screen system in the project settings easily and automatically add a Loading Screen in your game whenever you open a new level.

- **Path:** `Marketplace\AsyncLoadingScreen`
- **Version:** 1.7.0
- **Created by:** Truong Bui
- **Docs:** https://github.com/truong-bui/AsyncLoadingScreen
- **Modules:** `AsyncLoadingScreen` (Runtime)

## Localization

### OneSky (`OneSkyLocalizationService`)

OneSky localization service

- **Path:** `Developer\OneSkyLocalizationService`
- **Version:** 0.5
- **Created by:** Epic Games, Inc.
- **Status:** Beta
- **Modules:** `OneSkyLocalizationService` (Editor)

### Portable Object File Data Source (`PortableObjectFileDataSource`)

Data Source plugin providing portable object (PO) file support for the Content Browser

- **Path:** `Editor\Localization\PortableObjectFileDataSource`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Status:** Enabled by default
- **Modules:** `PortableObjectFileDataSource` (Editor)
- **Depends on:** `ContentBrowserFileDataSource`

## Media

### Media Plate (`MediaPlate`)

Actor that can play media.

- **Path:** `Media\MediaPlate`
- **Version:** 0.1
- **Created by:** Epic Games, Inc.
- **Status:** Enabled by default, Beta
- **Docs:** https://docs.unrealengine.com/en-US/Engine/MediaFramework/Overview
- **Modules:** `MediaPlate` (Runtime), `MediaPlateEditor` (Editor)
- **Depends on:** `MediaCompositing`, `MediaPlayerEditor`, `MeshModelingToolset`, `CompositeCore`

### MP4 (ISO/IEC 14496-12) utilities (`MP4Utilities`)

Provides helpers to work with mp4 files

- **Path:** `Media\MP4Utilities`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Modules:** `MP4Utilities` (Runtime), `MP4Boxes` (Runtime), `MP4Muxer` (Runtime)

## Media Players

### Advanced Professional Video (APV) Decoder for Electra (`APVDecoderElectra`)

OpenAPV video decoder

- **Path:** `Media\APVDecoderElectra`
- **Version:** 0.1
- **Created by:** Epic Games, Inc.
- **Status:** Beta, Experimental
- **Platforms:** Win64
- **Modules:** `APVDecoderElectra` (Runtime)
- **Depends on:** `ElectraCodecs`

### AJA Media Player (`AjaMedia`)

Implements input and output using AJA Capture cards.

- **Path:** `Media\AjaMedia`
- **Version:** 2.0
- **Created by:** Epic Games, Inc.
- **Platforms:** Win64
- **Modules:** `AjaCore` (Runtime), `AjaMedia` (Runtime), `AjaMediaOutput` (Runtime), `AjaMediaFactory` (Editor), `AjaMediaFactory` (RuntimeNoCommandlet), `AjaMediaEditor` (Editor)
- **Depends on:** `MediaIOFramework`, `MediaPlayerEditor`

### Android Camera Player (`AndroidCamera`)

Implements camera preview using the Android Camera library.

- **Path:** `Media\AndroidCamera`
- **Version:** 2.0
- **Created by:** Epic Games, Inc.
- **Docs:** https://forums.unrealengine.com/showthread.php?46879-Media-Framework-Documentation-for-4-5-Preview
- **Modules:** `AndroidCamera` (RuntimeNoCommandlet), `AndroidCameraEditor` (Editor), `AndroidCameraFactory` (Editor), `AndroidCameraFactory` (RuntimeNoCommandlet)

### Android Media Player (`AndroidMedia`)

Implements a media player using the Android Media library.

- **Path:** `Media\AndroidMedia`
- **Version:** 2.0
- **Created by:** Epic Games, Inc.
- **Status:** Enabled by default
- **Docs:** https://forums.unrealengine.com/showthread.php?46879-Media-Framework-Documentation-for-4-5-Preview
- **Modules:** `AndroidMedia` (RuntimeNoCommandlet), `AndroidMediaEditor` (Editor), `AndroidMediaFactory` (Editor), `AndroidMediaFactory` (RuntimeNoCommandlet)

### Android Movie Player (`AndroidMoviePlayer`)

Android Platform Movie Player using Android Media library

- **Path:** `Runtime\AndroidMoviePlayer`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Status:** Enabled by default
- **Modules:** `AndroidMoviePlayer` (RuntimeNoCommandlet)

### Apple Movie Player (`AppleMoviePlayer`)

Apple Platform Movie Player using AVPlayer library

- **Path:** `Runtime\AppleMoviePlayer`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Status:** Enabled by default
- **Modules:** `AppleMoviePlayer` (RuntimeNoCommandlet)

### Apple ProRes Decoder for Electra (`AppleProResDecoderElectra`)

Implements video playback of Apple ProRes encoded videos. Apple ProRes is a high quality, lossy video compression format.

- **Path:** `Media\AppleProResDecoderElectra`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Platforms:** Win64, Mac
- **Modules:** `AppleProResDecoderElectra` (Runtime)
- **Depends on:** `ElectraCodecs`

### Apple ProRes Media (`AppleProResMedia`)

Implements video playback and the export of the Apple ProRes Codec.  Apple ProRes is a high quality, lossy video compression format.

- **Path:** `Media\AppleProResMedia`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Platforms:** Win64
- **Modules:** `AppleProResMedia` (Runtime)
- **Depends on:** `WmfMedia`, `MovieRenderPipeline`

### Audio Capture Timecode Provider (`AudioCaptureTimecodeProvider`)

Decodes an LTC signal (linear timcode) from a live audio capture device (ie. the computer audio jack).

- **Path:** `Media\AudioCaptureTimecodeProvider`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Status:** Beta
- **Modules:** `AudioCaptureTimecodeProvider` (Runtime)
- **Depends on:** `AudioCapture`, `LinearTimecode`

### AV1 software decoder for Electra (`AV1DecoderElectra`)

Enables decoding of AV1 encoded videos with the Electra media player

- **Path:** `Media\AV1DecoderElectra`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Status:** Beta, Experimental
- **Modules:** `AV1DecoderElectra` (Runtime)
- **Depends on:** `ElectraCodecs`

### AVF Media Player (`AvfMedia`)

Implements a media player using Apple AV Foundation.

- **Path:** `Media\AvfMedia`
- **Version:** 2.0
- **Created by:** Epic Games, Inc.
- **Status:** Enabled by default
- **Docs:** https://forums.unrealengine.com/showthread.php?46879-Media-Framework-Documentation-for-4-5-Preview
- **Modules:** `AvfMedia` (RuntimeNoCommandlet), `AvfMediaEditor` (Editor), `AvfMediaFactory` (Editor), `AvfMediaFactory` (RuntimeNoCommandlet), `AvfMediaCapture` (RuntimeNoCommandlet)

### Avid DNxHD® decoder for Electra (`AvidDNxHDDecoderElectra`)

Avid DNxHD® video decoder

- **Path:** `Media\AvidDNxHDDecoderElectra`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Platforms:** Win64
- **Modules:** `AvidDNxHDDecoderElectra` (Runtime)
- **Depends on:** `ElectraCodecs`

### Avid DNxHR/DNxMXF Media Plugin (`AvidDNxMedia`)

Implements video export using Avid DNx Codecs.

- **Path:** `Media\AvidDNxMedia`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Modules:** `AvidDNxMedia` (Runtime)
- **Depends on:** `MovieRenderPipeline`

### Bink Media (`BinkMedia`)

Implements a media player using Bink.

- **Path:** `Media\BinkMedia`
- **Version:** 2.0
- **Created by:** Epic Games, Inc.
- **Modules:** `BinkMediaPlayer` (Runtime), `BinkMediaPlayerEditor` (Editor)

### Blackmagic Media Player (`BlackmagicMedia`)

Implements input and output using Blackmagic Capture cards.

- **Path:** `Media\BlackmagicMedia`
- **Version:** 2.1
- **Created by:** Epic Games, Inc.
- **Platforms:** Win64, Linux
- **Modules:** `BlackmagicCore` (Runtime), `BlackmagicMedia` (Runtime), `BlackmagicMediaOutput` (Runtime), `BlackmagicMediaFactory` (Editor), `BlackmagicMediaFactory` (RuntimeNoCommandlet), `BlackmagicMediaEditor` (Editor)
- **Depends on:** `MediaIOFramework`, `MediaPlayerEditor`

### D3D12 Hardware accelerated video decoding plugin for the Electra media player (`D3D12VideoDecodersElectra`)

Uses GPU vendor provided accelerators under Direct3D 12 Video

- **Path:** `Media\D3D12VideoDecodersElectra`
- **Version:** 0.1
- **Created by:** Epic Games, Inc.
- **Modules:** `D3D12VideoDecodersElectra` (Runtime)
- **Depends on:** `ElectraCodecs`

### Electra Codecs (`ElectraCodecs`)

Codecs for use with Electra player.

- **Path:** `Media\ElectraCodecs`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Docs:** https://docs.unrealengine.com/en-US/Engine/MediaFramework/Overview
- **Modules:** `ElectraDecoders` (RuntimeNoCommandlet), `ElectraCodecFactory` (RuntimeNoCommandlet), `ElectraCodecFactory` (Editor)
- **Depends on:** `ElectraUtil`, `MP4Utilities`

### Electra Player (`ElectraPlayer`)

Cross platform media player for local files and internet streaming.
Also provides optimized local mp4 file only player (Protron) for desktop machines.

- **Path:** `Media\ElectraPlayer`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Docs:** https://docs.unrealengine.com/en-US/Engine/MediaFramework/Overview
- **Modules:** `ElectraPlayerPluginHandler` (RuntimeNoCommandlet), `ElectraPlayerRuntime` (RuntimeNoCommandlet), `ElectraPlayerPlugin` (RuntimeNoCommandlet), `ElectraPlayerFactory` (Editor), `ElectraPlayerFactory` (RuntimeNoCommandlet), `ElectraProtron` (RuntimeNoCommandlet), `ElectraProtronFactory` (Editor), `ElectraProtronFactory` (RuntimeNoCommandlet)
- **Depends on:** `ElectraUtil`, `ElectraCodecs`, `ElectraCDM`, `ElectraSubtitles`, `MP4Utilities`, `OpusDecoderElectra`, `D3D12VideoDecodersElectra`

### Electra Player Content Decryption Module (`ElectraCDM`)

Content Decryption Module for Electra Player Media Playback

- **Path:** `Media\ElectraCDM`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Docs:** https://docs.unrealengine.com/en-US/Engine/MediaFramework/Overview
- **Modules:** `ElectraCDM` (RuntimeNoCommandlet)

### Electra Player Subtitle Module (`ElectraSubtitles`)

Subtitle Decoder Module for Electra Player Media Playback

- **Path:** `Media\ElectraSubtitles`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Docs:** https://docs.unrealengine.com/en-US/Engine/MediaFramework/Overview
- **Modules:** `ElectraSubtitles` (RuntimeNoCommandlet)
- **Depends on:** `ElectraUtil`

### Electra Player Utilities (`ElectraUtil`)

Reusable Base Components for Electra Player Media Playback

- **Path:** `Media\ElectraUtil`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Docs:** https://docs.unrealengine.com/en-US/Engine/MediaFramework/Overview
- **Modules:** `ElectraBase` (RuntimeNoCommandlet), `ElectraSamples` (RuntimeNoCommandlet), `ElectraHTTPStream` (RuntimeNoCommandlet)

### FLAC audio decoder for Electra (`FlacDecoderElectra`)

Implements FLAC audio playback with the Electra media player

- **Path:** `Media\FlacDecoderElectra`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Modules:** `FlacDecoderElectra` (Runtime)
- **Depends on:** `ElectraCodecs`

### HAP Decoder for Electra (`HAPDecoderElectra`)

Implements video playback of the HAP Codec. HAP is a high performance, high resolution codec that runs on the GPU.

- **Path:** `Media\HAPDecoderElectra`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Platforms:** Win64, Mac
- **Modules:** `HAPDecoderElectra` (Runtime)
- **Depends on:** `ElectraCodecs`

### HAP Media (`HAPMedia`)

Implements video playback of the HAP Codec. HAP is a high performance, high resolution codec that runs on the GPU.

- **Path:** `Media\HAPMedia`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Platforms:** Win64
- **Modules:** `HAPMedia` (Runtime)
- **Depends on:** `WmfMedia`

### Image Sequence Media Player (`ImgMedia`)

Implements a media player for image sequences in EXR and other formats.

- **Path:** `Media\ImgMedia`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Status:** Enabled by default, Beta
- **Docs:** https://forums.unrealengine.com/showthread.php?46879-Media-Framework-Documentation-for-4-5-Preview
- **Modules:** `ImgMedia` (RuntimeNoCommandlet), `ImgMediaEditor` (Editor), `ImgMediaEngine` (RuntimeNoCommandlet), `ImgMediaFactory` (Editor), `ImgMediaFactory` (RuntimeNoCommandlet), `OpenExrWrapper` (RuntimeNoCommandlet), `ExrReaderGpu` (Runtime)
- **Depends on:** `TmvMedia`, `MediaPlayerEditor`

### Legacy - Linear Timecode Reader (`LinearTimecode`)

Component to read a linear timecode from a media source. Does not use synchronization mechanism.

- **Path:** `Media\LinearTimecode`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Modules:** `LinearTimecode` (Runtime)

### Media Foundation Media Player (`MfMedia`)

Implements a media player using the Microsoft Media Foundation framework. Requires Xbox One or Windows 7 and higher.

- **Path:** `Media\MfMedia`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Docs:** https://forums.unrealengine.com/showthread.php?46879-Media-Framework-Documentation-for-4-5-Preview
- **Modules:** `MfMedia` (RuntimeNoCommandlet), `MfMediaEditor` (Editor), `MfMediaFactory` (Editor), `MfMediaFactory` (RuntimeNoCommandlet)

### Media Framework Utilities (`MediaFrameworkUtilities`)

This plugin provides utility assets and actors designed to simplify the Media Framework setup. It includes access to the the Media Profile editor.

- **Path:** `Media\MediaFrameworkUtilities`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Modules:** `MediaFrameworkUtilities` (Runtime), `MediaFrameworkUtilitiesEditor` (Editor)
- **Depends on:** `MediaIOFramework`, `OpenCVLensDistortion`, `MediaPlayerEditor`, `MediaProfile`

### Media Profile (`MediaProfile`)

This plugin contains the Media Profile asset and related entities, which help manage media sources and outputs

- **Path:** `Media\MediaProfile`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Status:** Experimental
- **Modules:** `MediaProfile` (Runtime), `MediaProfileEditor` (Editor)
- **Depends on:** `MediaIOFramework`, `MediaPlayerEditor`

### MotionJPEG Decoder for Electra (`MJPEGDecoderElectra`)

Implements video playback of MotionJPEG encoded video files

- **Path:** `Media\MJPEGDecoderElectra`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Platforms:** Win64
- **Modules:** `MJPEGDecoderElectra` (Runtime)
- **Depends on:** `ElectraCodecs`

### Movie Player for WebM files (`WebMMoviePlayer`)

Movie Player for WebM files

- **Path:** `Runtime\WebMMoviePlayer`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Status:** Enabled by default
- **Modules:** `WebMMoviePlayer` (RuntimeNoCommandlet)
- **Depends on:** `WebMMedia`

### NDI Media (`NDIMedia`)

Implements media source and media output using NDI protocol

- **Path:** `Media\NDIMedia`
- **Version:** 1.0
- **Created by:** Epic Games
- **Status:** Experimental
- **Platforms:** Win64, Mac, Linux
- **Modules:** `NDIMedia` (Runtime), `NDIMediaEditor` (Editor), `NDIMediaRendering` (Runtime)
- **Depends on:** `MediaIOFramework`, `MediaPlayerEditor`

### NVDEC hardware decoder support for Electra (`NVDECElectra`)

Adds codecs from the NVIDIA Media Codec SDK for use with Electra. Which codecs are supported depends on your GPU.
Requires D3D12.

- **Path:** `Media\NVDECElectra`
- **Version:** 0.1
- **Created by:** Epic Games, Inc.
- **Status:** Beta, Experimental
- **Modules:** `NVDECElectra` (Runtime)
- **Depends on:** `ElectraCodecs`

### Opus audio decoder  for Electra (`OpusDecoderElectra`)

Implements Opus audio playback with the Electra media player

- **Path:** `Media\OpusDecoderElectra`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Modules:** `OpusDecoderElectra` (Runtime)
- **Depends on:** `ElectraCodecs`

### RTSP Media (`RTSPMedia`)

Real-time media streaming via the RTSP protocol

- **Path:** `Media\RTSPMedia`
- **Version:** 1.0
- **Created by:** Epic Games
- **Status:** Experimental
- **Platforms:** Win64, Mac, Linux
- **Modules:** `RTSPMedia` (Runtime), `RTSPMediaEditor` (Editor)
- **Depends on:** `ElectraCodecs`, `MediaIOFramework`, `MediaPlayerEditor`

### Tiled Mipmap Video Player (`TmvMedia`)

Framework for tiled-mipmap video (TMV) playback, includes transcoding tools.
Implemented using Advanced Professional Video (APV) codec.

- **Path:** `Media\TmvMedia`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Status:** Beta
- **Modules:** `TmvMedia` (Runtime), `TmvMediaEditor` (Editor), `TmvMediaShaders` (Runtime), `ApvMedia` (Runtime), `TmvMediaMp4Utils` (Runtime)
- **Depends on:** `MP4Utilities`

### Tiled Mipmap Video Utilities (`TmvMediaUtils`)

Additional tools for the tiled-mipmap video (TMV) framework.
Implements Movie Render Graph (MRG) integration.

- **Path:** `Media\TmvMediaUtils`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Status:** Beta
- **Modules:** `MovieRenderPipelineTmvEncoder` (Runtime)
- **Depends on:** `TmvMedia`, `MovieRenderPipeline`

### VP8 and VP9 software decoder for Electra (`VPxDecoderElectra`)

Implements VP8 and VP9 playback with the Electra media player on desktop machines

- **Path:** `Media\VPxDecoderElectra`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Modules:** `VPxDecoderElectra` (Runtime)
- **Depends on:** `ElectraCodecs`

### WebM Video Player (`WebMMedia`)

- **Path:** `Media\WebMMedia`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Status:** Beta
- **Modules:** `WebMMedia` (RuntimeNoCommandlet), `WebMMediaEditor` (Editor), `WebMMediaFactory` (Editor), `WebMMediaFactory` (RuntimeNoCommandlet)

### Windows Movie Player (`WindowsMoviePlayer`)

Windows Specific Movie Player using Media Foundation

- **Path:** `Runtime\WindowsMoviePlayer`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Status:** Enabled by default
- **Modules:** `WindowsMoviePlayer` (RuntimeNoCommandlet)

### WMF Media Player (`WmfMedia`)

Implements a media player using the Windows Media Foundation framework.

- **Path:** `Media\WmfMedia`
- **Version:** 2.0
- **Created by:** Epic Games, Inc.
- **Status:** Enabled by default
- **Docs:** https://forums.unrealengine.com/showthread.php?46879-Media-Framework-Documentation-for-4-5-Preview
- **Modules:** `WmfMedia` (Runtime), `WmfMediaEditor` (Editor), `WmfMediaFactory` (Editor), `WmfMediaFactory` (RuntimeNoCommandlet)

## Mesh

### ImpostorBaker

Generates a variety of Impostors for use as distant mesh LODs.

- **Path:** `Experimental\ImpostorBaker`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Depends on:** `BlueprintMaterialTextureNodes`, `GeometryScripting`

## Mesh Partition

### Mesh Partition (`MeshPartition`)

Large-scale mesh authoring system through spatial partitioning, non-destructive modifier editing, and platform-adaptive runtime representations.

- **Path:** `Experimental\MeshPartition`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Status:** Experimental
- **Docs:** https://dev.epicgames.com/community/learning/knowledge-base/nK7J/unreal-engine-introduction-to-mesh-terrain
- **Modules:** `MeshPartition` (Runtime), `MeshPartitionEditor` (Editor), `MeshPartitionCompute` (Runtime), `MeshPartitionModelingToolset` (Editor), `MeshPartitionEditorUI` (Editor)
- **Depends on:** `GeometryScripting`, `GeometryProcessing`, `HairStrands`, `MeshModelingToolset`, `ModelingToolsEditorMode`, `EditorDataStorageFeatures`, `VEUV`

### Mesh Partition Water (`MeshPartitionWater`)

Interoperability of Mesh Partition with the Water plugin.

- **Path:** `Experimental\MeshPartitionWater`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Status:** Experimental
- **Docs:** https://dev.epicgames.com/community/learning/knowledge-base/nK7J/unreal-engine-introduction-to-mesh-terrain#usingwaterbodytools
- **Modules:** `MeshPartitionWater` (Editor)
- **Depends on:** `Water`, `MeshPartition`

### Mesh Terrain Mode (`MeshTerrainMode`)

Mesh Terrain Mode includes a suite of interactive tools for creating and editing Mesh Partitions in the Editor

- **Path:** `Experimental\MeshTerrainMode`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Status:** Experimental
- **Docs:** https://dev.epicgames.com/community/learning/knowledge-base/nK7J/unreal-engine-introduction-to-mesh-terrain#meshterrainmode
- **Modules:** `MeshTerrainMode` (Editor)
- **Depends on:** `MeshModelingToolset`, `MeshModelingToolsetExp`, `MeshLODToolset`, `ToolPresets`, `StylusInput`, `ModelingToolsEditorMode`, `MeshPartition`

### Procedural Content Generation Framework (PCG) Mesh Partition Interop (`PCGMeshPartitionInterop`)

Interoperability of Mesh Partition with PCG.

- **Path:** `Experimental\PCGMeshPartitionInterop`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Status:** Experimental
- **Docs:** https://docs.unrealengine.com/latest/en-US/procedural-content-generation--framework-in-unreal-engine/
- **Modules:** `PCGMeshPartitionInterop` (Runtime), `PCGMeshPartitionInteropEditor` (Editor)
- **Depends on:** `PCG`, `MeshPartition`, `PCGGeometryScriptInterop`

## Messaging

### Discovery Beacon Receiver (`DiscoveryBeaconReceiver`)

Listens for messages on a multicast socket and replies with information about the engine.

- **Path:** `DiscoveryBeaconReceiver`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Modules:** `DiscoveryBeaconReceiver` (Runtime)

### Epic Stage App (`EpicStageApp`)

Enables remote connections from the Epic Stage App

- **Path:** `VirtualProduction\EpicStageApp`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Status:** Beta
- **Modules:** `EpicStageApp` (Runtime)
- **Depends on:** `RemoteControl`, `nDisplay`, `nDisplayModularFeatures`, `DiscoveryBeaconReceiver`

### Localizable Message (`LocalizableMessage`)

Utility for a text message that can be replicated. It supports parameter resolution for the client.

- **Path:** `Experimental\LocalizableMessage`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Status:** Enabled by default
- **Modules:** `LocalizableMessage` (Runtime), `LocalizableMessageBlueprint` (Runtime)

### MessageBus Tester (`MessageBusTester`)

Plugin to test and monitor message bus reliability

- **Path:** `Experimental\MessageBusTester`
- **Version:** 1.0
- **Status:** Beta
- **Modules:** `MessageBusTester` (Runtime), `MessageBusTesterEditor` (UncookedOnly)
- **Depends on:** `UdpMessaging`

### Messaging Debugger (`MessagingDebugger`)

Provides a visual debugger for the messaging sub-system.

- **Path:** `Messaging\MessagingDebugger`
- **Version:** 1.1
- **Created by:** Epic Games, Inc.
- **Status:** Beta
- **Modules:** `MessagingDebugger` (UncookedOnly)

### QUIC Messaging (`QuicMessaging`)

Adds a QUIC based transport layer to the messaging sub-system for sending and receiving messages between networked computers and devices.

- **Path:** `Experimental\QuicMessaging`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Platforms:** Win64, Linux, Mac
- **Modules:** `QuicMessaging` (RuntimeAndProgram), `QuicMessagingTransport` (RuntimeAndProgram)
- **Depends on:** `MsQuic`

### Remote Control Actor Modifier Bridge (`RemoteControlActorModifierBridge`)

Interface between the Remote Control, Actor Modifier and Property Animator plugins.

- **Path:** `Experimental\RemoteControlActorModifierBridge`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Status:** Beta
- **Modules:** `RemoteControlActorModifierBridge` (Editor)
- **Depends on:** `ActorModifierCore`, `OperatorStack`, `RemoteControl`, `PropertyAnimatorCore`

### Remote Control API (`RemoteControl`)

A suite of tools for controlling the Unreal Engine, both in Editor or at Runtime via a webserver. This allows users to control Unreal Engine remotely through HTTP or WebSockets requests. This functionality allows developers to control Unreal through 3rd party applications and web services.

- **Path:** `VirtualProduction\RemoteControl`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Modules:** `RemoteControl` (Runtime), `RemoteControlLogic` (Runtime), `WebRemoteControl` (Runtime), `RemoteControlCommon` (Runtime), `RemoteControlUI` (Editor), `RemoteControlProtocol` (Runtime), `RemoteControlProtocolWidgets` (Editor), `RemoteControlMultiUser` (UncookedOnly)
- **Depends on:** `WebSocketNetworking`, `RemoteControlInterception`, `ConcertSyncClient`

### Remote Control Interception API (`RemoteControlInterception`)

Plugin that allows to intercept Remote Control commands

- **Path:** `VirtualProduction\RemoteControlInterception`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Modules:** `RemoteControlInterception` (Runtime)

### Remote Control Protocol DMX (`RemoteControlProtocolDMX`)

Allows interactions between DMX and RemoteControl API.

- **Path:** `VirtualProduction\RemoteControlProtocolDMX`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Modules:** `RemoteControlProtocolDMX` (Runtime), `RemoteControlProtocolDMXEditor` (Editor)
- **Depends on:** `RemoteControl`, `DMXProtocol`, `DMXEngine`

### Remote Control Protocol MIDI (`RemoteControlProtocolMIDI`)

Allows interactions between MIDI and RemoteControl API.

- **Path:** `VirtualProduction\RemoteControlProtocolMIDI`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Modules:** `RemoteControlProtocolMIDI` (Runtime), `RemoteControlProtocolMIDIEditor` (Editor)
- **Depends on:** `RemoteControl`, `MIDIDevice`

### Remote Control Protocol OSC (`RemoteControlProtocolOSC`)

Allows interactions between OSC and RemoteControl API.

- **Path:** `VirtualProduction\RemoteControlProtocolOSC`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Modules:** `RemoteControlProtocolOSC` (Runtime)
- **Depends on:** `RemoteControl`, `OSC`

### Remote Control Web Interface (`RemoteControlWebInterface`)

Provides a web interface to control unreal engine via presets, requires nodejs to be installed

- **Path:** `VirtualProduction\RemoteControlWebInterface`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Modules:** `RemoteControlWebInterface` (Runtime)
- **Depends on:** `RemoteControl`

### TCP Messaging (`TcpMessaging`)

Adds a TCP connection based transport layer to the messaging sub-system for sending and receiving messages between networked computers and devices.

- **Path:** `Messaging\TcpMessaging`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Status:** Enabled by default
- **Modules:** `TcpMessaging` (Runtime)

### UDP Messaging (`UdpMessaging`)

Adds a UDP based transport and tunneling layer to the messaging sub-system for sending and receiving messages between networked computers and devices.

- **Path:** `Messaging\UdpMessaging`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Status:** Enabled by default
- **Modules:** `UdpMessaging` (RuntimeAndProgram)

## MetaHuman

### MetaHuman Animation Tools (`MetaHumanAnimationTools`)

Tooling for working with MetaHuman Animation data.

- **Path:** `MetaHuman\MetaHumanAnimationTools`
- **Version:** 1.0.0
- **Created by:** Epic Games, Inc.
- **Modules:** `MetaHumanAnimationSerialization` (Runtime), `MetaHumanAnimationSerializationEditor` (Editor)

### MetaHuman Animator (`MetaHuman`)

The official MetaHuman Unreal Engine toolkit

- **Path:** `MetaHuman\MetaHumanAnimator`
- **Version:** 5.0.0
- **Created by:** Epic Games, Inc.
- **Platforms:** Win64, Linux, Mac
- **Modules:** `MetaHumanCore` (Runtime), `MetaHumanCoreEditor` (Editor), `MetaHumanImageViewerEditor` (Editor), `MetaHumanPipeline` (Editor), `MetaHumanFaceContourTracker` (Runtime), `MetaHumanFaceContourTrackerEditor` (Editor), `MetaHumanIdentity` (Editor), `MetaHumanIdentityEditor` (Editor), `MetaHumanCaptureDataEditor` (Editor), `MetaHumanCaptureSource` (Editor), `MetaHumanFootageIngest` (Editor), `MetaHumanDepthGenerator` (Editor), `MetaHumanPerformance` (Editor), `MetaHumanSequencer` (Editor), `MetaHumanCaptureUtils` (Editor), `MetaHumanCaptureProtocolStack` (Editor), `MetaHumanToolkit` (Editor), `MetaHumanSpeech2Face` (Editor), `MetaHumanBatchProcessor` (Editor), `MetaHumanConfig` (Runtime), `MetaHumanConfigEditor` (Editor), `MetaHumanFaceAnimationSolver` (Runtime), `MetaHumanFaceAnimationSolverEditor` (Editor), `MetaHumanFaceFittingSolver` (Runtime), `MetaHumanFaceFittingSolverEditor` (Editor), `MetaHumanPlatform` (Runtime), `MetaHumanControlsConversionTest` (Editor), `MeshTrackerInterface` (Editor)
- **Depends on:** `RigLogic`, `NNERuntimeORT`, `MeshModelingToolset`, `ImgMedia`, `CaptureData`, `CaptureManagerEditor`, `ProceduralMeshComponent`, `MediaCompositing`, `CameraCalibrationCore`, `LensComponent`, `MediaIOFramework`, `PlatformCrypto`, `Interchange`, `LiveLinkHub`, `DNACalib`, `IKRig`, `PerformanceCaptureCore`, `MetaHumanCoreTech`, `MetaHumanSDK`

### MetaHuman Animator Calibration Diagnostics (`MetaHumanCalibrationDiagnostics`)

The official MetaHuman Calibration Diagnostics Unreal Engine toolkit

- **Path:** `Experimental\MetaHuman\MetaHumanCalibrationDiagnostics`
- **Version:** 1.0.0
- **Created by:** Epic Games, Inc.
- **Status:** Experimental
- **Platforms:** Win64, Linux, Mac
- **Modules:** `MetaHumanCalibrationDiagnostics` (Editor)
- **Depends on:** `MetaHumanCalibrationProcessing`

### MetaHuman Animator Calibration Processing (`MetaHumanCalibrationProcessing`)

The official MetaHuman Calibration Processing Unreal Engine toolkit

- **Path:** `MetaHuman\MetaHumanCalibrationProcessing`
- **Version:** 1.0.0
- **Created by:** Epic Games, Inc.
- **Platforms:** Win64, Linux, Mac
- **Modules:** `MetaHumanCalibrationGenerator` (Editor), `MetaHumanCalibrationLib` (Editor), `MetaHumanCalibrationCore` (Editor)
- **Depends on:** `ImgMedia`, `CaptureData`, `CameraCalibrationCore`, `LensComponent`, `CaptureManagerCore`, `OpenCV`, `RigLogic`, `MetaHumanCoreTech`

### MetaHuman Core Tech (`MetaHumanCoreTech`)

The core technology behind the MetaHuman Creator and MetaHuman Animator plugins.

- **Path:** `MetaHuman\MetaHumanCoreTechLib`
- **Version:** 1.0.0
- **Created by:** Epic Games, Inc.
- **Modules:** `MetaHumanCoreTechLib` (Editor), `MetaHumanCoreTech` (Runtime), `MetaHumanImageViewer` (Runtime), `MetaHumanCaptureData` (Runtime), `MetaHumanPipelineCore` (Editor), `MetaHumanBodyTrackerInterface` (Runtime)
- **Depends on:** `MeshModelingToolset`, `EditorScriptingUtilities`, `RigLogic`, `MetaHumanSDK`, `CaptureData`, `StreamingADA`, `MetaHumanCoreML`

### MetaHuman CoreML (`MetaHumanCoreML`)

CoreML models and dependencies for MetaHuman inference on Apple platforms.

- **Path:** `MetaHuman\MetaHumanCoreML`
- **Version:** 1.0.0
- **Created by:** Epic Games, Inc.
- **Platforms:** Mac, IOS, TVOS, VisionOS
- **Depends on:** `NNERuntimeCoreML`

### MetaHuman Creator (`MetaHumanCharacter`)

MetaHuman Character Asset Creator and Editor.

- **Path:** `MetaHuman\MetaHumanCharacter`
- **Version:** 1.0.0
- **Created by:** Epic Games, Inc.
- **Status:** Beta
- **Modules:** `MetaHumanCharacterEditor` (Editor), `MetaHumanCharacter` (Runtime), `MetaHumanCharacterPaletteEditor` (Editor), `MetaHumanCharacterPalette` (Runtime), `MetaHumanDefaultPipeline` (Runtime), `MetaHumanDefaultEditorPipeline` (Editor), `MetaHumanCharacterMigrationEditor` (Editor)
- **Depends on:** `MeshModelingToolset`, `EditorScriptingUtilities`, `AppleARKit`, `AppleARKitFaceSupport`, `LiveLink`, `LiveLinkControlRig`, `RigLogic`, `MetaHumanSDK`, `HairStrands`, `Dataflow`, `MetaHuman`, `TextureGraph`, `ChaosClothAsset`, `ChaosClothAssetEditorCore`, `ChaosOutfitAsset`, `PerformanceCaptureCore`, `IKRig`, `PluginUtils`, `ScriptableToolsFramework`, `GeometryScripting`

### MetaHuman Creator - UAF support (`MetaHumanCharacterUAF`)

UAF (Unreal Animation Framework) support for MetaHuman Creator

- **Path:** `Experimental\MetaHuman\MetaHumanCharacterUAF`
- **Version:** 0.0.1
- **Created by:** Epic Games Inc.
- **Status:** Experimental
- **Modules:** `MetaHumanCharacterUAFEditor` (Editor)
- **Depends on:** `UAF`, `UAFAnimGraph`, `UAFControlRig`, `RigLogicUAF`, `MetaHumanCharacter`

### MetaHuman Crowd (`MetaHumanCrowd`)

Support for crowds of MetaHumans

- **Path:** `MetaHuman\MetaHumanCrowd`
- **Version:** 1.0.0
- **Created by:** Epic Games, Inc.
- **Status:** Experimental
- **Modules:** `MetaHumanCrowd` (Runtime), `MetaHumanCrowdEditor` (Editor)
- **Depends on:** `MetaHumanCharacter`, `HairStrands`, `Dataflow`, `ChaosClothAsset`, `ChaosOutfitAsset`, `MassAI`, `MassCrowd`, `Mover`, `MoverIntegrations`, `MassGameplay`, `SmartObjects`, `SlateIM`

### MetaHuman Generator (`MetaHumanGenerator`)

Simplified MetaHuman toolset for AI-driven character creation and editing

- **Path:** `Experimental\Toolsets\MetaHumanGenerator`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Status:** Experimental
- **Modules:** `MetaHumanGenerator` (Editor)
- **Depends on:** `MetaHumanCharacter`, `MetaHumanCoreTech`, `MetaHumanSDK`, `ToolsetRegistry`

### MetaHuman Live Link (`MetaHumanLiveLink`)

Live Link sources and associated utilities for streaming real time MetaHuman animation data.

- **Path:** `MetaHuman\MetaHumanLiveLink`
- **Version:** 1.0.0
- **Created by:** Epic Games, Inc.
- **Modules:** `MetaHumanLiveLinkSource` (Runtime), `MetaHumanLiveLinkSourceEditor` (Editor), `LiveLinkFaceSource` (Runtime), `LiveLinkFaceSourceEditor` (Editor), `LiveLinkFaceDiscovery` (Runtime), `MetaHumanLocalLiveLinkSource` (Runtime), `MetaHumanLocalLiveLinkSourceEditor` (Editor)
- **Depends on:** `LiveLink`, `LiveLinkHub`, `MediaFrameworkUtilities`, `CaptureManagerCore`, `MetaHumanCoreTech`, `NNERuntimeORT`

### MetaHuman SDK (`MetaHumanSDK`)

Utilities and tools for working with MetaHumans in Unreal Engine.

- **Path:** `MetaHuman\MetaHumanSDK`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Status:** Enabled by default
- **Modules:** `MetaHumanSDKEditor` (Editor), `MetaHumanSDKRuntime` (Runtime), `InterchangeDNA` (Editor)
- **Depends on:** `EditorScriptingUtilities`, `ControlRig`, `HairStrands`, `RigLogic`, `Interchange`, `EOSShared`

## Misc

### AES GCM network packet handler (`AESGCMHandlerComponent`)

Provides a packet handler component to do AES GCM encryption and decryption.

- **Path:** `Runtime\PacketHandlers\AESGCMHandlerComponent`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Modules:** `AESGCMHandlerComponent` (Runtime)
- **Depends on:** `PlatformCrypto`

### AES network packet handler (`AESHandlerComponent`)

Provides a packet handler component to do AES encryption and decryption.

- **Path:** `Runtime\PacketHandlers\AESHandlerComponent`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Modules:** `AESHandlerComponent` (Runtime)
- **Depends on:** `PlatformCrypto`

### Color Grading (`ColorGrading`)

Adds a panel with detailed color grading controls

- **Path:** `Editor\ColorGrading`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Status:** Enabled by default
- **Modules:** `ColorGradingEditor` (Editor)
- **Depends on:** `ObjectMixer`

### Data Charts (`DataCharts`)

Generate charts based on data tables

- **Path:** `VirtualProduction\DataCharts`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Status:** Beta
- **Modules:** `DataCharts` (Runtime), `DataChartsEditor` (Editor)

### DMX Modular Features (`DMXModularFeatures`)

Modular Features for DMX

- **Path:** `VirtualProduction\DMX\DMXModularFeatures`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Modules:** `DMXFixtureActorInterface` (Runtime)

### DTLS network packet handler (`DTLSHandlerComponent`)

Provides a packet handler component to do DTLS encryption and decryption.

- **Path:** `Runtime\PacketHandlers\DTLSHandlerComponent`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Status:** Experimental
- **Modules:** `DTLSHandlerComponent` (Runtime)

### Experimental WebSocket Networking Plugin (`WebSocketNetworking`)

WebSocket Networking - NOTE: MUST disable all other existing NetDriverDefinitions in order to use WebSocketNetDriver. ALSO: MUST disable all PackHandlerComponents not supported by HTML5/Websockets (e.g. SteamAuthComponentModuleInterface)

- **Path:** `Experimental\WebSocketNetworking`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Modules:** `WebSocketNetworking` (Runtime)

### Global Configuration Data (`GlobalConfigurationData`)

A system that is used to query configuration data that can come from many different sources without knowing specifically which one.

- **Path:** `Experimental\GlobalConfigurationData`
- **Version:** 0.1
- **Created by:** Epic Games, Inc.
- **Status:** Enabled by default, Experimental
- **Modules:** `GlobalConfigurationData` (Runtime), `GlobalConfigurationDataCore` (Runtime)

### JSON Web Token Plugin (`JWT`)

An API for working with JSON Web Token (JWT) data.

- **Path:** `Experimental\JWT`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Modules:** `JWT` (Runtime)
- **Depends on:** `PlatformCrypto`

### Live Link Over nDisplay (`LiveLinkOverNDisplay`)

LiveLink subjects synchronization for nDisplay setup

- **Path:** `Runtime\LiveLinkOvernDisplay`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Platforms:** Win64, Linux
- **Modules:** `LiveLinkOverNDisplay` (Runtime)
- **Depends on:** `nDisplay`

### Mac Graphics Switching (`MacGraphicsSwitching`)

Provides support for switching between multiple graphics devices on macOS.

- **Path:** `Editor\MacGraphicsSwitching`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Status:** Enabled by default
- **Modules:** `MacGraphicsSwitching` (Editor)

### nDisplay

Support for synchronized clustered rendering using multiple PCs in mono or stereo

- **Path:** `Runtime\nDisplay`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Platforms:** Win64, Linux
- **Modules:** `DisplayCluster` (Runtime), `DisplayClusterFillDerivedDataCache` (Editor), `DisplayClusterEditor` (Editor), `DisplayClusterProjection` (Runtime), `DisplayClusterWarp` (Runtime), `DisplayClusterShaders` (Runtime), `DisplayClusterMessageInterception` (Runtime), `DisplayClusterConfiguration` (Runtime), `DisplayClusterOperator` (Editor), `DisplayClusterConfigurator` (Editor), `DisplayClusterLightCardEditor` (Editor), `DisplayClusterLightCardEditorShaders` (Runtime), `DisplayClusterScenePreview` (Runtime), `DisplayClusterColorGrading` (Editor), `DisplayClusterDetails` (Editor), `DisplayClusterStageMonitoring` (Runtime), `DisplayClusterRemoteControlInterceptor` (Runtime), `DisplayClusterMedia` (Runtime), `DisplayClusterMediaEditor` (Editor), `DisplayClusterMonitor` (Runtime), `DisplayClusterMonitorEditor` (Editor), `DisplayClusterMultiUser` (UncookedOnly), `DisplayClusterTests` (UncookedOnly), `DisplayClusterMoviePipeline` (UncookedOnly), `DisplayClusterMoviePipelineEditor` (Editor), `SharedMemoryMedia` (Runtime), `SharedMemoryMediaEditor` (Editor), `DisplayClusterReplication` (Runtime)
- **Depends on:** `ColorCorrectRegions`, `ColorGrading`, `ConcertSyncClient`, `EngineAssetDefinitions`, `EnhancedInput`, `MediaIOFramework`, `NDIMedia`, `nDisplayModularFeatures`, `OpenCV`, `ProceduralMeshComponent`, `RemoteControlInterception`, `MediaPlayerEditor`, `MovieRenderPipeline`, `OnlineSubsystem`, `OnlineSubsystemUtils`, `CompositeCore`

### nDisplay Modular Features (`nDisplayModularFeatures`)

Modular Features for nDisplay

- **Path:** `Runtime\nDisplayModularFeatures`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Status:** Beta
- **Modules:** `DisplayClusterLightCardExtender` (Runtime), `DisplayClusterModularFeaturesEditor` (Editor)

### Platform Cryptography Plugin (`PlatformCrypto`)

Exposes a unified API for cryptography functionality provided by the platform, if available. Otherwise, interfaces with OpenSSL.

- **Path:** `Experimental\PlatformCrypto`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Status:** Enabled by default
- **Modules:** `PlatformCrypto` (RuntimeAndProgram), `PlatformCryptoTypes` (RuntimeAndProgram), `PlatformCryptoContext` (RuntimeAndProgram)

### RigVM

Provides frontend and backend for the RigVM visual programming language and runtime

- **Path:** `Runtime\RigVM`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Status:** Enabled by default
- **Modules:** `RigVM` (Runtime), `RigVMDeveloper` (UncookedOnly), `RigVMEditor` (Editor)
- **Depends on:** `GameplayInsights`, `Scribble`, `PythonScriptPlugin`

### Sun Position Calculator (`SunPosition`)

Calculates the sun position based on latitude/longitude and date/time.

- **Path:** `Runtime\SunPosition`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Modules:** `SunPosition` (Runtime)

### Viewport Widget Overlay (`ViewportWidgetOverlay`)

Adds a utility for overlaying a widget in the viewport.

- **Path:** `VirtualProduction\ViewportWidgetOverlay`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Modules:** `ViewportWidgetOverlay` (Runtime)

### Warp Utils (`WarpUtils`)

PFM/MPCDI generation & visualization

- **Path:** `Runtime\WarpUtils`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Status:** Beta
- **Modules:** `PFMExporter` (Runtime), `WarpUtils` (Runtime)

### Wizard for mobile packaging scenarios (`MobileLauncherProfileWizard`)

Wizard for mobile packaging scenarios

- **Path:** `Editor\MobileLauncherProfileWizard`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Status:** Enabled by default
- **Modules:** `MobileLauncherProfileWizard` (Editor)

## Mixed Reality

### XRVisualization

Visualization Library for XR HMDs and controllers

- **Path:** `Runtime\XR\XRVisualization`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Status:** Beta
- **Modules:** `XRVisualization` (Runtime)
- **Depends on:** `XRBase`, `ProceduralMeshComponent`

## ML

### NNEModelTests

Infrastructure to import and add neural network model tests to automation tests that run on different NNE runtimes.

- **Path:** `Experimental\NNE\NNEModelTests`
- **Version:** 0.1
- **Created by:** Epic Games, Inc.
- **Status:** Experimental
- **Docs:** https://dev.epicgames.com/community/learning/courses/e7w/unreal-engine-neural-network-engine-nne
- **Modules:** `NNEModelTests` (Runtime), `NNEModelTestsEditor` (Editor)

### NNERuntimeCoreML

CoreML backed runtime for the Neural Network Engine (NNE).

- **Path:** `Experimental\NNERuntimeCoreML`
- **Version:** 0.1
- **Created by:** Epic Games, Inc.
- **Status:** Experimental
- **Docs:** https://dev.epicgames.com/community/learning/courses/e7w/unreal-engine-neural-network-engine-nne
- **Modules:** `NNERuntimeCoreMLEditor` (Editor), `NNERuntimeCoreML` (RuntimeAndProgram), `NNERuntimeCoreMLUtils` (RuntimeAndProgram)

### NNERuntimeIREE

A runtime implementing the Neural Network Engine (NNE) API which is based on IREE, MLIR and LLVM and compiles neural networks directly to game code.

- **Path:** `Experimental\NNERuntimeIREE`
- **Version:** 0.1
- **Created by:** Epic Games, Inc.
- **Status:** Experimental
- **Modules:** `IREETracing` (Runtime), `IREEUtils` (Runtime), `IREEDriverRDG` (Runtime), `NNERuntimeIREE` (Runtime), `NNERuntimeIREEEditor` (Editor), `NNERuntimeIREEShader` (Runtime)

### NNERuntimeORT

ONNX Runtime backed runtime for the Neural Network Engine (NNE), accelerated by the CPU and DirectML execution providers.

- **Path:** `NNE\NNERuntimeORT`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Status:** Beta
- **Docs:** https://dev.epicgames.com/community/learning/courses/e7w/unreal-engine-neural-network-engine-nne
- **Modules:** `NNERuntimeORT` (RuntimeAndProgram)

### NNERuntimeRDG

A runtime implementing the Neural Network Engine (NNE) API, using the Render Dependency Graph (RDG).

- **Path:** `Experimental\NNERuntimeRDG`
- **Version:** 0.1
- **Created by:** Epic Games, Inc.
- **Status:** Experimental
- **Modules:** `NNEHlslShaders` (RuntimeAndProgram), `NNERuntimeRDG` (RuntimeAndProgram), `NNERuntimeRDGData` (RuntimeAndProgram), `NNERuntimeRDGUtils` (EditorAndProgram)

## Mobile

### Mobile Location Services - Android Implementation (`LocationServicesAndroidImpl`)

Android implementation for blueprint access for location data from mobile devices

- **Path:** `Runtime\LocationServicesAndroidImpl`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Modules:** `LocationServicesAndroidEditor` (Editor), `LocationServicesAndroidImpl` (Runtime)
- **Depends on:** `LocationServicesBPLibrary`, `AndroidPermission`

### Mobile Location Services - IOS Implementation (`LocationServicesIOSImpl`)

IOS implementation for blueprint access for location data from mobile devices

- **Path:** `Runtime\LocationServicesIOSImpl`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Modules:** `LocationServicesIOSEditor` (Editor), `LocationServicesIOSImpl` (Runtime)
- **Depends on:** `LocationServicesBPLibrary`

### Mobile Location Services Blueprints Library (`LocationServicesBPLibrary`)

Common interface for blueprint access for location data from mobile devices

- **Path:** `Runtime\LocationServicesBPLibrary`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Status:** Enabled by default
- **Modules:** `LocationServicesBPLibrary` (Runtime)

### Mobile Patching Utilities (`MobilePatchingUtils`)

Blueprint exposed functionality for downloading and patching content on mobile platforms

- **Path:** `Runtime\MobilePatchingUtils`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Status:** Enabled by default
- **Modules:** `MobilePatchingUtils` (Runtime)

### Optional Mobile Features Blueprint Library (`OptionalMobileFeaturesBPLibrary`)

Gives blueprint access to Sound Volume, Battery Charge Level, and System Temperature for Android and iOS devices

- **Path:** `Runtime\OptionalMobileFeaturesBPLibrary`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Modules:** `OptionalMobileFeaturesBPLibrary` (Runtime)

### ReplayKit for iOS (`IOSReplayKit`)

Support for local recording and broadcasting using ReplayKit

- **Path:** `Runtime\IOSReplayKit`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Modules:** `IOSReplayKit` (Runtime)

## Movie Capture

### Panoramic Capture (`PanoramicCapture`)

A plugin to capture a sequence of panoramic images in monoscopic or stereoscopic (top/bottom).

- **Path:** `Experimental\PanoramicCapture`
- **Version:** Alpha
- **Created by:** Kite & Lightning
- **Modules:** `PanoramicCapture` (UncookedOnly)

## Movie Players

### Media Movie Streamer (`MediaMovieStreamer`)

Movie Streamer using MediaFramework.

- **Path:** `Media\MediaMovieStreamer`
- **Version:** 0.1
- **Created by:** Epic Games, Inc.
- **Status:** Beta
- **Docs:** https://docs.unrealengine.com/en-US/Engine/MediaFramework/Overview
- **Modules:** `MediaMovieStreamer` (Runtime)

## Mutable

### Mutable Clothing (`MutableClothing`)

Adds Mutable functionality to work with clothing

- **Path:** `Experimental\MutableClothing`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Status:** Experimental
- **Modules:** `MutableClothing` (Runtime)
- **Depends on:** `Mutable`

## Networking

### Concert - Main (`ConcertMain`)

Allow collaborative multi-users sessions in the Editor

- **Path:** `Developer\Concert\ConcertMain`
- **Version:** 0.2
- **Created by:** Epic Games, Inc.
- **Status:** Beta
- **Modules:** `Concert` (UncookedOnly), `ConcertClient` (UncookedOnly), `ConcertServer` (UncookedOnly), `ConcertTransport` (UncookedOnly)

### Concert Replication Scripting (`ConcertReplicationScripting`)

Exposes Concert Replication types for scripting, e.g. in Blueprints

- **Path:** `Developer\Concert\ConcertScripting\ConcertReplicationScripting`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Modules:** `ConcertReplicationScripting` (Runtime), `ConcertReplicationScriptingEditor` (Editor)
- **Depends on:** `ConcertSharedSlate`, `ConcertSyncCore`

### Concert Shared Slate (`ConcertClientSharedSlate`)

Contains UI that is shared by client UI modules only

- **Path:** `Developer\Concert\ConcertUI\ConcertClientSharedSlate`
- **Version:** 0.1
- **Created by:** Epic Games, Inc.
- **Status:** Beta
- **Modules:** `ConcertClientSharedSlate` (UncookedOnly)
- **Depends on:** `ConcertMain`, `ConcertSharedSlate`, `ConcertSyncCore`, `ConcertSyncClient`

### Concert Shared Slate (`ConcertSharedSlate`)

Contains UI that is shared for server and client UI modules

- **Path:** `Developer\Concert\ConcertUI\ConcertSharedSlate`
- **Version:** 0.2
- **Created by:** Epic Games, Inc.
- **Status:** Beta
- **Modules:** `ConcertSharedSlate` (UncookedOnly)
- **Depends on:** `ConcertMain`, `ConcertSyncCore`

### Concert Sync - Client (`ConcertSyncClient`)

Client plugin to enables multi-users editor sessions when connecting to a Concert Server

- **Path:** `Developer\Concert\ConcertSync\ConcertSyncClient`
- **Version:** 0.2
- **Created by:** Epic Games, Inc.
- **Status:** Beta
- **Modules:** `ConcertSyncClient` (UncookedOnly)
- **Depends on:** `ConcertSyncCore`, `ConcertMain`, `FileSandbox`

### Concert Sync - Server (`ConcertSyncServer`)

Server plugin to enables multi-users editor sessions

- **Path:** `Developer\Concert\ConcertSync\ConcertSyncServer`
- **Version:** 0.2
- **Created by:** Epic Games, Inc.
- **Status:** Beta
- **Modules:** `ConcertSyncServer` (UncookedOnly)
- **Depends on:** `ConcertMain`, `ConcertSyncCore`

### Concert Sync - Test (`ConcertSyncTest`)

Plugin to enables multi-users tests

- **Path:** `Developer\Concert\ConcertSync\ConcertSyncTest`
- **Version:** 0.2
- **Created by:** Epic Games, Inc.
- **Status:** Beta
- **Modules:** `ConcertSyncTest` (UncookedOnly)
- **Depends on:** `ConcertClientSharedSlate`, `ConcertSharedSlate`, `ConcertSyncClient`, `ConcertSyncServer`

### Concert Sync Core (`ConcertSyncCore`)

Shared plugin for Concert Sync client and server plugins

- **Path:** `Developer\Concert\ConcertSync\ConcertSyncCore`
- **Version:** 0.2
- **Created by:** Epic Games, Inc.
- **Status:** Beta
- **Modules:** `ConcertSyncCore` (UncookedOnly)
- **Depends on:** `ConcertMain`, `SQLiteCore`

### ConcertInsightsClient

Extends status bar so you can start a synchronized trace on all connected Concert endpoints.

- **Path:** `Developer\Concert\ConcertInsights\ConcertInsightsClient`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Status:** Experimental
- **Modules:** `ConcertInsightsClient` (Editor)
- **Depends on:** `ConcertInsightsCore`, `ConcertSharedSlate`, `ConcertSyncClient`, `TraceUtilities`

### ConcertInsightsCore

Shared logic for starting synchronized tracing

- **Path:** `Developer\Concert\ConcertInsights\ConcertInsightsCore`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Status:** Experimental
- **Modules:** `ConcertInsightsCore` (EditorAndProgram)
- **Depends on:** `ConcertMain`

### ConcertInsightsServer

Listens for requests of clients to start synchronized tracing, which is initiated in the ConcertInsightsClient plugin.

- **Path:** `Developer\Concert\ConcertInsights\ConcertInsightsServer`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Status:** Experimental
- **Modules:** `ConcertInsightsServer` (Program)
- **Depends on:** `ConcertInsightsCore`, `ConcertSyncServer`

### ConcertInsightsVisualizer

Analyses and provides visualization widgets for Concert message types in Unreal Insights.

- **Path:** `Developer\Concert\ConcertInsights\ConcertInsightsVisualizer`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Status:** Experimental
- **Modules:** `ConcertInsightsVisualizer` (EditorAndProgram)

### Iris

Iris networking.

- **Path:** `Experimental\Iris`
- **Version:** 0.1
- **Created by:** Epic Games, Inc.
- **Status:** Beta
- **Modules:** `Iris` (Runtime)

### Multi User Server (`MultiUserServer`)

Visualizes the multi-user server

- **Path:** `Developer\Concert\ConcertApp\MultiUserServer`
- **Version:** 0.2
- **Created by:** Epic Games, Inc.
- **Status:** Beta
- **Modules:** `MultiUserServer` (UncookedOnly)
- **Depends on:** `ConcertMain`, `ConcertSharedSlate`, `ConcertSyncCore`, `ConcertSyncServer`

### Multi-server Replication (`MultiServerReplication`)

Code to help facilitate connecting multiple UE server processes to each other.

- **Path:** `Runtime\MultiServerReplication`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Status:** Experimental
- **Modules:** `MultiServerReplication` (Runtime), `MultiServerConfiguration` (Runtime)
- **Depends on:** `OnlineSubsystemUtils`

### Netcode Unit Test (`NetcodeUnitTest`)

A unit testing framework for testing the Unreal Engine netcode, primarily for bugs and exploits

- **Path:** `NetcodeUnitTest\NetcodeUnitTest`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Modules:** `NetcodeUnitTest` (UncookedOnly)

### Netcode Unit Test - Unreal Engine (`NUTUnrealEngine`)

Exploit unit tests for Unreal Engine and some base Unreal Engine games, based on the Netcode Unit Test framework

- **Path:** `NetcodeUnitTest\NUTUnrealEngine`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Modules:** `NUTUnrealEngine` (UncookedOnly)
- **Depends on:** `NetcodeUnitTest`

### Replication System Test Plugin (`ReplicationSystemTestPlugin`)

Unit and functional tests for the network replication system.

- **Path:** `Runtime\ReplicationSystemTestPlugin`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Modules:** `ReplicationSystemTestPlugin` (UncookedOnly)

### Steam Sockets (`SteamSockets`)

New Steamworks Networking code that supports the SteamSockets interface. NOTE: This plugin is only compatible with the SteamSockets Netdriver. It will not work if the proper netdriver definitions have not been set.

- **Path:** `Runtime\Steam\SteamSockets`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Modules:** `SteamSockets` (Runtime)
- **Depends on:** `OnlineSubsystem`, `OnlineSubsystemSteam`, `SteamShared`

## Online

### Online Framework Common (`OnlineFrameworkCommon`)

Common functionality for Online Frameworks

- **Path:** `Online\OnlineFrameworkCommon`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Status:** Beta
- **Modules:** `OnlineFrameworkCommon` (Runtime)
- **Depends on:** `OnlineServices`, `OnlineServicesNull`, `OnlineServicesOSSAdapter`

## Online Platform

### Chunk Downloader (`ChunkDownloader`)

Implements a streaming install client

- **Path:** `Runtime\ChunkDownloader`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Status:** Enabled by default
- **Modules:** `ChunkDownloader` (Runtime)

### EOS Overlay Input Provider (`EOSOverlayInputProvider`)

Responsible for providing input forwarding to the EOSSDK Overlay.

- **Path:** `Online\EOSOverlayInputProvider`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Modules:** `EOSOverlayInputProvider` (ClientOnlyNoCommandlet)
- **Depends on:** `EOSShared`

### EOS Shared (`EOSShared`)

Responsible for init/shutdown of the EOSSDK runtime library.

- **Path:** `Online\EOSShared`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Modules:** `EOSShared` (Runtime)
- **Depends on:** `SteamShared`

### EOS Voice Chat (`EOSVoiceChat`)

IVoiceChat integration of the EOS Voice service

- **Path:** `Online\VoiceChat\EOSVoiceChat`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Modules:** `EOSVoiceChat` (ClientOnlyNoCommandlet)
- **Depends on:** `EOSShared`, `VoiceChat`

### Firebase

Support for remote notifications using Firebase

- **Path:** `Runtime\Firebase`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Platforms:** Android, IOS
- **Modules:** `Firebase` (Runtime)

### GDK Net Driver (`GDKNetDriver`)

Net driver for GDK platforms

- **Path:** `Online\Microsoft\GDKNetDriver`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Platforms:** Win64
- **Modules:** `GDKNetDriver` (RuntimeNoCommandlet)
- **Depends on:** `OnlineSubsystemUtils`

### Google Cloud Messaging (`GoogleCloudMessaging`)

Support for remote notifications using Google Cloud Messaging

- **Path:** `Runtime\GoogleCloudMessaging`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Status:** Enabled by default
- **Modules:** `GoogleCloudMessaging` (Runtime)

### HTTP Chunk Installer (`HTTPChunkInstaller`)

Implements a streaming install client

- **Path:** `Runtime\HTTPChunkInstaller`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Modules:** `HTTPChunkInstaller` (Runtime)

### Online Base (`OnlineBase`)

Shared code online subsystem (OSSv1) and online service (OSSv2) interfaces.

- **Path:** `Online\OnlineBase`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Status:** Enabled by default
- **Modules:** `OnlineBase` (Runtime)

### Online Framework Plugin (`OnlineFramework`)

Shared code for interacting with online gameplay services.

- **Path:** `Online\OnlineFramework`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Modules:** `Qos` (Runtime), `Party` (Runtime), `Lobby` (Runtime), `PatchCheck` (Runtime), `Hotfix` (Runtime), `Rejoin` (Runtime), `PlayTimeLimit` (Runtime), `LoginFlow` (ClientOnly)
- **Depends on:** `OnlineFrameworkCommon`, `OnlineSubsystem`, `OnlineSubsystemUtils`, `OnlineServicesOSSAdapter`, `OnlineSubsystemGDK`

### Online Services (`OnlineServices`)

Shared code for interacting with online services implementations.

- **Path:** `Online\OnlineServices`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Modules:** `OnlineServicesInterface` (Runtime), `OnlineServicesCommon` (Runtime), `OnlineServicesCommonEngineUtils` (Runtime)
- **Depends on:** `OnlineBase`

### Online Services EOS (`OnlineServicesEOS`)

Online Services implementation for EOS Account and Game services.

- **Path:** `Online\OnlineServicesEOS`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Modules:** `OnlineServicesEOS` (Runtime)
- **Depends on:** `OnlineServices`, `OnlineServicesEOSGS`, `EOSShared`

### Online Services EOS (Game Services) (`OnlineServicesEOSGS`)

Online Services implementation for EOS Game services only.

- **Path:** `Online\OnlineServicesEOSGS`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Modules:** `OnlineServicesEOSGS` (Runtime)
- **Depends on:** `OnlineServicesEpicCommon`, `OnlineServices`, `EOSShared`, `SocketSubsystemEOS`

### Online Services Epic Common (`OnlineServicesEpicCommon`)

Common Online Services implementation with shared funcionality between Epic Account Services and Epic Game Services.

- **Path:** `Online\OnlineServicesEpicCommon`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Modules:** `OnlineServicesEpicCommon` (Runtime)
- **Depends on:** `OnlineServices`, `EOSShared`

### Online Services Null (`OnlineServicesNull`)

Online Services implementation without an external service.

- **Path:** `Online\OnlineServicesNull`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Modules:** `OnlineServicesNull` (Runtime)
- **Depends on:** `OnlineServices`, `OnlineSubsystem`, `OnlineSubsystemUtils`

### Online Services OSS Adapter (`OnlineServicesOSSAdapter`)

Online Services adapter for Online Subsystem implementations.

- **Path:** `Online\OnlineServicesOSSAdapter`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Modules:** `OnlineServicesOSSAdapter` (Runtime)
- **Depends on:** `OnlineServices`, `OnlineSubsystem`

### Online Services Xbox Live (`OnlineServicesXbl`)

Online Services implementation for Xbox Live.

- **Path:** `Online\Microsoft\OnlineServicesXbl`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Platforms:** Win64
- **Modules:** `OnlineServicesXbl` (RuntimeNoCommandlet)
- **Depends on:** `OnlineServices`

### Online Subsystem (`OnlineSubsystem`)

Shared code for interacting online subsystem implementations.

- **Path:** `Online\OnlineSubsystem`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Status:** Enabled by default
- **Modules:** `OnlineSubsystem` (Runtime)
- **Depends on:** `OnlineBase`

### Online Subsystem Amazon (`OnlineSubsystemAmazon`)

Access to Amazon platform

- **Path:** `Online\OnlineSubsystemAmazon`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Modules:** `OnlineSubsystemAmazon` (Runtime)
- **Depends on:** `OnlineSubsystem`

### Online Subsystem Apple (`OnlineSubsystemApple`)

Access to Sign in with Apple platform

- **Path:** `Online\OnlineSubsystemApple`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Platforms:** Mac, IOS, TVOS
- **Modules:** `OnlineSubsystemApple` (Runtime)
- **Depends on:** `OnlineSubsystem`

### Online Subsystem EOS (`OnlineSubsystemEOS`)

Online Subsystem for Epic Online Services

- **Path:** `Online\OnlineSubsystemEOS`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Modules:** `OnlineSubsystemEOS` (Runtime)
- **Depends on:** `OnlineSubsystem`, `OnlineSubsystemUtils`, `EOSShared`, `EOSVoiceChat`, `SocketSubsystemEOS`, `EOSOverlayInputProvider`, `VoiceChat`

### Online Subsystem Facebook (`OnlineSubsystemFacebook`)

Access to Facebook platform

- **Path:** `Online\OnlineSubsystemFacebook`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Modules:** `OnlineSubsystemFacebook` (Runtime)
- **Depends on:** `OnlineSubsystem`

### Online Subsystem GDK (`OnlineSubsystemGDK`)

Access to GDK platform

- **Path:** `Online\Microsoft\OnlineSubsystemGDK`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Platforms:** Win64
- **Modules:** `OnlineSubsystemGDK` (RuntimeNoCommandlet)
- **Depends on:** `OnlineSubsystem`, `OnlineSubsystemUtils`, `GDKNetDriver`, `PlayFabParty`

### Online Subsystem Google (`OnlineSubsystemGoogle`)

Access to Google platform

- **Path:** `Online\OnlineSubsystemGoogle`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Modules:** `OnlineSubsystemGoogle` (Runtime)
- **Depends on:** `OnlineSubsystem`

### Online Subsystem GooglePlay (`OnlineSubsystemGooglePlay`)

Access to GooglePlay platform

- **Path:** `Online\Android\OnlineSubsystemGooglePlay`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Status:** Enabled by default
- **Platforms:** Android
- **Modules:** `OnlineSubsystemGooglePlay` (Runtime)
- **Depends on:** `OnlineSubsystem`, `AndroidPermission`

### Online Subsystem iOS (`OnlineSubsystemIOS`)

Access to iOS platform

- **Path:** `Online\IOS\OnlineSubsystemIOS`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Status:** Enabled by default
- **Platforms:** IOS, TVOS
- **Modules:** `OnlineSubsystemIOS` (Runtime)
- **Depends on:** `OnlineSubsystem`

### Online Subsystem NULL (`OnlineSubsystemNull`)

Access to NULL platform

- **Path:** `Online\OnlineSubsystemNull`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Status:** Enabled by default
- **Modules:** `OnlineSubsystemNull` (Runtime)
- **Depends on:** `OnlineSubsystem`, `OnlineSubsystemUtils`

### Online Subsystem Steam (`OnlineSubsystemSteam`)

Access to Steam platform

- **Path:** `Online\OnlineSubsystemSteam`
- **Version:** 1.2
- **Created by:** Epic Games, Inc.
- **Modules:** `OnlineSubsystemSteam` (Runtime)
- **Depends on:** `OnlineSubsystem`, `OnlineSubsystemUtils`, `SteamShared`

### Online Subsystem Tencent (`OnlineSubsystemTencent`)

Access to Tencent platform

- **Path:** `Online\OnlineSubsystemTencent`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Modules:** `OnlineSubsystemTencent` (Runtime)
- **Depends on:** `OnlineSubsystem`, `OnlineSubsystemUtils`, `OnlineFramework`

### Online Subsystem Utils (`OnlineSubsystemUtils`)

Shared code for interacting online service and online subsystem implementations.

- **Path:** `Online\OnlineSubsystemUtils`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Status:** Enabled by default
- **Modules:** `OnlineSubsystemUtils` (Runtime), `OnlineBlueprintSupport` (UncookedOnly)
- **Depends on:** `OnlineSubsystem`, `OnlineServices`

### PlayFab Party (`PlayFabParty`)

PlayFab Party Socket Subsystem plugin

- **Path:** `Online\Microsoft\PlayFabParty`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Platforms:** Win64
- **Modules:** `PlayFabParty` (RuntimeNoCommandlet)
- **Depends on:** `OnlineSubsystemUtils`

### Socket Subsystem EOS (`SocketSubsystemEOS`)

Responsible for management of EOS P2P Socket connections.

- **Path:** `Online\SocketSubsystemEOS`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Modules:** `SocketSubsystemEOS` (RuntimeNoCommandlet)
- **Depends on:** `OnlineSubsystemUtils`, `EOSShared`

### Socket Subsystem Steam (IP) (`SocketSubsystemSteamIP`)

Responsible for Steam net connections between users. Does NOT use NAT punchthrough, use the SteamSockets plugin for P2P support

- **Path:** `Online\SocketSubsystemSteamIP`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Modules:** `SocketSubsystemSteamIP` (RuntimeNoCommandlet)
- **Depends on:** `OnlineSubsystemUtils`, `SteamShared`

### Steam Shared Module (`SteamShared`)

Shared module loader for the Steam API

- **Path:** `Runtime\Steam\SteamShared`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Modules:** `SteamShared` (Runtime)

### Voice Chat Interface (`VoiceChat`)

Voice Chat Interface

- **Path:** `Online\VoiceChat\VoiceChat`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Modules:** `VoiceChat` (ClientOnly)

### Web Authentication Plugin (`WebAuth`)

Access to Web Authenticated Sessions.

- **Path:** `Online\WebAuth`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Modules:** `WebAuth` (Runtime)

## Other

### 5.8 Gizmo Testing (`EditorTRSGizmo`)

A temporary plugin for New TRS Gizmo work

- **Path:** `Experimental\EditorTRSGizmo`
- **Version:** 1.0
- **Status:** Enabled by default, Experimental
- **Modules:** `EditorTRSGizmoTests` (Editor)

### AI Assistant (`AIAssistant`)

- **Path:** `Experimental\AIAssistant`
- **Version:** 1.0
- **Status:** Experimental
- **Modules:** `AIAssistant` (Editor)
- **Depends on:** `PythonScriptPlugin`, `EditorScriptingUtilities`, `ToolsetRegistry`

### All Toolsets (`AllToolsets`)

Aggregator plugin that depends on all Toolsets plugins.

- **Path:** `Experimental\Toolsets\AllToolsets`
- **Version:** 1.0
- **Status:** Experimental
- **Depends on:** `AIModuleToolset`, `AnimationAssistantToolset`, `AutomationTestToolset`, `ConfigSettingsToolset`, `ConversationToolset`, `DataRegistryToolset`, `DataflowAgent`, `EditorToolset`, `GameFeaturesToolset`, `GameplayTagsToolset`, `GASToolsets`, `MCPClientToolset`, `NiagaraToolsets`, `PCGToolset`, `PhysicsToolsets`, `PluginToolset`, `SemanticSearchToolset`, `SlateInspectorToolset`, `StateTreeToolset`, `UMGToolSet`, `WorldConditionsToolset`

### AnimationAssistantToolset

Toolset for Animation Systems

- **Path:** `Experimental\Toolsets\AnimationAssistantToolset`
- **Version:** 1.0
- **Created by:** Epic Games
- **Status:** Experimental
- **Modules:** `AnimationAssistantToolset` (Editor)
- **Depends on:** `ControlRig`, `ToolsetRegistry`, `LevelSequenceEditor`, `SequencerScripting`

### Asset Tags (`AssetTags`)

Provides high-level management and access to asset tags and collections for runtime and editor scripting.

- **Path:** `Runtime\AssetTags`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Status:** Enabled by default
- **Modules:** `AssetTags` (Runtime)

### BaseCharacterFXEditor

Base classes for character FX asset editors

- **Path:** `Experimental\CharacterFXEditor\BaseCharacterFXEditor`
- **Version:** 0.1
- **Created by:** Epic Games, Inc.
- **Status:** Experimental
- **Modules:** `BaseCharacterFXEditor` (Editor)
- **Depends on:** `GeometryProcessing`, `MeshModelingToolset`

### BaseMaterial

Unified base material function repository

- **Path:** `BaseMaterial`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Status:** Enabled by default, Beta

### CelestialVault

A DaySequence implementation of a Celestial Vault for Earth using ephemeris

- **Path:** `Runtime\CelestialVault`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Status:** Beta
- **Modules:** `CelestialVault` (Runtime), `CelestialVaultEditor` (Editor)
- **Depends on:** `DaySequence`

### ChaosDataflowSolver

- **Path:** `Experimental\ChaosDataflowSolver`
- **Version:** 1.0
- **Status:** Experimental
- **Modules:** `ChaosDataflowSolver` (Runtime)

### Color Correction Regions (CCR) (`ColorCorrectRegions`)

Color correction/shading constrained to regions/volumes

- **Path:** `Experimental\ColorCorrectRegions`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Modules:** `ColorCorrectRegions` (Runtime), `ColorCorrectRegionsEditor` (Editor)
- **Depends on:** `nDisplayModularFeatures`, `ColorGrading`, `ObjectMixer`, `ConcertSyncClient`

### Command Link Server (`CmdLinkServer`)

Listens to and runs console commands from CmdLink

- **Path:** `CmdLinkServer`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Status:** Enabled by default
- **Modules:** `CmdLinkServer` (Editor)

### ConfigSettingsToolset

Toolset for listing, inspecting, and editing Config Settings sections via the AI Toolset Registry.

- **Path:** `Experimental\Toolsets\ConfigSettingsToolset`
- **Version:** 1.0
- **Status:** Experimental
- **Modules:** `ConfigSettingsToolset` (Editor)
- **Depends on:** `ToolsetRegistry`

### ControlFlows

Tool to cleanly implement Asynchronous Operations

- **Path:** `Experimental\ControlFlows`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Modules:** `ControlFlows` (Runtime)

### ConversationToolset

Toolset for Conversation Systems

- **Path:** `Experimental\Toolsets\ConversationToolset`
- **Version:** 1.0
- **Created by:** Epic Games
- **Status:** Experimental
- **Modules:** `ConversationToolset` (Editor)
- **Depends on:** `CommonConversation`, `ToolsetRegistry`

### CryptoKeys

- **Path:** `Editor\CryptoKeys`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Status:** Enabled by default
- **Modules:** `CryptoKeys` (Editor), `CryptoKeysOpenSSL` (Editor)

### DataflowAgent

AI Agent toolset for editing Dataflow graphs

- **Path:** `Experimental\Toolsets\DataflowAgent`
- **Version:** 1.0
- **Status:** Experimental
- **Modules:** `DataflowAgent` (Editor)
- **Depends on:** `GeometryCollectionPlugin`, `ToolsetRegistry`

### DataRegistryToolset

Toolset for querying and inspecting Data Registries

- **Path:** `Experimental\Toolsets\DataRegistryToolset`
- **Version:** 1.0
- **Created by:** Epic Games
- **Status:** Experimental
- **Modules:** `DataRegistryToolset` (Editor)
- **Depends on:** `ToolsetRegistry`, `DataRegistry`

### Datasmith Runtime (`DatasmithRuntime`)

- **Path:** `Experimental\Enterprise\DatasmithRuntime`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Status:** Beta
- **Modules:** `DatasmithRuntime` (Runtime)
- **Depends on:** `DatasmithImporter`, `UdpMessaging`

### DaySequence

- **Path:** `Experimental\DaySequence`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Status:** Experimental
- **Modules:** `DaySequenceEditor` (Editor), `DaySequence` (Runtime)
- **Depends on:** `LevelSequenceEditor`, `SequencerScripting`

### Editor System Configuration Assistant (`EditorSysConfigAssistant`)

Editor utility for offering system configuration suggestions

- **Path:** `Editor\EditorSysConfigAssistant`
- **Version:** 0.1
- **Created by:** Epic Games, Inc.
- **Status:** Experimental
- **Modules:** `EditorSysConfigAssistant` (Editor)

### EditorDebugTools

- **Path:** `Editor\EditorDebugTools`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Status:** Enabled by default
- **Modules:** `EditorDebugTools` (Editor)

### EditorToolset

Toolsets for interacting with the Unreal Editor and core types (Blueprints, Actors, Properties, etc.) via the AI Toolset Registry.

- **Path:** `Experimental\Toolsets\EditorToolset`
- **Version:** 1.0
- **Status:** Experimental
- **Modules:** `EditorToolset` (Editor)
- **Depends on:** `ToolsetRegistry`

### Engine Asset Definitions (`EngineAssetDefinitions`)

- **Path:** `Editor\EngineAssetDefinitions`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Status:** Enabled by default
- **Modules:** `EngineAssetDefinitions` (Editor)

### ExampleCharacterFXEditor

Example asset editor using the BaseCharacterFXEditor base classes

- **Path:** `Experimental\CharacterFXEditor\ExampleCharacterFXEditor`
- **Version:** 0.1
- **Created by:** Epic Games, Inc.
- **Status:** Experimental
- **Modules:** `ExampleCharacterFXEditor` (Editor)
- **Depends on:** `BaseCharacterFXEditor`, `MeshModelingToolset`, `MeshModelingToolsetExp`

### Experimental Mesh Modeling Toolset (`MeshModelingToolsetExp`)

A set of experimental modules implementing 3D mesh creation and editing based on the Interactive Tools Framework

- **Path:** `Experimental\MeshModelingToolsetExp`
- **Version:** 0.1
- **Created by:** Epic Games, Inc.
- **Status:** Experimental
- **Modules:** `MeshModelingToolsExp` (Runtime), `MeshModelingToolsEditorOnlyExp` (Editor), `GeometryProcessingAdapters` (Editor), `ModelingEditorUI` (Editor), `ModelingUI` (Runtime)
- **Depends on:** `MeshModelingToolset`, `GeometryProcessing`, `ProxyLODPlugin`

### Fab

Fab Plugin

- **Path:** `Fab`
- **Version:** 0.0.23
- **Created by:** Epic Games, Inc.
- **Status:** Enabled by default
- **Modules:** `Fab` (Editor)
- **Depends on:** `Interchange`, `EditorDataStorageFeatures`, `EditorScriptingUtilities`, `EOSShared`

### Full Body IK (`FullBodyIK`)

- **Path:** `Experimental\FullBodyIK`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Modules:** `FullBodyIK` (Runtime), `PBIK` (Runtime)
- **Depends on:** `ControlRig`

### Game Features Toolset (`GameFeaturesToolset`)

Toolset for listing, inspecting, and creating Game Feature Plugins via the AI Toolset Registry.

- **Path:** `Experimental\Toolsets\GameFeaturesToolset`
- **Version:** 1.0
- **Status:** Experimental
- **Modules:** `GameFeaturesToolset` (Editor)
- **Depends on:** `ToolsetRegistry`, `GameFeatures`

### Gameplay Tags Toolset (`GameplayTagsToolset`)

Toolset for reading and managing gameplay tags via the AI Toolset Registry.

- **Path:** `Experimental\Toolsets\GameplayTagsToolset`
- **Version:** 1.0
- **Status:** Experimental
- **Modules:** `GameplayTagsToolset` (Editor)
- **Depends on:** `ToolsetRegistry`, `GameplayTagsEditor`

### GameplayBehaviorSmartObjects

Plugins for SmartObjects using GameplayBehavior as their default runtime behavior

- **Path:** `Runtime\GameplayBehaviorSmartObjects`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Status:** Experimental
- **Modules:** `GameplayBehaviorSmartObjectsModule` (Runtime)
- **Depends on:** `GameplayBehaviors`, `SmartObjects`

### GASToolsets

Toolsets for the Gameplay Ability System

- **Path:** `Experimental\Toolsets\GASToolsets`
- **Version:** 1.0
- **Created by:** Epic Games
- **Status:** Experimental
- **Modules:** `GASToolsets` (Editor)
- **Depends on:** `GameplayAbilities`, `ToolsetRegistry`

### GeometryCacheLevelSequenceBaker

Bake Skeletal Meshes in Level Sequence to Geometry Cache

- **Path:** `Experimental\GeometryCacheLevelSequenceBaker`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Status:** Experimental
- **Modules:** `GeometryCacheLevelSequenceBaker` (Editor)
- **Depends on:** `LevelSequenceEditor`, `GeometryCache`, `DeformerGraph`

### GeoReferencing

GeoReferencing tools for UE worlds

- **Path:** `Runtime\GeoReferencing`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Modules:** `GeoReferencing` (Runtime), `GeoReferencingEditor` (Editor)
- **Depends on:** `SQLiteCore`

### ImageWidgets

Generic Slate widgets for displaying images and image-like content, and content related to images.

- **Path:** `Editor\ImageWidgets`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Status:** Beta
- **Modules:** `ImageWidgets` (Editor)

### Landmass

- **Path:** `Experimental\Landmass`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Status:** Beta
- **Modules:** `Landmass` (Runtime), `LandmassEditor` (Editor)

### Launcher Chunk Installer (`LauncherChunkInstaller`)

Chunk installer module that hooks into launcher

- **Path:** `Portal\LauncherChunkInstaller`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Status:** Enabled by default
- **Modules:** `LauncherChunkInstaller` (Runtime)

### LightWeightInstancesEditor (DEPRECATED) (`LightWeightInstancesEditor`)

Light Weight Instances provide the flexibility and interaction of actors while having performance similar to instanced meshes. This plugin is now DEPRECATED. Use InstancedActors for similar functionality.

- **Path:** `LightWeightInstancesEditor`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Status:** Beta
- **Modules:** `LightWeightInstancesEditor` (Runtime)

### Live Update for Slate (`LiveUpdateForSlate`)

Refreshes the editor layout and tabs when Live Coding is complete

- **Path:** `Editor\LiveUpdateForSlate`
- **Version:** 1.0
- **Created by:** Alessa Baker & Epic Games, Inc.
- **Modules:** `LiveUpdateForSlate` (Editor)

### LiveLinkFaceImporter

Imports CSV recordings from the Live Link Face app.

- **Path:** `Experimental\LiveLinkFaceImporter`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Status:** Beta
- **Modules:** `LiveLinkFaceImporter` (Editor)
- **Depends on:** `LiveLink`

### LiveLinkGenericRecordingDevice

Provides a generic recording device that can be used by Python scripts for Live Link Hub. It is hidden by default as the classes are abstract.

- **Path:** `Animation\LiveLinkGenericRecordingDevice`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Status:** Experimental
- **Modules:** `LiveLinkGenericRecordingDevice` (Editor)
- **Depends on:** `LiveLinkDevice`

### MediaViewer

Media viewer to display and compare media.

- **Path:** `Media\MediaViewer`
- **Version:** 0.1
- **Created by:** Epic Games, Inc.
- **Status:** Beta
- **Modules:** `MediaViewer` (Editor)
- **Depends on:** `MediaStream`, `MediaPlayerEditor`

### Mesh LOD Toolset (`MeshLODToolset`)

A set of modules implementing 3D mesh LOD creation

- **Path:** `Editor\MeshLODToolset`
- **Version:** 0.1
- **Created by:** Epic Games, Inc.
- **Status:** Beta
- **Modules:** `MeshLODToolset` (Editor)
- **Depends on:** `GeometryProcessing`, `GeometryFlow`, `MeshModelingToolsetExp`, `EditorScriptingUtilities`

### Mesh Modeling Toolset (`MeshModelingToolset`)

A set of modules implementing 3D mesh creation and editing based on the Interactive Tools Framework

- **Path:** `Runtime\MeshModelingToolset`
- **Version:** 0.1
- **Created by:** Epic Games, Inc.
- **Status:** Beta
- **Modules:** `MeshModelingTools` (Runtime), `MeshModelingToolsEditorOnly` (Editor), `ModelingComponents` (Runtime), `ModelingComponentsEditorOnly` (Editor), `ModelingOperators` (Runtime), `ModelingOperatorsEditorOnly` (Editor), `SkeletalMeshModifiers` (Editor)
- **Depends on:** `GeometryProcessing`, `ProxyLODPlugin`, `PlanarCut`, `GeometryCache`

### MetaHumanRuntime

Deprecated plugin now redirected to MetaHumanSDK

- **Path:** `Experimental\MetaHuman\MetaHumanRuntime`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Status:** Experimental
- **Depends on:** `MetaHumanSDK`

### Motion Design Data Link (`DataLink`)

- **Path:** `VirtualProduction\DataLink`
- **Version:** 1.0
- **Status:** Beta
- **Modules:** `DataLink` (Runtime), `DataLinkEdGraph` (UncookedOnly), `DataLinkEditor` (Editor), `DataLinkHttp` (Runtime), `DataLinkJson` (Runtime), `DataLinkJsonEditor` (Editor), `DataLinkDataTable` (Runtime), `DataLinkWebSocket` (Runtime)

### Motion Design Data Link Integration (`AvalancheDataLink`)

- **Path:** `VirtualProduction\AvalancheDataLink`
- **Version:** 1.0
- **Status:** Beta
- **Modules:** `AvalancheDataLink` (Runtime), `AvalancheDataLinkEditor` (Editor)
- **Depends on:** `Avalanche`, `DataLink`

### Motion Design Data Link OAuth (`DataLinkOAuth`)

Motion Design Data Link functionality for OAuth 2.0

- **Path:** `VirtualProduction\DataLinkOAuth`
- **Version:** 1.0
- **Status:** Beta
- **Modules:** `DataLinkOAuth` (Runtime), `DataLinkOAuthEditor` (Editor)
- **Depends on:** `DataLink`

### Motion Design Scene State Data Link Bridge (`SceneStateDataLink`)

Scene State Tasks that execute Data Link Graphs

- **Path:** `VirtualProduction\SceneStateDataLink`
- **Version:** 1.0
- **Status:** Beta
- **Modules:** `SceneStateDataLink` (Runtime), `SceneStateDataLinkEditor` (Editor)
- **Depends on:** `SceneState`, `DataLink`

### Motion Design Scene State Integration (`AvalancheSceneState`)

- **Path:** `VirtualProduction\AvalancheSceneState`
- **Version:** 1.0
- **Status:** Beta
- **Modules:** `AvalancheSceneState` (Runtime), `AvalancheSceneStateBlueprint` (UncookedOnly), `AvalancheSceneStateEditor` (Editor)
- **Depends on:** `Avalanche`, `SceneState`

### Mover Integrations (`MoverIntegrations`)

Mover Integrations is a Unreal Engine plugin acting as an umbrella to cover a variety of modules supporting Mover's integration with other plugins, such as animation, AI, and other gameplay systems.

- **Path:** `Experimental\MoverIntegrations`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Status:** Experimental
- **Modules:** `MoverIntegrations` (Runtime), `MoverMassIntegration` (Runtime)
- **Depends on:** `Mover`, `MassGameplay`

### MVVM Toolset (`MVVMToolset`)

Toolset for creating and managing MVVM data via the AI Toolset Registry.

- **Path:** `Experimental\Toolsets\MVVMToolset`
- **Version:** 1.0
- **Status:** Experimental
- **Modules:** `MVVMToolset` (Editor)
- **Depends on:** `ToolsetRegistry`, `ModelViewViewModel`

### Niagara Example Custom DataInterface (`ExampleCustomDataInterface`)

This plugin contains C++ example content that shows how to write your own data interface for Niagara. 
Check out the plugin folder Engine/Plugins/FX/ExampleCustomDataInterface for the source files.

- **Path:** `FX\ExampleCustomDataInterface`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Modules:** `ExampleCustomDataInterface` (Runtime)
- **Depends on:** `Niagara`

### PCG Biome Core (`PCGBiomeCore`)

PCG Biome Creation Tool

- **Path:** `Experimental\PCGBiomeCore`
- **Version:** 0.2
- **Created by:** Epic Games, Inc.
- **Status:** Experimental
- **Modules:** `PCGBiomeCore` (Runtime)
- **Depends on:** `PCG`, `PCGGeometryScriptInterop`

### PCG Biome Sample (`PCGBiomeSample`)

PCG Biome Sample Plugin

- **Path:** `Experimental\PCGBiomeSample`
- **Version:** 0.2
- **Created by:** Epic Games, Inc.
- **Status:** Experimental
- **Depends on:** `PCGBiomeCore`, `PCG`

### PCG Primitives (`PCGPrimitives`)

PCG Primitives and Examples Library for World Building

- **Path:** `Experimental\PCGPrimitives`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Status:** Experimental
- **Depends on:** `PCG`, `PCGGeometryScriptInterop`, `PCGBiomeCore`, `PCGBiomeSample`, `PCGExternalDataInterop`

### PCG Primitives Mesh Partition Interop (`PCGPrimitives_MeshPartitionInterop`)

Extra PCG Primitives and Examples Library for Mesh Partition interop

- **Path:** `Experimental\PCGPrimitives_MeshPartitionInterop`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Status:** Experimental
- **Depends on:** `PCGPrimitives`, `MeshPartition`, `MeshTerrainMode`, `PCGMeshPartitionInterop`, `PCG`, `PCGBiomeSample`

### Physics Toolsets (`PhysicsToolsets`)

AI-callable toolsets for working with Unreal Engine physics.

- **Path:** `Experimental\Toolsets\PhysicsToolsets`
- **Version:** 1.0
- **Status:** Experimental
- **Modules:** `PhysicsToolsets` (Editor)
- **Depends on:** `ToolsetRegistry`

### PlayerInputDebugger

Plugin for debugging input related things

- **Path:** `Experimental\PlayerInputDebugger`
- **Version:** 0.1
- **Created by:** Epic Games, Inc.
- **Status:** Beta, Experimental
- **Modules:** `PlayerInputDebugger` (Editor)
- **Depends on:** `EnhancedInput`, `CommonUI`

### PluginToolset

Toolset for listing, inspecting, and creating Plugins via the AI Toolset Registry.

- **Path:** `Experimental\Toolsets\PluginToolset`
- **Version:** 1.0
- **Status:** Experimental
- **Modules:** `PluginToolset` (Editor)
- **Depends on:** `ToolsetRegistry`, `PluginUtils`

### Post Process Material Chain Graph (`PostProcessMaterialChainGraph`)

Post Process Material Chain Graph allows users to stack post process materials and render those into render targets separate from Scene Color.
This can operate on textures other than scene color without writing those into scene color.

- **Path:** `Experimental\PostProcessMaterialChainGraph`
- **Version:** 1.0
- **Created by:** Epic Games
- **Status:** Experimental
- **Modules:** `PPMChainGraph` (Runtime), `PPMChainGraphEditor` (Editor)

### Procedural Vegetation Editor (`ProceduralVegetationEditor`)

Node Graph based Editor that allows users to create Nanite Foliage ready vegetation directly in the engine. Users can load Procedural Vegetation Presets that contain prebuilt data for a species, and customize/create variations using the node graph.

- **Path:** `Experimental\ProceduralVegetationEditor`
- **Version:** 1.0
- **Status:** Experimental
- **Modules:** `ProceduralVegetation` (Runtime), `ProceduralVegetationEditor` (Editor)
- **Depends on:** `Dataflow`, `GeometryScripting`, `PCG`, `DynamicWind`

### PSD Importer (`PSDImporter`)

- **Path:** `Experimental\PSDImporter`
- **Version:** 1.0
- **Status:** Experimental
- **Platforms:** Win64
- **Modules:** `PSDImporterEditor` (Editor), `PSDImporter` (Runtime), `PSDImporterCore` (Runtime)
- **Depends on:** `GeometryMask`

### PSD Importer Material Designer Bridge (`PSDImporterMaterialDesignerBridge`)

- **Path:** `Experimental\PSDImporterMaterialDesignerBridge`
- **Version:** 1.0
- **Status:** Experimental
- **Platforms:** Win64
- **Modules:** `PSDImporterMaterialDesignerBridge` (Editor)
- **Depends on:** `DynamicMaterial`, `PSDImporter`

### Semantic Search (`SemanticSearch`)

Very early work in progress of a semantic search system for assets.

- **Path:** `Experimental\SemanticSearch`
- **Version:** 0.1
- **Created by:** Epic Games, Inc.
- **Status:** Experimental
- **Modules:** `SemanticSearch` (Editor), `SemanticSearchEditorIntegrations` (Editor)

### Semantic Search Toolset (`SemanticSearchToolset`)

Exposes the SemanticSearch plugin's hybrid vector+BM25 asset search as an AI Toolset Registry tool.

- **Path:** `Experimental\Toolsets\SemanticSearchToolset`
- **Version:** 1.0
- **Status:** Experimental
- **Modules:** `SemanticSearchToolset` (Editor)
- **Depends on:** `ToolsetRegistry`, `SemanticSearch`

### SequencerAnimMixerToolset

EDA toolset for the Sequencer Animation Mixer

- **Path:** `Experimental\Toolsets\SequencerAnimMixerToolset`
- **Version:** 1.0
- **Created by:** Epic Games
- **Status:** Experimental
- **Depends on:** `ToolsetRegistry`, `MovieSceneAnimMixer`

### Skeletal Merging (`SkeletalMerging`)

Provides Blueprint functionality to perform runtime Skeletal Mesh merging

- **Path:** `Runtime\SkeletalMerging`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Modules:** `SkeletalMerging` (Runtime)

### State Graph (`StateGraph`)

Generic state machine management class.

- **Path:** `Experimental\StateGraph`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Modules:** `StateGraph` (Runtime), `StateGraphManager` (Runtime)

### StateTreeToolset

Toolset for StateTree Inspection

- **Path:** `Experimental\Toolsets\StateTreeToolset`
- **Version:** 1.0
- **Created by:** Epic Games
- **Status:** Experimental
- **Modules:** `StateTreeToolset` (Editor)
- **Depends on:** `StateTree`, `ToolsetRegistry`

### SurfaceEffects

A flexible, context-driven surface system

- **Path:** `Experimental\SurfaceEffects`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Status:** Experimental
- **Modules:** `SurfaceEffects` (Runtime)

### Threepeat Anim Tools (Tatools) (`ThreepeatAnimTools`)

- **Path:** `Marketplace\ThreepeatAnimTools`
- **Version:** 1.0
- **Created by:** Threepeat Games
- **Modules:** `ThreepeatAnimTools` (Editor)
- **Depends on:** `LevelSequenceEditor`, `CommonUI`

### Toolset Registry (`ToolsetRegistry`)

- **Path:** `Experimental\ToolsetRegistry`
- **Version:** 1.0
- **Status:** Experimental
- **Modules:** `ToolsetRegistry` (Editor)
- **Depends on:** `PythonScriptPlugin`, `EditorScriptingUtilities`, `FileSandbox`

### TraceUtilities

A collection of tools that increase usability of Unreal Insights and the Trace Framework

- **Path:** `TraceUtilities`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Status:** Enabled by default
- **Modules:** `TraceUtilities` (Runtime), `EditorTraceUtilities` (EditorNoCommandlet), `InsightsEditor` (EditorNoCommandlet)

### UAF Mirroring (`UAFMirroring`)

Keyframe mirroring for UAF

- **Path:** `Experimental\UAF\UAFMirroring`
- **Version:** 0.1
- **Created by:** Epic Games, Inc.
- **Status:** Experimental
- **Modules:** `UAFMirroring` (Runtime), `UAFMirroringUncookedOnly` (UncookedOnly)
- **Depends on:** `UAF`, `UAFAnimGraph`, `RigVM`

### UAF Shared Assets (`UAFSharedAssets`)

UAF Default Assets that interact with multiple plugins

- **Path:** `Experimental\UAF\UAFSharedAssets`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Status:** Experimental
- **Depends on:** `Workspace`, `Chooser`, `EvaluationNotifies`, `PoseSearch`, `RigVM`, `UAF`, `UAFAnimNode`, `UAFAnimGraph`, `UAFStateTree`

### UAF Tests (`UAFTestSuites`)

UAF Automated Tests

- **Path:** `Experimental\UAF\UAFTestSuites`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Status:** Experimental
- **Modules:** `UAFCQTestSuite` (Editor), `UAFTestSuite` (UncookedOnly), `UAFAnimGraphTestSuite` (UncookedOnly), `UAFAnimNodeTestData` (DeveloperTool)
- **Depends on:** `Workspace`, `UAFAnimNode`, `UAF`, `UAFAnimGraph`, `UAFStateTree`, `RigVM`, `PythonAutomationTest`

### Unreal MCP (`ModelContextProtocol`)

Anthropic MCP (Model Context Protocol) server implementation for Unreal Engine.

- **Path:** `Experimental\ModelContextProtocol`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Status:** Experimental
- **Modules:** `ModelContextProtocol` (Runtime), `ModelContextProtocolEngine` (Runtime), `ModelContextProtocolEditor` (Editor), `ModelContextProtocolTests` (UncookedOnly), `ModelContextProtocolEngineTests` (UncookedOnly), `ModelContextProtocolEditorTests` (Editor)
- **Depends on:** `EngineAssetDefinitions`, `ToolsetRegistry`

### USD Core (`USDCore`)

Adds support for USD SDK, UE wrapper classes and USD conversion utilities

- **Path:** `Runtime\USDCore`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Status:** Beta
- **Modules:** `UnrealUSDWrapper` (Runtime), `USDUtilities` (Runtime), `USDClasses` (Runtime)
- **Depends on:** `ControlRig`, `GeometryCache`, `HairStrands`, `LiveLink`

### USDPregen

Library to assist with pre-generating USD-based content.

- **Path:** `Experimental\USDPregen`
- **Version:** 0.1
- **Created by:** Epic Games, Inc.
- **Status:** Beta, Experimental
- **Modules:** `USDPregenCore` (Editor), `USDPregenHttpWorker` (Editor), `USDPregenPy` (Editor), `USDPregenWrapper` (Editor), `USDPregenInterchange` (Editor), `USDPregenInterchangeEditor` (Editor), `USDPregenUObjectStorage` (Editor)
- **Depends on:** `USDCore`, `Interchange`, `InterchangeOpenUSD`

### UVEditor

Asset editor for modifying the UV mapping of a mesh

- **Path:** `Editor\UVEditor`
- **Version:** 0.2
- **Created by:** Epic Games, Inc.
- **Status:** Enabled by default, Beta
- **Modules:** `UVEditor` (Editor), `UVEditorTools` (Editor), `UVEditorToolsEditorOnly` (Editor)
- **Depends on:** `GeometryProcessing`, `MeshModelingToolset`, `MeshModelingToolsetExp`

### WorldConditionsToolset

Toolset for WorldConditions Inspection

- **Path:** `Experimental\Toolsets\WorldConditionsToolset`
- **Version:** 1.0
- **Created by:** Epic Games
- **Status:** Experimental
- **Modules:** `WorldConditionsToolset` (Editor)
- **Depends on:** `WorldConditions`, `ToolsetRegistry`

## PCG

### PCGEx (`PCGExtendedToolkit`)

A rather large toolset that expand on existing PCG capabilities in unique ways.

- **Path:** `Marketplace\PCGExten1dda27593d86V6`
- **Version:** 0.79.8+0.1
- **Created by:** Timothé Lapetite
- **Docs:** https://pcgex.gitbook.io/pcgex
- **Modules:** `PCGExtendedToolkit` (Runtime), `PCGExtendedToolkitEditor` (Editor), `PCGExBlending` (Runtime), `PCGExCollections` (Runtime), `PCGExCollectionsEditor` (Editor), `PCGExCollectionsUncooked` (UncookedOnly), `PCGExCore` (Runtime), `PCGExCoreEditor` (Editor), `PCGExElementsActions` (Runtime), `PCGExElementsBridges` (Runtime), `PCGExElementsClipper2` (Runtime), `PCGExElementsClusters` (Runtime), `PCGExElementsClustersDecomp` (Runtime), `PCGExElementsClustersDiagrams` (Runtime), `PCGExElementsClustersEditor` (Editor), `PCGExElementsClustersRefine` (Runtime), `PCGExElementsClustersRelax` (Runtime), `PCGExElementsFloodFill` (Runtime), `PCGExElementsMeta` (Runtime), `PCGExElementsMetaEditor` (Editor), `PCGExElementsPathfinding` (Runtime), `PCGExElementsPathfindingNavmesh` (Runtime), `PCGExElementsPaths` (Runtime), `PCGExElementsProbing` (Runtime), `PCGExElementsSampling` (Runtime), `PCGExElementsShapes` (Runtime), `PCGExElementsSpatial` (Runtime), `PCGExElementsTensors` (Runtime), `PCGExElementsTopology` (Runtime), `PCGExFilters` (Runtime), `PCGExFoundations` (Runtime), `PCGExFoundationsEditor` (Editor), `PCGExGraphs` (Runtime), `PCGExHeuristics` (Runtime), `PCGExMatching` (Runtime), `PCGExMediator` (Editor), `PCGExNoise3D` (Runtime), `PCGExPickers` (Runtime), `PCGExProperties` (Runtime), `PCGExPropertiesEditor` (UncookedOnly), `PCGExSpatialDomains` (Runtime), `PCGExToolsetCollections` (Editor), `PCGExToolsetProperties` (Editor)
- **Depends on:** `PCG`, `GeometryScripting`, `PCGGeometryScriptInterop`

## Performance

### Editor Performance (`EditorPerformance`)

Plugin that provides Editor Performance feedback to developers

- **Path:** `Experimental\EditorPerformance`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Status:** Enabled by default
- **Modules:** `EditorPerformance` (Editor), `StallLogSubsystem` (Editor), `CrashDiagnostics` (Editor)
- **Depends on:** `EditorDataStorageFeatures`

### PerformanceMonitor

A plugin for tracking the value of certain timers during gameplay.

- **Path:** `Performance\PerformanceMonitor`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Modules:** `PerformanceMonitor` (Runtime)

### Reflex

NVIDIA Reflex Latency Tracking and Tick Rate Handling

- **Path:** `Runtime\Nvidia\Reflex`
- **Version:** 1.6
- **Created by:** Epic Games, Inc.
- **Modules:** `Reflex` (ClientOnly)

### Replication Graph (`ReplicationGraph`)

The Replication Graph plugin provides a Replication Driver implementation designed for a large number of actors and connections by mainting persistent replicated actor lists in a graph structure.

- **Path:** `Runtime\ReplicationGraph`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Status:** Beta
- **Modules:** `ReplicationGraph` (Runtime)

### Significance Manager (`SignificanceManager`)

The significance manager plugin provides an extensible framework for allowing games to calculate the significance of an object and change behavior in response.

- **Path:** `Runtime\SignificanceManager`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Modules:** `SignificanceManager` (Runtime)

## Peripherals

### Razer Chroma Devices (`RazerChromaDevices`)

Provides some functionality to set Razer Chroma effects at runtime.

- **Path:** `Experimental\RazerChromaDevices`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Status:** Beta
- **Modules:** `RazerChromaDevices` (ClientOnlyNoCommandlet), `RazerChromaEditor` (Editor)

## Physics

### Advanced Vehicle System (`VehicleSystemPlugin`)

System for creating physics based vehicles

- **Path:** `Marketplace\Advanced323742ccce9aV14`
- **Version:** 1.5.3
- **Created by:** Overtorque Creations LLC
- **Docs:** https://avs.overtorque-creations.com/
- **Modules:** `VehicleSystemPlugin` (Runtime)
- **Depends on:** `Niagara`

### Apex Destruction (`ApexDestruction`)

APEX implementation of destruction

- **Path:** `Runtime\ApexDestruction`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Modules:** `ApexDestruction` (Runtime), `ApexDestructionEditor` (UncookedOnly)

### Chaos Cloth (`ChaosCloth`)

Adds Chaos Cloth modules.

- **Path:** `ChaosCloth`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Status:** Enabled by default
- **Modules:** `ChaosCloth` (Runtime), `ChaosClothEditor` (Editor)
- **Depends on:** `ChaosCaching`, `Buoyancy`, `Water`

### Chaos Cloth Asset (`ChaosClothAsset`)

Pattern based cloth asset using the Chaos Cloth simulation.

- **Path:** `ChaosClothAsset`
- **Version:** 0.1
- **Created by:** Epic Games, Inc.
- **Modules:** `ChaosClothAsset` (Runtime), `ChaosClothAssetEngine` (Runtime), `ChaosClothAssetTools` (Editor)
- **Depends on:** `ChaosCloth`, `GeometryCache`, `Dataflow`

### Chaos Cloth Asset Dataflow Nodes (`ChaosClothAssetDataflowNodes`)

Dataflow node plugin required to edit a Cloth Asset.

- **Path:** `ChaosClothAssetDataflowNodes`
- **Version:** 0.1
- **Created by:** Epic Games, Inc.
- **Modules:** `ChaosClothAssetDataflowNodes` (Editor)
- **Depends on:** `ChaosCloth`, `ChaosClothAsset`, `Dataflow`, `GeometryProcessing`, `MeshResizing`

### Chaos Cloth Asset Editor (Deprecated) (`ChaosClothAssetEditor`)

Deprecated plugin, please use the Chaos Cloth Asset Editor Core and Chaos Cloth Asset Usd Dataflow Nodes plugins instead.

- **Path:** `ChaosClothAssetEditor`
- **Version:** 0.1
- **Created by:** Epic Games, Inc.
- **Depends on:** `ChaosClothAssetEditorCore`, `ChaosClothAssetUsdDataflowNodes`

### Chaos Cloth Asset Editor Core (`ChaosClothAssetEditorCore`)

Core required functionalities for editing and creating Dataflow based Cloth Assets.

- **Path:** `ChaosClothAssetEditorCore`
- **Version:** 0.1
- **Created by:** Epic Games, Inc.
- **Modules:** `ChaosClothAssetEditor` (Editor), `ChaosClothAssetEditorTools` (Editor)
- **Depends on:** `GeometryProcessing`, `ChaosCaching`, `ChaosClothAsset`, `ChaosClothAssetDataflowNodes`, `ChaosCloth`, `MeshModelingToolsetExp`, `BaseCharacterFXEditor`, `Dataflow`, `MeshResizing`

### Chaos Cloth Asset USD Dataflow Nodes (`ChaosClothAssetUsdDataflowNodes`)

Dataflow nodes for importing USD Cloth Assets.

- **Path:** `ChaosClothAssetUsdDataflowNodes`
- **Version:** 0.1
- **Created by:** Epic Games, Inc.
- **Modules:** `ChaosClothAssetUsdDataflowNodes` (Editor)
- **Depends on:** `ChaosClothAsset`, `ChaosClothAssetDataflowNodes`, `Dataflow`, `USDImporter`

### Chaos Cloth Editor (Deprecated) (`ChaosClothEditor`)

Deprecated plugin, please use the Chaos Cloth plugin instead.

- **Path:** `Experimental\ChaosClothEditor`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Depends on:** `ChaosCloth`

### Chaos Flesh (`ChaosFlesh`)

Chaos Flesh Simulation

- **Path:** `Experimental\ChaosFlesh`
- **Version:** 0.1
- **Created by:** Epic Games, Inc.
- **Status:** Experimental
- **Modules:** `ChaosFlesh` (Runtime), `ChaosFleshEngine` (Runtime), `ChaosFleshEditor` (Editor), `ChaosFleshNodes` (Runtime), `ChaosFleshDeprecatedNodes` (Runtime)
- **Depends on:** `ProceduralMeshComponent`, `Dataflow`, `ChaosCaching`, `ChaosCachingUSD`, `GeometryProcessing`, `ComputeFramework`, `DeformerGraph`, `USDImporter`, `TetMeshing`

### Chaos Modular Vehicle (`ChaosModularVehicle`)

Modular Vehicle Integration

- **Path:** `Experimental\ChaosModularVehicle`
- **Version:** 0.1
- **Created by:** Epic Games, Inc.
- **Status:** Experimental
- **Modules:** `ChaosModularVehicle` (Runtime), `ChaosModularVehicleEngine` (Runtime), `ChaosModularVehicleEditor` (UncookedOnly)
- **Depends on:** `EnhancedInput`

### Chaos Modular Vehicle Examples (`ChaosModularVehicleExamples`)

Modular Vehicle Example Assets

- **Path:** `Experimental\ChaosModularVehicleExamples`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Status:** Beta
- **Depends on:** `Mover`, `ChaosMover`

### Chaos Mover (`ChaosMover`)

Chaos Mover is an Unreal Engine plugin to support Chaos physics based character movement using the Mover framework.

- **Path:** `Experimental\ChaosMover`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Status:** Experimental
- **Modules:** `ChaosMover` (Runtime)
- **Depends on:** `Mover`

### Chaos Outfit Asset (`ChaosOutfitAsset`)

Outfit Asset plugin to create and assemble outfits made of Cloth Assets.

- **Path:** `ChaosOutfitAsset`
- **Version:** 0.1
- **Created by:** Epic Games, Inc.
- **Status:** Beta
- **Modules:** `ChaosOutfitAssetDataflowNodes` (Runtime), `ChaosOutfitAssetEngine` (Runtime), `ChaosOutfitAssetEditor` (Editor)
- **Depends on:** `ChaosClothAsset`, `Dataflow`, `MeshResizing`, `ChaosClothAssetEditorCore`

### Chaos Rigid Asset (`ChaosRigidAsset`)

Rigid Asset plugin for creating and utilising collections of rigid bodies

- **Path:** `Experimental\ChaosRigidAsset`
- **Version:** 0.1
- **Created by:** Epic Games, Inc.
- **Status:** Experimental
- **Modules:** `ChaosRigidAssetEditor` (Editor), `ChaosRigidAssetNodes` (Runtime), `ChaosRigidAssetEngine` (Runtime)
- **Depends on:** `Dataflow`, `GeometryProcessing`

### Chaos Rigid Physics Async (`ChaosRigidPhysicsAsync`)

Provides the Chaos Rigid Body Physics Engine (Async Implementation)

- **Path:** `Experimental\ChaosRigidPhysicsAsync`
- **Version:** 0.1
- **Created by:** Epic Games, Inc.
- **Status:** Experimental
- **Modules:** `ChaosRigidPhysicsAsync` (Runtime)

### Chaos Solver (`ChaosSolverPlugin`)

Physics Solver

- **Path:** `Experimental\ChaosSolverPlugin`
- **Version:** 0.1
- **Created by:** Epic Games, Inc.
- **Status:** Enabled by default, Beta
- **Modules:** `ChaosSolverEditor` (Editor)

### Chaos Visual Debugger (`ChaosVD`)

Enables support for Visual debugging of Chaos Physics simulations

- **Path:** `ChaosVD`
- **Version:** 0.1
- **Created by:** Epic Games, Inc.
- **Status:** Enabled by default, Beta
- **Modules:** `ChaosVD` (EditorAndProgram), `ChaosVDBlueprint` (RuntimeAndProgram), `ChaosVDBuiltInExtensions` (EditorAndProgram)
- **Depends on:** `EditorDataStorage`, `EditorDataStorageFeatures`, `GeometryProcessing`

### ChaosCaching

Chaos Cache asset support for recording and playing back physics simulations

- **Path:** `Experimental\ChaosCaching`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Status:** Experimental
- **Modules:** `ChaosCaching` (Runtime), `ChaosCachingEditor` (Editor)
- **Depends on:** `Takes`

### ChaosVehiclesPlugin

Chaos Vehicle Integration

- **Path:** `Experimental\ChaosVehiclesPlugin`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Status:** Experimental
- **Modules:** `ChaosVehicles` (Runtime), `ChaosVehiclesEditor` (UncookedOnly)

### Fracture

Adds Module for FractureEditor

- **Path:** `Experimental\Fracture`
- **Version:** 0.1
- **Created by:** Epic Games, Inc.
- **Status:** Beta
- **Modules:** `FractureEngine` (Runtime)
- **Depends on:** `PlanarCut`

### PhysicsControl

Physically control static and skeletal meshes through the Physics Control Component and the Rigid Body With Control animation graph node.

- **Path:** `Animation\PhysicsControl`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Modules:** `PhysicsControl` (Runtime), `PhysicsControlUncookedOnly` (UncookedOnly), `PhysicsControlEditor` (Editor)

### Planar Cut (`PlanarCut`)

Adds Module for Planar Cuts.

- **Path:** `Experimental\PlanarCutPlugin`
- **Version:** 0.1
- **Created by:** Epic Games, Inc.
- **Status:** Beta
- **Modules:** `PlanarCut` (Runtime)
- **Depends on:** `GeometryProcessing`

### Render Trace (`RenderTrace`)

The Render Trace plugin provides a way to have pixel perfect sampling of physical materials on meshes.

- **Path:** `Runtime\RenderTrace`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Status:** Beta
- **Modules:** `RenderTrace` (Runtime)

### Tet Meshing (`TetMeshing`)

Adds Module for Generating and Refining Tetrahedral Meshes.

- **Path:** `Experimental\TetMeshing`
- **Version:** 0.1
- **Created by:** Epic Games, Inc.
- **Status:** Beta
- **Modules:** `TetMeshing` (Runtime)
- **Depends on:** `GeometryProcessing`

## Platform

### Configuration for Microsoft GDK Plug-ins for Unreal Engine (`MSGamingSupport`)

Microsoft Gaming Runtime and Microsoft Game Store plugins.

- **Path:** `Runtime\Windows\MSGamingSupport`
- **Version:** 0.1
- **Created by:** Epic Games, Inc.
- **Platforms:** Win64
- **Modules:** `MSGamingSupportEditor` (Editor)

### DLC Support for GDK (`GDKPlatformDLC`)

Experimental support for DLC in GDK.

- **Path:** `Experimental\Microsoft\GDKPlatformDLC`
- **Version:** 0.1
- **Created by:** Epic Games, Inc.
- **Status:** Beta
- **Platforms:** Win64
- **Modules:** `GDKPlatformDLC` (RuntimeNoCommandlet)
- **Depends on:** `PlatformDLC`

### GDK Package Chunk Installer (`GDKPackageChunkInstall`)

Allows titles to use GDK chunk installer (XPackage)

- **Path:** `Runtime\Microsoft\GDKPackageChunkInstall`
- **Version:** 0.1
- **Created by:** Epic Games, Inc.
- **Platforms:** Win64
- **Modules:** `GDKPackageChunkInstall` (RuntimeNoCommandlet)
- **Depends on:** `MSGameStore`, `MSGamingRuntime`

### GDK Virtual Keyboard (`GDKVirtualKeyboard`)

Virtual Keyboard support for GDK. Used for Slate text input etc

- **Path:** `Runtime\Microsoft\GDKVirtualKeyboard`
- **Version:** 0.1
- **Created by:** Epic Games, Inc.
- **Platforms:** Win64
- **Modules:** `GDKVirtualKeyboard` (RuntimeNoCommandlet)

### Microsoft GDK Runtime Plug-in for Unreal Engine (`MSGamingRuntime`)

Provides GDK Runtime capabilities for Windows games

- **Path:** `Runtime\Windows\MSGamingRuntime`
- **Version:** 0.1
- **Created by:** Epic Games, Inc.
- **Platforms:** Win64
- **Modules:** `MSGamingRuntime` (RuntimeNoCommandlet)
- **Depends on:** `MSGamingSupport`

### Microsoft GDK Store Plug-in for Unreal Engine (`MSGameStore`)

Allows packaging Windows games for submission to the Xbox PC App

- **Path:** `Runtime\Windows\MSGameStore`
- **Version:** 0.1
- **Created by:** Epic Games, Inc.
- **Platforms:** Win64
- **Modules:** `MSGameStore` (RuntimeNoCommandlet)
- **Depends on:** `MSGamingSupport`

### Online Subsystem Selector - GDK (Xbox PC) (`MSGameOSSSelector`)

Automatically switches to OnlineSubsystemGDK when the game is installed via the Xbox PC App.

- **Path:** `Runtime\Windows\MSGameOSSSelector`
- **Version:** 0.1
- **Created by:** Epic Games, Inc.
- **Status:** Beta
- **Platforms:** Win64
- **Modules:** `MSGameOSSSelector` (RuntimeNoCommandlet)
- **Depends on:** `OnlineSubsystemGDK`

### Platform DLC (`PlatformDLC`)

Experimental support for native platform DLC (on supported platforms)

- **Path:** `Experimental\PlatformDLC`
- **Version:** 0.1
- **Created by:** Epic Games, Inc.
- **Status:** Beta
- **Modules:** `PlatformDLC` (RuntimeNoCommandlet)

### Project Launcher (`ProjectLauncher`)

Configure custom project launch profiles.

- **Path:** `Developer\ProjectLauncher`
- **Version:** 0.1
- **Created by:** Epic Games, Inc.
- **Status:** Enabled by default, Beta
- **Platforms:** Win64, Linux, Mac
- **Modules:** `ProjectLauncher` (Editor), `CommonLaunchExtensions` (Editor)

## PreLoadScreenMoviePlayer

### Pre-Load Screen Movie Player (`PreLoadScreenMoviePlayer`)

Handles a default implementation of using a Pre-Load screen to display an engine loading movie.

- **Path:** `Runtime\PreLoadScreenMoviePlayer`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Modules:** `PreLoadScreenMoviePlayer` (RuntimeNoCommandlet)

## Profiling

### Low-level network trace Plugin (`LowLevelNetTrace`)

Actively monitors & reports system network throughput.

- **Path:** `Experimental\LowLevelNetTrace`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Status:** Enabled by default, Beta
- **Modules:** `LowLevelNetTrace` (Runtime)

### World Metrics (`WorldMetrics`)

Provides access to the world metrics system

- **Path:** `WorldMetrics`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Status:** Enabled by default, Experimental
- **Modules:** `WorldMetricsCore` (RuntimeAndProgram), `WorldMetricsTest` (RuntimeAndProgram), `CsvMetrics` (RuntimeAndProgram)

## Programming

### 10X Editor Integration (`N10XSourceCodeAccess`)

Allows access to source code in the 10X Editor .

- **Path:** `Developer\N10XSourceCodeAccess`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Status:** Enabled by default
- **Modules:** `N10XSourceCodeAccess` (UncookedOnly)

### CLion Integration (`CLionSourceCodeAccess`)

Allows access to source code in CLion.

- **Path:** `Developer\CLionSourceCodeAccess`
- **Version:** 2.0
- **Created by:** dotBunny, Inc.
- **Status:** Enabled by default
- **Modules:** `CLionSourceCodeAccess` (UncookedOnly)

### Code Editor (`CodeEditor`)

[EXPERIMENTAL] Allows editing of code from within the Unreal editor

- **Path:** `Experimental\CodeEditor`
- **Version:** 0.1
- **Created by:** Epic Games, Inc.
- **Status:** Beta
- **Modules:** `CodeEditor` (Editor)

### Code View (`CodeView`)

Provides an in-editor code view of game classes and structures with direct IDE accessibility

- **Path:** `Experimental\CodeView`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Modules:** `CodeView` (Editor)

### CodeLite Integration (`CodeLiteSourceCodeAccess`)

Allows access to source code in CodeLite.

- **Path:** `Developer\CodeLiteSourceCodeAccess`
- **Version:** 1.0
- **Created by:** Cengiz Terzibas (yaakuro)
- **Status:** Enabled by default, Beta
- **Modules:** `CodeLiteSourceCodeAccess` (UncookedOnly)

### KDevelop Integration (`KDevelopSourceCodeAccess`)

Allows access to source code in KDevelop.

- **Path:** `Developer\KDevelopSourceCodeAccess`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Status:** Enabled by default
- **Modules:** `KDevelopSourceCodeAccess` (UncookedOnly)

### Linux Compiler-only Integration (`NullSourceCodeAccess`)

Allows access to c++ projects while only looking for clang++

- **Path:** `Developer\NullSourceCodeAccess`
- **Version:** 1.0
- **Created by:** Salamanderrake
- **Status:** Enabled by default
- **Modules:** `NullSourceCodeAccess` (UncookedOnly)

### Plugin Utilities (`PluginUtils`)

Helpers to create and edit plugins. Used by Plugin Browser.

- **Path:** `Developer\PluginUtils`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Status:** Enabled by default
- **Modules:** `PluginUtils` (Editor)
- **Depends on:** `EditorScriptingUtilities`, `PythonScriptPlugin`

### Rider Integration (`RiderSourceCodeAccess`)

Allows access to source code in Rider.

- **Path:** `Developer\RiderSourceCodeAccess`
- **Version:** 1.7
- **Created by:** JetBrains
- **Status:** Enabled by default
- **Docs:** https://github.com/JetBrains/RiderSourceCodeAccess
- **Modules:** `RiderSourceCodeAccess` (EditorNoCommandlet)

### Visual Studio Code Integration (`VisualStudioCodeSourceCodeAccess`)

Allows access to source code in Visual Studio Code.

- **Path:** `Developer\VisualStudioCodeSourceCodeAccess`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Status:** Enabled by default
- **Modules:** `VisualStudioCodeSourceCodeAccess` (UncookedOnly)

### Visual Studio Integration (`VisualStudioSourceCodeAccess`)

Allows access to source code in Visual Studio.

- **Path:** `Developer\VisualStudioSourceCodeAccess`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Status:** Enabled by default
- **Modules:** `VisualStudioSourceCodeAccess` (UncookedOnly)

### XCode Integration (`XCodeSourceCodeAccess`)

Allows access to source code in XCode.

- **Path:** `Developer\XCodeSourceCodeAccess`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Status:** Enabled by default
- **Platforms:** Mac
- **Modules:** `XCodeSourceCodeAccess` (UncookedOnly)

## Rendering

### Blueprint Material and Texture Nodes (`BlueprintMaterialTextureNodes`)

Adds blueprint editor-only nodes for reading textures and render targets as well as creating and modifiying Material Instance Constants

- **Path:** `Editor\BlueprintMaterialTextureNodes`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Modules:** `BlueprintMaterialTextureNodes` (UncookedOnly)

### Cable Component (`CableComponent`)

A simulated cable component.

- **Path:** `Runtime\CableComponent`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Status:** Enabled by default
- **Modules:** `CableComponent` (Runtime)

### Cinematic Prestreaming (`CinematicPrestreaming`)

Adds a way to record certain types of streaming data requests in cinematic cutscenes. The requests can then be played back in advance on the Sequencer timeline to pre-stream data during normal gameplay/rendering.

- **Path:** `MovieScene\CinematicPrestreaming`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Status:** Beta
- **Modules:** `CinematicPrestreaming` (Runtime), `CinematicPrestreamingEditor` (UncookedOnly)
- **Depends on:** `MovieRenderPipeline`

### Compute Framework (`ComputeFramework`)

Support for user authored GPU compute graphs

- **Path:** `Runtime\ComputeFramework`
- **Version:** 0.9
- **Created by:** Epic Games, Inc.
- **Status:** Beta
- **Modules:** `ComputeFramework` (Runtime), `ComputeFrameworkEditor` (Editor), `ComputeDataInterface` (Runtime), `EditableComputeGraph` (Runtime), `EditableComputeGraphEditor` (Editor)

### Custom Mesh Component (`CustomMeshComponent`)

A new renderable Component class that allows you to specify custom geometry via C++ or Blueprint.

- **Path:** `Runtime\CustomMeshComponent`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Status:** Enabled by default
- **Modules:** `CustomMeshComponent` (Runtime)

### Dump GPU Services (`DumpGPUServices`)

Implements automatic upload services for the DumpGPU command.

- **Path:** `Developer\DumpGPUServices`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Status:** Enabled by default, Experimental
- **Modules:** `DumpGPUServices` (Runtime)

### Dynamic Wind (`DynamicWind`)

Extremely experimental dynamic wind support for Nanite foliage.

- **Path:** `Experimental\DynamicWind`
- **Version:** 0.1
- **Created by:** Epic Games, Inc.
- **Status:** Experimental
- **Modules:** `DynamicWind` (Runtime), `DynamicWindEditor` (Editor)

### External GPU Statistics (`ExternalGPUStatistics`)

Plugin to find out more detailed GPU usage for NVIDIA, AMD, and Intel GPUs.

- **Path:** `Runtime\ExternalGPUStatistics`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Status:** Experimental
- **Platforms:** Win64, Linux
- **Modules:** `ExternalGPUStatistics` (Runtime)

### Geometry Cache from Alembic File(Experimental) (`GeometryCacheAbcFile`)

Support Geometry Cache from Alembic file without importing

- **Path:** `Experimental\GeometryCacheAbcFile`
- **Version:** 0.1
- **Created by:** Epic Games, Inc.
- **Status:** Beta
- **Modules:** `GeometryCacheAbcFile` (Editor)
- **Depends on:** `AlembicImporter`, `GeometryCache`

### GPU Reshape Plugin (`GPUReshape`)

GPU Reshape editor integration

- **Path:** `Developer\GPUReshape`
- **Version:** 0.1
- **Created by:** Epic Games, Inc.
- **Status:** Enabled by default
- **Platforms:** Win64
- **Modules:** `GPUReshape` (DeveloperTool)

### HDRIBackdrop

- **Path:** `Runtime\HDRIBackdrop`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Modules:** `HDRIBackdrop` (Editor)

### Image Plate (`ImagePlate`)

Actor and component types that provide a camera-aligned image plate

- **Path:** `Experimental\ImagePlate`
- **Version:** 0.1
- **Created by:** Epic Games, Inc.
- **Status:** Beta
- **Modules:** `ImagePlate` (Runtime), `ImagePlateEditor` (Editor)

### LiDAR Point Cloud Support (`LidarPointCloud`)

Adds support for importing, processing and rendering of LiDAR Point Clouds.

- **Path:** `Enterprise\LidarPointCloud`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Platforms:** Win64, Mac, Linux
- **Modules:** `LidarPointCloudRuntime` (Runtime), `LidarPointCloudEditor` (Editor)

### Media Compositing (`MediaCompositing`)

Actors, components and Sequencer extensions for compositing media

- **Path:** `Media\MediaCompositing`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Status:** Enabled by default
- **Modules:** `MediaCompositing` (Runtime), `MediaCompositingEditor` (Editor)
- **Depends on:** `ImgMedia`

### Modular Viewports (`ModularViewports`)

Viewport Client implementations that provide more flexibility and granularity than Game Viewport Client.

- **Path:** `Runtime\ModularViewports`
- **Version:** 0.1
- **Created by:** Epic Games, Inc.
- **Status:** Experimental
- **Modules:** `ModularViewports` (Runtime)

### Movie Render Queue (`MovieRenderPipeline`)

Advanced movie rendering pipeline for use in creating rendered cinematics or other multi-media creation.

- **Path:** `MovieScene\MovieRenderPipeline`
- **Version:** 1.3
- **Created by:** Epic Games, Inc.
- **Modules:** `MovieRenderPipelineCore` (Runtime), `MovieRenderPipelineSettings` (Runtime), `MovieRenderPipelineRenderPasses` (Runtime), `MovieRenderPipelineEditor` (Editor), `MovieRenderPipelineMP4Encoder` (Runtime), `UEOpenExrRTTI` (Runtime)
- **Depends on:** `ActorLayerUtilities`, `ConsoleVariables`, `EditorScriptingUtilities`, `LevelSequenceEditor`, `OpenColorIO`, `SequencerScripting`, `ChaosClothAsset`, `NamingTokens`

### Movie Render Queue Additional Render Passes (`MoviePipelineMaskRenderPass`)

Additional render passes for the Movie Render Queue. This currently includes the ObjectId pass (Editor Only) which generates object mattes with some limitations (using the Cryptomatte specification), and a Panoramic pass with better Sequencer integration than the Panoramic Capture plugin.

- **Path:** `MovieScene\MoviePipelineMaskRenderPass`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Status:** Beta
- **Modules:** `MoviePipelineMaskRenderPass` (UncookedOnly)
- **Depends on:** `MovieRenderPipeline`, `ActorLayerUtilities`

### Movie Render Queue DLSS/DLAA Support (`DLSSMoviePipelineSupport`)

Plugin that adds DLSS/DLAA support to Movie Render Queue.

- **Path:** `Marketplace\Nvidia\Plugins\DLSSMoviePipelineSupport`
- **Version:** 8.7.2
- **Created by:** NVIDIA
- **Modules:** `DLSSMoviePipelineSupport` (Runtime)
- **Depends on:** `MovieRenderPipeline`, `DLSS`

### Nanite Assembly Editor Utilities (`NaniteAssemblyEditorUtils`)

Experimental support for Nanite Assembly creation in blueprint.

- **Path:** `Experimental\NaniteAssemblyEditorUtils`
- **Version:** 0.1
- **Created by:** Epic Games, Inc.
- **Status:** Experimental
- **Modules:** `NaniteAssemblyEditorUtils` (Editor)

### Nanite Displaced Mesh (`NaniteDisplacedMesh`)

Asset and component types that provide a basic pre-displacement pipeline for Nanite meshes

- **Path:** `Experimental\NaniteDisplacedMesh`
- **Version:** 0.1
- **Created by:** Epic Games, Inc.
- **Status:** Beta
- **Modules:** `NaniteDisplacedMesh` (Runtime), `NaniteDisplacedMeshEditor` (Editor)

### NVIDIA DLSS Frame Generation and DLSS Multi Frame Generation (`StreamlineDLSSG`)

NVIDIA DLSS Frame Generation and DLSS Multi Frame Generation use AI to boost frame rates by generating additional high-quality frames, all while optimizing responsiveness with NVIDIA Reflex.

- **Path:** `Marketplace\Nvidia\Plugins\StreamlineDLSSG`
- **Version:** 8.7.2-SL2.11.1
- **Created by:** NVIDIA
- **Modules:** `StreamlineDLSSGBlueprint` (Runtime)
- **Depends on:** `StreamlineCore`, `StreamlineReflex`

### NVIDIA DLSS Super Resolution/Ray Reconstruction/DLAA (`DLSS`)

DLSS Super Resolution boosts frame rates by rendering fewer pixels and using AI to output high resolution frames. DLSS Ray Reconstruction enhances image quality by generating high-quality pixels between sampled rays for intensive ray traced content. DLAA is an AI-based anti-aliasing mode to improve image quality.

- **Path:** `Marketplace\Nvidia\Plugins\DLSS`
- **Version:** 8.7.2-NGX310.6.0
- **Created by:** NVIDIA
- **Modules:** `DLSSUtility` (Runtime), `DLSS` (Runtime), `DLSSBlueprint` (Runtime), `NGXRHI` (Runtime), `NGXD3D11RHI` (Runtime), `NGXD3D12RHI` (Runtime), `NGXVulkanRHIPreInit` (Runtime), `NGXVulkanRHI` (Runtime), `DLSSEditor` (Editor)
- **Depends on:** `StreamlineNGXCommon`

### NVIDIA Image Scaling (NIS) (`NIS`)

NVIDIA Image Scaling boosts frame rates using GPU scaling and sharpening.

- **Path:** `Marketplace\Nvidia\Plugins\NIS`
- **Version:** 8.7.2
- **Created by:** NVIDIA
- **Modules:** `NISCore` (Runtime), `NISShaders` (Runtime), `NISBlueprint` (Runtime)

### NVIDIA NGX/Streamline Common (`StreamlineNGXCommon`)

Please use the feature specific NVIDIA plugins for DLSS-FG, DLSS etc

- **Path:** `Marketplace\Nvidia\Plugins\StreamlineNGXCommon`
- **Version:** 8.7.2
- **Created by:** NVIDIA
- **Modules:** `StreamlineNGXCommon` (Runtime)

### NVIDIA Reflex Low Latency (`StreamlineReflex`)

NVIDIA Reflex Low Latency reduces PC latency and increases responsiveness.

- **Path:** `Marketplace\Nvidia\Plugins\StreamlineReflex`
- **Version:** 8.7.2-SL2.11.1
- **Created by:** NVIDIA
- **Modules:** `StreamlineReflexBlueprint` (Runtime)
- **Depends on:** `StreamlineCore`

### NVIDIA RTX Dynamic Vibrance (`StreamlineDeepDVC`)

NVIDIA RTX Dynamic Vibrance enhances visual clarity by dynamically tuning color saturation and contrast.

- **Path:** `Marketplace\Nvidia\Plugins\StreamlineDeepDVC`
- **Version:** 8.7.2-SL2.11.1
- **Created by:** NVIDIA
- **Modules:** `StreamlineDeepDVCBlueprint` (Runtime)
- **Depends on:** `StreamlineCore`

### NVIDIA Streamline (deprecated) (`Streamline`)

For compatibility with projects using previous versions of the Streamline plugins

- **Path:** `Marketplace\Nvidia\Plugins\Streamline`
- **Version:** 8.7.2
- **Created by:** NVIDIA
- **Depends on:** `StreamlineCore`, `StreamlineDLSSG`, `StreamlineDeepDVC`, `StreamlineReflex`

### NVIDIA Streamline Core (hidden, implementation detail) (`StreamlineCore`)

Please use the specific NVIDIA Streamline feature plugins for DLSS-FG etc

- **Path:** `Marketplace\Nvidia\Plugins\StreamlineCore`
- **Version:** 8.7.2-SL2.11.1
- **Created by:** NVIDIA
- **Modules:** `StreamlineShaders` (Runtime), `StreamlineExtension` (Runtime), `StreamlineCore` (Runtime), `StreamlineBlueprint` (Runtime), `StreamlineRHI` (Runtime), `StreamlineDXGIRHI` (Runtime), `StreamlineD3D11RHI` (Runtime), `StreamlineD3D12RHI` (Runtime)
- **Depends on:** `StreamlineNGXCommon`

### OpenColorIO (OCIO) (`OpenColorIO`)

Provides support for OpenColorIO

- **Path:** `Compositing\OpenColorIO`
- **Version:** 0.1
- **Created by:** Epic Games, Inc.
- **Status:** Beta
- **Modules:** `OpenColorIO` (Runtime), `OpenColorIOEditor` (Editor)

### PIX on Windows GPU Capture Plugin (`PixWinPlugin`)

PIX on Windows graphics debugger integration.

- **Path:** `Developer\PixWinPlugin`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Status:** Enabled by default
- **Platforms:** Win64
- **Modules:** `PixWinPlugin` (DeveloperTool)

### Procedural Mesh Component (`ProceduralMeshComponent`)

A renderable component and library of utilities for creating and modifying mesh geometry procedurally.

- **Path:** `Runtime\ProceduralMeshComponent`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Status:** Enabled by default
- **Modules:** `ProceduralMeshComponent` (Runtime), `ProceduralMeshComponentEditor` (Editor)

### RenderDoc Plugin (`RenderDocPlugin`)

RenderDoc graphics debugger/profiler integration.

- **Path:** `Developer\RenderDocPlugin`
- **Version:** 1.0
- **Created by:** Fredrik Lindh (Temaran)
- **Status:** Enabled by default
- **Docs:** https://renderdoc.org/docs/index.html
- **Modules:** `RenderDocPlugin` (DeveloperTool)

### Virtual Heightfield Mesh (`VirtualHeightfieldMesh`)

Mesh renderer for virtual texture heightfields

- **Path:** `Experimental\VirtualHeightfieldMesh`
- **Version:** 0.1
- **Created by:** Epic Games, Inc.
- **Status:** Experimental
- **Modules:** `VirtualHeightfieldMesh` (Runtime), `VirtualHeightfieldMeshEditor` (Editor)

### Volumetrics

A library of volume creation and rendering tools using Blueprints.

- **Path:** `Experimental\Volumetrics`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Depends on:** `BlueprintMaterialTextureNodes`, `Landmass`, `Niagara`

### Xcode GPU Debugger Plugin (`XcodeGPUDebuggerPlugin`)

Xcode GPU debugger integration.

- **Path:** `Developer\XcodeGPUDebuggerPlugin`
- **Version:** 1.0
- **Created by:** Apple, Inc.
- **Modules:** `XcodeGPUDebuggerPlugin` (DeveloperTool)

## Runtime

### Customizable Sequencer Tracks (Experimental) (`CustomizableSequencerTracks`)

Library that provides a blueprintable track type that can be added to sequencer

- **Path:** `MovieScene\CustomizableSequencerTracks`
- **Version:** 0.1
- **Created by:** Epic Games, Inc.
- **Status:** Beta
- **Modules:** `CustomizableSequencerTracks` (Runtime), `CustomizableSequencerTracksEditor` (Editor)

### MsQuic Runtime Plugin (`MsQuic`)

Runtime plugin for the MsQuic library.

- **Path:** `Runtime\MsQuic`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Status:** Enabled by default
- **Platforms:** Win64, Linux, Mac
- **Modules:** `MsQuicRuntime` (Runtime)

### Property Access Editor (`PropertyAccessEditor`)

Editor support for copying properties from one object to another. Required for Animation and UMG systems to function correctly

- **Path:** `Runtime\PropertyAccess`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Status:** Enabled by default
- **Modules:** `PropertyAccessEditor` (UncookedOnly)

### Remote Procedure Calls Base (`RPCBase`)

RPC base framework that client applications can use to implement RPC libraries.

- **Path:** `RPCBase`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Modules:** `RPCBase` (Runtime)

## Scripting

### Editor Scripting Utilities (`EditorScriptingUtilities`)

Helper functions to script your own UE editor functionalities with Blueprint or other scripting tools.

- **Path:** `Editor\EditorScriptingUtilities`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Status:** Beta
- **Modules:** `EditorScriptingUtilities` (Editor)

### MLflow

Optional mlflow python package and dependencies

- **Path:** `Experimental\MLflow`
- **Version:** 0.1
- **Created by:** Epic Games, Inc.
- **Status:** Experimental
- **Depends on:** `PythonMLPackages`

### Python Editor Script Plugin (`PythonScriptPlugin`)

Python integration for the Unreal Editor.

- **Path:** `Experimental\PythonScriptPlugin`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Status:** Beta
- **Docs:** https://docs.unrealengine.com/en-US/Engine/Editor/ScriptingAndAutomation/Python/index.html
- **Modules:** `PythonScriptPluginPreload` (Runtime), `PythonScriptPlugin` (UncookedOnly)
- **Depends on:** `ContentBrowserFileDataSource`

### Python Foundation Packages (`PythonFoundationPackages`)

Common Python packages such as NumPy and PyTorch used by engine plugins

- **Path:** `Experimental\PythonFoundationPackages`
- **Version:** 0.1
- **Created by:** Epic Games, Inc.
- **Status:** Experimental
- **Depends on:** `PythonScriptPlugin`

### Python ML Package (`PythonMLPackages`)

Auto-install Pytorch and related ML packages used by engine plugins

- **Path:** `Experimental\PythonMLPackages`
- **Version:** 0.1
- **Created by:** Epic Games, Inc.
- **Status:** Experimental
- **Depends on:** `PythonFoundationPackages`

### Sequencer Scripting (`SequencerScripting`)

Python and editor utility scripting extensions for sequencer and movie scenes

- **Path:** `MovieScene\SequencerScripting`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Status:** Beta
- **Modules:** `SequencerScripting` (Runtime), `SequencerScriptingEditor` (Editor)
- **Depends on:** `PythonScriptPlugin`

### Slate Scripting (`SlateScripting`)

Allows interacting with Slate through scripting

- **Path:** `Slate\SlateScripting`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Modules:** `SlateScriptingCommands` (Runtime)

### TargetDeviceServices scripting library (`TargetDeviceServicesScripting`)

Set of blueprint functions that enables working with TargetDeviceServices module via scripting

- **Path:** `Experimental\TargetDeviceServicesScripting`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Status:** Experimental
- **Modules:** `TargetDeviceServicesScripting` (Editor)

### Tensorboard

Optional tensorboard python package and dependencies

- **Path:** `Experimental\Tensorboard`
- **Version:** 0.1
- **Created by:** Epic Games, Inc.
- **Status:** Experimental
- **Depends on:** `PythonMLPackages`

## Security

### Security Sandbox (`SecuritySandbox`)

Provides features to help reduce the operating system permissions your game client runs with and therefore reduce the impact to players if an attacker takes control of it through a vulnerability.

- **Path:** `Experimental\SecuritySandbox`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Status:** Experimental
- **Modules:** `SecuritySandbox` (Runtime)

## Source Control

### Changelist Reviews (`ChangelistReview`)

Review source control changelists

- **Path:** `Editor\ChangelistReview`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Status:** Enabled by default
- **Modules:** `ChangelistReview` (Editor)

### Directory Placeholder (`DirectoryPlaceholder`)

Adds a lightweight Directory Placeholder asset type, which can be added to otherwise empty folders in order to add them to source control.

- **Path:** `Developer\DirectoryPlaceholder`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Status:** Experimental
- **Modules:** `DirectoryPlaceholder` (Editor)

### Git (`GitSourceControl`)

Git source control management

- **Path:** `Developer\GitSourceControl`
- **Version:** 1.4
- **Created by:** SRombauts and Epic Games, Inc.
- **Status:** Enabled by default, Beta
- **Modules:** `GitSourceControl` (Editor)

### Perforce (`PerforceSourceControl`)

Perforce source control management

- **Path:** `Developer\PerforceSourceControl`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Status:** Enabled by default
- **Modules:** `PerforceSourceControl` (UncookedOnly)

### Plastic SCM (`PlasticSourceControl`)

Unity Version Control (formerly Plastic SCM)

- **Path:** `Developer\PlasticSourceControl`
- **Version:** 1.11.0
- **Created by:** SRombauts for Codice Software.
- **Status:** Enabled by default
- **Docs:** https://docs.unity.com/ugs/en-us/manual/devops/manual/vcs-plugins/unreal-plugin
- **Modules:** `PlasticSourceControl` (UncookedOnly)

### Subversion (`SubversionSourceControl`)

Subversion source control management

- **Path:** `Developer\SubversionSourceControl`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Status:** Enabled by default
- **Modules:** `SubversionSourceControl` (UncookedOnly)

## Telemetry

### Editor Telemetry (`EditorTelemetry`)

Plugin that emits common telemetry events from the Editor

- **Path:** `Experimental\EditorTelemetry`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Status:** Enabled by default
- **Modules:** `EditorTelemetry` (Editor)
- **Depends on:** `DataValidation`

### Editor Telemetry (`RuntimeTelemetry`)

Plugin that emits common telemetry events from the Editor

- **Path:** `Experimental\RuntimeTelemetry`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Status:** Enabled by default
- **Modules:** `RuntimeTelemetry` (RuntimeAndProgram)

## Testing

### Audio Code Quality Tests (`AudioCQTests`)

Audio Code Quality Tests

- **Path:** `Tests\AudioCQTests`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Modules:** `AudioCQTests` (DeveloperTool)

### AutomatedPerfTesting

This plugin provides Gauntlet Test Controllers to facilitate automatic performance testing.

- **Path:** `Performance\AutomatedPerfTesting`
- **Version:** 0.1
- **Status:** Experimental
- **Modules:** `AutomatedPerfTesting` (Runtime)
- **Depends on:** `Gauntlet`, `ProjectLauncher`

### AutomatedPerfTestTools

Tools for Automated Perf Testing framework

- **Path:** `Performance\AutomatedPerfTestTools`
- **Version:** 0.1
- **Status:** Enabled by default, Experimental
- **Modules:** `AutomatedPerfTestLaunchExtension` (Editor)
- **Depends on:** `ProjectLauncher`

### Automation Controller RPC Component (`AutomationControllerRpc`)

Enabling the use of the Automation Controller to run registered tests through remote procedure calls

- **Path:** `AutomationControllerRpc`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Status:** Experimental
- **Modules:** `AutomationControllerRpc` (Runtime)

### Automation Driver Tests (`AutomationDriverTests`)

- **Path:** `Tests\AutomationDriverTests`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Modules:** `AutomationDriverTests` (UncookedOnly)

### Automation Utilities (`AutomationUtils`)

Tools and Utilities for Automation purposes

- **Path:** `Experimental\AutomationUtils`
- **Version:** 0.1
- **Created by:** Epic Games, Inc.
- **Status:** Enabled by default, Beta
- **Modules:** `AutomationUtils` (Runtime), `AutomationUtilsEditor` (Editor)

### Code Quality Tests Unreal Test Plugin (`CQTest`)

Tests for the CQTest Unreal Engine module

- **Path:** `Tests\CQTest`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Modules:** `CQTestTests` (DeveloperTool)

### Editor Tests (`EditorTests`)

- **Path:** `Tests\EditorTests`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Modules:** `EditorTests` (Editor)

### Enhanced Input Code Quality Unreal Test Plugin (`CQTestEnhancedInput`)

Simplified testing of the Enhanced Input for Unreal Engine

- **Path:** `Tests\CQTestEnhancedInput`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Status:** Beta
- **Modules:** `CQTestEnhancedInput` (DeveloperTool), `CQTestEnhancedInputTests` (DeveloperTool)
- **Depends on:** `EnhancedInput`

### Experimental Code Quality Unreal Test Plugin (`CQTestExperimental`)

Simplified testing of experimental features for Unreal Engine

- **Path:** `Tests\CQTestExperimental`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Status:** Experimental
- **Modules:** `CQTestExperimentalTests` (DeveloperTool)

### FbxAutomationTestBuilder

- **Path:** `Tests\FbxAutomationTestBuilder`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Modules:** `FbxAutomationTestBuilder` (Editor)

### Functional Testing Editor (`FunctionalTestingEditor`)

- **Path:** `Tests\FunctionalTestingEditor`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Modules:** `FunctionalTestingEditor` (Editor)

### Gauntlet

Provides a helper class for creating and managing tests in your game

- **Path:** `Experimental\Gauntlet`
- **Version:** 0.1
- **Created by:** Epic Games, Inc.
- **Status:** Beta
- **Modules:** `Gauntlet` (Runtime)

### Interchange Tests (`InterchangeTests`)

Plugin for Interchange automation tests.

- **Path:** `Tests\InterchangeTests`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Status:** Enabled by default, Beta
- **Platforms:** Win64, Linux, Mac
- **Modules:** `InterchangeTests` (Editor), `InterchangeTestEditor` (Editor)
- **Depends on:** `Interchange`, `VariantManagerContent`, `EditorScriptingUtilities`

### Python Automation Test (`PythonAutomationTest`)

- **Path:** `Tests\PythonAutomationTest`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Status:** Beta
- **Modules:** `PythonAutomationTest` (Editor)
- **Depends on:** `PythonScriptPlugin`, `FunctionalTestingEditor`

### RHI Tests (`RHITests`)

- **Path:** `Tests\RHITests`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Modules:** `RHITests` (Runtime)

### Runtime Tests (`RuntimeTests`)

Automated tests for runtime code used in both editor and cooked builds

- **Path:** `Tests\RuntimeTests`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Modules:** `RuntimeTests` (Runtime)
- **Depends on:** `AsyncMessageSystem`

### TestFramework

- **Path:** `Tests\TestFramework`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Modules:** `TestFramework` (DeveloperTool)

### TestSamples

- **Path:** `Tests\TestSamples`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Modules:** `TestSamples` (Editor)

### WidgetAutomationTests

- **Path:** `Tests\WidgetAutomationTests`
- **Version:** 1.0
- **Created by:** Epic Games, Inc
- **Status:** Experimental
- **Modules:** `WidgetAutomationTests` (Editor)
- **Depends on:** `EditorTests`

## Text

### MovieSceneTextTrack

Deprecated plugin. Text support moved to Movie Scene Tracks (built-in).

- **Path:** `MovieScene\MovieSceneTextTrack`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Status:** Experimental
- **Modules:** `MovieSceneTextTrack` (Runtime), `MovieSceneTextTrackEditor` (Editor)

### Text 3D (`Text3D`)

Tool to create 3D Text with advanced options

- **Path:** `VirtualProduction\Text3D`
- **Created by:** Epic Games, Inc.
- **Modules:** `Text3D` (Runtime), `Text3DEditor` (Editor)
- **Depends on:** `GeometryProcessing`, `GeometryScripting`, `GeometryMask`

## UI

### Common UI Plugin (`CommonUI`)

A repository for game independent UI elements.

- **Path:** `Runtime\CommonUI`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Modules:** `CommonUI` (Runtime), `CommonUIEditor` (Editor), `CommonInput` (Runtime)
- **Depends on:** `EngineAssetDefinitions`, `GameplayTagsEditor`, `EnhancedInput`

### Field Notification Trace (`FieldNotificationTrace`)

Add support to trace field notification object.

- **Path:** `Developer\FieldNotificationTrace`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Status:** Beta
- **Modules:** `FieldNotificationTrace` (Runtime), `FieldNotificationTraceEditor` (Editor)
- **Depends on:** `GameplayInsights`

### NVIDIA UI Widgets Lib (`UIWidgetsLib`)

Plugin for UI controls and procedural widgets that facilitate implementing UIs

- **Path:** `Marketplace\Nvidia\Samples\DLSS4Sample\Plugins\UIWidgetsLib`
- **Version:** 1.1
- **Created by:** NVIDIA Corp.

### Slate Model View Viewmodel (`SlateModelViewViewModel`)

Implementation of the Model View Viewmodel pattern for Slate

- **Path:** `Experimental\SlateModelViewViewModel`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Modules:** `SlateMVVM` (Runtime)

### SlateIM

An immediate mode wrapper for Slate. Intended for building debugging tools.

- **Path:** `Experimental\SlateIM`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Status:** Experimental
- **Modules:** `SlateIM` (Runtime), `SlateIMEngine` (Runtime), `SlateIMInGame` (Runtime), `SlateIMBlueprint` (Runtime)

### UIFramework

A framework to control UMG from server.

- **Path:** `Experimental\UIFramework`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Modules:** `UIFramework` (Runtime)
- **Depends on:** `ModelViewViewModel`, `LocalizableMessage`, `CommonUI`

### UMG ToolSet (`UMGToolSet`)

AI assistant tools for creating and manipulating UMG widgets via reflection.

- **Path:** `Experimental\Toolsets\UMGToolSet`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Status:** Experimental
- **Modules:** `UMGToolSet` (Editor)
- **Depends on:** `ToolsetRegistry`

### UMG Viewmodel (`ModelViewViewModel`)

A plugin to support the Model-View-Viewmodel pattern in UMG.

- **Path:** `Runtime\ModelViewViewModel`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Status:** Beta
- **Modules:** `ModelViewViewModel` (Runtime), `ModelViewViewModelBlueprint` (UncookedOnly), `ModelViewViewModelEditor` (Editor), `ModelViewViewModelDebugger` (UncookedOnly), `ModelViewViewModelDebuggerEditor` (Editor)
- **Depends on:** `EnhancedInput`

### UMG Viewmodel for UMG Preview (`ModelViewViewModelPreview`)

A plugin to support UMG MVVM within the UMG Widget Preview plugin.

- **Path:** `Editor\ModelViewViewModelPreview`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Status:** Beta
- **Modules:** `ModelViewViewModelPreview` (Editor)
- **Depends on:** `ModelViewViewModel`, `UMGWidgetPreview`

### UMG Widget Preview (`UMGWidgetPreview`)

Quickly preview and debug UMG widgets without running PIE.

- **Path:** `Editor\UMGWidgetPreview`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Status:** Enabled by default, Experimental
- **Modules:** `UMGWidgetPreview` (Editor)
- **Depends on:** `DataValidation`

### Web Browser (`WebBrowserWidget`)

Allows the user to create a Web Browser Widget

- **Path:** `Runtime\WebBrowserWidget`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Modules:** `WebBrowserWidget` (Runtime)

### Web Browser to Native Proxying (`WebBrowserNativeProxy`)

Maintains the browser to native proxy and provides hooks for registering UObjects bindings

- **Path:** `Runtime\WebBrowserNativeProxy`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Modules:** `WebBrowserNativeProxy` (Runtime)

## Uncategorized

### AutomationTestToolset

Automation test discovery and execution tools.

- **Path:** `Experimental\Toolsets\AutomationTestToolset`
- **Version:** 1.0
- **Status:** Experimental
- **Modules:** `AutomationTestToolset` (Editor), `AutomationTestToolsetTests` (Editor)
- **Depends on:** `ToolsetRegistry`

### Chaos Niagara (`ChaosNiagara`)

Import destruction data from Chaos into Niagara to generate secondary destruction effects.

- **Path:** `Experimental\ChaosNiagara`
- **Version:** 0.1
- **Created by:** Epic Games, Inc.
- **Status:** Enabled by default, Beta
- **Modules:** `ChaosNiagara` (Runtime)
- **Depends on:** `Niagara`, `ChaosSolverPlugin`

### Default Install Bundle Manager (`DefaultInstallBundleManager`)

Default engine handler for downloading, patching, and mounting content bundles while the game is running.

- **Path:** `Experimental\DefaultInstallBundleManager`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Modules:** `DefaultInstallBundleManager` (Runtime)
- **Depends on:** `OnlineSubsystem`, `OnlineFramework`, `PlatformDLC`

### DLSS_WinGDK

- **Path:** `Marketplace\Nvidia\Platforms\WinGDK\Plugins\DLSS`
- **Modules:** `DLSSUtility` (Runtime), `DLSS` (Runtime), `NGXRHI` (Runtime), `NGXD3D11RHI` (Runtime), `NGXD3D12RHI` (Runtime), `NGXVulkanRHIPreInit` (Runtime), `NGXVulkanRHI` (Runtime)

### Interchange AxF (`InterchangeAxF`)

Imports AxF2UE files from X-Rite Pantora as Substrate materials via the Interchange framework.

- **Path:** `Experimental\InterchangeAxF\Runtime`
- **Version:** 1.0
- **Status:** Experimental
- **Platforms:** Win64, Linux, Mac
- **Modules:** `InterchangeAxF` (Editor)
- **Depends on:** `Interchange`, `InterchangeAxFAssets`

### Interchange AxF Assets (`InterchangeAxfAssets`)

The Interchange AxF Assets plugin exposes the assets used by the InterchangeAxf import plugin.

- **Path:** `Experimental\InterchangeAxF\Assets`
- **Version:** 1.0
- **Status:** Enabled by default, Experimental
- **Modules:** `InterchangeAxFAssets` (Runtime)
- **Depends on:** `InterchangeAssets`, `BaseMaterial`

### Level Streaming Persistence (`LevelStreamingPersistence`)

An experimental framework for persisting world state: actor and subobject property values, actor destroyed states, and actor respawning. State is associated with streaming levels, and optionally the persistent level.

- **Path:** `Runtime\LevelStreamingPersistence`
- **Version:** 0.2
- **Created by:** Epic Games, Inc.
- **Status:** Experimental
- **Modules:** `LevelStreamingPersistence` (Runtime)

### LiveCodingToolset

Live Coding compile toolset.

- **Path:** `Experimental\Toolsets\LiveCodingToolset`
- **Version:** 1.0
- **Status:** Experimental
- **Modules:** `LiveCodingToolset` (Editor), `LiveCodingToolsetTests` (Editor)
- **Depends on:** `ToolsetRegistry`

### MakeCookedEditorAsDLC

This plugin is used in conjunction with the MakeCookedEditor UAT script to generate a cooked editor as a DLC add-on to a cooked client. It does not need to be enabled.

- **Path:** `Editor\MakeCookedEditorAsDLC`
- **Created by:** Epic Games, Inc.

### SlateInspectorToolset

Slate UI automation and inspection tools.

- **Path:** `Experimental\Toolsets\SlateInspectorToolset`
- **Version:** 1.0
- **Status:** Experimental
- **Modules:** `SlateInspectorToolset` (Editor), `SlateInspectorToolsetTests` (Editor)
- **Depends on:** `ToolsetRegistry`

### SpatialReadiness

- **Path:** `Experimental\SpatialReadiness`
- **Modules:** `SpatialReadiness` (Runtime)
- **Depends on:** `ChaosUserDataPT`

### StreamlineCore_WinGDK

- **Path:** `Marketplace\Nvidia\Platforms\WinGDK\Plugins\StreamlineCore`
- **Modules:** `StreamlineShaders` (Runtime), `StreamlineCore` (Runtime), `StreamlineRHI` (Runtime), `StreamlineDXGIRHI` (Runtime), `StreamlineD3D11RHI` (Runtime), `StreamlineD3D12RHI` (Runtime)

### Terminal

Native Slate terminal emulator.

- **Path:** `Experimental\Terminal`
- **Version:** 1.0
- **Status:** Experimental
- **Modules:** `Terminal` (Editor), `TerminalTests` (Editor)

### VerseModuleIndependenceA

Test fixture plugin A for the Verse module independence test. Defines a_class which inherits from b_class in VerseModuleIndependenceB.

- **Path:** `Tests\VerseModuleIndependenceA`
- **Version:** 1.0
- **Depends on:** `VerseModuleIndependenceB`

### VerseModuleIndependenceB

Test fixture plugin B for the Verse module independence test. Defines b_class which is imported by VerseModuleIndependenceA.

- **Path:** `Tests\VerseModuleIndependenceB`
- **Version:** 1.0

## Virtual Production

### Accumulation Depth of Field (`AccumulationDOF`)

Thin-lens aperture-sampled depth of field for production rendering

- **Path:** `VirtualProduction\AccumulationDOF`
- **Version:** 1.0
- **Created by:** Epic Games
- **Status:** Experimental
- **Modules:** `AccumulationDOF` (Runtime), `AccumulationDOFEditor` (Editor)
- **Depends on:** `MovieRenderPipeline`

### Actor Modifier (`ActorModifier`)

Actual implementation of modifiers for actors based on ActorModifierCore plugin

- **Path:** `VirtualProduction\ActorModifier`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Modules:** `ActorModifier` (Runtime), `ActorModifierEditor` (Editor), `ActorModifierLayout` (Runtime), `ActorModifierRendering` (Runtime)
- **Depends on:** `ActorModifierCore`, `ClonerEffector`, `CompositeCore`

### Actor Modifier Core (`ActorModifierCore`)

Use modifier objects on actors to apply a custom behavior

- **Path:** `VirtualProduction\ActorModifierCore`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Modules:** `ActorModifierCore` (Runtime), `ActorModifierCoreBlueprint` (UncookedOnly), `ActorModifierCoreEditor` (Editor)
- **Depends on:** `OperatorStack`

### Camera Calibration (`CameraCalibration`)

Framework to support lens distortion and camera calibration in engine.

- **Path:** `VirtualProduction\CameraCalibration`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Status:** Beta
- **Modules:** `CameraCalibrationEditor` (Editor), `TrackingAlignment` (Runtime), `TrackingAlignmentEditor` (Editor)
- **Depends on:** `CameraCalibrationCore`, `LensComponent`, `MediaFrameworkUtilities`, `OpenCVLensDistortion`

### Camera Calibration Core (`CameraCalibrationCore`)

Supports lens distortion and camera calibration.

- **Path:** `VirtualProduction\CameraCalibrationCore`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Status:** Beta
- **Modules:** `CameraCalibrationCore` (Runtime), `CameraCalibrationCoreEditor` (Editor)
- **Depends on:** `GameplayCameras`, `ProceduralMeshComponent`

### Camera Calibration Machine Learning (`CameraCalibrationML`)

Reference implementation of a machine learning approach to distortion calibration.

- **Path:** `VirtualProduction\CameraCalibrationML`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Status:** Experimental
- **Modules:** `CameraCalibrationML` (Editor)
- **Depends on:** `CameraCalibration`, `PythonMLPackages`

### Capture Data (`CaptureData`)

Classes releated to captured data

- **Path:** `VirtualProduction\CaptureData`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Modules:** `CaptureDataCore` (Runtime), `CaptureDataEditor` (Editor), `CaptureDataUtils` (Runtime)
- **Depends on:** `ImgMedia`, `CameraCalibrationCore`, `EditorScriptingUtilities`

### Capture Manager Application (`CaptureManagerApp`)

The Capture Manager allows control and monitoring of the capture device, obtains and transcodes the data from the devices and upload the data for import to the UE

- **Path:** `VirtualProduction\CaptureManager\CaptureManagerApp`
- **Version:** 1.0.0
- **Created by:** Epic Games, Inc.
- **Modules:** `CaptureManagerEditor` (Editor), `CaptureManagerUnrealEndpoint` (Editor), `CaptureManagerSettings` (Editor), `LiveLinkCapabilities` (Editor), `IngestLiveLinkDevice` (Editor)
- **Depends on:** `LiveLinkHub`, `CaptureManagerCore`, `CaptureData`, `LiveLinkDevice`, `ElectraPlayer`, `MJPEGDecoderElectra`, `MediaFrameworkUtilities`

### Capture Manager Core (`CaptureManagerCore`)

The Capture Manager Core plugin contains utility modules that are shared between Capture Manager App plugin and Capture Manager Editor plugin.

- **Path:** `VirtualProduction\CaptureManager\CaptureManagerCore`
- **Version:** 1.0.0
- **Created by:** Epic Games, Inc.
- **Modules:** `CaptureUtils` (Runtime), `CaptureProtocolStack` (Runtime), `CaptureManagerCPSClient` (Runtime), `CaptureManagerPipeline` (Editor), `CaptureManagerMediaRW` (Editor), `CaptureDataConverter` (Editor), `DataIngestCore` (Editor), `LiveLinkHubCaptureMessaging` (Editor), `CaptureManagerStyle` (Editor), `CaptureManagerTakeMetadata` (Editor), `CaptureMetadataExtraction` (Editor)
- **Depends on:** `CaptureData`, `ControlFlows`, `NamingTokens`, `ElectraPlayer`

### Capture Manager Devices (`CaptureManagerDevices`)

The Capture Manager Devices contains devices that can be used from the Capture Manager layout of the LiveLink Hub

- **Path:** `VirtualProduction\CaptureManager\CaptureManagerDevices`
- **Version:** 1.0.0
- **Created by:** Epic Games, Inc.
- **Modules:** `MonoVideoIngestDevice` (Editor), `CPSLiveLinkDevice` (Editor), `TakeArchiveIngestDevice` (Editor), `StereoVideoIngestDevice` (Editor), `VideoLiveLinkDeviceCommon` (Editor)
- **Depends on:** `CaptureManagerApp`, `CaptureManagerCore`, `RTSPMedia`

### Capture Manager Editor (`CaptureManagerEditor`)

The Capture Manager Editor plugin is used for importing the Capture archive data into UE/UEFN to create necessary assets

- **Path:** `VirtualProduction\CaptureManager\CaptureManagerEditor`
- **Version:** 1.0.0
- **Created by:** Epic Games, Inc.
- **Modules:** `CaptureManagerEditorSettings` (Editor), `LiveLinkHubWorkerManager` (Editor), `LiveLinkHubExportServer` (Editor), `DataIngestCoreEditor` (Editor), `LiveLinkHubDiscoveryEditor` (Editor), `CaptureManagerIngestBlueprint` (Editor), `CaptureManagerDeviceBlueprint` (Editor)
- **Depends on:** `ImgMedia`, `CameraCalibrationCore`, `CaptureManagerCore`, `CaptureData`, `NamingTokens`, `LiveLinkHub`

### CineCameraRigs

Extended camera rigs for cinematic workflow

- **Path:** `Experimental\CineCameraRigs`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Status:** Beta
- **Modules:** `CineCameraRigs` (Runtime), `CineCameraRigsEditor` (Editor)
- **Depends on:** `EditorScriptingUtilities`, `ConcertSyncCore`, `SequencerScripting`, `LevelSequenceEditor`

### CineCameraSceneCapture

This plugin adds the ability to render cine camera views into Render Targets identically to Scene Capture

- **Path:** `Experimental\CineCameraSceneCapture`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Status:** Experimental
- **Modules:** `CineCameraSceneCapture` (Runtime)
- **Depends on:** `OpenColorIO`

### Cinematic Assembly Tools (CAT) (`CinematicAssemblyTools`)

CAT is a suite of cinematic pipeline tools for shot management and linear content creation

- **Path:** `VirtualProduction\CinematicAssemblyTools`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Status:** Experimental
- **Modules:** `CineAssemblyTools` (Runtime), `CineAssemblyToolsEditor` (Editor)
- **Depends on:** `LevelSequenceEditor`, `DirectoryPlaceholder`, `MovieRenderPipeline`, `NamingTokens`, `Takes`

### Cloners and Effectors (`ClonerEffector`)

Niagara based cloner system with various layouts and effector affecting each clone instances

- **Path:** `VirtualProduction\ClonerEffector`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Modules:** `ClonerEffector` (Runtime), `ClonerEffectorEditor` (Editor), `ClonerEffectorMeshBuilder` (Runtime)
- **Depends on:** `GeometryMask`, `GeometryScripting`, `MeshModelingToolsetExp`, `ProceduralMeshComponent`, `Niagara`, `NiagaraSimCaching`

### Composite Plane (`CompositePlane`)

Provides a cine camera actor for projecting textures and videos

- **Path:** `VirtualProduction\CompositePlane`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Status:** Beta
- **Modules:** `CompositePlane` (Editor)

### Console Variables Editor (`ConsoleVariables`)

Save, load and control Console Variables (cvars) from this panel using Slate.

- **Path:** `Editor\ConsoleVariablesEditor`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Status:** Enabled by default
- **Modules:** `ConsoleVariablesEditor` (UncookedOnly), `ConsoleVariablesEditorRuntime` (Runtime)
- **Depends on:** `ConcertSyncClient`, `ConcertSyncCore`, `ConcertMain`, `ConcertSharedSlate`

### Custom Details View (`CustomDetailsView`)

- **Path:** `VirtualProduction\CustomDetailsView`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Modules:** `CustomDetailsView` (Editor)

### Datasmith MVR (`DatasmithMVR`)

Enabled support to import .udatasmith files with MVR content.

- **Path:** `VirtualProduction\DMX\DatasmithMVR`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Modules:** `DatasmithMVRTranslator` (Editor)
- **Depends on:** `DMXEngine`, `DatasmithContent`, `DatasmithImporter`

### DMX Control Console (`DMXControlConsole`)

Console that can be patched from DMX Libraries and sends DMX to Output Ports

- **Path:** `VirtualProduction\DMX\DMXControlConsole`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Modules:** `DMXControlConsole` (Runtime), `DMXControlConsoleEditor` (Editor)
- **Depends on:** `DMXProtocol`, `DMXEngine`

### DMX DisplayCluster (`DMXDisplayCluster`)

Allows integration between DMX and DisplayCluster

- **Path:** `VirtualProduction\DMX\DMXDisplayCluster`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Modules:** `DMXDisplayCluster` (Runtime), `DMXDisplayClusterLightCard` (Runtime)
- **Depends on:** `DMXEngine`, `DMXProtocol`, `nDisplay`, `nDisplayModularFeatures`

### DMX Engine (`DMXEngine`)

Functionality and assets for communication with DigitalMultiplexer (DMX) enabled devices

- **Path:** `VirtualProduction\DMX\DMXEngine`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Modules:** `DMXBlueprintGraph` (UncookedOnly), `DMXEditor` (Editor), `DMXRuntime` (Runtime)
- **Depends on:** `DatasmithContent`, `DMXGDTF`, `DMXModularFeatures`, `DMXProtocol`, `Takes`

### DMX Fixtures (`DMXFixtures`)

DMX Light Fixtures Blueprints

- **Path:** `VirtualProduction\DMX\DMXFixtures`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Modules:** `DMXFixtures` (Runtime)
- **Depends on:** `DMXEngine`, `DMXModularFeatures`, `DMXProtocol`, `ProceduralMeshComponent`

### DMX GDTF (`DMXGDTF`)

Implementation of the GDTF standard using Unreal Engine types

- **Path:** `VirtualProduction\DMX\DMXGDTF`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Modules:** `DMXGDTF` (Runtime), `DMXGDTFTests` (Editor), `DMXZip` (Runtime)

### DMX Pixel Mapping (`DMXPixelMapping`)

Tools set for map LED digital pixel strip or fixture arrays regardless of shape or size

- **Path:** `VirtualProduction\DMX\DMXPixelMapping`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Modules:** `DMXPixelMappingCore` (Runtime), `DMXPixelMappingRuntime` (Runtime), `DMXPixelMappingEditor` (Editor), `DMXPixelMappingEditorWidgets` (Editor), `DMXPixelMappingBlueprintGraph` (UncookedOnly), `DMXPixelMappingRenderer` (Runtime)
- **Depends on:** `DMXProtocol`, `DMXEngine`

### DMX Protocol (`DMXProtocol`)

DMX Protocols implementation

- **Path:** `VirtualProduction\DMX\DMXProtocol`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Modules:** `DMXProtocol` (Runtime), `DMXProtocolArtNet` (Runtime), `DMXProtocolSACN` (Runtime), `DMXProtocolEditor` (Editor), `DMXProtocolBlueprintGraph` (UncookedOnly)

### Geometry Mask (`GeometryMask`)

- **Path:** `VirtualProduction\GeometryMask`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Modules:** `GeometryMask` (Runtime), `GeometryMaskEditor` (Editor)

### ICVFX

Conveniently collects plugins for In-Camera VFX

- **Path:** `VirtualProduction\ICVFX`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Status:** Beta
- **Depends on:** `AjaMedia`, `BlackmagicMedia`, `CameraCalibration`, `Composure`, `ColorCorrectRegions`, `GPULightmass`, `LevelSnapshots`, `MultiUserClient`, `LiveLink`, `LiveLinkOverNDisplay`, `LiveLinkLens`, `LiveLinkCamera`, `MediaFrameworkUtilities`, `MultiUserTakes`, `nDisplay`, `OSC`, `OpenColorIO`, `RemoteControl`, `RemoteControlWebInterface`, `StageMonitoring`, `Switchboard`, `Takes`, `TimedDataMonitor`, `SequencerScripting`, `ConsoleVariables`, `VirtualProductionUtilities`, `EpicStageApp`, `RivermaxMedia`, `ICVFXTesting`

### ICVFXTesting

Testing utilities to be used by ICVFX projects

- **Path:** `VirtualProduction\ICVFXTesting`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Status:** Beta
- **Modules:** `ICVFXTesting` (Runtime)
- **Depends on:** `Gauntlet`, `LiveLinkCamera`, `nDisplay`

### Inline Material Instance (`InlineMaterialInstance`)

Allows creation and modification of materials within the property editor

- **Path:** `Experimental\InlineMaterialInstance`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Status:** Beta
- **Modules:** `InlineMaterialInstanceEditor` (Editor)

### Led Wall Calibration (`LedWallCalibration`)

Tools for Led Wall calibration

- **Path:** `Experimental\VirtualProduction\LedWallCalibration`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Status:** Beta
- **Modules:** `LedWallCalibrationEditor` (Editor), `LedWallCalibration` (Runtime)
- **Depends on:** `CameraCalibrationCore`, `OpenCV`

### Lens Component (`LensComponent`)

Implements the Lens Component for adding distortion to a cinematic camera

- **Path:** `VirtualProduction\LensComponent`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Status:** Beta
- **Modules:** `LensComponent` (Runtime), `LensComponentEditor` (Editor)
- **Depends on:** `CameraCalibrationCore`, `LiveLink`, `Takes`

### LevelSnapshots

- **Path:** `VirtualProduction\LevelSnapshots`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Status:** Beta
- **Modules:** `LevelSnapshots` (UncookedOnly), `LevelSnapshotFilters` (UncookedOnly), `LevelSnapshotsEditor` (UncookedOnly), `FoliageSupport` (UncookedOnly), `nDisplaySupport` (UncookedOnly)
- **Depends on:** `EngineAssetDefinitions`

### Live Link Hub OBS Device (`LiveLinkOBSDevice`)

Live Link Hub device for controlling OBS Studio recording and ingesting recorded video as mono takes via the OBS WebSocket v5 protocol.

- **Path:** `VirtualProduction\LiveLinkOBSDevice`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Status:** Experimental
- **Modules:** `LiveLinkOBSDevice` (Editor)
- **Depends on:** `CaptureManagerApp`, `CaptureManagerDevices`, `LiveLinkDevice`, `LiveLinkHub`

### Live Link KiPro Device (`LiveLinkKiProDevice`)

AJA Ki Pro recorder support for Live Link Hub with recording and connection capabilities

- **Path:** `VirtualProduction\LiveLinkKiProDevice`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Status:** Experimental
- **Modules:** `LiveLinkKiProDevice` (Editor)
- **Depends on:** `LiveLinkDevice`, `LiveLinkGenericRecordingDevice`, `PythonScriptPlugin`

### Live Link Sound Device (`LiveLinkSoundDevice`)

Sound Devices recorder support for Live Link Hub with recording and connection capabilities

- **Path:** `VirtualProduction\LiveLinkSoundDevice`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Status:** Experimental
- **Modules:** `LiveLinkSoundDevice` (Editor)
- **Depends on:** `LiveLinkDevice`

### LiveLinkCamera

Live Link plugin adding functionalities for camera handling

- **Path:** `VirtualProduction\LiveLinkCamera`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Status:** Beta
- **Modules:** `LiveLinkCamera` (Runtime), `LiveLinkCameraEditor` (Editor), `LiveLinkCameraRecording` (UncookedOnly)
- **Depends on:** `LiveLink`, `CameraCalibrationCore`, `LensComponent`

### LiveLinkFreeD

Live Link plugin for the FreeD protocol

- **Path:** `VirtualProduction\LiveLinkFreeD`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Status:** Beta
- **Modules:** `LiveLinkFreeD` (Runtime)
- **Depends on:** `UdpMessaging`

### LiveLinkInputDevice

Live Link plugin for Unreal Engine Input Devices, i.e. Game Controllers. It uses the InputDevice system to query values and share state over LiveLink.

- **Path:** `VirtualProduction\LiveLinkInputDevice`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Status:** Beta
- **Modules:** `LiveLinkInputDevice` (Runtime)
- **Depends on:** `LiveLink`

### LiveLinkLens

Adds a new LiveLink LensRole and LensController to support streaming of pre-calibrated lens data

- **Path:** `VirtualProduction\LiveLinkLens`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Status:** Beta
- **Modules:** `LiveLinkLens` (Runtime)
- **Depends on:** `LiveLink`, `CameraCalibrationCore`, `LensComponent`

### LiveLinkMasterLockit

Live Link support for the Ambient MasterLockit metadata server

- **Path:** `VirtualProduction\LiveLinkMasterLockit`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Status:** Beta
- **Modules:** `LiveLinkMasterLockit` (Runtime), `LiveLinkMasterLockitEditor` (Editor)

### LiveLinkOpenTrackIO

Live Link plugin for supporting OpenTrackIO (https://opentrackio.org) devices in Unreal Engine or Live Link Hub.

- **Path:** `VirtualProduction\LiveLinkOpenTrackIO`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Status:** Beta
- **Modules:** `LiveLinkOpenTrackIO` (Runtime)
- **Depends on:** `LiveLink`, `LiveLinkCamera`, `LiveLinkLens`

### LiveLinkOpenVR

Live Link plugin for OpenVR (Not supported for native arm64.)

- **Path:** `Experimental\LiveLinkOpenVR`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Status:** Experimental
- **Platforms:** Win64
- **Modules:** `LiveLinkOpenVR` (Runtime)

### LiveLinkPrestonMDR

Live Link support for the Preston MDR-3 Motor Driver

- **Path:** `VirtualProduction\LiveLinkPrestonMDR`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Status:** Beta
- **Modules:** `LiveLinkPrestonMDR` (Runtime), `LiveLinkPrestonMDREditor` (Editor)

### LiveLinkVRPN

Live Link plugin for the VRPN protocol

- **Path:** `VirtualProduction\LiveLinkVRPN`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Status:** Beta
- **Modules:** `LiveLinkVRPN` (Runtime)
- **Depends on:** `UdpMessaging`

### LiveLinkXR

Live Link plugin for using XR tracked devices

- **Path:** `VirtualProduction\LiveLinkXR`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Status:** Beta
- **Platforms:** Win64
- **Modules:** `LiveLinkXR` (Runtime), `LiveLinkXROpenXRExt` (Runtime)
- **Depends on:** `OpenXR`

### Material Designer (`DynamicMaterial`)

Compact dynamic material creator and editor, similar in style to other DDCs.

- **Path:** `VirtualProduction\DynamicMaterial`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Modules:** `DynamicMaterial` (RuntimeAndProgram), `DynamicMaterialTextureSet` (RuntimeAndProgram), `DynamicMaterialEditor` (Editor), `DynamicMaterialTextureSetEditor` (Editor), `DynamicMaterialShaders` (Runtime)
- **Depends on:** `CustomDetailsView`

### Media IO Framework (`MediaIOFramework`)

Media Framework classes to support Professional Media IO used by the Virtual Production industry.

- **Path:** `Media\MediaIOFramework`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Modules:** `MediaIOCore` (Runtime), `MediaIOEditor` (Editor), `GPUTextureTransfer` (Runtime)
- **Depends on:** `OpenColorIO`

### Motion Design (`Avalanche`)

Compositing, designer and broadcasting tool.

Plugin Dependencies: Advanced Renamer, Custom Details View, Dynamic Material, Geometry Cache, Geometry Scripting, Media Compositing, Media IO Framework, Mesh Modeling Toolset Exp, Remote Control, SVG Importer, Text3D and ActorModifierCore.

- **Path:** `VirtualProduction\Avalanche`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Platforms:** Win64, Linux, Mac
- **Modules:** `Avalanche` (RuntimeAndProgram), `AvalancheCore` (Runtime), `AvalancheCamera` (Runtime), `AvalancheEditor` (Editor), `AvalancheEditorCore` (Editor), `AvalancheComponentVisualizers` (Editor), `AvalancheEffectors` (RuntimeAndProgram), `AvalancheEffectorsEditor` (Editor), `AvalancheInteractiveTools` (Editor), `AvalancheInteractiveToolsRuntime` (Runtime), `AvalancheLevelViewport` (Editor), `AvalancheOutliner` (Editor), `AvalancheMask` (Runtime), `AvalancheMaskEditor` (Editor), `AvalancheMedia` (Runtime), `AvalancheMediaEditor` (Editor), `AvalancheModifiers` (Runtime), `AvalancheModifiersEditor` (Editor), `AvalanchePropertyAnimator` (Runtime), `AvalanchePropertyAnimatorEditor` (Editor), `AvalancheRemoteControl` (Runtime), `AvalancheRemoteControlEditor` (Editor), `AvalancheSequence` (Runtime), `AvalancheSequencer` (Editor), `AvalancheShapes` (RuntimeAndProgram), `AvalancheShapesEditor` (Editor), `AvalancheText` (RuntimeAndProgram), `AvalancheTextEditor` (Editor), `AvalancheViewport` (Editor), `AvalancheSceneTree` (Runtime), `AvalancheTransition` (Runtime), `AvalancheTransitionEditor` (UncookedOnly), `AvalancheMRQ` (Runtime), `AvalancheMRQEditor` (Editor), `AvalancheSVGEditor` (Editor), `AvalancheTag` (Runtime), `AvalancheTagEditor` (Editor), `AvalancheAttribute` (Runtime), `AvalancheAttributeEditor` (Editor), `AvalancheSceneRig` (Runtime), `AvalancheSceneRigEditor` (Editor), `AvalancheMaterial` (Runtime), `AvalancheFunctionalTest` (DeveloperTool)
- **Depends on:** `AdvancedRenamer`, `CustomDetailsView`, `DynamicMaterial`, `GeometryCache`, `GeometryScripting`, `LevelSequenceEditor`, `MediaCompositing`, `MediaIOFramework`, `MediaPlate`, `MeshModelingToolsetExp`, `MovieRenderPipeline`, `ProceduralMeshComponent`, `PropertyAnimator`, `PropertyAnimatorCore`, `RemoteControl`, `RemoteControlComponents`, `SequenceNavigator`, `SerializationUtils`, `StateTree`, `SVGImporter`, `Text3D`, `ActorModifierCore`, `ActorModifier`, `OperatorStack`, `GeometryMask`, `ClonerEffector`

### nDisplay Launch (`DisplayClusterLaunch`)

Launch local nDisplay nodes with ease.

- **Path:** `Editor\DisplayClusterLaunch`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Status:** Beta
- **Platforms:** Win64, Linux
- **Modules:** `DisplayClusterLaunchEditor` (Editor)
- **Depends on:** `nDisplay`, `ConsoleVariables`, `ConcertMain`, `ConcertSyncClient`, `MultiUserClient`, `UdpMessaging`

### NVIDIA Rivermax Media Streaming (`RivermaxMedia`)

Adding NVIDIA Rivermax capabilities for Media Captures and Media Players

- **Path:** `VirtualProduction\Rivermax\RivermaxMedia`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Status:** Beta
- **Platforms:** Win64, Linux
- **Modules:** `RivermaxMedia` (Runtime), `RivermaxMediaEditor` (Editor), `RivermaxMediaFactory` (RuntimeNoCommandlet)
- **Depends on:** `MediaIOFramework`, `MediaPlayerEditor`, `nDisplayModularFeatures`, `RivermaxCore`

### NVIDIA Rivermax Media synchronization for nDisplay (`RivermaxSync`)

Adding NVIDIA Rivermax synchronization capabilities for nDisplay

- **Path:** `VirtualProduction\Rivermax\RivermaxSync`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Status:** Beta
- **Platforms:** Win64, Linux
- **Modules:** `RivermaxSync` (Runtime), `RivermaxSyncEditor` (Editor)
- **Depends on:** `nDisplay`, `RivermaxCore`, `RivermaxMedia`

### Operator Stack (`OperatorStack`)

Allows you to display linked objects in a container with an intuitive UI

- **Path:** `VirtualProduction\OperatorStack`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Modules:** `OperatorStackEditor` (Editor)
- **Depends on:** `CustomDetailsView`

### Playlists (`SequencerPlaylists`)

Sequencer Playlists allow users to prepare, queue, and trigger level sequences on the fly during a virtual production session, providing increased flexibility and agility when interacting with animation on set.

- **Path:** `VirtualProduction\SequencerPlaylists`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Status:** Beta
- **Modules:** `SequencerPlaylists` (Editor)
- **Depends on:** `ConcertSyncClient`, `ConcertSyncCore`, `Takes`

### Property Animator (`PropertyAnimator`)

Re-usable behaviors to animate the value of one or more properties

- **Path:** `VirtualProduction\PropertyAnimator`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Modules:** `PropertyAnimator` (Runtime), `PropertyAnimatorEditor` (Editor)
- **Depends on:** `PropertyAnimatorCore`, `Text3D`, `AudioSynesthesia`

### Property Animator Core (`PropertyAnimatorCore`)

Re-usable behaviors to control properties at runtime and in editor

- **Path:** `VirtualProduction\PropertyAnimatorCore`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Modules:** `PropertyAnimatorCore` (Runtime), `PropertyAnimatorCoreEditor` (Editor)
- **Depends on:** `OperatorStack`

### RivermaxCore

Base plugin exposing rivermax to engine

- **Path:** `VirtualProduction\Rivermax\RivermaxCore`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Status:** Beta
- **Platforms:** Win64, Linux
- **Modules:** `RivermaxCore` (Runtime), `RivermaxEditor` (Editor), `RivermaxRendering` (Runtime)
- **Depends on:** `MediaIOFramework`

### Stage Monitor (`StageMonitoring`)

Plugin enabling monitoring in the context of a virtual production stage where multiple machines are in operation

- **Path:** `VirtualProduction\StageMonitoring`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Status:** Beta
- **Modules:** `StageMonitor` (UncookedOnly), `StageMonitorEditor` (Editor), `StageDataProvider` (Runtime), `StageMonitorCommon` (Runtime)
- **Depends on:** `Takes`, `VirtualProductionUtilities`

### Storm Sync (`StormSync`)

Sync, Pull, Push, asset dependencies.

This plugin is a recommended part of the Motion Design work flow.

- **Path:** `VirtualProduction\StormSync`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Modules:** `StormSyncCore` (Runtime), `StormSyncDrives` (Runtime), `StormSyncEditor` (Editor), `StormSyncTests` (UncookedOnly), `StormSyncTransportCore` (Runtime), `StormSyncTransportClient` (Runtime), `StormSyncTransportServer` (Runtime), `StormSyncImport` (Runtime)
- **Depends on:** `ContentBrowserAssetDataSource`

### Storm Sync Motion Design Bridge (`StormSyncAvalancheBridge`)

Plugin bridge between Motion Design Plugin and Storm Sync to provide in-editor integration to synchronize assets

- **Path:** `VirtualProduction\StormSyncAvalancheBridge`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Modules:** `StormSyncAvaBridgeEditor` (Editor), `StormSyncAvaBridge` (Runtime)
- **Depends on:** `Avalanche`, `StormSync`

### Switchboard

Launcher/Installer for the Switchboard application.

- **Path:** `VirtualProduction\Switchboard`
- **Version:** 0.1
- **Created by:** Epic Games, Inc.
- **Status:** Beta
- **Modules:** `SwitchboardCommon` (Runtime), `SwitchboardEditor` (Editor)
- **Depends on:** `OSC`, `Takes`, `VirtualProductionUtilities`

### Take Recorder (`Takes`)

A suite of tools and interfaces designed for recording, reviewing and playing back takes in a virtual production environment.

- **Path:** `VirtualProduction\Takes`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Modules:** `TakesCore` (Runtime), `TakeTrackRecorders` (Runtime), `TakeRecorderSources` (Runtime), `TakeRecorder` (Runtime), `TakeRecorderEditor` (UncookedOnly), `TakeMovieScene` (Runtime), `TakeSequencer` (Editor), `CacheTrackRecorder` (UncookedOnly), `TakeRecorderNamingTokens` (Runtime)
- **Depends on:** `AudioCapture`, `LevelSequenceEditor`, `NamingTokens`

### Take Recorder Multi-User synchronization (`MultiUserTakes`)

Enables opt-in multi-user synchronization for Take Recorder.

- **Path:** `VirtualProduction\MultiUserTakes`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Modules:** `ConcertTakeRecorder` (UncookedOnly)
- **Depends on:** `ConcertSyncClient`, `ConcertSyncCore`, `ConcertMain`, `Takes`

### Texture Share (`TextureShare`)

Share textures and data between processes

- **Path:** `VirtualProduction\TextureShare`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Status:** Beta
- **Modules:** `TextureShareCore` (Runtime), `TextureShare` (Runtime), `TextureShareDisplayCluster` (Runtime)
- **Depends on:** `nDisplay`

### Timecode Synchronizer (Deprecated) (`TimecodeSynchronizer`)

This plugin has been deprecated and will be removed in a future engine version. Please update your project to use the features of the TimedDataMonitor plugin instead.
An asset that will become the TimecodeProvider once all the inputs get synchronized to a timecode.

- **Path:** `Media\TimecodeSynchronizer`
- **Version:** 0.1
- **Created by:** Epic Games, Inc.
- **Status:** Beta
- **Modules:** `TimecodeSynchronizer` (Runtime), `TimecodeSynchronizerEditor` (Editor)
- **Depends on:** `MediaPlayerEditor`

### Timed Data Monitor (`TimedDataMonitor`)

Utilities to monitor inputs that can be time synchronized.

- **Path:** `VirtualProduction\TimedDataMonitor`
- **Version:** 0.1
- **Created by:** Epic Games, Inc.
- **Status:** Beta
- **Modules:** `TimedDataMonitor` (UncookedOnly), `TimedDataMonitorEditor` (Editor)
- **Depends on:** `LiveLink`

### Virtual Production Roles (`VPRoles`)

Allows users to manage Virtual Production Role assignment.

- **Path:** `Experimental\VirtualProduction\VPRoles`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Status:** Beta
- **Modules:** `VPRoles` (Runtime), `VPRolesEditor` (Editor)
- **Depends on:** `VPSettings`, `GameplayTagsEditor`

### Virtual Production Settings (`VPSettings`)

Allows users to manage Virtual Production settings.

- **Path:** `Experimental\VirtualProduction\VPSettings`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Status:** Beta
- **Modules:** `VPSettings` (Runtime)

### Virtual Production Utilities (`VirtualProductionUtilities`)

Utility classes and functions for Virtual Production

- **Path:** `Experimental\VirtualProductionUtilities`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Status:** Beta
- **Modules:** `VPUtilities` (Runtime), `VPUtilitiesEditor` (Editor), `VPBookmark` (UncookedOnly), `VPBookmarkEditor` (Editor)
- **Depends on:** `MultiUserClient`, `EditorScriptingUtilities`, `SequencerScripting`, `Takes`, `OSC`, `VPRoles`, `VPSettings`, `ConsoleVariables`, `XRBase`, `CineCameraSceneCapture`, `InlineMaterialInstance`, `ViewportWidgetOverlay`

### Virtual Scouting (`VirtualScouting`)

Virtual Scouting lets filmmakers scout a digital environment in virtual reality.

- **Path:** `VirtualProduction\VirtualScouting`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Platforms:** Win64
- **Modules:** `VirtualScoutingOpenXR` (Runtime), `VirtualScouting` (Runtime), `VirtualScoutingEditor` (Editor)
- **Depends on:** `XRCreativeFramework`, `OpenXR`, `EnhancedInput`, `CommonUI`, `BlueprintFileUtils`, `JsonBlueprintUtilities`, `MultiUserClient`, `LiveLink`, `GeometryScripting`, `GizmoFramework`, `ModelingToolsEditorMode`, `ConsoleVariables`, `LevelSnapshots`, `CineCameraSceneCapture`, `VirtualProductionUtilities`

### VirtualCamera

Content for VirtualCameraCore which adds actors, components, and utilities for controlling and viewing cameras via physical devices.

- **Path:** `VirtualProduction\VirtualCamera`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Status:** Beta
- **Modules:** `VCamExtensions` (Runtime), `VCamExtensionsEditor` (Editor), `VirtualCamera` (Runtime), `VirtualCameraEditor` (Editor)
- **Depends on:** `CineCameraRigs`, `MultiUserTakes`, `VirtualCameraCore`, `CineCameraSceneCapture`, `BlueprintFileUtils`

### VirtualCameraCore

Code for actors, components, and utilities for controlling and viewing cameras via physical devices. See VirtualCamera for content.

- **Path:** `VirtualProduction\VirtualCameraCore`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Status:** Beta
- **Modules:** `DecoupledOutputProvider` (Runtime), `PixelStreamingVCam` (UncookedOnly), `VCamBlueprintNodes` (UncookedOnly), `VCamCore` (Runtime), `VCamCoreEditor` (Editor)
- **Depends on:** `MediaIOFramework`, `MediaFrameworkUtilities`, `RemoteSession`, `LevelSequenceEditor`, `Takes`, `VirtualProductionUtilities`, `VPRoles`, `LiveLink`, `EnhancedInput`, `CommonUI`, `EngineAssetDefinitions`, `PixelStreaming`, `PixelCapture`, `DiscoveryBeaconReceiver`, `MultiUserClient`, `ViewportWidgetOverlay`

### XR Creative Framework (`XRCreativeFramework`)

- **Path:** `Experimental\XRCreativeFramework`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Status:** Beta
- **Platforms:** Win64
- **Modules:** `XRCreative` (Runtime), `XRCreativeEditor` (Editor)
- **Depends on:** `XRBase`, `OpenXR`, `EnhancedInput`, `CommonUI`, `MultiUserClient`, `ModelViewViewModel`

## Virtual Reality

### HP Motion Controller (`HPMotionController`)

Controller mappings for the HP Reverb G2 motion controller in OpenXR and SteamVR

- **Path:** `Runtime\HPMotionController`
- **Version:** 1.0
- **Created by:** Microsoft Corporation
- **Platforms:** Win64
- **Modules:** `HPMotionController` (Runtime)
- **Depends on:** `OpenXR`

### Mixed Reality Capture Framework (`MixedRealityCaptureFramework`)

A simple framework that provides users a way to integrate mixed reality capture into their VR projects.

- **Path:** `Runtime\MixedRealityCaptureFramework`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Status:** Beta
- **Modules:** `MixedRealityCaptureFramework` (Runtime)
- **Depends on:** `OpenCVLensDistortion`, `XRBase`

### OpenXR

OpenXR is an open VR/AR standard

- **Path:** `Runtime\OpenXR`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Modules:** `OpenXRHMD` (Runtime), `OpenXRInput` (Runtime), `OpenXRAR` (Runtime), `OpenXREditor` (Editor)
- **Depends on:** `XRBase`, `EnhancedInput`

### OpenXREyeTracker

OpenXR Eye Tracker provides XR_EXT_eye_gaze_interaction support.

- **Path:** `Runtime\OpenXREyeTracker`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Modules:** `OpenXREyeTracker` (Runtime)
- **Depends on:** `XRBase`, `OpenXR`

### OpenXRHandTracking

OpenXR Hand Tracking provides XR_EXT_hand_tracking support.

- **Path:** `Runtime\OpenXRHandTracking`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Modules:** `OpenXRHandTracking` (Runtime), `OpenXRHandTrackingEditor` (Editor)
- **Depends on:** `OpenXR`, `LiveLink`

### OpenXRMsftHandInteraction

OpenXRMsftHandInteraction provides support for the XR_MSFT_hand_interaction OpenXR Extension.  This allows hand tracking to act as a motion controller.

- **Path:** `Runtime\OpenXRMsftHandInteraction`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Modules:** `OpenXRMsftHandInteraction` (Runtime)
- **Depends on:** `OpenXR`

### OpenXRViveTracker

OpenXR Vive Tracker provides XR_HTCX_vive_tracker_interaction.

- **Path:** `Runtime\OpenXRViveTracker`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Status:** Beta
- **Platforms:** Win64, Linux, Android
- **Modules:** `OpenXRViveTracker` (Runtime)
- **Depends on:** `OpenXR`

### PICO Controller (`PICOController`)

This plugin provides support for XR_BD_controller_interaction and XR_BD_ultra_controller_interaction extensions.

- **Path:** `Runtime\PICOController`
- **Version:** 1.0
- **Created by:** PICO
- **Platforms:** Win64, Linux, Android
- **Modules:** `PICOController` (Runtime)
- **Depends on:** `OpenXR`

### Sample Mesh Reconstructor (`DummyMeshReconstructor`)

Sample of how to drive mesh reconstruction. Generates dummy geometry to demonstrate API usage.

- **Path:** `Runtime\MeshReconstruction\DummyMeshReconstructor`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Status:** Beta
- **Modules:** `DummyMeshReconstructor` (Runtime)

### SimpleHMD

SimpleHMD is a sample of a basic stereo HMD implementation

- **Path:** `Experimental\SimpleHMD`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Platforms:** Win64, Linux, Android, Mac, IOS, VisionOS
- **Modules:** `SimpleHMD` (Runtime)
- **Depends on:** `XRBase`

### XRBase

XR Base Feature Implementations.  (Generally this plugin will be automatically enabled by another plugin that requires it.)

- **Path:** `Runtime\XRBase`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Modules:** `XRBase` (Runtime), `XRBaseEditor` (Editor)

### XRScribe

OpenXR API Capture/Emulation

- **Path:** `Runtime\XR\XRScribe`
- **Version:** 0.1
- **Created by:** Epic Games, Inc.
- **Status:** Experimental
- **Platforms:** Win64
- **Modules:** `XRScribe` (Runtime)
- **Depends on:** `OpenXR`

## Water

### Buoyancy

Set of tools for adding buoyant behavior to objects which interact with water bodies generated by the Water plugin

- **Path:** `Experimental\Buoyancy`
- **Version:** 0.1
- **Created by:** Epic Games, Inc.
- **Status:** Experimental
- **Modules:** `Buoyancy` (Runtime)
- **Depends on:** `Water`, `ChaosUserDataPT`

### Water

Full suite of water tools and rendering techniques to easily add oceans, river, lakes or custom water bodies that carve landscape and interacts with gameplay

- **Path:** `Experimental\Water`
- **Version:** 0.1
- **Created by:** Epic Games, Inc.
- **Status:** Experimental
- **Modules:** `Water` (Runtime), `WaterEditor` (Editor)
- **Depends on:** `Landmass`, `Niagara`, `GeometryProcessing`, `BlueprintMaterialTextureNodes`

### Water Advanced (`WaterAdvanced`)

Collection of easy to use water simulation systems built on the Niagara Fluids and Water plugins

- **Path:** `Experimental\WaterAdvanced`
- **Version:** 0.1
- **Created by:** Epic Games, Inc.
- **Status:** Experimental
- **Modules:** `WaterAdvanced` (Runtime)
- **Depends on:** `Niagara`, `NiagaraFluids`, `Water`

### Water Extras (`WaterExtras`)

Samples, test maps, etc intended to help developers start using the water system. Not intended to be used directly in a shipping product.

- **Path:** `Experimental\WaterExtras`
- **Version:** 0.1
- **Created by:** Epic Games, Inc.
- **Status:** Experimental
- **Depends on:** `Water`

## Web

### HttpBlueprint

Allows for sending and receiving HTTP requests in Blueprint

- **Path:** `Web\HttpBlueprint`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Status:** Experimental
- **Modules:** `HttpBlueprint` (Runtime), `HttpBlueprintGraph` (UncookedOnly)
- **Depends on:** `JsonBlueprintUtilities`

### WebAPI

Automated generation of web based APIs

- **Path:** `Experimental\Web\WebAPI`
- **Version:** 1.0
- **Created by:** Epic Games, Inc.
- **Status:** Experimental
- **Modules:** `WebAPI` (Runtime), `WebAPIEditor` (Editor), `WebAPIBlueprintGraph` (UncookedOnly), `WebAPIOpenAPI` (Editor), `WebAPILiquidJS` (Editor)
- **Depends on:** `PluginBrowser`, `WebSocketNetworking`

## World Building

### FastGeo Streaming (`FastGeoStreaming`)

A system that extracts and converts a partitioned world's geometry to optimize world streaming performance.

- **Path:** `Experimental\FastGeoStreaming`
- **Version:** 0.1
- **Created by:** Epic Games, Inc.
- **Status:** Experimental
- **Modules:** `FastGeoStreaming` (Runtime), `FastGeoStreamingEditor` (Editor)
