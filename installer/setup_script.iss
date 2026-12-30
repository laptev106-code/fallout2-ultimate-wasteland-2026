; ==============================================================================
;  Fallout 2: Ultimate Wasteland Edition (2026) - Release v1.1.3
;  Master Installer Script for Inno Setup 6.5+ (SHA-256 Hash parameter required)
;
;  Standalone distribution: two complete game profiles (Ultimate / Expanded
;  and Canon / Clean) plus the Pip-Boy 2000 Plus launcher. No Fallout 2,
;  Steam or GOG installation is required or touched.
;
;  Prepare:  py -3.13 -B tools\release_staging.py prepare
;  Build:  "C:\Users\<user>\AppData\Local\Programs\Inno Setup 6\ISCC.exe" setup_script.iss
;  Output: E:\Projects\Fallout2_Dist\Setup_Fallout2_Ultimate_2026.exe (+ .bin slice)
; ==============================================================================

#define MyAppName "Fallout 2: Ultimate Wasteland Edition"
#define MyAppShortName "Fallout 2 Ultimate 2026"
#ifndef MyAppVersion
  #define MyAppVersion "2026 - v1.1.3"
#endif
#ifndef AppVerNum
  #define AppVerNum "1.1.3.0"
#endif
#ifndef AppDescVer
  #define AppDescVer "v1.1.3"
#endif
#ifndef OutputDirOverride
  #define OutputDirOverride "E:\Projects\Fallout2_Dist"
#endif
#ifndef OutputBaseOverride
  #define OutputBaseOverride "Setup_Fallout2_Ultimate_2026"
#endif
#ifndef StageFilesInclude
  #define StageFilesInclude "release_stage\files.iss"
#endif
#ifndef InfoBeforeRuFile
  #define InfoBeforeRuFile "info_before_ru.txt"
#endif
#ifndef InfoAfterRuFile
  #define InfoAfterRuFile "info_after_ru.txt"
#endif
#ifndef InfoBeforeEnFile
  #define InfoBeforeEnFile "info_before_en.txt"
#endif
#ifndef InfoAfterEnFile
  #define InfoAfterEnFile "info_after_en.txt"
#endif
#define MyAppPublisher "Wasteland 2026 Community (genix106)"
#define MyAppExeName "Fallout2_NextGen_Launcher.exe"
#define MyAppURL "https://boosty.to/fallout2ultimate"
#define MyAppSupportURL "https://t.me/fallout2_ult_support_bot"

[Setup]
; --- identity (must stay stable: upgrades and uninstall rely on AppId) --------
AppId={{5E285641-7FEA-4C2E-8E5A-7C5BD58EA920}
AppName={#MyAppName}
AppVersion={#MyAppVersion}
AppVerName={#MyAppName} {#MyAppVersion}
AppPublisher={#MyAppPublisher}
AppPublisherURL={#MyAppURL}
AppSupportURL={#MyAppSupportURL}
AppUpdatesURL={#MyAppURL}
VersionInfoVersion={#AppVerNum}
VersionInfoCompany={#MyAppPublisher}
VersionInfoDescription={#MyAppName} Setup - {#AppDescVer}
VersionInfoCopyright=Free non-commercial fan project. Fallout 2 (c) Bethesda Softworks / Interplay.
VersionInfoProductName={#MyAppName}
VersionInfoProductVersion={#AppVerNum}

; --- install location and output ---------------------------------------------
DefaultDirName={code:GetDefaultInstallDir}
DefaultGroupName=Fallout 2 Ultimate Wasteland Edition
DisableProgramGroupPage=no
AllowNoIcons=yes
OutputDir={#OutputDirOverride}
OutputBaseFilename={#OutputBaseOverride}
SetupIconFile=app.ico
UninstallDisplayIcon={app}\{#MyAppExeName}
UninstallDisplayName={#MyAppName}

; --- compression (ultra LZMA2 solid, DVD-style disk spanning) ----------------
#ifndef CompressionOverride
  #define CompressionOverride "lzma2/ultra64"
#endif
Compression={#CompressionOverride}
SolidCompression=yes
InternalCompressLevel=ultra64
LZMAUseSeparateProcess=yes
DiskSpanning=yes
DiskSliceSize=max
SlicesPerDisk=1

; --- wizard look & feel -------------------------------------------------------
WizardStyle=modern
ShowComponentSizes=yes
WizardImageFile=wizard\wizard_image_*.bmp
WizardSmallImageFile=wizard\wizard_small_*.bmp
WizardImageBackColor=$141210
WizardImageStretch=yes
DisableWelcomePage=no
ShowLanguageDialog=auto

; --- privileges / architecture ------------------------------------------------
PrivilegesRequired=lowest
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible
MinVersion=10.0

[Languages]
Name: "russian"; MessagesFile: "compiler:Languages\Russian.isl"; InfoBeforeFile: "{#InfoBeforeRuFile}"; InfoAfterFile: "{#InfoAfterRuFile}"
Name: "english"; MessagesFile: "compiler:Default.isl"; InfoBeforeFile: "{#InfoBeforeEnFile}"; InfoAfterFile: "{#InfoAfterEnFile}"

[Types]
Name: "full"; Description: "{cm:TypeFull}"
Name: "gameplay"; Description: "{cm:TypeGameplay}"
Name: "hd"; Description: "{cm:TypeHD}"
Name: "custom"; Description: "{cm:TypeCustom}"; Flags: iscustom

[Components]
; The launcher is mandatory: it is the only supported way to start either game.
Name: "launcher"; Description: "{cm:CompLauncher}"; Types: full gameplay hd custom; Flags: fixed
; Main handcrafted edition
Name: "gameplay"; Description: "{cm:CompGameplay}"; Types: full gameplay custom
; Classic edition (additional, no EcCo / no reworked gameplay)
Name: "hd"; Description: "{cm:CompHD}"; Types: full hd custom

[Tasks]
Name: "desktopicon"; Description: "{cm:DesktopIcon}"; GroupDescription: "{cm:GroupDesc}"; Flags: checkedonce
Name: "startmenuicon"; Description: "{cm:StartMenuIcon}"; GroupDescription: "{cm:GroupDesc}"; Flags: checkedonce

[Dirs]
Name: "{app}\Fallout2_Gameplay\DATA\sound\sfx"; Components: gameplay
Name: "{app}\Fallout2_HD\DATA\sound\sfx"; Components: hd

[Files]
; Generated by tools/release_staging.py prepare. Every file has its own
; approved SHA-256, destination and component. No recursive profile imports.
#include StageFilesInclude

[Icons]
; Desktop shortcut for the master launcher (the only supported entry point)
Name: "{autodesktop}\{#MyAppShortName}"; Filename: "{app}\{#MyAppExeName}"; IconFilename: "{app}\{#MyAppExeName}"; Comment: "{cm:IconLauncherComment}"; Tasks: desktopicon

; Start menu
Name: "{group}\{#MyAppShortName}"; Filename: "{app}\{#MyAppExeName}"; Comment: "{cm:IconLauncherComment}"; Tasks: startmenuicon
Name: "{group}\{cm:IconChangelog}"; Filename: "{app}\CHANGELOG_2026.txt"; Tasks: startmenuicon
Name: "{group}\{cm:IconUninstall}"; Filename: "{uninstallexe}"; Tasks: startmenuicon

[Run]
Filename: "{app}\{#MyAppExeName}"; Description: "{cm:RunLauncher}"; Flags: nowait postinstall skipifsilent unchecked

[CustomMessages]
; ---------------------------------------------------------------------------
; RUSSIAN
; ---------------------------------------------------------------------------
russian.TypeFull=Полная установка — оба издания: Ultimate / Expanded (основная) + Canon / Clean (классика) [Рекомендуется]
russian.TypeGameplay=Только основная игра — Ultimate / Expanded (Fallout2_Gameplay)
russian.TypeHD=Только классика — Canon / Clean (Fallout2_HD, чистый RPU v28 без EcCo)
russian.TypeCustom=Выборочная установка

russian.CompLauncher=Мастер-лаунчер Pip-Boy 2000 Plus, документация и проверка целостности (SHA-256)
russian.CompGameplay=[ОСНОВНАЯ] Ultimate / Expanded — Fallout2_Gameplay: RPU v28 + EcCo + крафт + авторские квесты и моды
russian.CompHD=[КЛАССИКА] Canon / Clean — Fallout2_HD: чистый RPU v28 без EcCo и геймплейных надстроек

russian.HelpTitle=Что устанавливается (наведите или выберите строку):
russian.CmpHelpLauncher=Мастер-лаунчер Pip-Boy 2000 Plus — единая точка входа. Здесь выбираются профиль игры, язык текста и озвучки (RU / EN), разрешение и режим экрана, скорость игры, пресеты ReShade, опции и модули. Лаунчер также содержит проверку целостности Integrity Doctor (SHA-256), менеджер сохранений и отправку баг-репорта. Устанавливается всегда.
russian.CmpHelpGameplay=[ОСНОВНАЯ ВЕРСИЯ] Ultimate / Expanded (Fallout2_Gameplay). Поверх RPU v28 и sFall 5.1.5.1 переработаны перестрелки (баллистика AP/JHP, прицельные попадания и укрытия), экономика и крафт (44 рецепта), медицина со спасением напарников, стелс со свидетелями и охраной, ручная экипировка спутников и квестовые исправления. 205 говорящих голов, музыка 44.1 кГц, перевод 18+ и RU/EN озвучка. Рекомендуется.
russian.CmpHelpHD=[КЛАССИЧЕСКИЙ ВАРИАНТ] Canon / Clean (Fallout2_HD). Чистый RPU v28 и баланс 1998 года: без EcCo, крафта и авторских механик. Классика с критическими багфиксами, 205 головами, звуком 44.1 кГц, RU/EN переводом и озвучкой, а также выбором движка на главном экране лаунчера: Dustlight CE (динамическое освещение DX11, мягкие тени и тёмные ночи по умолчанию) или Classic sFall 5.1.5.1 (все QoL-скрипты). Дополнительный вариант, не основная версия.
russian.CmpHelpBoth=Выбраны ОБА издания — рекомендуется. Основное: Ultimate / Expanded (Fallout2_Gameplay) — RPU v28 + EcCo, крафт, авторские квесты и модули. Дополнительно: Canon / Clean (Fallout2_HD) — чистый RPU v28 с балансом 1998 года, без EcCo. Профиль переключается в лаунчере в один клик; у каждого свои настройки и сохранения.
russian.CmpHelpNone=Сейчас не выбрано ни одного игрового профиля. Установка невозможна: отметьте Ultimate / Expanded (основная версия) и/или Canon / Clean (классика).
russian.WebView2Missing=Для лаунчера требуется Microsoft Edge WebView2 Runtime. Установите его с https://developer.microsoft.com/microsoft-edge/webview2/ и повторите установку игры.

russian.DesktopIcon=Создать ярлык на &Рабочем столе
russian.StartMenuIcon=Создать ярлыки в меню &Пуск
russian.GroupDesc=Дополнительные ярлыки:
russian.IconChangelog=Журнал изменений (CHANGELOG_2026)
russian.IconUninstall=Удалить {#MyAppName}
russian.IconLauncherComment=Fallout 2: Ultimate Wasteland Edition 2026 — выбор профиля, языка и настроек
russian.RunLauncher=Запустить Pip-Boy 2000 Plus и начать играть
russian.PFSWarning=Вы устанавливаете игру в системную папку:%n%n%1%n%nWindows может ограничивать запись настроек, сохранений и логов в Program Files, а антивирус — мешать работе лаунчера. Рекомендуется отдельная папка (например, D:\Games\Fallout2_Ultimate или C:\Games\Fallout2_Ultimate).%n%nПродолжить установку в системную папку?%n(«Нет» — будет предложен рекомендуемый путь.)
russian.NoProfile=Не выбран ни один игровой профиль.%nУстановка остановлена: отметьте «Ultimate / Expanded» (основная версия) и/или «Canon / Clean» (классика).

; ---------------------------------------------------------------------------
; ENGLISH
; ---------------------------------------------------------------------------
english.TypeFull=Full installation — both editions: Ultimate / Expanded (main) + Canon / Clean (classic) [Recommended]
english.TypeGameplay=Main game only — Ultimate / Expanded (Fallout2_Gameplay)
english.TypeHD=Classic only — Canon / Clean (Fallout2_HD, pure RPU v28 without EcCo)
english.TypeCustom=Custom installation

english.CompLauncher=Pip-Boy 2000 Plus master launcher, documentation and integrity check (SHA-256)
english.CompGameplay=[MAIN] Ultimate / Expanded — Fallout2_Gameplay: RPU v28 + EcCo + crafting + author quests and mods
english.CompHD=[CLASSIC] Canon / Clean — Fallout2_HD: pure RPU v28 without EcCo or gameplay overhauls

english.HelpTitle=What gets installed (hover or select a row):
english.CmpHelpLauncher=Pip-Boy 2000 Plus master launcher — the single entry point. Choose the game profile, text and voice language (RU / EN), resolution and screen mode, game speed, ReShade presets, options and modules. It also includes the Integrity Doctor check (SHA-256 checksums), a save manager and bug-report submission. Always installed.
english.CmpHelpGameplay=[MAIN EDITION] Ultimate / Expanded (Fallout2_Gameplay). Built on RPU v28 and sFall 5.1.5.1 with reworked combat (AP/JHP ballistics, aimed shots, cover), economy and 44 crafting recipes, medicine with companion rescue, witness-based stealth and guards, manual companion gear, and quest fixes. 205 talking heads, 44.1 kHz soundtrack, uncensored dialogue and RU/EN voice-over. Recommended.
english.CmpHelpHD=[CLASSIC OPTION] Canon / Clean (Fallout2_HD). Pure RPU v28 and the 1998 balance: no EcCo, no crafting, no author mechanics. A cleaned-up classic with critical bug fixes, 205 heads, 44.1 kHz sound, RU/EN text and voice-over, plus a main-screen launcher switch between Dustlight CE (DX11 dynamic lighting, soft shadows and darker nights by default) and Classic sFall 5.1.5.1 (full QoL scripts). An additional variant, not the main edition.
english.CmpHelpBoth=BOTH editions are selected — recommended. Main: Ultimate / Expanded (Fallout2_Gameplay) — RPU v28 + EcCo, crafting, author quests and modules. Also: Canon / Clean (Fallout2_HD) — pure RPU v28 with the 1998 balance, no EcCo. Switch profiles in the launcher with one click; each keeps its own settings and saves.
english.CmpHelpNone=No game profile is selected. Installation cannot proceed: tick Ultimate / Expanded (main edition) and/or Canon / Clean (classic).
english.WebView2Missing=The launcher requires Microsoft Edge WebView2 Runtime. Install it from https://developer.microsoft.com/microsoft-edge/webview2/ and run Setup again.

english.DesktopIcon=Create a &Desktop shortcut
english.StartMenuIcon=Create &Start Menu shortcuts
english.GroupDesc=Additional shortcuts:
english.IconChangelog=Changelog (CHANGELOG_2026)
english.IconUninstall=Uninstall {#MyAppName}
english.IconLauncherComment=Fallout 2: Ultimate Wasteland Edition 2026 — profile, language and settings
english.RunLauncher=Launch the Pip-Boy 2000 Plus and start playing
english.PFSWarning=You are installing the game into a system folder:%n%n%1%n%nWindows may restrict writing settings, saves and logs into Program Files, and antivirus software may interfere with the launcher. A separate folder (e.g., D:\Games\Fallout2_Ultimate or C:\Games\Fallout2_Ultimate) is recommended.%n%nContinue installing into the system folder?%n("No" will suggest the recommended path.)
english.NoProfile=No game profile is selected.%nInstallation aborted: tick "Ultimate / Expanded" (main edition) and/or "Canon / Clean" (classic).

[Code]
var
  CompHelpPanel: TPanel;
  CompHelpTitle: TNewStaticText;
  CompHelpText: TNewStaticText;
  CompBaseListHeight: Integer;
  CompShrunkHeight: Integer;
  CompHelpHeight: Integer;
  CompHelpReady: Boolean;

function SelectedHelpText: String;
var
  HasGameplay, HasHD: Boolean;
begin
  HasGameplay := WizardIsComponentSelected('gameplay');
  HasHD := WizardIsComponentSelected('hd');
  if HasGameplay and HasHD then
    Result := ExpandConstant('{cm:CmpHelpBoth}')
  else if HasGameplay then
    Result := ExpandConstant('{cm:CmpHelpGameplay}')
  else if HasHD then
    Result := ExpandConstant('{cm:CmpHelpHD}')
  else
    Result := ExpandConstant('{cm:CmpHelpNone}');
end;

procedure ApplyComponentHelpLayout;
begin
  if CompHelpPanel = nil then
    Exit;
  { Inno resets the list to full height on every page show / wizard resize. }
  if (not CompHelpReady) or (WizardForm.ComponentsList.Height > CompShrunkHeight) then
    CompBaseListHeight := WizardForm.ComponentsList.Height;
  CompHelpReady := True;

  WizardForm.ComponentsList.Height := CompBaseListHeight - CompHelpHeight - ScaleY(8);
  if WizardForm.ComponentsList.Height < ScaleY(56) then
    WizardForm.ComponentsList.Height := ScaleY(56);
  CompShrunkHeight := WizardForm.ComponentsList.Height;

  with CompHelpPanel do
  begin
    Left := WizardForm.ComponentsList.Left;
    Width := WizardForm.ComponentsList.Width;
    Top := WizardForm.ComponentsList.Top + WizardForm.ComponentsList.Height + ScaleY(6);
    Height := CompHelpHeight;
  end;

  CompHelpTitle.Left := ScaleX(10);
  CompHelpTitle.Top := ScaleY(8);
  CompHelpTitle.Width := CompHelpPanel.Width - ScaleX(20);

  CompHelpText.Left := ScaleX(10);
  CompHelpText.Top := ScaleY(30);
  CompHelpText.Width := CompHelpPanel.Width - ScaleX(20);
  CompHelpText.Height := CompHelpHeight - ScaleY(40);
end;

procedure RefreshComponentHelp;
begin
  if CompHelpText <> nil then
    CompHelpText.Caption := SelectedHelpText;
end;

procedure ComponentsListClick(Sender: TObject);
var
  Idx: Integer;
  Cap: String;
begin
  if CompHelpText = nil then
    Exit;
  Idx := WizardForm.ComponentsList.ItemIndex;
  if Idx >= 0 then
  begin
    Cap := WizardForm.ComponentsList.ItemCaption[Idx];
    if Pos(ExpandConstant('{cm:CompGameplay}'), Cap) = 1 then
      CompHelpText.Caption := ExpandConstant('{cm:CmpHelpGameplay}')
    else if Pos(ExpandConstant('{cm:CompHD}'), Cap) = 1 then
      CompHelpText.Caption := ExpandConstant('{cm:CmpHelpHD}')
    else if Pos(ExpandConstant('{cm:CompLauncher}'), Cap) = 1 then
      CompHelpText.Caption := ExpandConstant('{cm:CmpHelpLauncher}')
    else
      CompHelpText.Caption := SelectedHelpText;
  end
  else
    CompHelpText.Caption := SelectedHelpText;
end;

procedure ComponentsListClickCheck(Sender: TObject);
begin
  RefreshComponentHelp;
end;

procedure WizardFormResized(Sender: TObject);
begin
  if (WizardForm <> nil) and (WizardForm.CurPageID = wpSelectComponents) then
  begin
    ApplyComponentHelpLayout;
    CompHelpPanel.Visible := True;
  end;
end;

procedure InitializeWizard;
begin
  CompHelpHeight := ScaleY(148);
  CompHelpReady := False;

  CompHelpPanel := TPanel.Create(WizardForm);
  with CompHelpPanel do
  begin
    Parent := WizardForm.SelectComponentsPage;
    BevelOuter := bvLowered;
    Color := clBtnFace;
    Visible := False;
  end;

  CompHelpTitle := TNewStaticText.Create(WizardForm);
  with CompHelpTitle do
  begin
    Parent := CompHelpPanel;
    Caption := ExpandConstant('{cm:HelpTitle}');
    Font.Style := [fsBold];
    AutoSize := False;
    Height := ScaleY(20);
  end;

  CompHelpText := TNewStaticText.Create(WizardForm);
  with CompHelpText do
  begin
    Parent := CompHelpPanel;
    AutoSize := False;
    WordWrap := True;
    Caption := '';
  end;

  WizardForm.ComponentsList.OnClick := @ComponentsListClick;
  WizardForm.ComponentsList.OnClickCheck := @ComponentsListClickCheck;
  WizardForm.OnResize := @WizardFormResized;
end;

procedure CurPageChanged(CurPageID: Integer);
begin
  if CurPageID = wpSelectComponents then
  begin
    ApplyComponentHelpLayout;
    RefreshComponentHelp;
    CompHelpPanel.Visible := True;
  end
  else if CompHelpPanel <> nil then
    CompHelpPanel.Visible := False;
end;

function IsSystemGamesFolder(const Dir: String): Boolean;
begin
  Result := Pos('program files', Lowercase(Dir)) > 0;
end;

function GetDefaultInstallDir(Param: String): String;
begin
  Result := ExpandConstant('{localappdata}\Games\Fallout2_Ultimate');
end;

function HasWebView2Runtime: Boolean;
var
  Ver: String;
begin
  Result := False;
  if RegQueryStringValue(HKLM32, 'SOFTWARE\Microsoft\EdgeUpdate\Clients\{F3017226-FE2A-4295-8BDF-00C3A9A7E4C5}', 'pv', Ver) and (Ver <> '') and (Ver <> '0.0.0.0') then
    Result := True
  else if RegQueryStringValue(HKLM64, 'SOFTWARE\WOW6432Node\Microsoft\EdgeUpdate\Clients\{F3017226-FE2A-4295-8BDF-00C3A9A7E4C5}', 'pv', Ver) and (Ver <> '') and (Ver <> '0.0.0.0') then
    Result := True
  else if RegQueryStringValue(HKCU, 'Software\Microsoft\EdgeUpdate\Clients\{F3017226-FE2A-4295-8BDF-00C3A9A7E4C5}', 'pv', Ver) and (Ver <> '') and (Ver <> '0.0.0.0') then
    Result := True;
end;

function InitializeSetup: Boolean;
begin
  Result := HasWebView2Runtime;
  if not Result then
  begin
    Log(ExpandConstant('{cm:WebView2Missing}'));
    SuppressibleMsgBox(ExpandConstant('{cm:WebView2Missing}'), mbError, MB_OK, IDOK);
  end;
end;

function PrepareToInstall(var NeedsRestart: Boolean): String;
begin
  Result := '';
  if (not WizardIsComponentSelected('gameplay')) and (not WizardIsComponentSelected('hd')) then
    Result := ExpandConstant('{cm:NoProfile}');
end;

function NextButtonClick(CurPageID: Integer): Boolean;
begin
  Result := True;

  if CurPageID = wpSelectDir then
  begin
    if IsSystemGamesFolder(WizardForm.DirEdit.Text) then
    begin
      if SuppressibleMsgBox(FmtMessage(ExpandConstant('{cm:PFSWarning}'), [WizardForm.DirEdit.Text]),
                mbConfirmation, MB_YESNO, IDNO) = IDNO then
      begin
        WizardForm.DirEdit.Text := GetDefaultInstallDir('');
        Result := False;
      end;
    end;
  end
  else if CurPageID = wpSelectComponents then
  begin
    if (not WizardIsComponentSelected('gameplay')) and (not WizardIsComponentSelected('hd')) then
    begin
      SuppressibleMsgBox(ExpandConstant('{cm:NoProfile}'), mbError, MB_OK, IDOK);
      Result := False;
    end;
  end;
end;
