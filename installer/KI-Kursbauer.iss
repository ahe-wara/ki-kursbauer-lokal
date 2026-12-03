; Inno-Setup-Skript für den lokalen KI-Kursbauer (Moodle 5.1 + Kursbauer + Tiles).
; Bauen: python installer/bauen.py installer   (vorher entpacken, vorinstallieren, starter)
; Installiert nur für das eigene Benutzerkonto – keine Administratorrechte nötig.

#ifndef AppVersion
  #define AppVersion "0.1.0"
#endif

[Setup]
AppId={{670BB24D-93DE-4D39-A3EE-8A1DE4F80E5A}
AppName=KI-Kursbauer Lokal
AppVersion={#AppVersion}
AppVerName=KI-Kursbauer Lokal {#AppVersion} (Moodle 5.1)
AppPublisher=Andreas Heid
AppCopyright=© 2026 Andreas Heid
; Nutzungsbedingungen müssen vor der Installation angenommen werden (UTF-8 mit BOM, von bauen.py erzeugt)
LicenseFile=_bau\app\LIZENZ.txt
DefaultDirName={localappdata}\Programs\KI-Kursbauer
DisableDirPage=yes
DisableProgramGroupPage=yes
DisableReadyPage=yes
PrivilegesRequired=lowest
OutputDir=_bau\ausgabe
OutputBaseFilename=KI-Kursbauer-Lokal-Setup-{#AppVersion}
Compression=lzma2/ultra64
SolidCompression=yes
LZMANumBlockThreads=4
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible
SetupIconFile=starter\kursbauer.ico
UninstallDisplayIcon={app}\KI-Kursbauer.exe
UninstallDisplayName=KI-Kursbauer Lokal
WizardStyle=modern
CloseApplications=force

[Languages]
Name: "de"; MessagesFile: "compiler:Languages\German.isl"

[Messages]
de.WelcomeLabel2=Dieses Programm richtet auf Ihrem Rechner ein eigenes Moodle mit direkter Claude-Anbindung ein: KI-Kursbauer Lokal.%n%nDanach kann Claude darin Kurse für Sie bauen. Das Moodle ist nur auf diesem Rechner erreichbar.%n%nSie brauchen keine Administratorrechte. Die Einrichtung dauert wenige Minuten.
de.FinishedLabel=KI-Kursbauer Lokal ist eingerichtet.%n%nSpäter finden Sie es über das Symbol „KI-Kursbauer Lokal“ auf dem Desktop oder im Startmenü. Ein Doppelklick startet Moodle und öffnet es angemeldet im Browser.

[Files]
Source: "_bau\app\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs
Source: "_bau\vorlage\*"; DestDir: "{app}\vorlage"; Flags: ignoreversion recursesubdirs createallsubdirs

[InstallDelete]
; Verknüpfungen aus Versionen vor der Umbenennung (hießen nur „KI-Kursbauer“)
Type: files; Name: "{autoprograms}\KI-Kursbauer.lnk"
Type: files; Name: "{autodesktop}\KI-Kursbauer.lnk"

[Icons]
Name: "{autoprograms}\KI-Kursbauer Lokal"; Filename: "{app}\KI-Kursbauer.exe"
Name: "{autodesktop}\KI-Kursbauer Lokal"; Filename: "{app}\KI-Kursbauer.exe"

[Run]
Filename: "{app}\KI-Kursbauer.exe"; Description: "KI-Kursbauer Lokal jetzt starten"; Flags: nowait postinstall skipifsilent

[UninstallRun]
Filename: "{sys}\taskkill.exe"; Parameters: "/F /T /IM KI-Kursbauer.exe"; Flags: runhidden; RunOnceId: "StarterBeenden"
; Eintrag in Claude entfernen, solange Python noch da ist (UninstallRun läuft vor dem Löschen der Dateien)
Filename: "{app}\python\python.exe"; Parameters: """{app}\setup\claude_austragen.py"" ""{app}"""; Flags: runhidden waituntilterminated; RunOnceId: "ClaudeAustragen"

[Code]
// Vor einer Neuinstallation einen laufenden Starter beenden (der Job beendet Datenbank und Webserver mit).
function PrepareToInstall(var NeedsRestart: Boolean): String;
var
  Code: Integer;
begin
  Exec(ExpandConstant('{sys}\taskkill.exe'), '/F /T /IM KI-Kursbauer.exe', '', SW_HIDE, ewWaitUntilTerminated, Code);
  Result := '';
end;
