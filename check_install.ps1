# Check and uninstall dict-app, clean database

# Check registry for installed dict-app
$uninstall = Get-ItemProperty 'HKCU:\Software\Microsoft\Windows\CurrentVersion\Uninstall\*' -ErrorAction SilentlyContinue | Where-Object { $_.DisplayName -like '*dict*' }

if ($uninstall) {
    Write-Host "Found installed dict-app:"
    $uninstall | ForEach-Object { 
        Write-Host "  Name: $($_.DisplayName)"
        Write-Host "  Location: $($_.InstallLocation)"
        Write-Host "  Uninstall: $($_.UninstallString)"
    }
} else {
    Write-Host "No dict-app found in registry"
}

# Check database directory
$dbPath = 'C:\Users\eason\AppData\Roaming\com.dict.app'
if (Test-Path $dbPath) {
    Write-Host "`nDatabase directory: $dbPath"
    Get-ChildItem $dbPath | ForEach-Object { 
        $size = if ($_.PSIsContainer) { "<DIR>" } else { "$([math]::Round($_.Length/1MB,2)) MB" }
        Write-Host "  $($_.Name) - $size"
    }
}

# Check app install directory
$installPath = "$env:LOCALAPPDATA\dict-app"
if (Test-Path $installPath) {
    Write-Host "`nInstall directory: $installPath"
    $size = (Get-ChildItem $installPath -Recurse -ErrorAction SilentlyContinue | Measure-Object -Property Length -Sum).Sum / 1MB
    Write-Host "  Total size: $([math]::Round($size,2)) MB"
}
