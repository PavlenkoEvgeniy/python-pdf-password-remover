; Inno Setup script for the PDF Unlocker Windows installer.
; Build with:
;   ISCC.exe /DMyAppVersion=0.1.0 /DRepoRoot=<repo> \
;       /DSourceExe=<repo>\dist\PdfUnlocker-windows.exe \
;       /DOutputDir=<repo>\dist\installers packaging\windows\pdf-unlocker.iss

#define MyAppName "PDF Unlocker"
#define MyAppPublisher "Pavlenko Evgeniy"
#define MyAppURL "https://github.com/PavlenkoEvgeniy/python-pdf-password-remover"

#ifndef MyAppVersion
  #define MyAppVersion "0.0.0"
#endif
#ifndef RepoRoot
  #define RepoRoot "."
#endif
#ifndef SourceExe
  #define SourceExe "dist\PdfUnlocker-windows.exe"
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
OutputBaseFilename=PdfUnlocker-{#MyAppVersion}-windows-setup
SetupIconFile={#RepoRoot}\assets\icon.ico
UninstallDisplayIcon={app}\PdfUnlocker.exe
UninstallDisplayName={#MyAppName}
Compression=lzma2/max
SolidCompression=yes
WizardStyle=modern
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible
MinVersion=10.0
VersionInfoVersion={#MyAppVersion}.0

[Languages]
Name: "english"; MessagesFile: "compiler:Default.isl"

[Tasks]
Name: "desktopicon"; Description: "Create a desktop shortcut"; GroupDescription: "Additional icons:"; Flags: unchecked

[Files]
Source: "{#SourceExe}"; DestDir: "{app}"; DestName: "PdfUnlocker.exe"; Flags: ignoreversion
Source: "{#RepoRoot}\LICENSE.md"; DestDir: "{app}"; Flags: ignoreversion
Source: "{#RepoRoot}\README.md"; DestDir: "{app}"; Flags: ignoreversion

[Icons]
Name: "{autoprograms}\PDF Unlocker"; Filename: "{app}\PdfUnlocker.exe"
Name: "{autodesktop}\PDF Unlocker"; Filename: "{app}\PdfUnlocker.exe"; Tasks: desktopicon

[Run]
Filename: "{app}\PdfUnlocker.exe"; Description: "Launch {#MyAppName}"; Flags: nowait postinstall skipifsilent
