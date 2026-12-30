#define Ver Trim(FileRead(FileOpen("VERSION")))
[Setup]
AppId=JasonSX1.StremioFilters
AppName=Stremio Filters
AppVersion={#Ver}
AppPublisher=JasonSX1
AppPublisherURL=https://github.com/JasonSX1/stremio-filters
DefaultDirName={localappdata}\Programs\StremioFilters
PrivilegesRequired=lowest
DisableDirPage=yes
DisableProgramGroupPage=yes
WizardStyle=modern
OutputDir=dist
OutputBaseFilename=StremioFilters-Setup
UninstallDisplayIcon={app}\StremioFilters.exe
Compression=lzma2
SolidCompression=yes
ArchitecturesAllowed=x64compatible
[Languages]
Name: "ptbr"; MessagesFile: "compiler:Languages\BrazilianPortuguese.isl"
[Files]
Source: "dist\StremioFilters\*"; DestDir: "{app}"; Flags: recursesubdirs ignoreversion
[Icons]
Name: "{userdesktop}\Stremio Filters"; Filename: "{app}\StremioFilters.exe"
Name: "{userprograms}\Stremio Filters"; Filename: "{app}\StremioFilters.exe"
[UninstallDelete]
Type: files; Name: "{app}\last-check"
Type: files; Name: "{app}\update-*.exe"
[Code]
function InitializeSetup(): Boolean;
begin
  if Pos('/UPDATE', Uppercase(GetCmdTail)) > 0 then Sleep(4000);
  Result := True;
end;

