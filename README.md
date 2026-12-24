# Lost Country Tools

Utilities for the Lost Country Unreal Engine 5.9 project and related content workflows.

## Requirements

- Run the `.ps1` utilities with PowerShell.
- Run Python files that import `unreal` from Unreal Editor's Python environment.
- `Export-EnginePlugins.ps1` needs the engine's `Engine/Plugins` directory. Pass `-EnginePluginsPath` or set `UE_ENGINE_PLUGINS` to that directory.

## Utilities

- `Generate-PluginApiDocs.ps1` scans project and engine plugin C++ sources and writes Markdown API documentation.
- `Export-EnginePlugins.ps1` exports engine plugin descriptor metadata to JSON.
- `Python/build_hand_drawn_post_process.py` creates the hand-drawn post-process assets.
- `Python/build_material_instances_from_textures.py` creates material instances from selected textures.
- `Python/build_metahuman_groom_bindings.py` creates MetaHuman groom bindings.
- `Python/build_movement_test_level.py` builds a movement test level.
- `Python/randomize_selected_actor_transforms.py` previews or randomizes selected actor transforms.
- `Python/rename_selected_assets.py` previews or renames selected assets.
- `Python/plugins_json_to_markdown.py` converts a plugin inventory JSON file to Markdown.
- `Python/json_to_markdown.py` converts transcript JSON files to Markdown when the matching input folder is present.
- `Run-NeutralFixtures.ps1` builds the `WWS_*` plugins in `NeutralFixtureHost`, a project with no Colossus code, and runs their tests in parallel. It copies the plugins into the host first, so edit them in `Plugins/`, never in the copy. Use `-Suites` to run only some, and `-SkipBuild` to rerun the last build.
- `Flatten-Docs.ps1` copies nested files to the `Documentation` folder beside the nearest `.uproject`; use `-Root` to override the target and `-WhatIf` to preview.
- `ProjectProgress.html` is a self-contained, project-agnostic progress dashboard. Open it in Chrome or Edge and choose a project folder. It inventories plugins/modules, source, tests, TODO/stub debt and content. It also extracts requirements from docs (status tables, checkboxes, acceptance-criteria IDs, user stories, requirement sections and MUST/SHALL/SHOULD statements), traces each one to code, tests and assets, and reports declared, evidence-based and blended progress by area, document and module. Results can be exported as Markdown, CSV or JSON, and scan history is kept in the browser. To override settings for a project, add `.progress-scanner.json` to the project root, for example `{ "docRoots": ["Documentation"], "docExclude": ["EnginePlugins.md"] }`.
