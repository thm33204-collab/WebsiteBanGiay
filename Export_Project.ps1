$projectPath = $PSScriptRoot
$zipPath = "$projectPath\SportX_SourceCode.zip"

if (Test-Path $zipPath) {
    Remove-Item $zipPath -Force
}

Write-Host "Dang chuan bi File Zip. Ban doi 1 chut nhe..."

# Add Type for Zip
Add-Type -AssemblyName System.IO.Compression
Add-Type -AssemblyName System.IO.Compression.FileSystem

$compressionLevel = [System.IO.Compression.CompressionLevel]::Optimal
$zipArchive = [System.IO.Compression.ZipFile]::Open($zipPath, [System.IO.Compression.ZipArchiveMode]::Create)

$excludeFolders = @(".git", "venv", "node_modules", ".next", "__pycache__", ".vscode", "staticfiles")

Get-ChildItem -Path $projectPath -Recurse | Where-Object { 
    $exclude = $false
    foreach ($folder in $excludeFolders) {
        if ($_.FullName -match "\\$folder\\") {
            $exclude = $true
            break
        }
        if ($_.PSIsContainer -and $_.Name -eq $folder) {
            $exclude = $true
            break
        }
    }
    if ($_.FullName -eq $zipPath) {
        $exclude = $true
    }
    -not $exclude 
} | ForEach-Object {
    if (-not $_.PSIsContainer) {
        $relativePath = $_.FullName.Substring($projectPath.Length + 1)
        [System.IO.Compression.ZipFileExtensions]::CreateEntryFromFile($zipArchive, $_.FullName, $relativePath, $compressionLevel)
    }
}

$zipArchive.Dispose()
Write-Host "Hoan thanh! Da nen xong toan bo Project vao file: $zipPath"
Write-Host "Cac thu muc nang (node_modules, venv...) da duoc bo qua de giam dung luong."
