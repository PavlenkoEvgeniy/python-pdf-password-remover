; Inno Setup script for the legacy Windows 7/8 installer (64-bit payload).
; Build with:
;   ISCC.exe /DMyAppVersion=0.2.0 /DRepoRoot=<repo> \
;       /DSourceDir=<repo>\dist\PdfUnlocker \
;       /DOutputDir=<repo>\dist\installers packaging\windows\pdf-unlocker-legacy.iss
;
; The payload is built with Python 3.8.10 (x64) and pikepdf 9.0.0 so it runs on
; 64-bit Windows 7 SP1, Windows 8, and Windows 8.1. Windows 10/11 use the
; modern installer in pdf-unlocker.iss instead.

#define MyAppName "PDF Unlocker"
#define MyAppPublisher "Pavlenko Evgeniy"
#define MyAppURL "https://github.com/PavlenkoEvgeniy/python-pdf-password-remover"

#ifndef MyAppVersion
  #define MyAppVersion "0.0.0"
#endif
#ifndef RepoRoot
  #define RepoRoot "."
#endif
#ifndef SourceDir
  #define SourceDir "dist\PdfUnlocker"
#endif
#ifndef OutputDir
  #define OutputDir "dist\installers"
#endif

[Setup]
AppId={{7B2E4C1A-9D3F-4A6B-8E2C-5F1A9D7B3C64}
AppName={#MyAppName}
AppVersion={#MyAppVersion}
AppVerName={#MyAppName} {#MyAppVersion}
AppPublisher={#MyAppPublisher}
AppPublisherURL={#MyAppURL}
AppSupportURL={#MyAppURL}/issues
AppUpdatesURL={#MyAppURL}/releases
DefaultDirName={autopf}\PDF Unlocker
DefaultGroupName=PDF Unlocker
DisableProgramGroupPage=yes
PrivilegesRequired=admin
OutputDir={#OutputDir}
OutputBaseFilename=PdfUnlocker-{#MyAppVersion}-windows7-setup
SetupIconFile={#RepoRoot}\assets\icon.ico
UninstallDisplayIcon={app}\PdfUnlocker.exe
UninstallDisplayName={#MyAppName}
Compression=lzma2/max
SolidCompression=yes
WizardStyle=modern
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible
MinVersion=6.1sp1
VersionInfoVersion={#MyAppVersion}.0
; RedirectionGuard (Inno Setup 6.7+) blocks Setup from traversing NTFS
; junctions/symlinks created by non-elevated processes. Keep Setup and the
; launched app compatible with redirected paths (OneDrive Desktop, redirected
; TEMP, folder redirection).
#if Ver >= EncodeVer(6, 7, 0)
RedirectionGuard=no
#endif

[Languages]
Name: "english"; MessagesFile: "compiler:Default.isl"

[Tasks]
Name: "desktopicon"; Description: "Create a desktop shortcut"; GroupDescription: "Additional icons:"; Flags: unchecked

[Files]
Source: "{#SourceDir}\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs
Source: "{#RepoRoot}\LICENSE.md"; DestDir: "{app}"; Flags: ignoreversion
Source: "{#RepoRoot}\README.md"; DestDir: "{app}"; Flags: ignoreversion

[Icons]
Name: "{autoprograms}\PDF Unlocker"; Filename: "{app}\PdfUnlocker.exe"
Name: "{autodesktop}\PDF Unlocker"; Filename: "{app}\PdfUnlocker.exe"; Tasks: desktopicon

[Run]
Filename: "{app}\PdfUnlocker.exe"; Description: "Launch {#MyAppName}"; Flags: nowait postinstall skipifsilent
