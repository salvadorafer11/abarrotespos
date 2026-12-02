; Instalador de AbarrotesPOS para Windows 10/11 de 64 bits (Inno Setup 6).
; No pide permisos de administrador: se instala para el usuario en %LOCALAPPDATA%\Programs.
; Se compila en GitHub Actions (.github/workflows/instalador.yml) con /DVersion=<versión>.
#ifndef Version
  #define Version "1.0.0"
#endif

[Setup]
AppId={{6B1E3F0A-7A44-4C1D-9E5B-ABA77E0C2026}
AppName=AbarrotesPOS
AppVersion={#Version}
AppVerName=AbarrotesPOS {#Version}
AppPublisher=Equipo AbarrotesPOS (TecNM campus Colima)
AppPublisherURL=https://github.com/salvadorafer11/abarrotespos
DefaultDirName={localappdata}\Programs\AbarrotesPOS
DefaultGroupName=AbarrotesPOS
DisableProgramGroupPage=yes
PrivilegesRequired=lowest
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible
MinVersion=10.0
OutputDir=..\salida
OutputBaseFilename=AbarrotesPOS-Instalador-{#Version}
SetupIconFile=icono.ico
UninstallDisplayIcon={app}\AbarrotesPOS.exe
Compression=lzma2/max
SolidCompression=yes
WizardStyle=modern
CloseApplications=yes

[Languages]
Name: "es"; MessagesFile: "compiler:Languages\Spanish.isl"

[Tasks]
Name: "escritorio"; Description: "Crear un acceso directo en el escritorio"; GroupDescription: "Accesos directos:"

[Files]
Source: "..\construccion\AbarrotesPOS\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs

[Icons]
Name: "{group}\AbarrotesPOS"; Filename: "{app}\AbarrotesPOS.exe"
Name: "{group}\Desinstalar AbarrotesPOS"; Filename: "{uninstallexe}"
Name: "{userdesktop}\AbarrotesPOS"; Filename: "{app}\AbarrotesPOS.exe"; Tasks: escritorio

[Run]
Filename: "{app}\AbarrotesPOS.exe"; Description: "Abrir AbarrotesPOS ahora"; Flags: nowait postinstall skipifsilent

[UninstallDelete]
Type: filesandordirs; Name: "{app}\app\data\bronce\pos_cliente"
Type: files; Name: "{app}\registro.txt"
