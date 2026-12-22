; Optional Inno Setup 6 Script for Ifti PDF Viewer
; After running INSTALL_IFTI_PDF_VIEWER.bat, open this file in Inno Setup Compiler
; to produce a single distributable IftiPDFViewer_Setup.exe file.

[Setup]
AppId={{8D6B4F1C-2A7E-4B19-9E5A-IFTI00000400}}
AppName=Ifti PDF Viewer
AppVersion=4.0
AppPublisher=Ifti
DefaultDirName={localappdata}\IftiPDFViewer
DefaultGroupName=Ifti PDF Viewer
PrivilegesRequired=lowest
OutputBaseFilename=IftiPDFViewer_Setup
SetupIconFile=app_icon.ico
UninstallDisplayIcon={app}\app_icon.ico
Compression=lzma2
SolidCompression=yes
ChangesAssociations=yes

[Files]
Source: "{#GetEnv('LOCALAPPDATA')}\IftiPDFViewer\IftiPDFViewer.exe"; DestDir: "{app}"; Flags: ignoreversion
Source: "app_icon.ico"; DestDir: "{app}"; Flags: ignoreversion
Source: "app_icon.png"; DestDir: "{app}"; Flags: ignoreversion

[Icons]
Name: "{group}\Ifti PDF Viewer"; Filename: "{app}\IftiPDFViewer.exe"; IconFilename: "{app}\app_icon.ico"
Name: "{autodesktop}\Ifti PDF Viewer"; Filename: "{app}\IftiPDFViewer.exe"; IconFilename: "{app}\app_icon.ico"

[Registry]
Root: HKCU; Subkey: "Software\Classes\IftiPDFViewer.PDF"; ValueType: string; ValueData: "Ifti PDF Document"; Flags: uninsdeletekey
Root: HKCU; Subkey: "Software\Classes\IftiPDFViewer.PDF\DefaultIcon"; ValueType: string; ValueData: "{app}\app_icon.ico,0"
Root: HKCU; Subkey: "Software\Classes\IftiPDFViewer.PDF\shell\open\command"; ValueType: string; ValueData: """{app}\IftiPDFViewer.exe"" ""%1"""
Root: HKCU; Subkey: "Software\Classes\.pdf\OpenWithProgids"; ValueType: none; ValueName: "IftiPDFViewer.PDF"; Flags: uninsdeletevalue

[Run]
Filename: "{app}\IftiPDFViewer.exe"; Description: "Launch Ifti PDF Viewer"; Flags: nowait postinstall
