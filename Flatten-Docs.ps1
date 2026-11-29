<#
.SYNOPSIS
    Copies files from nested folders into a project's Documentation folder.

.DESCRIPTION
    When -Root is omitted, finds the nearest parent folder containing a .uproject file
    and uses its Documentation folder. Original files and folders are kept. Files with
    conflicting names receive a numbered suffix. Identical files already at the target
    are skipped, so the script can be rerun safely.

.PARAMETER Root
    Optional documentation folder to use instead of the auto-detected project folder.

.EXAMPLE
    .\Flatten-Docs.ps1 -WhatIf

.EXAMPLE
    .\Flatten-Docs.ps1 -Root 'D:\OtherProject\Documentation' -WhatIf
#>
[CmdletBinding(SupportsShouldProcess = $true)]
param(
    [Parameter(Position = 0)]
    [ValidateNotNullOrEmpty()]
    [string] $Root
)

function Find-ProjectRoot {
    $directory = Get-Item -LiteralPath $PSScriptRoot -ErrorAction Stop
    while ($null -ne $directory) {
        $projectFiles = @(Get-ChildItem -LiteralPath $directory.FullName -File -Filter '*.uproject' -ErrorAction SilentlyContinue)
        if ($projectFiles.Count -gt 1) {
            throw "Multiple .uproject files were found in '$($directory.FullName)'. Pass -Root explicitly."
        }
        if ($projectFiles.Count -eq 1) {
            return $directory.FullName
        }
        $directory = $directory.Parent
    }
    return $null
}

function Get-NormalizedDirectoryPath {
    param([Parameter(Mandatory = $true)][string] $Path)

    $fullPath = [IO.Path]::GetFullPath($Path)
    $separators = [char[]]@([IO.Path]::DirectorySeparatorChar, [IO.Path]::AltDirectorySeparatorChar)
    return $fullPath.TrimEnd($separators)
}

if ([string]::IsNullOrWhiteSpace($Root)) {
    $projectRoot = Find-ProjectRoot
    if (-not $projectRoot) {
        throw "No .uproject was found above '$PSScriptRoot'. Pass -Root to choose a folder."
    }
    $Root = Join-Path $projectRoot 'Documentation'
}

if (-not (Test-Path -LiteralPath $Root -PathType Container)) {
    throw "The input path must be an existing folder: $Root"
}
$rootPath = (Resolve-Path -LiteralPath $Root -ErrorAction Stop).Path
$rootComparisonPath = Get-NormalizedDirectoryPath -Path $rootPath

Get-ChildItem -LiteralPath $rootPath -File -Recurse -Force |
    Where-Object { (Get-NormalizedDirectoryPath -Path $_.DirectoryName) -ne $rootComparisonPath } |
    ForEach-Object {
        $sourcePath = $_.FullName
        $destination = Join-Path $rootPath $_.Name

        if (Test-Path -LiteralPath $destination) {
            $sourceHash = (Get-FileHash -LiteralPath $sourcePath -Algorithm SHA256).Hash
            if ((Get-FileHash -LiteralPath $destination -Algorithm SHA256).Hash -eq $sourceHash) {
                $destination = $null
            }
            else {
                $base = [IO.Path]::GetFileNameWithoutExtension($_.Name)
                $extension = [IO.Path]::GetExtension($_.Name)
                $index = 2
                do {
                    $candidate = Join-Path $rootPath ("{0} ({1}){2}" -f $base, $index, $extension)
                    if (-not (Test-Path -LiteralPath $candidate)) {
                        $destination = $candidate
                        break
                    }
                    if ((Get-FileHash -LiteralPath $candidate -Algorithm SHA256).Hash -eq $sourceHash) {
                        $destination = $null
                        break
                    }
                    $index++
                } while ($true)
            }
        }

        if ($destination -and $PSCmdlet.ShouldProcess($sourcePath, "Copy to $destination")) {
            Copy-Item -LiteralPath $sourcePath -Destination $destination
        }
    }
