# Cleanly uninstalls Ifti PDF Viewer from Windows
$ErrorActionPreference = "SilentlyContinue"
Add-Type -AssemblyName System.Windows.Forms

$AppName = "Ifti PDF Viewer"
$InstallDir = Join-Path $env:LOCALAPPDATA "IftiPDFViewer"

Get-Process -Name "IftiPDFViewer" -ErrorAction SilentlyContinue | Stop-Process -Force -ErrorAction SilentlyContinue
Start-Sleep -Milliseconds 300

Remove-Item (Join-Path ([Environment]::GetFolderPath("Desktop")) "$AppName.lnk") -Force
Remove-Item (Join-Path ([Environment]::GetFolderPath("Programs")) $AppName) -Recurse -Force

Remove-Item "HKCU:\Software\Microsoft\Windows\CurrentVersion\Uninstall\IftiPDFViewer" -Recurse -Force
Remove-Item "HKCU:\Software\Microsoft\Windows\CurrentVersion\App Paths\IftiPDFViewer.exe" -Recurse -Force
Remove-Item "HKCU:\Software\Classes\IftiPDFViewer.PDF" -Recurse -Force
Remove-Item "HKCU:\Software\Classes\Applications\IftiPDFViewer.exe" -Recurse -Force
Remove-Item "HKCU:\Software\IftiPDFViewer" -Recurse -Force
Remove-ItemProperty -Path "HKCU:\Software\Classes\.pdf\OpenWithProgids" -Name "IftiPDFViewer.PDF" -Force
Remove-ItemProperty -Path "HKCU:\Software\RegisteredApplications" -Name "IftiPDFViewer" -Force

Start-Process -FilePath "cmd.exe" -ArgumentList "/c ping 127.0.0.1 -n 3 >nul & rmdir /s /q `"$InstallDir`"" -WindowStyle Hidden

[System.Windows.Forms.MessageBox]::Show(
    "$AppName has been completely removed from your computer.",
    "Uninstall Complete",
    [System.Windows.Forms.MessageBoxButtons]::OK,
    [System.Windows.Forms.MessageBoxIcon]::Information
) | Out-Null
