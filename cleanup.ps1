# Cleanup dict-app

# Remove database directory
$dbPath = 'C:\Users\eason\AppData\Roaming\com.dict.app'
if (Test-Path $dbPath) {
    Remove-Item $dbPath -Recurse -Force
    Write-Host "Removed database directory: $dbPath"
}

# Remove install directory
$installPath = 'D:\Apps\dict-local\dict-app'
if (Test-Path $installPath) {
    Remove-Item $installPath -Recurse -Force
    Write-Host "Removed install directory: $installPath"
}

# Check registry
$reg = Get-ItemProperty 'HKCU:\Software\Microsoft\Windows\CurrentVersion\Uninstall\*' -ErrorAction SilentlyContinue | Where-Object { $_.DisplayName -like '*dict*' }
if ($reg) {
    Write-Host "Warning: Registry entries still exist"
} else {
    Write-Host "Registry cleaned"
}

Write-Host "`nDone! Ready to reinstall from desktop package."
