<#
.SYNOPSIS
    Generates organized, human- and AI-readable Markdown API docs for every C++ plugin
    referenced by an Unreal Engine project.

.DESCRIPTION
    Project agnostic. Point it at a .uproject file (or a folder containing/under one).
    It reads the "Plugins" list from the .uproject, discovers plugins recursively under
    <Engine>/Plugins (including category folders such as Animation and Experimental),
    and includes engine/plugin descriptors enabled by default or by project config. It locates
    each plugin's .uplugin (under <Project>/Plugins by default, plus any -ExtraPluginRoots), scans every
    .h/.hpp/.inl/.cpp in the plugin's Source tree, and writes Markdown API docs (split only when
    needed to respect -MaxWords):

        <ProjectRoot>/Documentation/generated-api/plugins/source/custom/<Plugin>.md
        <ProjectRoot>/Documentation/generated-api/plugins/source/engine/<Category>/<Plugin>.md

    Each file contains: plugin metadata, module + dependency info, gameplay tags, an
    overview table of every type, then per header: every UCLASS/USTRUCT/UENUM/UINTERFACE
    (and plain native classes/structs), their doc comments, base classes, specifiers,
    UPROPERTYs, UFUNCTIONs, enum values, delegates, the .cpp methods that implement them,
    and (optionally) the full header source.

    Plugins explicitly listed in the .uproject, enabled by default in a discovered descriptor,
    or enabled in project/engine Config/*.ini are considered. Missing plugins are skipped and reported;
    plugins with no C++ source still receive metadata-only docs. Explicitly listed disabled entries
    retain the legacy behavior.

.PARAMETER ProjectPath
    Path to a .uproject, or a directory at/under the project root. Default: current directory.

.PARAMETER OutputDir
    Base output folder. Custom plugin docs go in a custom/ subfolder and engine plugin
    docs go in an engine/<Category>/ subfolder. Optional project source docs go directly in this folder.
    Relative paths resolve against the project root. Default: Documentation/generated-api/plugins/source

.PARAMETER Plugin
    Only generate docs for these plugin names (wildcards allowed).

.PARAMETER ExtraPluginRoots
    Additional folders searched recursively for .uplugin files (e.g. a plugin category folder or
    <Engine>/Plugins to document engine plugins).

.PARAMETER EnginePath
    Unreal Engine install/source root (the folder containing Engine/), the Engine folder, or the
    Engine/Plugins folder, or a nested folder under it (such as Engine/Plugins/Experimental).
    Plugins enabled by the .uproject, enabled by default in their descriptors, or enabled in
    project or engine Config/*.ini are resolved from the recursive Engine/Plugins tree and documented.
    If omitted, the script tries to find the engine from the .uproject's EngineAssociation via
    the Windows registry.

.PARAMETER MaxWords
    Word limit per output file (default 500000). Documents over the limit are split at section
    headings into <Plugin>.md, <Plugin>_1.md, <Plugin>_2.md, ... A 5% safety margin is applied.

.PARAMETER IncludeDisabled
    Legacy no-op. Disabled plugins are documented by default so every .uproject entry is included.

.PARAMETER IncludeProjectSource
    Also document the project's own Source/ folder as <ProjectName>.md.

.PARAMETER NoSource
    Omit the full header source blocks (smaller output; declarations tables remain).

.PARAMETER IncludeCppBodies
    Include each .cpp function body in the output (larger, but gives the full picture).

.EXAMPLE
    .\Generate-PluginApiDocs.ps1 -ProjectPath .\MyGame.uproject

.EXAMPLE
    .\Generate-PluginApiDocs.ps1 -Plugin 'WWS_*' -NoSource -IncludeProjectSource
#>
[CmdletBinding()]
param(
    [string]$ProjectPath = '.',
    [string]$OutputDir = 'Documentation/generated-api/plugins/source',
    [string[]]$Plugin,
    [string[]]$ExtraPluginRoots = @(),
    [string]$EnginePath,
    [int]$MaxWords = 500000,
    [switch]$IncludeDisabled,
    [switch]$IncludeProjectSource,
    [switch]$NoSource,
    [switch]$IncludeCppBodies
)

$ErrorActionPreference = 'Stop'
$script:ExcludeRx = '[\\/](Intermediate|Binaries|ThirdParty|Saved|DerivedDataCache|\.git|\.vs|node_modules)[\\/]'

# ----------------------------------------------------------------------------
# Generic helpers
# ----------------------------------------------------------------------------

function Resolve-Project([string]$Path) {
    $full = (Resolve-Path -LiteralPath $Path).Path
    if (Test-Path -LiteralPath $full -PathType Leaf) {
        if ($full -notmatch '\.uproject$') { throw "Not a .uproject file: $full" }
        return Get-Item -LiteralPath $full
    }
    $dir = Get-Item -LiteralPath $full
    while ($null -ne $dir) {
        $found = @(Get-ChildItem -LiteralPath $dir.FullName -Filter *.uproject -File -ErrorAction SilentlyContinue)
        if ($found.Count -gt 0) {
            if ($found.Count -gt 1) { Write-Warning "Multiple .uproject files in $($dir.FullName); using $($found[0].Name)" }
            return $found[0]
        }
        $dir = $dir.Parent
    }
    throw "No .uproject found at or above: $full"
}

# Index of the matching close char for the open char at $s. Skips comments and "strings".
function Find-Close([string]$t, [int]$s, [char]$o, [char]$c) {
    $d = 0; $n = $t.Length; $i = $s
    while ($i -lt $n) {
        $ch = $t[$i]
        if ($ch -eq '/' -and ($i + 1) -lt $n) {
            $nx = $t[$i + 1]
            if ($nx -eq '/') { $e = $t.IndexOf("`n", $i); if ($e -lt 0) { return -1 }; $i = $e + 1; continue }
            if ($nx -eq '*') { $e = $t.IndexOf('*/', $i + 2); if ($e -lt 0) { return -1 }; $i = $e + 2; continue }
        }
        elseif ($ch -eq '"') {
            $i++
            while ($i -lt $n -and $t[$i] -ne '"') { if ($t[$i] -eq '\') { $i++ }; $i++ }
            $i++; continue
        }
        elseif ($ch -eq $o) { $d++ }
        elseif ($ch -eq $c) { $d--; if ($d -eq 0) { return $i } }
        $i++
    }
    return -1
}

function Get-CleanComment([string]$raw) {
    if ([string]::IsNullOrWhiteSpace($raw)) { return '' }
    $out = New-Object System.Collections.Generic.List[string]
    foreach ($l in ($raw -split "`r?`n")) {
        $s = $l.Trim()
        $s = $s -replace '^/\*+!?<?', '' -replace '\*+/$', '' -replace '^///?<?', '' -replace '^\*+', ''
        $s = $s.Trim()
        if ($s -match '^[-=_*/~#]{3,}$') { continue }
        $out.Add($s)
    }
    return (($out -join "`n").Trim() -replace "(\n){3,}", "`n`n")
}

# Doc comment immediately above 0-based line index $idx.
function Get-LeadingDoc([string[]]$lines, [int]$idx) {
    $buf = New-Object System.Collections.Generic.List[string]
    $i = $idx - 1
    while ($i -ge 0) {
        $l = $lines[$i].Trim()
        if ($l -match '^(//|/\*|\*)' -or $l -match '\*/$') {
            $buf.Insert(0, $lines[$i])
            if ($l -match '^/\*') { break }
            $i--
        }
        else { break }
    }
    return (Get-CleanComment ($buf -join "`n"))
}

function Esc([string]$s) {
    if ($null -eq $s) { return '' }
    return (($s -replace '\r?\n', ' ') -replace '\|', '\|').Trim()
}

function First-Line([string]$s) {
    if ([string]::IsNullOrWhiteSpace($s)) { return '' }
    $t = ($s -split "`n" | Where-Object { $_.Trim() -ne '' -and $_ -notmatch '^@' } | Select-Object -First 1)
    if ($null -eq $t) { return '' }
    return $t.Trim()
}

function Norm([string]$s) { return ($s -replace '\s+', ' ').Trim() }

function Get-Rel([string]$root, [string]$full) {
    return ($full.Substring($root.Length).TrimStart('\', '/') -replace '\\', '/')
}

# ----------------------------------------------------------------------------
# Header parsing
# ----------------------------------------------------------------------------

$script:MemberRx = [regex]::new(
    '(?m)((?:^[ \t]*//[^\r\n]*\r?\n|^[ \t]*/\*[\s\S]*?\*/[ \t]*\r?\n)*)^[ \t]*(UPROPERTY|UFUNCTION)\s*\(((?:[^()]|\((?:[^()]|\([^()]*\))*\))*)\)\s*([^;{]+?)\s*(;|\{)')
$script:MacroTypeRx = [regex]::new('(?m)^[ \t]*(UCLASS|USTRUCT|UENUM|UINTERFACE)\s*\(')
$script:AfterMacroRx = [regex]::new(
    '^(?:\s|//[^\n]*\n)*(?:UE_DEPRECATED\s*\([^)]*\)\s*)?(class|struct|enum\s+class|enum)\s+(?:[A-Z][A-Z0-9_]*_API\s+)?(\w+)\s*(?:final\s*)?(?::\s*([^{;]+?))?\s*\{')
$script:PlainTypeRx = [regex]::new(
    '(?m)^(class|struct)\s+(?:[A-Z][A-Z0-9_]*_API\s+)?(\w+)\s*(?:final\s*)?(?::\s*([^{;]+?))?\s*\{')
$script:DelegateRx = [regex]::new('(?m)^[ \t]*(DECLARE_\w*(?:DELEGATE|EVENT)\w*)\s*\(([^;]*)\)\s*;')
$script:TagRx = [regex]::new(
    '(?:UE_DECLARE_GAMEPLAY_TAG_EXTERN|UE_DEFINE_GAMEPLAY_TAG(?:_STATIC)?(?:_COMMENT)?)\s*\(\s*(\w+)\s*,\s*TEXT\("([^"]+)"\)(?:\s*,\s*TEXT\("([^"]*)"\))?')

function Parse-Members([string]$body) {
    $props = New-Object System.Collections.Generic.List[object]
    $funcs = New-Object System.Collections.Generic.List[object]
    foreach ($m in $script:MemberRx.Matches($body)) {
        $doc = Get-CleanComment $m.Groups[1].Value
        $kind = $m.Groups[2].Value
        $spec = Norm $m.Groups[3].Value
        $decl = Norm $m.Groups[4].Value
        if ($kind -eq 'UPROPERTY') {
            $d = $decl -replace '\s*=.*$', ''
            $type = ''; $name = $d
            if ($d -match '^(.*?)(\w+)\s*(\[[^\]]*\])?$') { $type = ($Matches[1]).Trim(); $name = $Matches[2] + $Matches[3] }
            $props.Add([pscustomobject]@{ Name = $name; Type = $type; Spec = $spec; Doc = $doc })
        }
        else {
            $p = $decl.IndexOf('(')
            if ($p -lt 0) { continue }
            $head = $decl.Substring(0, $p)
            $name = ''; $ret = $head
            if ($head -match '(~?\w+)\s*$') { $name = $Matches[1]; $ret = $head.Substring(0, $head.Length - $Matches[0].Length) }
            $ret = Norm (($ret -replace '\b(virtual|static|inline|FORCEINLINE|FORCEINLINE_DEBUGGABLE|constexpr)\b', '') -replace '\b[A-Z][A-Z0-9_]*_API\b', '')
            $close = Find-Close $decl $p '(' ')'
            $params = ''; $trail = ''
            if ($close -gt $p) { $params = $decl.Substring($p + 1, $close - $p - 1).Trim(); $trail = $decl.Substring($close + 1).Trim() }
            $isStatic = ($head -match '\bstatic\b')
            $funcs.Add([pscustomobject]@{ Name = $name; Return = $ret; Params = $params; Trail = $trail; Static = $isStatic; Spec = $spec; Doc = $doc })
        }
    }
    return @{ Props = $props; Funcs = $funcs }
}

function Parse-EnumValues([string]$body) {
    $vals = New-Object System.Collections.Generic.List[object]
    $pending = New-Object System.Collections.Generic.List[string]
    $inBlock = $false
    foreach ($line in ($body -split "`r?`n")) {
        $t = $line.Trim()
        if ($inBlock) { $pending.Add($t); if ($t -match '\*/') { $inBlock = $false }; continue }
        if ($t -eq '') { continue }
        if ($t -match '^/\*') { $pending.Add($t); if ($t -notmatch '\*/') { $inBlock = $true }; continue }
        if ($t -match '^//') { $pending.Add($t); continue }
        if ($t -match '^(\w+)\s*(?:=\s*([^,/]*?))?\s*(?:UMETA\s*\((.*)\))?\s*,?\s*(?://\s*(.*))?$') {
            $doc = Get-CleanComment ($pending -join "`n")
            if (-not $doc -and $Matches[4]) { $doc = $Matches[4].Trim() }
            $meta = $Matches[3]
            if (-not $doc -and $meta -match 'DisplayName\s*=\s*"([^"]*)"') { $doc = $Matches[1] }
            $vals.Add([pscustomobject]@{ Name = $Matches[1]; Value = "$($Matches[2])".Trim(); Meta = (Norm $meta); Doc = $doc })
        }
        $pending.Clear()
    }
    return $vals
}

function Parse-Header([System.IO.FileInfo]$file, [string]$root) {
    $text = [IO.File]::ReadAllText($file.FullName)
    $lines = $text -split "`r?`n"
    # newline offsets -> line numbers
    $nl = New-Object System.Collections.Generic.List[int]
    for ($k = $text.IndexOf("`n"); $k -ge 0; $k = $text.IndexOf("`n", $k + 1)) { $nl.Add($k) }
    $nlArr = $nl.ToArray()
    $lineOf = {
        param($pos)
        $r = [Array]::BinarySearch($nlArr, [int]$pos)
        if ($r -lt 0) { $r = -($r + 1) }
        return $r   # 0-based line index
    }

    $types = New-Object System.Collections.Generic.List[object]
    $seen = @{}

    $addType = {
        param($macro, $specifiers, $kw, $name, $base, $openIdx, $declPos)
        if ($seen.ContainsKey($name)) { return }
        $close = Find-Close $text $openIdx '{' '}'
        if ($close -lt 0) { return }
        $body = $text.Substring($openIdx + 1, $close - $openIdx - 1)
        $kind = switch -Regex ($macro) { 'UCLASS' { 'Class' } 'USTRUCT' { 'Struct' } 'UENUM' { 'Enum' } 'UINTERFACE' { 'Interface' } default { if ($kw -eq 'struct') { 'Struct (native)' } else { 'Class (native)' } } }
        if ($kw -like 'enum*') { $kind = 'Enum' }
        $li = & $lineOf $declPos
        $doc = Get-LeadingDoc $lines $li
        $mem = @{ Props = @(); Funcs = @() }
        $enumVals = @()
        if ($kind -eq 'Enum') { $enumVals = Parse-EnumValues $body } else { $mem = Parse-Members $body }
        $seen[$name] = $true
        $types.Add([pscustomobject]@{
                Name = $name; Kind = $kind; Macro = $macro; Specifiers = $specifiers
                Base = (Norm $base); Doc = $doc; Props = $mem.Props; Funcs = $mem.Funcs; EnumVals = $enumVals
                File = (Get-Rel $root $file.FullName); Line = ($li + 1); Impl = @()
            })
    }

    foreach ($m in $script:MacroTypeRx.Matches($text)) {
        $pOpen = $m.Index + $m.Length - 1
        $pClose = Find-Close $text $pOpen '(' ')'
        if ($pClose -lt 0) { continue }
        $spec = Norm $text.Substring($pOpen + 1, $pClose - $pOpen - 1)
        $window = $text.Substring($pClose + 1, [Math]::Min(800, $text.Length - $pClose - 1))
        $a = $script:AfterMacroRx.Match($window)
        if (-not $a.Success) { continue }
        $open = $pClose + 1 + $a.Index + $a.Length - 1
        & $addType $m.Groups[1].Value $spec $a.Groups[1].Value $a.Groups[2].Value $a.Groups[3].Value $open $m.Index
    }
    foreach ($m in $script:PlainTypeRx.Matches($text)) {
        $open = $m.Index + $m.Length - 1
        & $addType '' '' $m.Groups[1].Value $m.Groups[2].Value $m.Groups[3].Value $open $m.Index
    }

    $delegates = New-Object System.Collections.Generic.List[object]
    foreach ($m in $script:DelegateRx.Matches($text)) {
        $dargs = @(($m.Groups[2].Value -split ',') | ForEach-Object { $_.Trim() })
        $dn = $dargs[0]; if ($m.Groups[1].Value -match 'RetVal' -and $dargs.Count -gt 1) { $dn = $dargs[1] }
        $li = & $lineOf $m.Index
        $delegates.Add([pscustomobject]@{ Name = $dn; Macro = $m.Groups[1].Value; Args = (Norm $m.Groups[2].Value); Doc = (Get-LeadingDoc $lines $li); Line = $li + 1 })
    }

    return [pscustomobject]@{ File = $file; Rel = (Get-Rel $root $file.FullName); Text = $text; Types = $types; Delegates = $delegates }
}

# ----------------------------------------------------------------------------
# .cpp parsing: Class::Method definitions
# ----------------------------------------------------------------------------

$script:CppDefRx = [regex]::new('(?m)^(?:template\s*<[^>]*>\s*)?(?:[\w:<>,\*&~ \t]+?[ \t]+)?(\w+)::(~?\w+)[ \t]*\(')

function Parse-Cpp([System.IO.FileInfo]$file, [string]$root) {
    $text = [IO.File]::ReadAllText($file.FullName)
    $lines = $text -split "`r?`n"
    $nl = New-Object System.Collections.Generic.List[int]
    for ($k = $text.IndexOf("`n"); $k -ge 0; $k = $text.IndexOf("`n", $k + 1)) { $nl.Add($k) }
    $nlArr = $nl.ToArray()
    $res = New-Object System.Collections.Generic.List[object]
    $lastEnd = 0
    foreach ($m in $script:CppDefRx.Matches($text)) {
        if ($m.Index -lt $lastEnd) { continue }
        $pOpen = $m.Index + $m.Length - 1
        $pClose = Find-Close $text $pOpen '(' ')'
        if ($pClose -lt 0) { continue }
        $rest = $text.Substring($pClose + 1, [Math]::Min(400, $text.Length - $pClose - 1))
        $r = [regex]::Match($rest, '^\s*(?:const\s*)?(?:noexcept\s*)?(?:override\s*)?(?:final\s*)?(?::[^{;]*)?\{')
        if (-not $r.Success) { continue }
        $open = $pClose + 1 + $r.Length - 1
        $close = Find-Close $text $open '{' '}'
        if ($close -lt 0) { continue }
        $lastEnd = $close
        $li = [Array]::BinarySearch($nlArr, [int]$m.Index); if ($li -lt 0) { $li = -($li + 1) }
        $li2 = [Array]::BinarySearch($nlArr, [int]$close); if ($li2 -lt 0) { $li2 = -($li2 + 1) }
        $res.Add([pscustomobject]@{
                Class = $m.Groups[1].Value; Method = $m.Groups[2].Value
                Params = (Norm $text.Substring($pOpen + 1, $pClose - $pOpen - 1))
                File = (Get-Rel $root $file.FullName); Line = $li + 1; Lines = ($li2 - $li + 1)
                Doc = (Get-LeadingDoc $lines $li)
                Body = $text.Substring($m.Index, $close - $m.Index + 1)
            })
    }
    return $res
}

# ----------------------------------------------------------------------------
# Plugin discovery
# ----------------------------------------------------------------------------

function Read-Json([string]$path) {
    $raw = [IO.File]::ReadAllText($path)

    # Unreal's .uplugin files allow comments and trailing commas. Normalize those
    # extensions to strict JSON while preserving quoted strings and escaped quotes.
    $withoutComments = New-Object System.Text.StringBuilder
    $inString = $false
    $escaped = $false
    for ($i = 0; $i -lt $raw.Length; $i++) {
        $ch = $raw[$i]
        if ($inString) {
            [void]$withoutComments.Append($ch)
            if ($escaped) { $escaped = $false }
            elseif ($ch -eq '\') { $escaped = $true }
            elseif ($ch -eq '"') { $inString = $false }
            continue
        }

        if ($ch -eq '"') {
            $inString = $true
            [void]$withoutComments.Append($ch)
            continue
        }
        if ($ch -eq '/' -and ($i + 1) -lt $raw.Length) {
            $next = $raw[$i + 1]
            if ($next -eq '/') {
                $i += 2
                while ($i -lt $raw.Length -and $raw[$i] -ne "`r" -and $raw[$i] -ne "`n") { $i++ }
                if ($i -lt $raw.Length) { [void]$withoutComments.Append($raw[$i]) }
                continue
            }
            if ($next -eq '*') {
                $i += 2
                while (($i + 1) -lt $raw.Length -and -not ($raw[$i] -eq '*' -and $raw[$i + 1] -eq '/')) {
                    if ($raw[$i] -eq "`r" -or $raw[$i] -eq "`n") { [void]$withoutComments.Append($raw[$i]) }
                    $i++
                }
                $i++
                continue
            }
        }
        [void]$withoutComments.Append($ch)
    }

    $commentFree = $withoutComments.ToString()
    $strictJson = New-Object System.Text.StringBuilder
    $inString = $false
    $escaped = $false
    for ($i = 0; $i -lt $commentFree.Length; $i++) {
        $ch = $commentFree[$i]
        if ($inString) {
            [void]$strictJson.Append($ch)
            if ($escaped) { $escaped = $false }
            elseif ($ch -eq '\') { $escaped = $true }
            elseif ($ch -eq '"') { $inString = $false }
            continue
        }
        if ($ch -eq '"') {
            $inString = $true
            [void]$strictJson.Append($ch)
            continue
        }
        if ($ch -eq ',') {
            $lookahead = $i + 1
            while ($lookahead -lt $commentFree.Length -and [char]::IsWhiteSpace($commentFree[$lookahead])) { $lookahead++ }
            if ($lookahead -lt $commentFree.Length -and ($commentFree[$lookahead] -eq ']' -or $commentFree[$lookahead] -eq '}')) { continue }
        }
        [void]$strictJson.Append($ch)
    }

    return (ConvertFrom-Json -InputObject $strictJson.ToString())
}

function Find-UPlugins([string[]]$roots) {
    $map = @{}
    foreach ($r in $roots) {
        if (-not (Test-Path -LiteralPath $r)) { continue }
        Get-ChildItem -LiteralPath $r -Recurse -Force -Filter *.uplugin -File -ErrorAction SilentlyContinue |
            Where-Object { $_.FullName -notmatch $script:ExcludeRx } |
            ForEach-Object { $n = [IO.Path]::GetFileNameWithoutExtension($_.Name); if (-not $map.ContainsKey($n)) { $map[$n] = $_ } }
    }
    return $map
}

# ----------------------------------------------------------------------------
# Markdown generation for one code root (plugin or project)
# ----------------------------------------------------------------------------

function Get-CodeFiles([string]$sourceDir) {
    if (-not (Test-Path -LiteralPath $sourceDir)) { return @() }
    return @(Get-ChildItem -LiteralPath $sourceDir -Recurse -File -ErrorAction SilentlyContinue |
            Where-Object { $_.Extension -in '.h', '.hpp', '.inl', '.cpp' -and $_.FullName -notmatch $script:ExcludeRx } |
            Sort-Object FullName)
}

function Get-ModuleOf([string]$rel) {
    if ($rel -match '^Source/([^/]+)/') { return $Matches[1] }
    return '(root)'
}

function Build-Markdown {
    param([string]$Name, [string]$Root, [string]$SourceDir, $Meta, [System.IO.FileInfo[]]$Files)

    $sb = New-Object System.Text.StringBuilder
    $w = { param($s) [void]$sb.AppendLine($s) }

    $headers = @($Files | Where-Object { $_.Extension -in '.h', '.hpp', '.inl' })
    $cpps = @($Files | Where-Object { $_.Extension -eq '.cpp' })
    $modules = @($Meta.Modules | Where-Object { $null -ne $_ -and $_.Name })

    $parsedHeaders = @($headers | ForEach-Object { Parse-Header $_ $Root })
    $impls = New-Object System.Collections.Generic.List[object]
    foreach ($c in $cpps) { foreach ($i in (Parse-Cpp $c $Root)) { $impls.Add($i) } }

    # tags
    $tags = @{}
    foreach ($f in $Files) {
        $t = [IO.File]::ReadAllText($f.FullName)
        foreach ($m in $script:TagRx.Matches($t)) {
            $k = $m.Groups[2].Value
            if (-not $tags.ContainsKey($k) -or ($m.Groups[3].Value -and -not $tags[$k].Doc)) {
                $tags[$k] = [pscustomobject]@{ Var = $m.Groups[1].Value; Tag = $k; Doc = $m.Groups[3].Value; File = (Get-Rel $Root $f.FullName) }
            }
        }
    }

    # attach impls to types
    $typeIndex = @{}
    foreach ($ph in $parsedHeaders) { foreach ($t in $ph.Types) { $typeIndex[$t.Name] = $t } }
    $orphans = New-Object System.Collections.Generic.List[object]
    foreach ($i in $impls) {
        if ($typeIndex.ContainsKey($i.Class)) { $typeIndex[$i.Class].Impl += , $i } else { $orphans.Add($i) }
    }

    $allTypes = @($parsedHeaders | ForEach-Object { $_.Types } | Sort-Object { $_.File }, { $_.Line })

    # ---- header
    & $w "# $Name"
    & $w ''
    & $w "> Auto-generated API reference by ``Generate-PluginApiDocs.ps1``. Do not edit by hand; re-run the script."
    & $w ''
    if ($Meta.Description) { & $w $Meta.Description; & $w '' }
    & $w '| | |'
    & $w '|---|---|'
    & $w "| Path | ``$($Meta.Path)`` |"
    if ($Meta.Version) { & $w "| Version | $($Meta.Version) |" }
    if ($Meta.Category) { & $w "| Category | $($Meta.Category) |" }
    if ($Meta.CreatedBy) { & $w "| Created by | $($Meta.CreatedBy) |" }
    & $w "| C++ files | $($headers.Count) headers, $($cpps.Count) source |"
    & $w "| Reflected/native types | $($allTypes.Count) |"
    & $w ''
    if ($Meta.NoSource) { & $w '_No C++ source files found; plugin manifest and README metadata are included._'; & $w '' }

    if ($modules.Count -gt 0) {
        & $w '## Modules'
        & $w ''
        & $w '| Module | Type | Loading phase | Public deps | Private deps |'
        & $w '|---|---|---|---|---|'
        foreach ($m in $modules) {
            $deps = $Meta.BuildDeps[$m.Name]
            $pub = ''; $priv = ''
            if ($deps) { $pub = ($deps.Public -join ', '); $priv = ($deps.Private -join ', ') }
            & $w "| $($m.Name) | $($m.Type) | $($m.LoadingPhase) | $(Esc $pub) | $(Esc $priv) |"
        }
        & $w ''
    }
    if ($Meta.PluginDeps.Count -gt 0) {
        & $w ("**Plugin dependencies:** " + (($Meta.PluginDeps | ForEach-Object { "``$_``" }) -join ', '))
        & $w ''
    }
    if ($Meta.Readme) {
        & $w '## Existing plugin README'
        & $w ''
        # flatten README headings to bold text so they don't collide with type headings
        & $w ($Meta.Readme -replace '(?m)^#+\s+(.*?)\s*$', '**$1**')
        & $w ''
    }

    # ---- overview
    & $w '## Type overview'
    & $w ''
    if ($allTypes.Count -eq 0) { & $w '_No types found._'; & $w '' }
    else {
        & $w '| Type | Kind | Base / underlying | Summary | Header |'
        & $w '|---|---|---|---|---|'
        foreach ($t in $allTypes) {
            $b = $t.Base -replace '\b(public|protected|private|virtual)\s+', ''
            & $w "| [$($t.Name)](#$(($t.Name).ToLower())) | $($t.Kind) | $(Esc $b) | $(Esc (First-Line $t.Doc)) | ``$($t.File)`` |"
        }
        & $w ''
    }

    if ($tags.Count -gt 0) {
        & $w '## Gameplay tags'
        & $w ''
        & $w '| Tag | C++ symbol | Description | Defined in |'
        & $w '|---|---|---|---|'
        foreach ($t in ($tags.Values | Sort-Object Tag)) { & $w "| ``$($t.Tag)`` | ``$($t.Var)`` | $(Esc $t.Doc) | ``$($t.File)`` |" }
        & $w ''
    }

    # ---- per-header detail
    & $w '## Headers and types'
    & $w ''
    $currentModule = $null
    foreach ($ph in ($parsedHeaders | Sort-Object Rel)) {
        $mod = Get-ModuleOf $ph.Rel
        if ($mod -ne $currentModule) { & $w "### Module: $mod"; & $w ''; $currentModule = $mod }
        & $w "#### File: ``$($ph.Rel)``"
        & $w ''
        if ($ph.Types.Count -eq 0 -and $ph.Delegates.Count -eq 0) { & $w '_No classes, structs or enums declared (macros, free functions or forward declarations only)._'; & $w '' }

        foreach ($t in $ph.Types) {
            & $w "##### $($t.Name)"
            & $w ''
            $bits = @("**$($t.Kind)**")
            if ($t.Base) { $bits += "extends/underlying ``$(Norm ($t.Base -replace '\bpublic\s+',''))``" }
            if ($t.Specifiers) { $bits += "specifiers ``$($t.Specifiers)``" }
            $bits += "``$($t.File):$($t.Line)``"
            & $w ($bits -join ' · ')
            & $w ''
            if ($t.Doc) { & $w $t.Doc; & $w '' }

            if ($t.EnumVals.Count -gt 0) {
                & $w '| Value | Explicit | Meta | Description |'
                & $w '|---|---|---|---|'
                foreach ($v in $t.EnumVals) { & $w "| ``$($v.Name)`` | $(if ($v.Value) { '`' + (Esc $v.Value) + '`' }) | $(if ($v.Meta) { '`' + (Esc $v.Meta) + '`' }) | $(Esc $v.Doc) |" }
                & $w ''
            }
            if ($t.Props.Count -gt 0) {
                & $w '**Properties**'
                & $w ''
                & $w '| Name | Type | Specifiers | Description |'
                & $w '|---|---|---|---|'
                foreach ($p in $t.Props) { & $w "| ``$($p.Name)`` | ``$(Esc $p.Type)`` | ``$(Esc $p.Spec)`` | $(Esc $p.Doc) |" }
                & $w ''
            }
            if ($t.Funcs.Count -gt 0) {
                & $w '**Functions** (reflected)'
                & $w ''
                & $w '| Signature | Specifiers | Description |'
                & $w '|---|---|---|'
                foreach ($f in $t.Funcs) {
                    $sig = ''
                    if ($f.Static) { $sig += 'static ' }
                    $sig += "$($f.Return) $($f.Name)($($f.Params))"
                    if ($f.Trail) { $sig += " $($f.Trail)" }
                    & $w "| ``$(Esc $sig)`` | ``$(Esc $f.Spec)`` | $(Esc $f.Doc) |"
                }
                & $w ''
            }
            if ($t.Impl.Count -gt 0) {
                & $w '**Implementation (.cpp)**'
                & $w ''
                foreach ($i in $t.Impl) {
                    $d = ''; if ($i.Doc) { $d = ' — ' + (Esc (First-Line $i.Doc)) }
                    & $w "- ``$($i.Class)::$($i.Method)($(Esc $i.Params))`` — ``$($i.File):$($i.Line)`` ($($i.Lines) lines)$d"
                }
                & $w ''
                if ($IncludeCppBodies) {
                    foreach ($i in $t.Impl) {
                        & $w "<details><summary>$($i.Class)::$($i.Method)</summary>"
                        & $w ''
                        & $w '```cpp'
                        & $w $i.Body
                        & $w '```'
                        & $w ''
                        & $w '</details>'
                        & $w ''
                    }
                }
            }
        }

        if ($ph.Delegates.Count -gt 0) {
            & $w '**Delegates**'
            & $w ''
            & $w '| Name | Macro | Arguments | Description |'
            & $w '|---|---|---|---|'
            foreach ($d in $ph.Delegates) { & $w "| ``$(Esc $d.Name)`` | ``$($d.Macro)`` | ``$(Esc $d.Args)`` | $(Esc (First-Line $d.Doc)) |" }
            & $w ''
        }

        if (-not $NoSource) {
            & $w '<details><summary>Full header source</summary>'
            & $w ''
            & $w '```cpp'
            & $w ($ph.Text.TrimEnd())
            & $w '```'
            & $w ''
            & $w '</details>'
            & $w ''
        }
    }

    # ---- implementation-only
    if ($orphans.Count -gt 0) {
        & $w '## Other implementations (.cpp)'
        & $w ''
        & $w '_Methods whose owning class is not declared in a scanned header (e.g. module-local or template/helper classes)._'
        & $w ''
        foreach ($grp in ($orphans | Group-Object File | Sort-Object Name)) {
            & $w "### ``$($grp.Name)``"
            & $w ''
            foreach ($i in $grp.Group) {
                $d = ''; if ($i.Doc) { $d = ' — ' + (Esc (First-Line $i.Doc)) }
                & $w "- ``$($i.Class)::$($i.Method)($(Esc $i.Params))`` (line $($i.Line), $($i.Lines) lines)$d"
            }
            & $w ''
            if ($IncludeCppBodies) {
                foreach ($i in $grp.Group) {
                    & $w '```cpp'; & $w $i.Body; & $w '```'; & $w ''
                }
            }
        }
    }

    return @{ Text = $sb.ToString(); Types = $allTypes.Count; Headers = $headers.Count; Cpps = $cpps.Count }
}

# ----------------------------------------------------------------------------
# Main
# ----------------------------------------------------------------------------

$uproject = Resolve-Project $ProjectPath
$projectRoot = $uproject.DirectoryName
$projectName = [IO.Path]::GetFileNameWithoutExtension($uproject.Name)
$projectJson = Read-Json $uproject.FullName

if ([IO.Path]::IsPathRooted($OutputDir)) { $baseOutDir = $OutputDir } else { $baseOutDir = Join-Path $projectRoot $OutputDir }
New-Item -ItemType Directory -Force -Path $baseOutDir | Out-Null

Write-Host "Project : $projectName ($($uproject.FullName))"
Write-Host "Output  : $baseOutDir"

function Resolve-EnginePlugins([string]$Path, $assoc) {
    $cands = New-Object 'System.Collections.Generic.List[string]'
    if ($Path) { $cands.Add($Path) }
    elseif ($assoc) {
        $reg = Get-ItemProperty "HKLM:\SOFTWARE\EpicGames\Unreal Engine\$assoc" -ErrorAction SilentlyContinue
        if ($reg -and $reg.InstalledDirectory) { $cands.Add($reg.InstalledDirectory) }
        $reg = Get-ItemProperty 'HKCU:\Software\Epic Games\Unreal Engine\Builds' -ErrorAction SilentlyContinue
        if ($reg -and $reg.PSObject.Properties[$assoc]) { $cands.Add($reg.$assoc) }

        $versionRootName = ([string]$assoc) -replace '^(?i:UE[_-]?)', ''
        $envNames = @('UE_ROOT', 'UE_ENGINE_ROOT', 'UNREAL_ENGINE_ROOT', "UE_$($versionRootName -replace '[^A-Za-z0-9]', '_')_ROOT")
        foreach ($envName in $envNames) {
            $envPath = [Environment]::GetEnvironmentVariable($envName)
            if ($envPath) { $cands.Add($envPath) }
        }

        foreach ($programFilesPath in @(
            [Environment]::GetEnvironmentVariable('ProgramFiles'),
            [Environment]::GetEnvironmentVariable('ProgramFiles(x86)'),
            [Environment]::GetEnvironmentVariable('ProgramW6432')
        )) {
            if ($programFilesPath) { $cands.Add((Join-Path $programFilesPath "Epic Games\UE_$versionRootName")) }
        }
    }

    function Find-PluginsFolder([string]$Candidate) {
        # An EnginePath may be supplied as a category folder (for example
        # Engine/Plugins/Experimental). Walk upward to its containing Plugins root.
        $current = $Candidate
        while ($current) {
            if ((Split-Path $current -Leaf) -eq 'Plugins' -and (Test-Path -LiteralPath $current -PathType Container)) {
                return (Resolve-Path -LiteralPath $current).Path
            }
            $parent = Split-Path $current -Parent
            if (-not $parent -or $parent -eq $current) { break }
            $current = $parent
        }
        foreach ($sub in @('', 'Engine', 'Engine\Plugins', 'Plugins')) {
            $p = if ($sub) { Join-Path $Candidate $sub } else { $Candidate }
            if ((Split-Path $p -Leaf) -eq 'Plugins' -and (Test-Path -LiteralPath $p -PathType Container)) {
                return (Resolve-Path -LiteralPath $p).Path
            }
        }
        return $null
    }

    foreach ($c in $cands) {
        $pluginsFolder = Find-PluginsFolder $c
        if ($pluginsFolder) { return $pluginsFolder }
    }

    # Source builds are not always registered with UnrealVersionSelector. Search
    # shallowly for a matching UE_<association> folder on local drives as a fallback.
    if (-not $Path -and $assoc) {
        $associationPattern = '(?i)(^|[^A-Z0-9])(?:UE[_ -]?)?' + [regex]::Escape($versionRootName) + '(?:$|[^0-9.])'
        $discovered = New-Object 'System.Collections.Generic.List[string]'
        foreach ($drive in [IO.DriveInfo]::GetDrives()) {
            if (-not $drive.IsReady -or $drive.DriveType -eq [IO.DriveType]::Network) { continue }
            $topDirs = @(Get-ChildItem -LiteralPath $drive.RootDirectory.FullName -Directory -Force -ErrorAction SilentlyContinue)
            foreach ($topDir in $topDirs) {
                if ($topDir.Name -match $associationPattern) { $discovered.Add($topDir.FullName) }
                foreach ($childDir in (Get-ChildItem -LiteralPath $topDir.FullName -Directory -Force -ErrorAction SilentlyContinue)) {
                    if ($childDir.Name -match $associationPattern) { $discovered.Add($childDir.FullName) }
                }
            }
        }
        foreach ($c in $discovered) {
            $pluginsFolder = Find-PluginsFolder $c
            if ($pluginsFolder) { return $pluginsFolder }
        }
    }
    return $null
}

$enginePlugins = Resolve-EnginePlugins $EnginePath $projectJson.EngineAssociation
if ($enginePlugins) { Write-Host "Engine  : $enginePlugins" }
elseif ($EnginePath) { Write-Warning "No Plugins folder found under -EnginePath '$EnginePath'" }

$enginePluginRoots = @()
if ($enginePlugins) { $enginePluginRoots += $enginePlugins }
# Extra roots may themselves point at an engine installation (for example, when
# -ExtraPluginRoots is used instead of -EnginePath). Track those as engine sources too.
foreach ($extraRoot in $ExtraPluginRoots) {
    $detectedEngineRoot = Resolve-EnginePlugins $extraRoot $null
    if ($detectedEngineRoot -and -not ($enginePluginRoots | Where-Object { $_ -eq $detectedEngineRoot })) {
        $enginePluginRoots += $detectedEngineRoot
    }
}

$roots = @(Join-Path $projectRoot 'Plugins') + $ExtraPluginRoots
if ($enginePlugins) { $roots += $enginePlugins }
Write-Host 'Locating .uplugin files...'
$pluginMap = Find-UPlugins $roots

function Test-PathUnderRoot([string]$Path, [string]$Root) {
    $fullPath = [IO.Path]::GetFullPath($Path).TrimEnd([char[]]@('\', '/'))
    $fullRoot = [IO.Path]::GetFullPath($Root).TrimEnd([char[]]@('\', '/'))
    if ($fullPath.Equals($fullRoot, [StringComparison]::OrdinalIgnoreCase)) { return $true }
    $rootPrefix = $fullRoot + [IO.Path]::DirectorySeparatorChar
    return $fullPath.StartsWith($rootPrefix, [StringComparison]::OrdinalIgnoreCase)
}

function Get-EngineDocCategory([string]$Name, [string]$Category) {
    # Keep these groups broad enough for Notebook imports while preserving useful topic boundaries.
    switch -Wildcard ($Name) {
        'MetaHuman*' { return 'Animation-and-Characters' }
        'SQLiteCore*' { return 'Data-and-Scripting' }
        'PCG*' { return 'Gameplay-and-World' }
        'Niagara*' { return 'Rendering-and-Virtual-Production' }
    }

    switch -Exact ($Name) {
        'ArchVisCharacter' { return 'Animation-and-Characters' }
        'ChaosNiagara' { return 'Rendering-and-Virtual-Production' }
        'InterchangeAxfAssets' { return 'Content-and-Editor' }
        'ColorGrading' { return 'Rendering-and-Virtual-Production' }
        'BaseCharacterFXEditor' { return 'Rendering-and-Virtual-Production' }
        'BaseMaterial' { return 'Rendering-and-Virtual-Production' }
        'CmdLinkServer' { return 'Online-and-Networking' }
        'BackChannel' { return 'Online-and-Networking' }
        'MsQuic' { return 'Online-and-Networking' }
        'OodleNetwork' { return 'Online-and-Networking' }
        'AdvancedRenamer' { return 'Content-and-Editor' }
        'GizmoFramework' { return 'Content-and-Editor' }
        'EditorTRSGizmo' { return 'Content-and-Editor' }
        'AssetTags' { return 'Content-and-Editor' }
        'EngineAssetDefinitions' { return 'Content-and-Editor' }
        'Fab' { return 'Content-and-Editor' }
        'ImageWidgets' { return 'Content-and-Editor' }
        'ToolsetRegistry' { return 'Content-and-Editor' }
        'UVEditor' { return 'Content-and-Editor' }
        'ControlFlows' { return 'Content-and-Editor' }
        'MeshLODToolset' { return 'Content-and-Editor' }
        'MeshModelingToolset' { return 'Content-and-Editor' }
        'MeshModelingToolsetExp' { return 'Content-and-Editor' }
        'PropertyAccessEditor' { return 'Content-and-Editor' }
        'FullBodyIK' { return 'Animation-and-Characters' }
        'FacialAnimation' { return 'Animation-and-Characters' }
        'SkeletalMerging' { return 'Animation-and-Characters' }
        'RigVM' { return 'Animation-and-Characters' }
        'Landmass' { return 'Gameplay-and-World' }
        'Voxel' { return 'Gameplay-and-World' }
        'MoverIntegrations' { return 'Gameplay-and-World' }
        'Paper2D' { return 'Gameplay-and-World' }
        'NNERuntimeBasicCpu' { return 'Data-and-Scripting' }
        'NNERuntimeCoreML' { return 'Data-and-Scripting' }
        'NNERuntimeORT' { return 'Data-and-Scripting' }
        'PlatformCrypto' { return 'Platforms-and-Build' }
        'CryptoKeys' { return 'Platforms-and-Build' }
        'GlobalConfigurationData' { return 'Platforms-and-Build' }
        'MacGraphicsSwitching' { return 'Platforms-and-Build' }
        'MobileLauncherProfileWizard' { return 'Platforms-and-Build' }
        'LauncherChunkInstaller' { return 'Platforms-and-Build' }
        'ProjectLauncher' { return 'Platforms-and-Build' }
        'GooglePAD' { return 'Platforms-and-Build' }
        'UObjectPlugin' { return 'Developer-Tools-and-Diagnostics' }
        'ModelContextProtocol' { return 'Developer-Tools-and-Diagnostics' }
        'FileSandbox' { return 'Developer-Tools-and-Diagnostics' }
        'ChaosInsights' { return 'Developer-Tools-and-Diagnostics' }
    }

    switch -Exact ($Category) {
        'Animation' { return 'Animation-and-Characters' }
        'BlendSpace' { return 'Animation-and-Characters' }
        'MetaHuman' { return 'Animation-and-Characters' }
        'AI' { return 'Gameplay-and-World' }
        'Gameplay' { return 'Gameplay-and-World' }
        'Input' { return 'Gameplay-and-World' }
        'Input Devices' { return 'Gameplay-and-World' }
        'Landscape' { return 'Gameplay-and-World' }
        'PCG' { return 'Gameplay-and-World' }
        'Physics' { return 'Gameplay-and-World' }
        'Water' { return 'Gameplay-and-World' }
        '2D' { return 'Gameplay-and-World' }
        'Editor' { return 'Content-and-Editor' }
        'Content Browser' { return 'Content-and-Editor' }
        'Importers' { return 'Content-and-Editor' }
        'Exporters' { return 'Content-and-Editor' }
        'Geometry' { return 'Content-and-Editor' }
        'Blueprints' { return 'Content-and-Editor' }
        'CustomizableObjects' { return 'Content-and-Editor' }
        'Localization' { return 'Content-and-Editor' }
        'Rendering' { return 'Rendering-and-Virtual-Production' }
        'FX' { return 'Rendering-and-Virtual-Production' }
        'Denoising' { return 'Rendering-and-Virtual-Production' }
        'Compositing' { return 'Rendering-and-Virtual-Production' }
        'Virtual Production' { return 'Rendering-and-Virtual-Production' }
        'Cameras' { return 'Rendering-and-Virtual-Production' }
        'Virtual Reality' { return 'Rendering-and-Virtual-Production' }
        'Audio' { return 'Audio-and-Media' }
        'Media' { return 'Audio-and-Media' }
        'Media Players' { return 'Audio-and-Media' }
        'Online Platform' { return 'Online-and-Networking' }
        'Networking' { return 'Online-and-Networking' }
        'Messaging' { return 'Online-and-Networking' }
        'Compression' { return 'Online-and-Networking' }
        'Android' { return 'Platforms-and-Build' }
        'Device Profile Selectors' { return 'Platforms-and-Build' }
        'Mobile' { return 'Platforms-and-Build' }
        'Platform' { return 'Platforms-and-Build' }
        'Loading Screen' { return 'Platforms-and-Build' }
        'Build Distribution' { return 'Platforms-and-Build' }
        'Programming' { return 'Developer-Tools-and-Diagnostics' }
        'Source Control' { return 'Developer-Tools-and-Diagnostics' }
        'Testing' { return 'Developer-Tools-and-Diagnostics' }
        'Profiling' { return 'Developer-Tools-and-Diagnostics' }
        'Performance' { return 'Developer-Tools-and-Diagnostics' }
        'Insights' { return 'Developer-Tools-and-Diagnostics' }
        'Telemetry' { return 'Developer-Tools-and-Diagnostics' }
        'Developer' { return 'Developer-Tools-and-Diagnostics' }
        'Examples' { return 'Developer-Tools-and-Diagnostics' }
        'Database' { return 'Data-and-Scripting' }
        'ML' { return 'Data-and-Scripting' }
        'Scripting' { return 'Data-and-Scripting' }
        'Experimental' { return 'Developer-Tools-and-Diagnostics' }
        'Runtime' { return 'Developer-Tools-and-Diagnostics' }
    }

    # Miscellaneous/uncategorized plugin descriptors land here until assigned above.
    return 'Developer-Tools-and-Diagnostics'
}

$entries = @()
if ($projectJson.Plugins) { $entries = @($projectJson.Plugins) }

# Start with every plugin named in the project file (including explicitly disabled
# entries, preserving the script's existing behavior). Add descriptors marked
# EnabledByDefault and plugins enabled from project/engine Config/*.ini so engine plugins
# nested under any category folder are included even when they are not repeated in
# the .uproject file.
$entryByName = @{}
$projectPluginState = @{}
foreach ($entry in $entries) {
    if (-not $entry.Name) { continue }
    $entryByName[[string]$entry.Name] = $entry
    $projectPluginState[[string]$entry.Name] = ($null -eq $entry.Enabled -or [bool]$entry.Enabled)
}

$configEnabledPlugins = [System.Collections.Generic.HashSet[string]]::new([System.StringComparer]::OrdinalIgnoreCase)
$configDisabledPlugins = [System.Collections.Generic.HashSet[string]]::new([System.StringComparer]::OrdinalIgnoreCase)
$configDirs = @((Join-Path $projectRoot 'Config'))
foreach ($engineRoot in $enginePluginRoots) {
    $engineConfigDir = Join-Path (Split-Path $engineRoot -Parent) 'Config'
    if ($configDirs -notcontains $engineConfigDir) { $configDirs += $engineConfigDir }
}
foreach ($configDir in $configDirs) {
    if (-not (Test-Path -LiteralPath $configDir -PathType Container)) { continue }
    foreach ($ini in (Get-ChildItem -LiteralPath $configDir -Recurse -Force -Filter *.ini -File -ErrorAction SilentlyContinue)) {
        $inPluginsSection = $false
        foreach ($line in [IO.File]::ReadAllLines($ini.FullName)) {
            if ($line -match '^\s*\[([^\]]+)\]') {
                $inPluginsSection = ($Matches[1] -ieq 'Plugins')
                continue
            }
            if (-not $inPluginsSection -or $line -match '^\s*[;#]') { continue }
            if ($line -match '^\s*\+?EnabledPlugins\s*=\s*"?([A-Za-z0-9_.-]+)') { [void]$configEnabledPlugins.Add($Matches[1]) }
            elseif ($line -match '^\s*\+?DisabledPlugins\s*=\s*"?([A-Za-z0-9_.-]+)') { [void]$configDisabledPlugins.Add($Matches[1]) }
        }
    }
}

$enabledQueue = New-Object 'System.Collections.Generic.Queue[string]'
foreach ($name in $projectPluginState.Keys) { if ($projectPluginState[$name]) { $enabledQueue.Enqueue($name) } }
foreach ($name in $configEnabledPlugins) { $enabledQueue.Enqueue($name) }
foreach ($up in $pluginMap.Values) {
    try { $descriptor = Read-Json $up.FullName }
    catch { Write-Warning "Could not read plugin descriptor '$($up.FullName)': $($_.Exception.Message)"; continue }
    $name = [IO.Path]::GetFileNameWithoutExtension($up.Name)
    if ($descriptor.EnabledByDefault -eq $true -and -not $projectPluginState.ContainsKey($name) -and -not $configDisabledPlugins.Contains($name)) {
        $enabledQueue.Enqueue($name)
    }
}

# Follow enabled plugin dependencies so that required engine plugins are included too.
$enabledPlugins = [System.Collections.Generic.HashSet[string]]::new([System.StringComparer]::OrdinalIgnoreCase)
while ($enabledQueue.Count -gt 0) {
    $name = $enabledQueue.Dequeue()
    if ($projectPluginState.ContainsKey($name)) {
        if (-not $projectPluginState[$name]) { continue }
    }
    elseif ($configDisabledPlugins.Contains($name)) { continue }
    if (-not $enabledPlugins.Add($name)) { continue }
    if (-not $pluginMap.ContainsKey($name)) { continue }
    try { $descriptor = Read-Json $pluginMap[$name].FullName } catch { continue }
    foreach ($dependency in @($descriptor.Plugins)) {
        if ($dependency -and $dependency.Name -and $dependency.Enabled -eq $true) {
            $dependencyName = [string]$dependency.Name
            $projectEnabled = $projectPluginState.ContainsKey($dependencyName) -and $projectPluginState[$dependencyName]
            $notDisabledByConfig = $projectEnabled -or -not $configDisabledPlugins.Contains($dependencyName)
            if ((-not $projectPluginState.ContainsKey($dependencyName) -or $projectEnabled) -and $notDisabledByConfig) {
                $enabledQueue.Enqueue($dependencyName)
            }
        }
    }
}
foreach ($name in $enabledPlugins) {
    if (-not $entryByName.ContainsKey($name)) {
        $entryByName[$name] = [pscustomobject]@{ Name = $name; Enabled = $true }
    }
}
$entries = @($entryByName.Values | Sort-Object Name)
Write-Host "Enabled plugins discovered: $($enabledPlugins.Count) (plus explicitly listed disabled plugins, if any)"

$written = New-Object System.Collections.Generic.List[string]
$skipped = New-Object System.Collections.Generic.List[string]

function Get-WordCount([string]$t) { return [regex]::Matches($t, '\S+').Count }

# Splits Markdown into parts of at most $maxWords whitespace-delimited words. Cuts land
# immediately BEFORE a section heading (## to #####) that is outside a code fence; if none
# fits, before a blank line outside a fence; as a last resort, between lines.
function Split-Markdown([string]$text, [int]$maxWords) {
    $lines = $text -split "`r?`n"
    $n = $lines.Count
    $wc = New-Object 'int[]' $n
    $kind = New-Object 'int[]' $n      # 1 = heading boundary, 2 = blank-line boundary
    $total = 0; $inFence = $false
    for ($i = 0; $i -lt $n; $i++) {
        $l = $lines[$i]
        $wc[$i] = [regex]::Matches($l, '\S+').Count
        $total += $wc[$i]
        if ($l -match '^\s{0,3}```') { $inFence = -not $inFence; continue }
        if (-not $inFence) {
            if ($l -match '^#{2,5} ') { $kind[$i] = 1 }
            elseif ($l.Trim() -eq '') { $kind[$i] = 2 }
        }
    }
    if ($total -le $maxWords) { return , @($text) }

    $parts = New-Object System.Collections.Generic.List[string]
    $start = 0
    while ($start -lt $n) {
        $acc = 0; $i = $start; $bestH = -1; $bestB = -1
        while ($i -lt $n -and ($acc + $wc[$i]) -le $maxWords) {
            if ($i -gt $start) { if ($kind[$i] -eq 1) { $bestH = $i } elseif ($kind[$i] -eq 2) { $bestB = $i } }
            $acc += $wc[$i]; $i++
        }
        if ($i -ge $n) { $end = $n }
        else {
            if ($kind[$i] -eq 1 -and $i -gt $start) { $bestH = $i }
            if ($bestH -gt $start) { $end = $bestH } elseif ($bestB -gt $start) { $end = $bestB } else { $end = $i }
            if ($end -le $start) { $end = $start + 1 }
        }
        $parts.Add((($lines[$start..($end - 1)]) -join [Environment]::NewLine).Trim() + [Environment]::NewLine)
        $start = $end
    }
    return , $parts.ToArray()
}

function Write-Doc([string]$name, $result, [string]$destinationDir) {
    $enc = New-Object System.Text.UTF8Encoding($false)
    $nl = [Environment]::NewLine
    # ~5% safety margin so different word counters still land under the limit
    $budget = [int]($MaxWords * 0.95)
    $parts = Split-Markdown $result.Text $budget
    New-Item -ItemType Directory -Force -Path $destinationDir | Out-Null

    # remove stale split files from a previous run (only ones this script generated)
    foreach ($old in (Get-ChildItem -LiteralPath $destinationDir -Filter "$name`_*.md" -File -ErrorAction SilentlyContinue)) {
        if ($old.Name -match "^$([regex]::Escape($name))_\d+\.md$") {
            $head = [IO.File]::ReadAllText($old.FullName)
            if ($head.Length -gt 600) { $head = $head.Substring(0, 600) }
            if ($head -match 'Generate-PluginApiDocs') { Remove-Item -LiteralPath $old.FullName -Force }
        }
    }

    $maxPartWords = 0
    for ($i = 0; $i -lt $parts.Count; $i++) {
        $txt = $parts[$i]
        if ($parts.Count -gt 1) {
            if ($i -eq 0) {
                $idx = $txt.IndexOf("`n")
                $note = "$nl> **Split document:** part 1 of $($parts.Count). Continues in " + ((1..($parts.Count - 1) | ForEach-Object { "``$name`_$_.md``" }) -join ', ') + '.'
                $txt = $txt.Substring(0, $idx).TrimEnd() + $nl + $note + $txt.Substring($idx)
            }
            else {
                $txt = "# $name (continued, part $($i + 1) of $($parts.Count))$nl$nl> Auto-generated API reference by ``Generate-PluginApiDocs.ps1``. Continuation of ``$name.md`` - split at a section boundary to stay under the word limit.$nl$nl" + $txt
            }
        }
        $file = if ($i -eq 0) { "$name.md" } else { "$name`_$i.md" }
        [IO.File]::WriteAllText((Join-Path $destinationDir $file), $txt, $enc)
        $wcnt = Get-WordCount $txt
        if ($wcnt -gt $maxPartWords) { $maxPartWords = $wcnt }
    }
    $suffix = ''
    if ($parts.Count -gt 1) { $suffix = "  -> $($parts.Count) parts (largest $maxPartWords words)" }
    $relativeDir = Get-Rel $baseOutDir $destinationDir
    $displayName = if ($relativeDir) { "$relativeDir/$name" } else { $name }
    $written.Add(("{0,-36} {1,4} types  {2,3} headers  {3,3} cpp{4}" -f $displayName, $result.Types, $result.Headers, $result.Cpps, $suffix))
}

foreach ($e in ($entries | Sort-Object Name)) {
    $name = $e.Name
    if ($Plugin -and -not ($Plugin | Where-Object { $name -like $_ })) { continue }
    if (-not $pluginMap.ContainsKey($name)) { $skipped.Add("$name (not found under project, extra, or engine plugin roots)"); continue }

    $up = $pluginMap[$name]
    $pRoot = $up.DirectoryName
    $pluginSource = 'custom'
    foreach ($engineRoot in $enginePluginRoots) {
        if (Test-PathUnderRoot $up.FullName $engineRoot) {
            $pluginSource = 'engine'
            break
        }
    }
    $pluginOutDir = Join-Path $baseOutDir $pluginSource
    $files = Get-CodeFiles (Join-Path $pRoot 'Source')

    $pj = Read-Json $up.FullName
    if ($pluginSource -eq 'engine') {
        $engineDocCategory = Get-EngineDocCategory $name ([string]$pj.Category)
        $pluginOutDir = Join-Path $pluginOutDir $engineDocCategory
    }
    $buildDeps = @{}
    foreach ($bf in (Get-ChildItem -LiteralPath (Join-Path $pRoot 'Source') -Recurse -Filter *.Build.cs -File -ErrorAction SilentlyContinue | Where-Object { $_.FullName -notmatch $script:ExcludeRx })) {
        $bt = [IO.File]::ReadAllText($bf.FullName)
        $mn = $bf.Name -replace '\.Build\.cs$', ''
        $d = @{ Public = @(); Private = @() }
        foreach ($m in [regex]::Matches($bt, '(Public|Private)DependencyModuleNames\s*\.\s*(?:AddRange\s*\(\s*new\s+string\s*\[\s*\]\s*\{([^}]*)\}|Add\s*\(\s*"([^"]+)"\s*\))')) {
            $names = @()
            if ($m.Groups[2].Success) { $names = [regex]::Matches($m.Groups[2].Value, '"([^"]+)"') | ForEach-Object { $_.Groups[1].Value } } else { $names = @($m.Groups[3].Value) }
            $d[$m.Groups[1].Value] += $names
        }
        $buildDeps[$mn] = $d
    }
    $readme = ''
    $rm = Join-Path $pRoot 'README.md'
    if (Test-Path -LiteralPath $rm) { $readme = [IO.File]::ReadAllText($rm).Trim() }

    $meta = @{
        Path = $(if ($pRoot.StartsWith($projectRoot, [StringComparison]::OrdinalIgnoreCase)) { Get-Rel $projectRoot $pRoot } else { $pRoot -replace '\\', '/' })
        Description = $pj.Description
        Version = $pj.VersionName
        Category = $pj.Category
        CreatedBy = $pj.CreatedBy
        Modules = @($pj.Modules)
        PluginDeps = @($pj.Plugins | Where-Object { $_ } | ForEach-Object { $_.Name })
        BuildDeps = $buildDeps
        Readme = $readme
        NoSource = ($files.Count -eq 0)
    }
    Write-Host "  Scanning $name ($($files.Count) files)..."
    $res = Build-Markdown -Name $name -Root $pRoot -SourceDir (Join-Path $pRoot 'Source') -Meta $meta -Files $files
    Write-Doc $name $res $pluginOutDir
}

if ($IncludeProjectSource -and (-not $Plugin -or ($Plugin | Where-Object { $projectName -like $_ }))) {
    $srcDir = Join-Path $projectRoot 'Source'
    $files = Get-CodeFiles $srcDir
    if ($files.Count -gt 0) {
        $buildDeps = @{}
        foreach ($bf in (Get-ChildItem -LiteralPath $srcDir -Recurse -Filter *.Build.cs -File -ErrorAction SilentlyContinue)) {
            $bt = [IO.File]::ReadAllText($bf.FullName); $mn = $bf.Name -replace '\.Build\.cs$', ''
            $d = @{ Public = @(); Private = @() }
            foreach ($m in [regex]::Matches($bt, '(Public|Private)DependencyModuleNames\s*\.\s*(?:AddRange\s*\(\s*new\s+string\s*\[\s*\]\s*\{([^}]*)\}|Add\s*\(\s*"([^"]+)"\s*\))')) {
                if ($m.Groups[2].Success) { $names = [regex]::Matches($m.Groups[2].Value, '"([^"]+)"') | ForEach-Object { $_.Groups[1].Value } } else { $names = @($m.Groups[3].Value) }
                $d[$m.Groups[1].Value] += $names
            }
            $buildDeps[$mn] = $d
        }
        $meta = @{
            Path = 'Source'; Description = "Game project source for $projectName."; Version = ''; Category = ''; CreatedBy = ''
            Modules = @($projectJson.Modules); PluginDeps = @(); BuildDeps = $buildDeps; Readme = ''
        }
        Write-Host "  Scanning $projectName (project source, $($files.Count) files)..."
        $res = Build-Markdown -Name $projectName -Root $projectRoot -SourceDir $srcDir -Meta $meta -Files $files
        Write-Doc $projectName $res $baseOutDir
    }
}

# Maintain a compact index for browsing and Notebook imports. Counts exclude this index.
$engineDocsDir = Join-Path $baseOutDir 'engine'
if (Test-Path -LiteralPath $engineDocsDir) {
    $indexLines = New-Object 'System.Collections.Generic.List[string]'
    $indexLines.Add('# Engine Plugin API Docs')
    $indexLines.Add('')
    $indexLines.Add('Generated Unreal Engine plugin API references, grouped by topic. Each category is kept below the 300-document Notebook limit.')
    $indexLines.Add('')
    $indexLines.Add('| Category | Documents | Includes |')
    $indexLines.Add('|---|---:|---|')
    $categoryInfo = @{
        'Animation-and-Characters' = @{ Title = 'Animation & Characters'; Scope = 'Animation, rigs, skeletal systems, and MetaHuman.' }
        'Audio-and-Media' = @{ Title = 'Audio & Media'; Scope = 'Audio systems, media playback, and media pipelines.' }
        'Content-and-Editor' = @{ Title = 'Content & Editor'; Scope = 'Asset creation, import, editor workflows, and modeling tools.' }
        'Data-and-Scripting' = @{ Title = 'Data & Scripting'; Scope = 'Data stores, scripting, and machine learning runtimes.' }
        'Developer-Tools-and-Diagnostics' = @{ Title = 'Developer Tools & Diagnostics'; Scope = 'Source control, testing, profiling, telemetry, and developer utilities.' }
        'Gameplay-and-World' = @{ Title = 'Gameplay & World'; Scope = 'Gameplay systems, AI, input, physics, and world building.' }
        'Online-and-Networking' = @{ Title = 'Online & Networking'; Scope = 'Online services, messaging, and network transport.' }
        'Platforms-and-Build' = @{ Title = 'Platforms & Build'; Scope = 'Platform support, device profiles, packaging, and distribution.' }
        'Rendering-and-Virtual-Production' = @{ Title = 'Rendering & Virtual Production'; Scope = 'Rendering, visual effects, cameras, capture, and virtual production.' }
    }
    foreach ($categoryDir in (Get-ChildItem -LiteralPath $engineDocsDir -Directory | Sort-Object Name)) {
        $docCount = (Get-ChildItem -LiteralPath $categoryDir.FullName -Recurse -File -Filter '*.md' | Measure-Object).Count
        $info = $categoryInfo[$categoryDir.Name]
        if (-not $info) { $info = @{ Title = $categoryDir.Name; Scope = 'Engine plugin API references.' } }
        $indexLines.Add("| [$($info.Title)]($($categoryDir.Name)/) | $docCount | $($info.Scope) |")
        if ($docCount -gt 300) { Write-Warning "Engine doc category '$($categoryDir.Name)' contains $docCount files; split it before importing as a Notebook." }
    }
    $indexLines.Add('')
    [IO.File]::WriteAllLines((Join-Path $engineDocsDir 'README.md'), $indexLines, (New-Object System.Text.UTF8Encoding($false)))
}

Write-Host ''
Write-Host "Written ($($written.Count)):" -ForegroundColor Green
$written | ForEach-Object { Write-Host "  $_" }
if ($skipped.Count -gt 0) {
    Write-Host "Skipped ($($skipped.Count)):" -ForegroundColor Yellow
    $skipped | ForEach-Object { Write-Host "  $_" }
}
