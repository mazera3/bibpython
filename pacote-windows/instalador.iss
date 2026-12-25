
#define MyAppName "Biblioteca"
#define MyAppVersion "1.0.0"
#define MyAppExeName "Biblioteca.exe"

[Setup]
SetupIconFile=biblioteca.ico
AppId={{A1234567-B123-4567-8901-123456789ABC}
AppName={#MyAppName}
AppVersion={#MyAppVersion}
DefaultDirName={autopf}\{#MyAppName}
DefaultGroupName={#MyAppName}
OutputDir=Instalador
OutputBaseFilename=Biblioteca-Setup
Compression=lzma
SolidCompression=yes
WizardStyle=modern
Uninstallable=yes
UninstallDisplayIcon={app}\Biblioteca.exe

[Languages]
Name: "portuguese"; MessagesFile: "compiler:Languages\BrazilianPortuguese.isl"

[Tasks]
Name: "desktopicon"; Description: "Criar atalho na Área de Trabalho"; GroupDescription: "Atalhos:"

[Files]
Source: "Biblioteca_1.0.0_amd64.exe"; DestDir: "{app}"; Flags: ignoreversion

[Icons]
Name: "{autoprograms}\Biblioteca"; Filename: "{app}\Biblioteca.exe"; IconFilename: "{app}\Biblioteca.exe"
Name: "{autodesktop}\{#MyAppName}"; Filename: "{app}\{#MyAppExeName}"; Tasks: desktopicon

[Run]
Filename: "{app}\{#MyAppExeName}"; Description: "Executar {#MyAppName}"; Flags: postinstall nowait skipifsilent
