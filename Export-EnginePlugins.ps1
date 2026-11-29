<#
.SYNOPSIS
    Exports a JSON list of all plugins found under an Unreal Engine "Engine\Plugins" folder.

.EXAMPLE
    $env:UE_ENGINE_PLUGINS = "C:\UE\UE_5.9\Engine\Plugins"
    .\Export-EnginePlugins.ps1

.EXAMPLE
    .\Export-EnginePlugins.ps1 -EnginePluginsPath "<EngineRoot>\Engine\Plugins" -OutFile ".\EnginePlugins.json"
#>
param(
    [string]$EnginePluginsPath = $env:UE_ENGINE_PLUGINS,
    [string]$OutFile = (Join-Path $PSScriptRoot "EnginePlugins.json")
)

if ([string]::IsNullOrWhiteSpace($EnginePluginsPath)) {
    Write-Error "Pass -EnginePluginsPath or set UE_ENGINE_PLUGINS to the Engine\Plugins directory."
    exit 1
}

if (-not (Test-Path $EnginePluginsPath)) {
    Write-Error "Plugins folder not found: $EnginePluginsPath"
    exit 1
}

$root = (Resolve-Path $EnginePluginsPath).Path.TrimEnd('\')
$files = Get-ChildItem -Path $root -Filter *.uplugin -Recurse -File -ErrorAction SilentlyContinue
$results = New-Object System.Collections.Generic.List[object]
$failed = 0

foreach ($file in $files) {
    $raw = Get-Content -Path $file.FullName -Raw -Encoding UTF8
    # Some .uplugin files contain trailing commas or // comments, which PS 5.1's parser rejects.
    $clean = $raw -replace '(?m)^\s*//.*$', '' -replace ',(\s*[\]}])', '$1'

    try {
        $p = $clean | ConvertFrom-Json -ErrorAction Stop
    } catch {
        Write-Warning "Could not parse: $($file.FullName)"
        $failed++
        continue
    }

    $relative = $file.DirectoryName.Substring($root.Length).TrimStart('\')

    $results.Add([ordered]@{
        Name                     = $file.BaseName
        FriendlyName             = $p.FriendlyName
        Description              = $p.Description
        Category                 = $p.Category
        Folder                   = $relative.Split('\')[0]
        RelativePath             = $relative
        Version                  = $p.Version
        VersionName              = $p.VersionName
        CreatedBy                = $p.CreatedBy
        # UE treats a missing EnabledByDefault as false for engine plugins
        EnabledByDefault         = [bool]$p.EnabledByDefault
        IsBetaVersion            = [bool]$p.IsBetaVersion
        IsExperimentalVersion    = [bool]$p.IsExperimentalVersion
        CanContainContent        = [bool]$p.CanContainContent
        IsHidden                 = [bool]$p.IsHidden
        EngineVersion            = $p.EngineVersion
        SupportedTargetPlatforms = @($p.SupportedTargetPlatforms | Where-Object { $_ })
        DocsURL                  = $p.DocsURL
        Modules                  = @($p.Modules | Where-Object { $_ } | ForEach-Object {
                                        [ordered]@{ Name = $_.Name; Type = $_.Type; LoadingPhase = $_.LoadingPhase }
                                    })
        Dependencies             = @($p.Plugins | Where-Object { $_ } | ForEach-Object {
                                        [ordered]@{ Name = $_.Name; Enabled = [bool]$_.Enabled; Optional = [bool]$_.Optional }
                                    })
    })
}

$sorted = @($results | Sort-Object { $_.Folder }, { $_.Name })

$export = [ordered]@{
    GeneratedAt       = (Get-Date).ToString("s")
    EnginePluginsPath = $root
    TotalPlugins      = $sorted.Count
    EnabledByDefault  = @($sorted | Where-Object { $_.EnabledByDefault }).Count
    ParseFailures     = $failed
    Plugins           = $sorted
}

$export | ConvertTo-Json -Depth 6 | Out-File -FilePath $OutFile -Encoding utf8
Write-Host "Exported $($sorted.Count) plugins ($($export.EnabledByDefault) enabled by default, $failed failed) to $OutFile"
