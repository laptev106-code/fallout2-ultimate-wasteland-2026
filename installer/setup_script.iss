; ==============================================================================
; Fallout 2: Ultimate Wasteland Edition 2026 // Master Installer Script
; Inno Setup 6 Script (Ultra LZMA2 Solid Compression)
; ==============================================================================

#define MyAppName "Fallout 2: Ultimate Wasteland Edition"
#define MyAppVersion "2026 (Beta 1.0 - sFall 5.1.5.1 / RPU v28)"
#define MyAppPublisher "Wasteland 2026 Community (genix106)"
#define MyAppExeName "Fallout2_NextGen_Launcher.exe"

[Setup]
AppId={{5E285641-7FEA-4C2E-8E5A-7C5BD58EA920}
AppName={#MyAppName}
AppVersion={#MyAppVersion}
AppPublisher={#MyAppPublisher}
DefaultDirName=D:\Games\Fallout2_Ultimate
DefaultGroupName={#MyAppName}
AllowNoIcons=yes
OutputDir=E:\Fallout2_Dist
OutputBaseFilename=Setup_Fallout2_Ultimate_2026
SetupIconFile=app.ico
UninstallDisplayIcon={app}\{#MyAppExeName}
Compression=lzma2/ultra64
SolidCompression=yes
InternalCompressLevel=ultra64
LZMAUseSeparateProcess=yes
DiskSpanning=yes
DiskSliceSize=max
SlicesPerDisk=1
WizardStyle=modern
DisableWelcomePage=no
PrivilegesRequired=lowest
ArchitecturesInstallIn64BitMode=x64

[Languages]
Name: "russian"; MessagesFile: "compiler:Languages\Russian.isl"
Name: "english"; MessagesFile: "compiler:Default.isl"

[Types]
Name: "full"; Description: "Полная установка (Рекомендуется: оба профиля Gameplay + HD)"
Name: "gameplay"; Description: "Только Ultimate / Expanded (sFall 5.1.5.1 + RPU v28 + EcCo + авторские модули)"
Name: "hd"; Description: "Только Canon / Clean (sFall 5.1.5.1 + RPU v28 без EcCo и авторских модов)"
Name: "custom"; Description: "Выборочная установка"; Flags: iscustom

[Components]
Name: "launcher"; Description: "Мастер-лаунчер Pip-Boy 2000 Plus и конфигуратор графики/модов"; Types: full gameplay hd custom; Flags: fixed
Name: "gameplay"; Description: "Профиль 'Ultimate / Expanded' (Fallout2_Gameplay: RPU v28, EcCo, Talking Heads, Wasteland Voices, Dynamic Theft, Last Stand)"; Types: full gameplay custom
Name: "hd"; Description: "Профиль 'Canon / Clean' (Fallout2_HD: каноничный RPU v28, Talking Heads, звук 44.1 кГц без EcCo и авторских геймплейных модов)"; Types: full hd custom

[Tasks]
Name: "desktopicon"; Description: "Создать ярлык на &Рабочем столе"; GroupDescription: "Дополнительные ярлыки:"; Flags: checkedonce
Name: "startmenuicon"; Description: "Создать ярлыки в меню &Пуск"; GroupDescription: "Дополнительные ярлыки:"; Flags: checkedonce

[Files]
; Документация, манифест контрольных сумм SHA-256 и журнал изменений
Source: "E:\Fallout2_Ultimate\README.md"; DestDir: "{app}"; Flags: ignoreversion; Components: launcher
Source: "E:\Fallout2_Ultimate\CREDITS.md"; DestDir: "{app}"; Flags: ignoreversion; Components: launcher
Source: "E:\Fallout2_Ultimate\MASTER_CHANGELOG.md"; DestDir: "{app}"; Flags: ignoreversion; Components: launcher
Source: "E:\Fallout2_Ultimate\ENGINE_AUDIT_PROTOCOL.md"; DestDir: "{app}"; Flags: ignoreversion; Components: launcher
Source: "E:\Fallout2_Ultimate\FALLOUT_LORE_CANON.md"; DestDir: "{app}"; Flags: ignoreversion; Components: launcher
Source: "E:\Fallout2_Ultimate\PROJECT_MAP.md"; DestDir: "{app}"; Flags: ignoreversion; Components: launcher
Source: "E:\Fallout2_Ultimate\checksums.json"; DestDir: "{app}"; Flags: ignoreversion; Components: launcher
Source: "E:\FALLOUT Ult pjt\CHANGELOG_2026.txt"; DestDir: "{app}"; Flags: ignoreversion; Components: launcher
Source: "E:\Fallout2_Ultimate\Docs\*"; DestDir: "{app}\Docs"; Flags: ignoreversion recursesubdirs createallsubdirs; Excludes: "__pycache__\*,*.log,*.tmp,*.bak,AUDIT_*,INDEPENDENT_AUDIT_*,BALANCE_AUDIT_*,GRAPHICS_ENGINE_AUDIT_*,FALLOUT_AUDIT_*,PROMPT_*,preflight_*,RELEASE_PUBLICATION_KIT.md,PROMO_AND_POSTS_PACK.md,CANDIDATE_MODS_REGISTER.md,FOXX_PORTING_AND_EXPANSION_MATRIX.md,TALKING_HEAD_PIPELINE.md"; Components: launcher

; Пресеты баланса EcCo / Rework 2026
Source: "E:\Fallout2_Ultimate\balance_presets\*"; DestDir: "{app}\balance_presets"; Flags: ignoreversion recursesubdirs createallsubdirs; Excludes: "*.bak,*.tmp,*.log"; Components: gameplay

; 1. Главный Next-Gen Лаунчер, ReShade-пресеты и интерфейс
Source: "E:\Fallout2_Ultimate\Fallout2_NextGen_Launcher.exe"; DestDir: "{app}"; Flags: ignoreversion; Components: launcher
Source: "E:\Fallout2_Ultimate\launcher_nextgen\*"; DestDir: "{app}\launcher_nextgen"; Flags: ignoreversion recursesubdirs createallsubdirs; Excludes: "__pycache__\*,*.log,*.tmp,*.bak,*.pyc,launcher_config.json,build\*,dist\*,*.spec,main.py,generate_posters.py,generate_new_posters.py,update_mods_db.py"; Components: launcher

; 2. Профиль Ultimate / Expanded (sFall 5.1.5.1 + RPU v28 + EcCo + авторские модули)
Source: "E:\Fallout2_Ultimate\Fallout2_Gameplay\*"; DestDir: "{app}\Fallout2_Gameplay"; Flags: ignoreversion recursesubdirs createallsubdirs; Excludes: "*.log,*.tmp,*.bak,*.bak448,*.dmp,sfall-log.txt,debug.log,f2_res.log,ReShade.log,DATA\SAVEGAME\SLOT*,DATA\SAVEGAME\slotdat.ini,save_backups\*,Backups\*,_old_files\*,bugs_inbox\*,rpu-install.*,tools\bug_reporter_bot\config.json,__pycache__\*"; Components: gameplay

; 3. Профиль Canon / Clean (RPU v28 без EcCo + опция dustlight.exe)
Source: "E:\Fallout2_Ultimate\Fallout2_HD\*"; DestDir: "{app}\Fallout2_HD"; Flags: ignoreversion recursesubdirs createallsubdirs; Excludes: "*.log,*.tmp,*.bak,*.bak448,*.dmp,sfall-log.txt,debug.log,f2_res.log,ReShade.log,DATA\SAVEGAME\SLOT*,DATA\SAVEGAME\slotdat.ini,save_backups\*,Backups\*,_old_files\*,bugs_inbox\*,rpu-install.*,tools\bug_reporter_bot\config.json,__pycache__\*"; Components: hd

[Icons]
; Ярлык на Рабочем столе для запуска главного лаунчера
Name: "{autodesktop}\Fallout 2 Ultimate 2026"; Filename: "{app}\{#MyAppExeName}"; IconFilename: "{app}\{#MyAppExeName}"; Tasks: desktopicon

; Ярлыки в меню Пуск
Name: "{group}\{#MyAppName} (Мастер-Лаунчер)"; Filename: "{app}\{#MyAppExeName}"; Tasks: startmenuicon
Name: "{group}\Журнал изменений (CHANGELOG_2026)"; Filename: "{app}\CHANGELOG_2026.txt"; Tasks: startmenuicon
Name: "{group}\Запуск Ultimate Expanded (sFall)"; Filename: "{app}\Fallout2_Gameplay\fallout2.exe"; WorkingDir: "{app}\Fallout2_Gameplay"; Components: gameplay; Tasks: startmenuicon
Name: "{group}\Запуск Canon Clean (RPU)"; Filename: "{app}\Fallout2_HD\fallout2.exe"; WorkingDir: "{app}\Fallout2_HD"; Components: hd; Tasks: startmenuicon
Name: "{group}\Удалить {#MyAppName}"; Filename: "{uninstallexe}"; Tasks: startmenuicon

[Run]
Filename: "{app}\{#MyAppExeName}"; Description: "Запустить лаунчер Fallout 2 Ultimate 2026"; Flags: nowait postinstall skipifsilent
