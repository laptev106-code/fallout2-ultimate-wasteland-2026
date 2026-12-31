/**
 * Fallout 2 Ultimate Wasteland Edition 2026 // Pip-Boy 2000 Plus
 * Application Core Logic: Navigation, Mod Catalog, Settings, Saves, and Feedback/Bug-Reports.
 */

// Match the 1920-wide catalog on a maximized QHD desktop.
// Use the WebView client area, independent of the game's render resolution.
function fitQhdLauncher() {
  const { innerWidth: w, innerHeight: h, screen, devicePixelRatio: dpr } = window;
  const qhd = Math.abs(screen.width * dpr - 2560) < 12 &&
              Math.abs(screen.height * dpr - 1440) < 12;
  const expanded = w >= screen.availWidth * 0.96 && h >= screen.availHeight * 0.90;
  const style = document.body.style;
  if (!qhd || !expanded) {
    for (const key of ['zoom', '--uwe-width', '--uwe-height']) style.removeProperty(key);
    return;
  }
  const scale = w / 1920;
  style.setProperty('--uwe-width', '1920px');
  style.setProperty('--uwe-height', (h / scale) + 'px');
  style.setProperty('zoom', String(scale));
}
fitQhdLauncher();
window.addEventListener('resize', fitQhdLauncher);
window.addEventListener('focus', fitQhdLauncher);

class LauncherApp {
  constructor() {
    this.currentView = 'launch';
    this.currentFilter = 'ALL';
    this.activeProfile = 'gameplay';
    this.savesProfile = 'gameplay';
    this.config = {
      resolution: '2560x1440',
      mode: 'borderless',
      scale: '2x',
      filtering: 'point',
      musicVol: 80,
      sfxVol: 80,
      gameLanguage: 'russian',
      voiceLanguage: 'match',
      hdEngine: 'dustlight',
      gameplayBalance: 'uwe',
      crtMode: 'new',
      pipboyMotion: 'on'
    };
    this._balanceBusy = false;
    this._pendingBalanceMode = null;
    this._balanceStatusMsg = '';
    this._balanceStatusKind = '';
    
    this.initElements();
    this.bindEvents();
    this.renderCatalog();
    this.loadInitialConfig();
    this.loadSavesInfo();

    // Play authentic CRT terminal boot sound and start hum


    window.addEventListener('pywebviewready', () => {
      this.loadInitialConfig();
      this.runSmartHealthCheck(false);
      this.checkForUpdatesOnStartup();
    });
    setTimeout(() => this.loadInitialConfig(), 150);
    setTimeout(() => {
      this.loadInitialConfig();
      this.runSmartHealthCheck(false);
    }, 500);
    setTimeout(() => {
      this.loadInitialConfig();
      this.runSmartHealthCheck(false);
    }, 1200);
  }

  initElements() {
    // Navigation items
    this.navItems = document.querySelectorAll('.nav-item');
    this.views = document.querySelectorAll('.view-page');
    this.crtToggleBtn = document.getElementById('btn-toggle-crt');
    this.audioToggleBtn = document.getElementById('btn-toggle-sound');
    this.humToggleBtn = document.getElementById('btn-toggle-hum');
    this.langToggleBtn = document.getElementById('btn-toggle-lang');
    this.modalOverlay = document.getElementById('modal-overlay');

    this.applyLanguageUI();
  }

  getActiveModsCount() {
    const db = (typeof MODS_DATABASE !== 'undefined' && Array.isArray(MODS_DATABASE)) ? MODS_DATABASE : [];
    return db.filter(m => m.statusType !== 'planned' && m.statusType !== 'experiment').length;
  }

  isEnglishUI() {
    return String(this.config.gameLanguage || 'russian').toLowerCase() === 'english';
  }

  applyLanguageUI() {
    const db = (typeof MODS_DATABASE !== 'undefined' && Array.isArray(MODS_DATABASE)) ? MODS_DATABASE : [];
    const total = db.length;
    const active = this.getActiveModsCount();
    const lang = this.isEnglishUI() ? 'english' : 'russian';
    if (typeof window.applyLauncherLanguage === 'function') {
      window.applyLauncherLanguage(lang, total, active);
    }
    const selLang = document.getElementById('select-game-language');
    if (selLang) selLang.value = lang;
    this.updateVoiceLanguageUI?.();
    this.applyInstalledProfilesUI?.();
    const native = Array.from(document.querySelectorAll('#select-res option')).find(o => o.value === this.config.nativeResolution);
    if (native) native.textContent = native.value + (this.isEnglishUI() ? ' (native)' : ' (родное разрешение)');
    this.updateCatalogViewToggle?.();
    this.updateHdEngineUI?.();
    this.updateGameplayBalanceUI?.();
    this.renderBuildVersionScreen?.(this._lastUpdateState, this._currentAppVersion);
    this.renderConfigDetails();
    this.switchPipBoyChannel(this.currentView);
  }

  getHdEngine() {
    return String(this.config.hdEngine || 'dustlight').toLowerCase() === 'sfall' ? 'sfall' : 'dustlight';
  }

  updateHdEngineUI() {
    const engine = this.getHdEngine();
    this.config.hdEngine = engine;
    const isEn = this.isEnglishUI();

    const lbl = document.getElementById('hd-engine-label');
    if (lbl) lbl.textContent = isEn ? 'Launch engine:' : 'Движок запуска:';

    const btnDust = document.getElementById('hd-engine-opt-dustlight');
    const btnSfall = document.getElementById('hd-engine-opt-sfall');
    if (btnDust) {
      const active = engine === 'dustlight';
      btnDust.classList.toggle('active', active);
      btnDust.setAttribute('aria-checked', String(active));
      const tag = btnDust.querySelector('.hd-engine-tag');
      if (tag) tag.textContent = isEn ? 'Lighting & shadows (DX11)' : 'Свет и тени (DX11)';
    }
    if (btnSfall) {
      const active = engine === 'sfall';
      btnSfall.classList.toggle('active', active);
      btnSfall.setAttribute('aria-checked', String(active));
      const tag = btnSfall.querySelector('.hd-engine-tag');
      if (tag) tag.textContent = isEn ? '5.1.5.1 · Full QoL' : '5.1.5.1 · Все QoL';
    }

    const note = document.getElementById('hd-engine-note');
    if (note) {
      if (engine === 'dustlight') {
        note.textContent = isEn
          ? 'Dynamic lighting, soft shadows, glowing fires/screens and darker nights (Ctrl+F7), plus 2x/3x/4x pack support in hd/ (Ctrl+F8). CE trade-off: skips sFall scripts (.int) like Shift highlight, auto-reload, and auto-doors.'
          : 'Динамическое освещение, мягкие тени, светящийся огонь/экраны и тёмные ночи (Ctrl+F7), плюс поддержка HD-пака 2x/3x/4x в папке hd/ (Ctrl+F8). Ограничение CE: не работают sFall-модули (.int) — подсветка по Shift, автоперезарядка и автодвери.';
      } else {
        note.textContent = isEn
          ? 'Classic DX9 engine with full QoL scripts: Shift item highlight, auto-reload, auto-doors, inventory filters, and full sFall Nagor/Smoke rescue branches. No Dustlight dynamic lighting or shadows.'
          : 'Классический DX9-движок со всеми QoL-скриптами: подсветка по Shift, автоперезарядка, автодвери, фильтры инвентаря и sFall-ветки Нагора/Дымка. Без динамического освещения и теней Dustlight.';
      }
    }

    if (!this.isLaunching && this.isProfileInstalled('hd')) {
      const launchSpan = document.querySelector('#btn-launch-hd span');
      if (launchSpan) {
        if (engine === 'dustlight') {
          launchSpan.textContent = isEn ? '▶ LAUNCH CANON · DUSTLIGHT' : '▶ ЗАПУСК CANON · DUSTLIGHT';
        } else {
          launchSpan.textContent = isEn ? '▶ LAUNCH CANON · SFALL' : '▶ ЗАПУСК CANON · SFALL';
        }
      }
    }
  }

  getGameplayBalanceState() {
    const raw = this.config.gameplayBalanceState;
    if (raw && typeof raw === 'object') return raw;
    if (!this.isProfileInstalled('gameplay')) {
      return { available: false, mode: 'hd_canon', effectiveMode: 'hd_canon', persistedMode: 'hd_canon', reason: 'hd_only' };
    }
    const mode = String(this.config.gameplayBalance || 'uwe').toLowerCase() === 'classic_ecco' ? 'classic_ecco' : 'uwe';
    return { available: true, mode, effectiveMode: mode, persistedMode: mode, reason: '' };
  }

  updateGameplayBalanceUI() {
    const box = document.getElementById('gameplay-balance-box');
    if (!box) return;
    const isEn = this.isEnglishUI();
    const dict = (window.GAMEPLAY_BALANCE_I18N && window.GAMEPLAY_BALANCE_I18N[isEn ? 'en' : 'ru']) || {};
    const state = this.getGameplayBalanceState();
    const hasGp = this.isProfileInstalled('gameplay') && state.reason !== 'hd_only';
    const curMode = state.mode === 'classic_ecco' ? 'classic_ecco' : (state.mode === 'uwe' ? 'uwe' : 'custom');
    const available = hasGp && Boolean(state.available) && !this._balanceBusy && !this.isLaunching;

    const lbl = document.getElementById('gameplay-balance-label');
    if (lbl && dict.label) lbl.textContent = dict.label;

    const btnUwe = document.getElementById('gameplay-balance-opt-uwe');
    const btnClassic = document.getElementById('gameplay-balance-opt-classic');
    if (btnUwe) {
      const active = hasGp && curMode === 'uwe';
      btnUwe.classList.toggle('active', active);
      btnUwe.setAttribute('aria-checked', String(active));
      btnUwe.disabled = !available;
      const t = btnUwe.querySelector('.gp-balance-title');
      const tag = btnUwe.querySelector('.gp-balance-tag');
      if (t && dict.uweTitle) t.textContent = dict.uweTitle;
      if (tag && dict.uweTag) tag.textContent = dict.uweTag;
    }
    if (btnClassic) {
      const active = hasGp && curMode === 'classic_ecco';
      btnClassic.classList.toggle('active', active);
      btnClassic.setAttribute('aria-checked', String(active));
      btnClassic.disabled = !available;
      const t = btnClassic.querySelector('.gp-balance-title');
      const tag = btnClassic.querySelector('.gp-balance-tag');
      if (t && dict.classicTitle) t.textContent = dict.classicTitle;
      if (tag && dict.classicTag) tag.textContent = dict.classicTag;
    }

    const note = document.getElementById('gameplay-balance-note');
    if (note) {
      if (!hasGp) {
        note.textContent = dict.noteHdOnly || 'Классический RPU (без EcCo)';
      } else if (curMode === 'classic_ecco') {
        note.textContent = dict.noteClassic || '';
      } else if (curMode === 'uwe') {
        note.textContent = dict.noteUwe || '';
      } else {
        note.textContent = state.reason || dict.noteCustomDefault || '';
      }
    }

    const confirmBox = document.getElementById('gameplay-balance-confirm');
    const confirmText = document.getElementById('gameplay-balance-confirm-text');
    const btnYes = document.getElementById('gameplay-balance-confirm-yes');
    const btnNo = document.getElementById('gameplay-balance-confirm-no');
    if (confirmText && dict.warning) confirmText.textContent = dict.warning;
    if (btnYes && dict.btnConfirm) {
      btnYes.textContent = dict.btnConfirm;
      btnYes.disabled = !available;
    }
    if (btnNo && dict.btnCancel) {
      btnNo.textContent = dict.btnCancel;
      btnNo.disabled = Boolean(this._balanceBusy);
    }
    if (confirmBox) {
      confirmBox.hidden = !(hasGp && this._pendingBalanceMode && state.available);
    }

    const statusEl = document.getElementById('gameplay-balance-status');
    if (statusEl) {
      const msg = this._balanceStatusMsg || (!hasGp ? '' : (!state.available && state.reason ? state.reason : ''));
      if (msg) {
        statusEl.hidden = false;
        statusEl.textContent = msg;
        statusEl.classList.toggle('is-ok', this._balanceStatusKind === 'ok');
        statusEl.classList.toggle('is-error', this._balanceStatusKind === 'error' || (!this._balanceStatusMsg && !state.available));
      } else {
        statusEl.hidden = true;
        statusEl.textContent = '';
        statusEl.classList.remove('is-ok', 'is-error');
      }
    }
  }

  requestGameplayBalance(nextMode) {
    const target = String(nextMode || '').toLowerCase() === 'classic_ecco' ? 'classic_ecco' : 'uwe';
    const state = this.getGameplayBalanceState();
    if (!this.isProfileInstalled('gameplay') || !state.available || this._balanceBusy || this.isLaunching) return;
    if (state.mode === target && state.effectiveMode === target) {
      this._pendingBalanceMode = null;
      this.updateGameplayBalanceUI();
      return;
    }
    this._pendingBalanceMode = target;
    this._balanceStatusMsg = '';
    this._balanceStatusKind = '';
    this.updateGameplayBalanceUI();
    document.getElementById('gameplay-balance-confirm-yes')?.focus();
  }

  cancelGameplayBalance() {
    if (this._balanceBusy) return;
    this._pendingBalanceMode = null;
    this.updateGameplayBalanceUI();
  }

  async confirmGameplayBalance() {
    const target = this._pendingBalanceMode;
    if (!target || this._balanceBusy) return;
    const isEn = this.isEnglishUI();
    const dict = (window.GAMEPLAY_BALANCE_I18N && window.GAMEPLAY_BALANCE_I18N[isEn ? 'en' : 'ru']) || {};
    this._balanceBusy = true;
    this._balanceStatusMsg = dict.busy || 'Переключение режима...';
    this._balanceStatusKind = '';
    this.updateGameplayBalanceUI();
    try {
      if (!(window.pywebview && window.pywebview.api && typeof window.pywebview.api.set_gameplay_balance === 'function')) {
        throw new Error('WebView2');
      }
      const res = await window.pywebview.api.set_gameplay_balance(target);
      if (res?.state && typeof res.state === 'object') {
        this.config.gameplayBalanceState = res.state;
      }
      if (res?.status === 'success') {
        const applied = res.effectiveMode === 'classic_ecco' ? 'classic_ecco' : 'uwe';
        this.config.gameplayBalance = applied;
        this.config.gameplayBalanceState = {
          available: Boolean(res.available ?? true),
          mode: res.mode || applied,
          persistedMode: res.persistedMode || applied,
          effectiveMode: applied,
          iniMode: res.iniMode || applied,
          voice: res.voice || 'unknown',
          reason: res.reason || ''
        };
        this._pendingBalanceMode = null;
        this._balanceStatusMsg = applied === 'classic_ecco' ? (dict.okClassic || res.message) : (dict.okUwe || res.message);
        this._balanceStatusKind = 'ok';
        if (window.pipAudio) window.pipAudio.playSwitchSnap();
      } else {
        this._pendingBalanceMode = null;
        this._balanceStatusMsg = res?.message || dict.errGeneric || 'Не удалось переключить режим.';
        this._balanceStatusKind = 'error';
      }
    } catch (err) {
      this._pendingBalanceMode = null;
      this._balanceStatusMsg = (err && err.message) ? String(err.message) : (dict.errGeneric || 'Не удалось переключить режим.');
      this._balanceStatusKind = 'error';
    } finally {
      this._balanceBusy = false;
      this.updateGameplayBalanceUI();
    }
  }

  isProfileInstalled(profile) {
    const map = this.config.installedProfiles;
    if (!map || typeof map !== 'object') return true;
    return map[profile] !== false;
  }

  updateVoiceLanguageUI() {
    const sel = document.getElementById('select-voice-language');
    const note = document.getElementById('voice-availability-note');
    if (!sel) return;
    const en = this.isEnglishUI();
    const avail = this.config.voiceAvailability;
    const rawVal = String(this.config.voiceLanguage || 'match').toLowerCase();
    const normalized = ['match', 'russian', 'english'].includes(rawVal) ? rawVal : 'match';
    this.config.voiceLanguage = normalized;

    const ruOpt = sel.querySelector('option[value="russian"]');
    const enOpt = sel.querySelector('option[value="english"]');
    const hasRu = !avail || avail.russian !== false;
    const hasEn = !avail || avail.english !== false;
    if (ruOpt) ruOpt.disabled = !hasRu;
    if (enOpt) enOpt.disabled = !hasEn;
    sel.value = normalized;

    if (note) {
      const missing = [];
      if (!hasRu) missing.push(en ? 'Russian (upu_russian_sound.dat missing)' : 'Русская (нет upu_russian_sound.dat)');
      if (!hasEn) missing.push(en ? 'English (en_Voice.dat missing)' : 'English (нет en_Voice.dat)');
      if (missing.length) {
        note.style.display = 'block';
        note.textContent = (en ? 'Unavailable track: ' : 'Недоступная дорожка: ') + missing.join(', ');
      } else {
        note.style.display = 'none';
        note.textContent = '';
      }
    }
  }

  applyInstalledProfilesUI() {
    const map = this.config.installedProfiles;
    if (!map || typeof map !== 'object') return;
    const en = this.isEnglishUI();
    const hasGp = map.gameplay !== false;
    const hasHd = map.hd !== false;

    const btnGp = document.getElementById('btn-launch-gameplay');
    const btnHd = document.getElementById('btn-launch-hd');
    const msgAbsent = en ? 'Profile not installed' : 'Профиль не установлен';

    if (btnGp) {
      btnGp.disabled = !hasGp || Boolean(this.isLaunching);
      btnGp.title = hasGp ? '' : msgAbsent;
      if (!hasGp && !this.isLaunching) {
        const sp = btnGp.querySelector('span');
        if (sp) sp.textContent = msgAbsent.toUpperCase();
      }
    }
    if (btnHd) {
      btnHd.disabled = !hasHd || Boolean(this.isLaunching);
      btnHd.title = hasHd ? '' : msgAbsent;
      if (!hasHd && !this.isLaunching) {
        const sp = btnHd.querySelector('span');
        if (sp) sp.textContent = msgAbsent.toUpperCase();
      }
    }
    ['hd-engine-opt-dustlight', 'hd-engine-opt-sfall'].forEach(id => {
      const b = document.getElementById(id);
      if (b) {
        b.disabled = !hasHd;
        b.title = hasHd ? '' : msgAbsent;
      }
    });
    this.updateGameplayBalanceUI?.();

    const savesGp = document.getElementById('btn-saves-profile-gameplay');
    const savesHd = document.getElementById('btn-saves-profile-hd');
    if (savesGp) {
      savesGp.disabled = !hasGp;
      savesGp.title = hasGp ? '' : msgAbsent;
    }
    if (savesHd) {
      savesHd.disabled = !hasHd;
      savesHd.title = hasHd ? '' : msgAbsent;
    }
    if (this.savesProfile === 'gameplay' && !hasGp && hasHd) {
      this.savesProfile = 'hd';
    } else if (this.savesProfile === 'hd' && !hasHd && hasGp) {
      this.savesProfile = 'gameplay';
    }
    savesGp?.classList.toggle('active', this.savesProfile === 'gameplay');
    savesHd?.classList.toggle('active', this.savesProfile === 'hd');

    const disableSaveActions = (!hasGp && !hasHd) || (this.savesProfile === 'gameplay' && !hasGp) || (this.savesProfile === 'hd' && !hasHd);
    ['btn-backup-saves', 'btn-open-saves-dir', 'btn-restore-save'].forEach(id => {
      const b = document.getElementById(id);
      if (b) {
        b.disabled = disableSaveActions;
        b.title = disableSaveActions ? msgAbsent : '';
      }
    });

    const reportSel = document.getElementById('report-profile');
    if (reportSel) {
      Array.from(reportSel.options).forEach(opt => {
        const isCanon = String(opt.value || '').toLowerCase().includes('canon') || String(opt.value || '').toLowerCase().includes('clean');
        opt.disabled = isCanon ? !hasHd : !hasGp;
      });
      if (reportSel.selectedOptions[0]?.disabled) {
        const firstOk = Array.from(reportSel.options).find(o => !o.disabled);
        if (firstOk) reportSel.value = firstOk.value;
      }
    }
  }

  savePanel() {
    if (!this._configLoaded || !window.pipAudio) return;
    const mode = localStorage.getItem('nextgen_crt_mode') || this.config.crtMode || 'new';
    const motion = localStorage.getItem('nextgen_pipboy_motion') || this.config.pipboyMotion || 'on';
    const {enabled, humEnabled} = window.pipAudio;
    Object.assign(this.config, {crtMode: mode, pipboyMotion: motion, soundEnabled: enabled, humEnabled});
    window.pywebview.api.save_panel(mode, enabled, humEnabled, motion).catch(console.error);
  }

  bindEvents() {
    document.getElementById('catalog-search').addEventListener('input', () => this.renderCatalog());
    document.addEventListener('keydown', e => {
      if (!this.modalOverlay?.classList.contains('active')) return;
      if (e.key === 'Escape') {
        e.preventDefault();
        this.closeModal();
      } else if (e.key === 'Tab') {
        const controls = Array.from(this.modalOverlay.querySelectorAll('button:not([disabled]), [tabindex="0"]'));
        if (!controls.length) return;
        const first = controls[0], last = controls[controls.length - 1];
        const focused = document.activeElement;
        if (!this.modalOverlay.contains(focused) || (e.shiftKey && focused === first) || (!e.shiftKey && focused === last)) {
          e.preventDefault();
          (e.shiftKey ? last : first).focus();
        }
      }
    });
    // Explicit CRT & Pip-Boy motion preference (persisted in launcher_config.json, ON by default).
    const motionBtn = document.getElementById('btn-tuner-motion');
    const applyMotionMode = (on) => {
      const enabled = on !== false;
      document.body.classList.toggle('crt-motion-explicit', enabled);
      document.body.classList.toggle('crt-motion-off', !enabled);
      localStorage.setItem('nextgen_pipboy_motion', enabled ? 'on' : 'off');
      if (motionBtn) {
        motionBtn.setAttribute('aria-pressed', String(enabled));
        motionBtn.textContent = enabled ? 'MOTION: ON' : 'MOTION: OFF';
        motionBtn.title = enabled ? 'Анимации ЭЛТ и помехи включены' : 'ЭЛТ-анимации и помехи выключены';
      }
    };
    this.applyMotionMode = applyMotionMode;
    applyMotionMode((localStorage.getItem('nextgen_pipboy_motion') || 'on') !== 'off');
    if (motionBtn) {
      motionBtn.addEventListener('click', () => {
        const nextOn = document.body.classList.contains('crt-motion-off');
        applyMotionMode(nextOn);
        this.savePanel();
        if (window.pipAudio) window.pipAudio.playSwitchSnap();
      });
    }
    // Tab switching
    this.navItems.forEach(item => {
      item.addEventListener('click', () => {
        const targetView = item.dataset.view;
        this.switchView(targetView);
        if (window.pipAudio) window.pipAudio.playTabSwitch();
      });
    });

    // CRT Mode Toggle: NEW (натуральный) -> CLASSIC (старый) -> OFF
    if (this.crtToggleBtn) {
      const applyCrtMode = (mode) => {
        const crt = document.getElementById('crt-overlay');
        document.body.classList.remove('crt-mode-new', 'crt-mode-classic', 'crt-mode-off');
        if (mode === 'off') {
          if (crt) crt.style.display = 'none';
          document.body.classList.add('crt-mode-off');
          this.crtToggleBtn.textContent = 'CRT: OFF';
        } else if (mode === 'classic') {
          if (crt) crt.style.display = 'block';
          document.body.classList.add('crt-mode-classic');
          this.crtToggleBtn.textContent = 'CRT: CLASSIC';
        } else {
          if (crt) crt.style.display = 'block';
          document.body.classList.add('crt-mode-new');
          this.crtToggleBtn.textContent = 'CRT: NEW';
        }
        localStorage.setItem('nextgen_crt_mode', mode);
      };

      this.applyCrtMode = applyCrtMode;
      const savedCrt = localStorage.getItem('nextgen_crt_mode') || 'new';
      applyCrtMode(savedCrt);

      this.crtToggleBtn.addEventListener('click', () => {
        const cur = localStorage.getItem('nextgen_crt_mode') || 'new';
        const next = cur === 'new' ? 'classic' : (cur === 'classic' ? 'off' : 'new');
        applyCrtMode(next);
          this.savePanel();
        if (window.pipAudio) window.pipAudio.playSwitchSnap();
      });
    }

    // Audio Toggle
    if (this.audioToggleBtn) {
      if (window.pipAudio) {
        this.audioToggleBtn.textContent = window.pipAudio.enabled ? 'SOUND: ON' : 'SOUND: OFF';
      }
      this.audioToggleBtn.addEventListener('click', () => {
        if (window.pipAudio) {
          const enabled = window.pipAudio.toggleSound();
          this.savePanel();
          this.audioToggleBtn.textContent = enabled ? 'SOUND: ON' : 'SOUND: OFF';

        }
      });
    }

    // Lamp Hum Toggle (Independent ambient CRT hum switch)
    if (this.humToggleBtn) {
      if (window.pipAudio) {
        this.humToggleBtn.textContent = window.pipAudio.humEnabled ? 'HUM: ON' : 'HUM: OFF';
      }
      this.humToggleBtn.addEventListener('click', () => {
        if (window.pipAudio) {
          const humOn = window.pipAudio.toggleHum();
          this.savePanel();
          this.humToggleBtn.textContent = humOn ? 'HUM: ON' : 'HUM: OFF';
          if (window.pipAudio.enabled) window.pipAudio.playSwitchSnap();
        }
      });
    }

    // Language Toggle (Header Button & Settings Select)
    const setLangAndSave = (nextLang) => {
      this.config.gameLanguage = (String(nextLang).toLowerCase() === 'english') ? 'english' : 'russian';
      this.applyLanguageUI();
      this.renderCatalog();
      if (window.pipAudio) window.pipAudio.playSwitchSnap();
      this.saveCurrentSettings(true);
    };

    if (this.langToggleBtn) {
      this.langToggleBtn.addEventListener('click', () => {
        const next = this.isEnglishUI() ? 'russian' : 'english';
        setLangAndSave(next);
      });
    }

    document.getElementById('select-game-language')?.addEventListener('change', (e) => {
      setLangAndSave(e.target.value);
    });

    document.getElementById('select-voice-language')?.addEventListener('change', (e) => {
      const v = String(e.target.value || 'match').toLowerCase();
      this.config.voiceLanguage = ['match', 'russian', 'english'].includes(v) ? v : 'match';
      this.updateVoiceLanguageUI();
      if (window.pipAudio) window.pipAudio.playSwitchSnap();
      this.saveCurrentSettings(true);
    });

    // Launch buttons
    document.getElementById('btn-launch-gameplay')?.addEventListener('click', () => {
      this.launchProfile('gameplay');
    });

    document.getElementById('btn-launch-hd')?.addEventListener('click', () => {
      this.launchProfile('hd');
    });

    const hdEngineButtons = [
      document.getElementById('hd-engine-opt-dustlight'),
      document.getElementById('hd-engine-opt-sfall')
    ].filter(Boolean);

    const selectHdEngine = (nextEngine) => {
      const normalized = (String(nextEngine).toLowerCase() === 'sfall') ? 'sfall' : 'dustlight';
      if (this.getHdEngine() === normalized) return;
      this.config.hdEngine = normalized;
      this.updateHdEngineUI();
      if (window.pipAudio) window.pipAudio.playSwitchSnap();
      this.saveCurrentSettings(true);
    };

    hdEngineButtons.forEach((btn, idx) => {
      btn.addEventListener('click', () => selectHdEngine(btn.dataset.engine));
      btn.addEventListener('keydown', (e) => {
        if (e.key === 'ArrowLeft' || e.key === 'ArrowRight') {
          e.preventDefault();
          const nextBtn = hdEngineButtons[(idx + 1) % hdEngineButtons.length];
          selectHdEngine(nextBtn.dataset.engine);
          nextBtn.focus();
        }
      });
    });

    const gpBalanceButtons = [
      document.getElementById('gameplay-balance-opt-uwe'),
      document.getElementById('gameplay-balance-opt-classic')
    ].filter(Boolean);

    gpBalanceButtons.forEach((btn, idx) => {
      btn.addEventListener('click', () => this.requestGameplayBalance(btn.dataset.balance));
      btn.addEventListener('keydown', (e) => {
        if (e.key === 'ArrowLeft' || e.key === 'ArrowRight') {
          e.preventDefault();
          const nextBtn = gpBalanceButtons[(idx + 1) % gpBalanceButtons.length];
          if (!nextBtn.disabled) {
            nextBtn.focus();
            this.requestGameplayBalance(nextBtn.dataset.balance);
          }
        }
      });
    });

    document.getElementById('gameplay-balance-confirm-yes')?.addEventListener('click', () => {
      this.confirmGameplayBalance();
    });
    document.getElementById('gameplay-balance-confirm-no')?.addEventListener('click', () => {
      this.cancelGameplayBalance();
    });

    // Catalog Filter Pills
    document.querySelectorAll('#view-catalog .filter-pill[data-filter]').forEach(pill => {
      pill.setAttribute('aria-pressed', String(pill.dataset.filter === this.currentFilter));
      pill.addEventListener('click', () => {
        document.querySelectorAll('#view-catalog .filter-pill[data-filter]').forEach(p => {
          const selected = p === pill;
          p.classList.toggle('active', selected);
          p.setAttribute('aria-pressed', String(selected));
        });
        pill.classList.add('active');
        this.currentFilter = pill.dataset.filter;
        this.renderCatalog();
        if (window.pipAudio) window.pipAudio.playTabSwitch();
      });
    });

    // Catalog View Toggle (Compact vs Thumbnails)
    this.setupCatalogViewToggle();
    // Hover sounds disabled to prevent audio fatigue on mouse movement

    // Sound on select changes
    document.querySelectorAll('.form-select').forEach(el => {
      el.addEventListener('change', () => {
        if (window.pipAudio) window.pipAudio.playPipClick();
      });
    });

    // Sound on slider drag (debounced)
    let sliderDebounce = 0;
    document.querySelectorAll('.form-slider').forEach(el => {
      el.addEventListener('input', () => {
        const now = Date.now();
        if (now - sliderDebounce > 70) {
          sliderDebounce = now;
          if (window.pipAudio) window.pipAudio.playPipSelect();
        }
      });
    });


    // Settings Save Button & Auto-Save on Change
    document.getElementById('btn-save-settings')?.addEventListener('click', () => {
      this.saveCurrentSettings();
    });

    ['select-res', 'select-mode', 'select-scale', 'select-filter', 'select-reshade', 'select-fps', 'select-quicksave'].forEach(id => {
      document.getElementById(id)?.addEventListener('change', () => {
        if (id === 'select-res' || id === 'select-scale') this.syncScaleOptions();
        if (id === 'select-quicksave') {
          const value = document.getElementById(id).value;
          if (!['0', '7', '8', '9'].includes(value)) return;
          this.config.autoQuickSave = value === '0' ? '0' : '1';
          if (value !== '0') this.config.autoQuickSavePage = value;
          this.config.quickSaveMixed = false;
          this.quickSaveChanged = true;
        }
        this.saveCurrentSettings(true);
      });
    });

    // Target highlight synchronization (Quick select on View 1 & Full select on View 3)
    const syncTargetHighlight = (val) => {
      const q = document.getElementById('quick-select-target-highlight');
      const s = document.getElementById('select-target-highlight');
      if (q) q.value = String(val);
      if (s) s.value = String(val);
      this.config.targetHighlight = parseInt(val, 10);
      if (window.pipAudio) window.pipAudio.playSwitchSnap();
      this.saveCurrentSettings(true);
    };
    document.getElementById('quick-select-target-highlight')?.addEventListener('change', (e) => syncTargetHighlight(e.target.value));
    document.getElementById('select-target-highlight')?.addEventListener('change', (e) => syncTargetHighlight(e.target.value));

    // Sync and Auto-Save for QoL toggles (Quick Bar and Settings page)
    const qolToggles = [
      { quick: 'quick-toggle-alwaysrun', full: 'toggle-alwaysrun', key: 'alwaysRun' },
      { quick: 'quick-toggle-autoreload', full: 'toggle-autoreload', key: 'autoReload' },
      { quick: 'quick-toggle-temple-tutorial', full: 'toggle-temple-tutorial', key: 'templeTutorial' },
      { quick: 'quick-toggle-hl-master', full: 'toggle-hl-master', key: 'hlMaster' },
      { quick: 'quick-toggle-hl-checklos', full: 'toggle-hl-checklos', key: 'hlCheckLOS' },
      { quick: 'quick-toggle-hl-critters', full: 'toggle-hl-critters', key: 'hlCritters' },
      { quick: 'quick-toggle-hl-combat-lof', full: 'toggle-hl-combat-lof', key: 'hlCombatLof' },
      { quick: 'quick-toggle-qol-clickoutside', full: 'toggle-qol-clickoutside', key: 'qolClickOutside' }
    ];

    qolToggles.forEach(({ quick, full, key }) => {
      const elQuick = document.getElementById(quick);
      const elFull = document.getElementById(full);

      const handleToggle = (checked) => {
        if (elQuick) elQuick.checked = checked;
        if (elFull) elFull.checked = checked;
        this.config[key] = checked;
        if (window.pipAudio) window.pipAudio.playSwitchSnap();
        this.saveCurrentSettings(true);
      };

      elQuick?.addEventListener('change', (e) => handleToggle(e.target.checked));
      elFull?.addEventListener('change', (e) => handleToggle(e.target.checked));
    });

    // Settings-only extra QoL & mod toggles
    [
      { id: 'toggle-qol-closeontakeall', key: 'qolCloseOnTakeAll' },
      { id: 'toggle-autodoors', key: 'autoDoors' },
      { id: 'toggle-mapblur', key: 'mapBlurFx' },
      { id: 'toggle-wasteland-voices', key: 'wastelandVoices' },
      { id: 'toggle-laststand-surrender', key: 'lastStandSurrender' },
      { id: 'toggle-dynamic-theft', key: 'dynamicTheft' },
      { id: 'toggle-npc-variety', key: 'npcVariety' },
      { id: 'toggle-smooth-arrow', key: 'smoothArrow' },
      { id: 'toggle-tactical-encounters', key: 'tacticalEncounters' },
      { id: 'toggle-party-equip', key: 'partyEquip' },
      { id: 'toggle-run-speed', key: 'runSpeed' },
      { id: 'toggle-smooth-scroll', key: 'smoothScroll' }
    ].forEach(({ id, key }) => {
      const el = document.getElementById(id);
      el?.addEventListener('change', (e) => {
        this.config[key] = e.target.checked;
        if (window.pipAudio) window.pipAudio.playSwitchSnap();
        this.saveCurrentSettings(true);
      });
    });

    // Highlight category toggles event listeners
    const hlToggleKeys = [
      { id: 'toggle-hl-items', key: 'hlItems' },
      { id: 'toggle-hl-containers', key: 'hlContainers' },
      { id: 'toggle-hl-empty-cont', key: 'hlEmptyContainers' },
      { id: 'toggle-hl-corpses', key: 'hlCorpses' },
      { id: 'toggle-hl-empty-corp', key: 'hlEmptyCorpses' },
      { id: 'toggle-hl-scenery', key: 'hlScenery' },
      { id: 'toggle-hl-doors', key: 'hlDoors' }
    ];
    hlToggleKeys.forEach(({ id, key }) => {
      const el = document.getElementById(id);
      el?.addEventListener('change', (e) => {
        this.config[key] = e.target.checked;
        if ((key === 'hlEmptyContainers' || key === 'hlEmptyCorpses') && e.target.checked) {
          const skipEl = document.getElementById('toggle-hl-skipempty');
          if (skipEl) skipEl.checked = false;
          this.config.hlSkipEmpty = false;
        }
        if (window.pipAudio) window.pipAudio.playSwitchSnap();
        this.saveCurrentSettings(true);
      });
    });

    document.getElementById('toggle-hl-skipempty')?.addEventListener('change', (e) => {
      this.config.hlSkipEmpty = e.target.checked;
      if (e.target.checked) {
        const ec = document.getElementById('toggle-hl-empty-cont');
        const ecp = document.getElementById('toggle-hl-empty-corp');
        if (ec) ec.checked = false;
        if (ecp) ecp.checked = false;
        this.config.hlEmptyContainers = false;
        this.config.hlEmptyCorpses = false;
      }
      if (window.pipAudio) window.pipAudio.playSwitchSnap();
      this.saveCurrentSettings(true);
    });

    document.getElementById('select-game-speed')?.addEventListener('change', (e) => {
      this.config.gameSpeed = e.target.value;
      if (window.pipAudio) window.pipAudio.playClick();
      this.saveCurrentSettings(true);
    });

    // Sliders: update label on input, persist to INI on change (avoids 30x/sec disk writes)
    const mouse = document.getElementById('slider-mouse');
    mouse?.addEventListener('input', () => {
      document.getElementById('val-mouse').textContent = mouse.value + '%';
    });
    mouse?.addEventListener('change', () => {
      this.config.mouseSensitivity = Number(mouse.value);
      this.mouseChanged = true;
      this.saveCurrentSettings(true);
    });
    document.getElementById('btn-display-defaults')?.addEventListener('click', () => {
      if (!this.config.nativeResolution) return;
      document.getElementById('select-res').value = this.config.nativeResolution;
      document.getElementById('select-mode').value = 'borderless';
      document.getElementById('select-scale').value = this.config.recommendedScale || '1x';
      this.saveCurrentSettings(true);
    });

    const sliderMusic = document.getElementById('slider-music');
    const labelMusic = document.getElementById('val-music');
    sliderMusic?.addEventListener('input', (e) => {
      if (labelMusic) labelMusic.textContent = `${e.target.value}%`;
    });
    sliderMusic?.addEventListener('change', () => {
      this.saveCurrentSettings(true);
    });

    const sliderSfx = document.getElementById('slider-sfx');
    const labelSfx = document.getElementById('val-sfx');
    sliderSfx?.addEventListener('input', (e) => {
      if (labelSfx) labelSfx.textContent = `${e.target.value}%`;
    });
    sliderSfx?.addEventListener('change', () => {
      this.saveCurrentSettings(true);
    });

    // Modal Close
    document.getElementById('modal-close')?.addEventListener('click', () => {
      this.closeModal();
    });

    this.modalOverlay?.addEventListener('click', (e) => {
      if (e.target === this.modalOverlay) this.closeModal();
    });

    // Saves profile switcher
    document.getElementById('btn-saves-profile-gameplay')?.addEventListener('click', () => {
      this.switchSavesProfile('gameplay');
    });
    document.getElementById('btn-saves-profile-hd')?.addEventListener('click', () => {
      this.switchSavesProfile('hd');
    });

    // Saves actions
    document.getElementById('btn-backup-saves')?.addEventListener('click', () => {
      this.backupSaves();
    });
    document.getElementById('btn-open-saves-dir')?.addEventListener('click', () => {
      this.openSavesDir();
    });
    document.getElementById('btn-restore-save')?.addEventListener('click', () => {
      this.restoreSelectedBackup();
    });

    // Bug Report & Feedback
    document.getElementById('report-profile')?.addEventListener('change', () => {
      this.refreshModPassport();
    });
    document.getElementById('btn-submit-report')?.addEventListener('click', () => {
      this.submitBugReport();
    });
    document.getElementById('btn-copy-report')?.addEventListener('click', () => {
      this.copyReportToClipboard();
    });
    document.getElementById('btn-run-integrity')?.addEventListener('click', () => {
      this.runIntegrityCheck();
    });

    // Smart Health & Compatibility
    document.getElementById('btn-run-smart-health')?.addEventListener('click', () => {
      if (window.pipAudio) window.pipAudio.playRelayClick();
      this.runSmartHealthCheck(true);
    });
    document.getElementById('btn-quick-doctor')?.addEventListener('click', () => {
      this.switchView('feedback');
      if (window.pipAudio) window.pipAudio.playTabSwitch();
      this.runSmartHealthCheck(true);
    });

    const isolateHandler = async () => {
      if (window.pipAudio) window.pipAudio.playSwitchSnap();
      if (window.pywebview && window.pywebview.api && window.pywebview.api.isolate_legacy_conflicts) {
        const res = await window.pywebview.api.isolate_legacy_conflicts();
        alert(res.message);
        await this.runSmartHealthCheck(true);
      }
    };
    document.getElementById('btn-quick-isolate')?.addEventListener('click', isolateHandler);
    document.getElementById('btn-isolate-conflicts')?.addEventListener('click', isolateHandler);

    // Social Links
    document.querySelectorAll('.channel-card').forEach(card => {
      card.addEventListener('click', (e) => {
        e.preventDefault();
        const url = card.dataset.url;
        if (url) this.openExternal(url);
      });
    });

    // Changelog View handlers
    document.getElementById('btn-open-changelog-file')?.addEventListener('click', async () => {
      if (window.pipAudio) window.pipAudio.playRelayClick();
      if (window.pywebview && window.pywebview.api && window.pywebview.api.open_changelog_file) {
        await window.pywebview.api.open_changelog_file();
      } else {
        alert("Файл CHANGELOG_2026.txt расположен в корневой папке игры.");
      }
    });

    document.getElementById('btn-copy-changelog')?.addEventListener('click', () => {
      if (window.pipAudio) window.pipAudio.playSwitchSnap();
      const container = document.getElementById('changelog-container');
      if (container && this.rawChangelog) {
        navigator.clipboard.writeText(this.rawChangelog).then(() => {
          const btn = document.getElementById('btn-copy-changelog');
          if (btn) {
            const orig = btn.textContent;
            btn.textContent = '✓ СКОПИРОВАНО!';
            setTimeout(() => { btn.textContent = orig; }, 1800);
          }
        });
      }
    });

    const searchInput = document.getElementById('changelog-search-input');
    searchInput?.addEventListener('input', (e) => {
      const term = e.target.value.trim();
      if (this.rawChangelog) {
        this.renderChangelogText(this.rawChangelog, term);
      }
    });

    document.getElementById('btn-reset-changelog-search')?.addEventListener('click', () => {
      if (window.pipAudio) window.pipAudio.playRelayClick();
      if (searchInput) searchInput.value = '';
      if (this.rawChangelog) {
        this.renderChangelogText(this.rawChangelog, '');
      }
    });
  }

  setupCatalogViewToggle() {
    const btn = document.getElementById('btn-toggle-thumbs');
    const container = document.getElementById('catalog-cards-container');
    if (!btn || !container) return;

    let isCompact = localStorage.getItem('nextgen_catalog_compact') === 'true';
    const updateUI = () => {
      container.classList.toggle('compact-view', isCompact);
      const en = this.isEnglishUI();
      btn.textContent = isCompact ? (en ? 'VIEW: COMPACT' : 'ВИД: КОМПАКТНЫЙ') : (en ? 'VIEW: POSTERS' : 'ВИД: ПОСТЕРЫ');
      btn.title = isCompact ? (en ? 'Show posters' : 'Показать постеры') : (en ? 'Use compact list' : 'Показать компактный список');
      btn.setAttribute('aria-pressed', String(isCompact));
      btn.classList.remove('active');
      btn.classList.toggle('view-active', !isCompact);
    };

    this.updateCatalogViewToggle = updateUI;
    updateUI();
    btn.addEventListener('click', () => {
      isCompact = !isCompact;
      localStorage.setItem('nextgen_catalog_compact', isCompact);
      updateUI();
      if (window.pipAudio) window.pipAudio.playRelayClick();
    });
  }

  switchView(viewId) {
    this.currentView = viewId;
    this.navItems.forEach(n => {
      const current = n.dataset.view === viewId;
      n.classList.toggle('active', current);
      if (current) n.setAttribute('aria-current', 'page');
      else n.removeAttribute('aria-current');
    });
    this.views.forEach(v => v.classList.toggle('active', v.id === 'view-' + viewId));
    this.switchPipBoyChannel(viewId);
    if (viewId === 'feedback') {
      this.runSmartHealthCheck(true);
      this.refreshModPassport();
    }
    if (viewId === 'changelog') {
      this.loadChangelog();
    }
  }

  switchPipBoyChannel(viewId) {
    const channels = {
      launch:    ['01','vault_boy_thumbsup.png','FIELD TERMINAL','\u041f\u041e\u041b\u0415\u0412\u041e\u0419 \u0422\u0415\u0420\u041c\u0418\u041d\u0410\u041b'],
      catalog:   ['02','vault_boy_catalog.png','MODULE INDEX','\u041a\u0410\u0422\u0410\u041b\u041e\u0413 \u041c\u041e\u0414\u041e\u0412'],
      settings:  ['03','vault_boy_settings.png','CALIBRATION','\u041a\u0410\u041b\u0418\u0411\u0420\u041e\u0412\u041a\u0410'],
      saves:     ['04','vault_boy_saves.png','MEMORY BANK','\u0411\u0410\u041d\u041a \u041f\u0410\u041c\u042f\u0422\u0418'],
      feedback:  ['05','vault_boy_feedback.png','RADIO SUPPORT','\u0420\u0410\u0414\u0418\u041e\u0421\u0412\u042f\u0417\u042c'],
      changelog: ['06','vault_boy_changelog.png','FIELD LOG','\u041f\u041e\u041b\u0415\u0412\u041e\u0419 \u0416\u0423\u0420\u041d\u0410\u041b']
    };
    const [number, asset, en, ru] = channels[viewId] || channels.launch;
    const screen = document.getElementById('pipboy-tv-screen');
    const img = document.getElementById('pipboy-channel-img');
    const badge = document.getElementById('pipboy-channel-badge');
    const label = document.getElementById('pipboy-channel-label');
    if (!screen || !img || !badge || !label) return;
    const old = screen.dataset.channel;
    screen.dataset.channel = number;
    badge.textContent = 'CH-' + number;
    label.textContent = this.isEnglishUI() ? en : ru;
    if (old === number) return;
    const program = Object.hasOwn(channels, viewId) ? viewId : 'launch';
    screen.dataset.program = program;
    img.hidden = false;
    img.src = 'assets/' + asset;
    clearTimeout(this.tunerFlashTimer);
    screen.classList.remove('crt-channel-zap');
    if (!old || document.body.classList.contains('crt-mode-off') ||
        document.body.classList.contains('crt-motion-off')) return;
    void screen.offsetWidth; // Replay once per real channel change.
    screen.classList.add('crt-channel-zap');
    this.tunerFlashTimer = setTimeout(() => screen.classList.remove('crt-channel-zap'), 410);
  }

  async loadChangelog() {
    const container = document.getElementById('changelog-container');
    if (!container) return;

    if (this.rawChangelog) {
      this.renderChangelogText(this.rawChangelog);
      return;
    }

    container.textContent = 'Чтение журнала изменений...';
    try {
      if (window.pywebview && window.pywebview.api && window.pywebview.api.get_changelog_text) {
        const text = await window.pywebview.api.get_changelog_text();
        this.rawChangelog = text;
        this.renderChangelogText(text);
      } else {
        const resp = await fetch('../../CHANGELOG_2026.txt');
        if (resp.ok) {
          const text = await resp.text();
          this.rawChangelog = text;
          this.renderChangelogText(text);
        } else {
          container.textContent = 'Журнал изменений доступен в файле CHANGELOG_2026.txt в корне игры.';
        }
      }
    } catch (e) {
      container.textContent = 'Ошибка загрузки журнала: ' + e.message;
    }
  }

  renderChangelogText(text, filterTerm = '') {
    const container = document.getElementById('changelog-container');
    if (!container) return;
    if (!filterTerm) {
      container.textContent = text;
      return;
    }

    const term = filterTerm.toLowerCase();
    const blocks = text.split(/--------------------------------------------------------------------------------/);
    const matchedBlocks = blocks.slice(1).filter(b => b.toLowerCase().includes(term));

    if (matchedBlocks.length === 0) {
      container.textContent = `[ПОИСК ПО ЗАПРОСУ "${filterTerm}"]: Совпадений не найдено.\nНажмите "СБРОС" для возврата к полному списку.`;
    } else {
      container.textContent = `[НАЙДЕНО ${matchedBlocks.length} ИСПРАВЛЕНИЙ ПО ЗАПРОСУ "${filterTerm}"]:\n\n` + 
        matchedBlocks.join('\n--------------------------------------------------------------------------------\n');
    }
  }

  renderCatalog() {
    const container = document.getElementById('catalog-cards-container');
    if (!container) return;

    container.innerHTML = '';
    const database = (typeof MODS_DATABASE !== 'undefined') ? MODS_DATABASE : [];
    const isEn = this.isEnglishUI();
    const allPill = document.querySelector('.filter-pill[data-filter="ALL"]');
    if (allPill) {
      allPill.textContent = isEn ? `ALL (${database.length})` : `ВСЕ (${database.length} МОДОВ)`;
    }
    const search = document.getElementById('catalog-search');
    search.placeholder = isEn ? 'Search mods' : 'Поиск модов';
    search.setAttribute('aria-label', search.placeholder);
    const normalize = value => String(value ?? '').normalize('NFKC').toLowerCase().replace(/ё/g, 'е');
    const tokens = normalize(search.value).trim().split(/\s+/).filter(Boolean);
    const filtered = database.filter(m => {
      const haystack = normalize([m.id, m.title, m.title_en, m.desc, m.desc_en, m.author].join(' '));
      if (!tokens.every(token => haystack.includes(token))) return false;
      if (this.currentFilter === 'ТЕСТИРУЕТСЯ') return m.statusType === 'testing';
      if (this.currentFilter === 'В ПЛАНАХ') return m.statusType === 'planned';
      if (this.currentFilter === 'ГЕЙМПЛЕЙ' && m.category.includes('УДОБСТВО')) return true;
      if (this.currentFilter === 'ДВИЖОК' && m.category.includes('ЯДРО')) return true;
      if (this.currentFilter === 'ALL') return true;
      return m.category.includes(this.currentFilter);
    });

    if (!filtered.length) container.textContent = isEn ? 'No matches. Try a different filter.' : 'Совпадений нет. Измените запрос или фильтр.';
    filtered.forEach(mod => {
      const mTitle = (isEn && mod.title_en) ? mod.title_en : mod.title;
      const mCat = (isEn && mod.category_en) ? mod.category_en : mod.category;
      const mVer = (isEn && mod.version_en) ? mod.version_en : mod.version;
      const mBadge = (isEn && mod.badge_en) ? mod.badge_en : mod.badge;
      const mDesc = (isEn && mod.desc_en) ? mod.desc_en : mod.desc;
      const mCancels = (isEn && mod.cancels_en) ? mod.cancels_en : mod.cancels;

      let statusBadgeHtml = '';
      if (mod.statusType === 'testing') {
        statusBadgeHtml = `<span style="display:inline-block; margin-bottom:6px; padding:2px 7px; font-size:10px; font-weight:700; color:#00ff66; border:1px solid rgba(0,255,102,0.5); background:rgba(0,255,102,0.08); border-radius:3px;">${mBadge}</span>`;
      } else if (mod.statusType === 'planned') {
        statusBadgeHtml = `<span style="display:inline-block; margin-bottom:6px; padding:2px 7px; font-size:10px; font-weight:700; color:#ffb000; border:1px solid rgba(255,176,0,0.5); background:rgba(255,176,0,0.08); border-radius:3px;">${mBadge}</span>`;
      } else if (mod.statusType === 'experiment') {
        statusBadgeHtml = `<span style="display:inline-block; margin-bottom:6px; padding:2px 7px; font-size:10px; font-weight:700; color:#00e5ff; border:1px solid rgba(0,229,255,0.45); background:rgba(0,229,255,0.08); border-radius:3px;">${mBadge}</span>`;
      }

      const card = document.createElement('div');
      card.className = 'mod-card';
      card.tabIndex = 0;
      card.setAttribute('role','button');
      card.onkeydown = e => {
        if (['Enter',' '].includes(e.key)) { e.preventDefault(); card.click(); }
      };
      card.innerHTML = `
        <div class="mod-thumb-container">
          <img class="mod-thumb-img" src="assets/posters/${mod.id}.webp" alt="${mTitle}" loading="lazy" decoding="async" onerror="this.onerror=null;this.src='assets/new_reno_hero.webp'">
        </div>
        <div class="mod-info">
          <div class="mod-header-row">
            <span class="mod-cat-badge">${mCat}</span>
            <span style="font-size: 10px; color: var(--phosphor-dim);">${mVer}</span>
          </div>
          ${statusBadgeHtml}
          <div class="mod-card-title">${mTitle}</div>
          <div class="mod-card-desc">${mDesc}</div>
          ${mCancels ? `
          <div class="mod-cancels-box">
            <span class="cancels-highlight">${isEn ? 'Fixes:' : 'Отменяет:'}</span> ${mCancels}
          </div>` : ''}
          <div class="mod-card-footer">
            <span>${isEn ? 'Author:' : 'Автор:'} ${mod.author.split(',')[0]}</span>
            <span style="color: var(--phosphor-primary);">${isEn ? 'Info ▹' : 'Инфо ▹'}</span>
          </div>
        </div>
      `;

      card.addEventListener('click', () => {
        this.lastCard = card;
        this.openModModal(mod);
      });

      container.appendChild(card);
    });
  }

  openModModal(mod) {
    const modal = document.getElementById('modal-overlay');
    if (!modal) return;

    const isEn = this.isEnglishUI();
    const mTitle = (isEn && mod.title_en) ? mod.title_en : mod.title;
    const mDesc = (isEn && mod.desc_en) ? mod.desc_en : mod.desc;
    const mCancels = (isEn && mod.cancels_en) ? mod.cancels_en : mod.cancels;
    const mSpecs = (isEn && Array.isArray(mod.specs_en)) ? mod.specs_en : mod.specs;

    document.getElementById('modal-title-text').textContent = mTitle;
    const poster = document.getElementById('modal-poster-view');
    if (poster) {
      poster.src = `assets/posters/${mod.id}.webp`;
      poster.onerror = () => { poster.onerror = null; poster.src = 'assets/new_reno_hero.webp'; };
      poster.alt = mTitle;
    }
    document.getElementById('modal-desc-view').textContent = mDesc;
    const authorEl = document.getElementById('modal-author-view');
    if (authorEl) {
      authorEl.innerHTML = `<span style="color: var(--phosphor-dim);">${isEn ? 'Original authors:' : 'Авторы:'}</span> <strong style="color: var(--phosphor-primary);">${mod.author}</strong>`;
    }

    let cancelsEl = document.getElementById('modal-cancels-view');
    if (!cancelsEl) {
      cancelsEl = document.createElement('div');
      cancelsEl.id = 'modal-cancels-view';
      cancelsEl.className = 'modal-cancels-box';
      const descView = document.getElementById('modal-desc-view');
      if (descView && descView.parentNode) {
        descView.parentNode.insertBefore(cancelsEl, descView.nextSibling);
      }
    }
    if (cancelsEl) {
      if (mCancels) {
        cancelsEl.style.display = 'block';
        cancelsEl.innerHTML = `<span class="cancels-highlight">${isEn ? 'WHAT IT FIXES OR REPLACES:' : 'ЧТО ОТМЕНЯЕТ И ИСПРАВЛЯЕТ:'}</span><br>${mCancels}`;
      } else {
        cancelsEl.style.display = 'none';
      }
    }

    const specsList = document.getElementById('modal-specs-list');
    specsList.innerHTML = '';
    mSpecs.forEach(s => {
      const li = document.createElement('li');
      li.textContent = s;
      specsList.appendChild(li);
    });

    modal.classList.add('active');
    modal.setAttribute('aria-hidden', 'false');
    const close = document.getElementById('modal-close');
    close.setAttribute('aria-label', isEn ? 'Close mod details' : 'Закрыть сведения о моде');
    document.querySelector('.crt-container').inert = true;
    modal.querySelector('.modal-body').scrollTop = 0;
    close.focus();
    if (window.pipAudio) window.pipAudio.playRelayClick();
  }

  closeModal() {
    document.querySelector('.crt-container').inert = false;
    (this.lastCard?.isConnected ? this.lastCard : document.getElementById('catalog-search'))?.focus();
    this.modalOverlay?.classList.remove('active');
    this.modalOverlay?.setAttribute('aria-hidden', 'true');
    if (window.pipAudio) window.pipAudio.playSwitchSnap();
  }

  async launchProfile(profile) {
    if (this.isLaunching) return;
    if (!this.isProfileInstalled(profile)) return;
    this.isLaunching = true;
    const btnGpLock = document.getElementById('btn-launch-gameplay');
    const btnHdLock = document.getElementById('btn-launch-hd');
    if (btnGpLock) btnGpLock.disabled = true;
    if (btnHdLock) btnHdLock.disabled = true;

    // 1. Автоматическое сохранение выбранных настроек перед запуском
    if (!await this.saveCurrentSettings(true)) {
      this.isLaunching = false;
      this.applyInstalledProfilesUI();
      return;
    }

    // 2. Мгновенно отключаем CRT-гул и воспроизводим механический лязг гермошлюза
    if (window.pipAudio) {
      window.pipAudio.stopCrtHum();
      window.pipAudio.playGameLaunch();
    }
    
    const btn = profile === 'gameplay' 
      ? document.getElementById('btn-launch-gameplay') 
      : document.getElementById('btn-launch-hd');
      
    const originalText = btn ? btn.innerHTML : '';
    if (btn) {
      btn.innerHTML = `<span>⏳ ЗАПУСК ИГРЫ...</span>`;
      btn.style.opacity = '0.85';
    }

    try {
      if (window.pywebview && window.pywebview.api) {
        const result = await window.pywebview.api.launch_profile(profile);
        if (result && result.status === 'error') {
          this.isLaunching = false;
          alert(`Внимание: ${result.message}`);
          if (btn) {
            btn.innerHTML = originalText;
            btn.style.opacity = '1';
          }
          this.applyInstalledProfilesUI();
          if (window.pipAudio) window.pipAudio.startCrtHum();
        } else {
          if (btn) {
            btn.innerHTML = `<span>✓ ИГРА ЗАПУЩЕНА (ВЫХОД)</span>`;
          }
        }
      } else {
        console.log(`[Dev Simulation] Launched profile: ${profile}`);
        setTimeout(() => {
          this.isLaunching = false;
          if (btn) {
            btn.innerHTML = originalText;
            btn.style.opacity = '1';
          }
          this.applyInstalledProfilesUI();
          if (window.pipAudio) window.pipAudio.startCrtHum();
        }, 3000);
      }
    } catch (e) {
      this.isLaunching = false;
      console.error("Launch error:", e);
      alert(`Ошибка запуска профиля ${profile}: ${e}`);
      if (btn) {
        btn.innerHTML = originalText;
        btn.style.opacity = '1';
      }
      this.applyInstalledProfilesUI();
      if (window.pipAudio) window.pipAudio.startCrtHum();
    }
  }

  async loadInitialConfig() {
    if (this._configLoaded || this._configLoading) return;
    this._configLoading = true;
    try {
      if (window.pywebview && window.pywebview.api) {
        const remoteCfg = await window.pywebview.api.read_config();
        if (remoteCfg) {
          this.config = remoteCfg;
          this.applyCrtMode?.(remoteCfg.crtMode || localStorage.getItem('nextgen_crt_mode') || 'new');
          this.applyMotionMode?.(String(remoteCfg.pipboyMotion || localStorage.getItem('nextgen_pipboy_motion') || 'on') !== 'off');
          const audio = window.pipAudio;
          if (audio) {
            if (typeof remoteCfg.soundEnabled === 'boolean' && remoteCfg.soundEnabled !== audio.enabled) audio.toggleSound(false);
            if (typeof remoteCfg.humEnabled === 'boolean' && remoteCfg.humEnabled !== audio.humEnabled) audio.toggleHum();
            this.audioToggleBtn.textContent = audio.enabled ? 'SOUND: ON' : 'SOUND: OFF';
            this.humToggleBtn.textContent = audio.humEnabled ? 'HUM: ON' : 'HUM: OFF';
          }
          if (audio?.enabled && !this._configLoaded) audio.playLauncherBoot();
          this._configLoaded = true;
          this.applyConfigToUI();
          await window.pywebview.api.confirm_ui_ready();
        }
      }
    } catch (e) {
      console.warn("Could not read remote config", e);
    } finally {
      this._configLoading = false;
    }
  }

  syncScaleOptions() {
    const res = document.getElementById('select-res');
    const scale = document.getElementById('select-scale');
    if (!res || !scale) return true;
    const [w, h] = res.value.split('x').map(Number);
    const valid = value => {
      const ratio = { '1x': 1, '2x': 2, '4x': 4 }[value];
      return ratio && Math.floor(w / ratio) >= 640 && Math.floor(h / ratio) >= 480;
    };
    for (const option of scale.options) option.disabled = !valid(option.value);
    if (!valid(scale.value)) scale.value = ['4x', '2x', '1x'].find(valid) || '';
    return Boolean(valid(scale.value));
  }

  renderConfigDetails() {
    const en = this.isEnglishUI();
    const med = document.getElementById('medicine-status');
    const state = this.config.medicineStatus;
    if (med) {
      if (!state) {
        med.textContent = this._configLoaded
          ? (en ? 'Medicine V3: Gameplay only' : 'Медицина V3: только в Gameplay')
          : (en ? 'Medicine V3: checking…' : 'Медицина V3: проверка…');
      } else {
        const labels = en ? ['Rest', 'KO', 'Skills', 'AP'] : ['Отдых', 'Нокаут', 'Навыки', 'ОД'];
        const flags = [state.rest, state.revive, state.healing, state.apCost];
        const on = en ? 'on' : 'вкл.', off = en ? 'off' : 'выкл.';
        const title = flags.every(x => x === true) ? (en ? 'enabled' : 'включена')
          : flags.every(x => x === false) ? (en ? 'inactive' : 'неактивна')
          : (en ? 'mixed / incomplete' : 'частичная конфигурация');
        med.textContent = (en ? 'Medicine V3 (INI/DAT): ' : 'Медицина V3 (INI/DAT): ') + title + '. '
          + labels.map((label, i) => label + ': ' + (flags[i] == null ? '?' : (flags[i] ? on : off))).join(' · ');
      }
    }
    const sel = document.getElementById('select-quicksave');
    const custom = document.getElementById('quicksave-custom');
    if (sel && custom) {
      const n = String(this.config.autoQuickSave ?? '0');
      const p = String(this.config.autoQuickSavePage ?? '?');
      const mixed = this.config.quickSaveMixed;
      const selection = mixed ? 'custom' : n === '0' ? '0'
        : n === '1' && ['7', '8', '9'].includes(p) ? p : 'custom';
      custom.hidden = selection !== 'custom';
      custom.textContent = mixed
        ? (en ? 'Different by profile · keep' : 'Различаются по профилям · сохранить')
        : (en ? 'Custom: pages ' : 'Свои: страниц ') + n + (en ? ', start ' : ', начало ') + p;
      sel.value = selection;
    }
    const drs = document.getElementById('drs-status');
    const info = this.config.drs;
    if (drs && info) {
      drs.textContent = info.status === 'verified'
        ? (en ? 'Driver profile verified · FRL=' : 'Профиль драйвера проверен · FRL=') + info.fps
        : (en ? 'Driver limit not confirmed: ' : 'Лимит драйвера не подтверждён: ') + (info.message || 'NVIDIA DRS');
    }
  }

  applyConfigToUI() {
    const selRes = document.getElementById('select-res');
    if (selRes) {
      if (this.config.nativeResolution) {
        const nat = this.config.nativeResolution;
        let exists = false;
        for (let opt of selRes.options) {
          if (opt.value === nat) {
            exists = true;
            opt.textContent = `${nat} (Родное разрешение вашего монитора — Рекомендуется)`;
            break;
          }
        }
        if (!exists) {
          const opt = document.createElement('option');
          opt.value = nat;
          opt.textContent = `${nat} (Родное разрешение вашего монитора — Рекомендуется)`;
          selRes.insertBefore(opt, selRes.firstChild);
        }
      }
      const selected = this.config.resolution || this.config.nativeResolution || '1920x1080';
      if (/^[0-9]{1,5}x[0-9]{1,5}$/.test(selected) && !Array.from(selRes.options).some(o => o.value === selected)) {
        const option = document.createElement('option');
        option.value = option.textContent = selected;
        selRes.appendChild(option);
      }
      selRes.value = selected;
    }

    const selMode = document.getElementById('select-mode');
    if (selMode) selMode.value = this.config.mode || 'fullscreen';

    const selScale = document.getElementById('select-scale');
    if (selScale) selScale.value = this.config.scale || '2x';
    this.syncScaleOptions();

    const headerRes = document.getElementById('header-res-pill');
    if (headerRes && this.config.resolution) {
      headerRes.textContent = `${this.isEnglishUI() ? 'GAME:' : 'ИГРА:'} ${this.config.resolution}`;
    }

    const selFilter = document.getElementById('select-filter');
    if (selFilter) selFilter.value = this.config.filtering || 'point';

    const selReShade = document.getElementById('select-reshade');
    if (selReShade) selReShade.value = this.config.reshade || 'off';
    const selFps = document.getElementById('select-fps');
    if (selFps) selFps.value = this.config.fpsLock ?? '0';


    const sMusic = document.getElementById('slider-music');
    const mouse = document.getElementById('slider-mouse');
    if (mouse) {
      mouse.value = this.config.mouseSensitivity ?? 100;
      document.getElementById('val-mouse').textContent = (this.config.mouseSensitivity ?? 100) + '%';
    }
    if (sMusic) {
      sMusic.value = this.config.musicVol ?? 80;
      document.getElementById('val-music').textContent = `${sMusic.value}%`;
    }

    const sSfx = document.getElementById('slider-sfx');
    if (sSfx) {
      sSfx.value = this.config.sfxVol ?? 80;
      document.getElementById('val-sfx').textContent = `${sSfx.value}%`;
    }

    const chkReload = document.getElementById('toggle-autoreload');
    const quickReload = document.getElementById('quick-toggle-autoreload');
    const autoReloadVal = !!this.config.autoReload;
    if (chkReload) chkReload.checked = autoReloadVal;
    if (quickReload) quickReload.checked = autoReloadVal;

    const chkRun = document.getElementById('toggle-alwaysrun');
    const quickRun = document.getElementById('quick-toggle-alwaysrun');
    const alwaysRunVal = this.config.alwaysRun !== false;
    if (chkRun) chkRun.checked = alwaysRunVal;
    if (quickRun) quickRun.checked = alwaysRunVal;

    const chkTutorial = document.getElementById('toggle-temple-tutorial');
    const quickTutorial = document.getElementById('quick-toggle-temple-tutorial');
    const templeTutVal = this.config.templeTutorial !== false;
    if (chkTutorial) chkTutorial.checked = templeTutVal;
    if (quickTutorial) quickTutorial.checked = templeTutVal;

    // Target highlight (0 = Off, 1 = Under cursor, 2 = All targets in combat)
    const targetVal = this.config.targetHighlight !== undefined ? String(this.config.targetHighlight) : '2';
    const qTarget = document.getElementById('quick-select-target-highlight');
    const sTarget = document.getElementById('select-target-highlight');
    if (qTarget) qTarget.value = targetVal;
    if (sTarget) sTarget.value = targetVal;

    // Master loot highlight (Shift / Caps Lock)
    const hlMasterVal = this.config.hlMaster !== false;
    const chkHlMaster = document.getElementById('toggle-hl-master');
    const quickHlMaster = document.getElementById('quick-toggle-hl-master');
    if (chkHlMaster) chkHlMaster.checked = hlMasterVal;
    if (quickHlMaster) quickHlMaster.checked = hlMasterVal;

    // CheckLOS & Critters pre-combat highlighting
    const checkLOSVal = this.config.hlCheckLOS !== false;
    const chkLOS = document.getElementById('toggle-hl-checklos');
    const quickLOS = document.getElementById('quick-toggle-hl-checklos');
    if (chkLOS) chkLOS.checked = checkLOSVal;
    if (quickLOS) quickLOS.checked = checkLOSVal;

    const crittersVal = this.config.hlCritters !== false;
    const chkCritters = document.getElementById('toggle-hl-critters');
    const quickCritters = document.getElementById('quick-toggle-hl-critters');
    const chkCombatLof = document.getElementById('toggle-hl-combat-lof');
    const quickCombatLof = document.getElementById('quick-toggle-hl-combat-lof');
    if (chkCombatLof) chkCombatLof.checked = this.config.hlCombatLof !== false;
    if (quickCombatLof) quickCombatLof.checked = this.config.hlCombatLof !== false;
    if (chkCritters) chkCritters.checked = crittersVal;
    if (quickCritters) quickCritters.checked = crittersVal;

    // Click outside closes inventory
    const clickOutsideVal = this.config.qolClickOutside !== false;
    const chkClickOut = document.getElementById('toggle-qol-clickoutside');
    const quickClickOut = document.getElementById('quick-toggle-qol-clickoutside');
    if (chkClickOut) chkClickOut.checked = clickOutsideVal;
    if (quickClickOut) quickClickOut.checked = clickOutsideVal;

    // Skip empty containers, Close on Take All, and mod toggles
    const chkSkipEmpty = document.getElementById('toggle-hl-skipempty');
    if (chkSkipEmpty) chkSkipEmpty.checked = !!this.config.hlSkipEmpty;

    const chkTakeAll = document.getElementById('toggle-qol-closeontakeall');
    if (chkTakeAll) chkTakeAll.checked = this.config.qolCloseOnTakeAll !== false;

    const chkAutoDoors = document.getElementById('toggle-autodoors');
    if (chkAutoDoors) chkAutoDoors.checked = this.config.autoDoors !== false;

    const chkMapBlur = document.getElementById('toggle-mapblur');
    if (chkMapBlur) chkMapBlur.checked = this.config.mapBlurFx !== false;

    const chkVoices = document.getElementById('toggle-wasteland-voices');
    if (chkVoices) chkVoices.checked = this.config.wastelandVoices !== false;

    const chkSurrender = document.getElementById('toggle-laststand-surrender');
    if (chkSurrender) chkSurrender.checked = this.config.lastStandSurrender !== false;

    const chkTheft = document.getElementById('toggle-dynamic-theft');
    if (chkTheft) chkTheft.checked = this.config.dynamicTheft !== false;

    const chkVariety = document.getElementById('toggle-npc-variety');
    if (chkVariety) chkVariety.checked = this.config.npcVariety !== false;

    const chkSmoothArrow = document.getElementById('toggle-smooth-arrow');
    if (chkSmoothArrow) chkSmoothArrow.checked = this.config.smoothArrow !== false;
    const chkTacticalEnc = document.getElementById('toggle-tactical-encounters');
    if (chkTacticalEnc) chkTacticalEnc.checked = this.config.tacticalEncounters !== false;
    const chkPartyEquip = document.getElementById('toggle-party-equip');
    if (chkPartyEquip) chkPartyEquip.checked = this.config.partyEquip !== false;

    const chkRunSpeed = document.getElementById('toggle-run-speed');
    if (chkRunSpeed) chkRunSpeed.checked = this.config.runSpeed !== false;

    const chkSmooth = document.getElementById('toggle-smooth-scroll');
    if (chkSmooth) chkSmooth.checked = this.config.smoothScroll !== false;

    const selGameSpeed = document.getElementById('select-game-speed');
    if (selGameSpeed) selGameSpeed.value = String(this.config.gameSpeed || '145');

    const selLang = document.getElementById('select-game-language');
    if (selLang) selLang.value = String(this.config.gameLanguage || 'russian');
    const selVoice = document.getElementById('select-voice-language');
    if (selVoice) selVoice.value = String(this.config.voiceLanguage || 'match');
    this.config.hdEngine = (String(this.config.hdEngine || 'dustlight').toLowerCase() === 'sfall') ? 'sfall' : 'dustlight';
    if (this.config.gameplayBalance) {
      this.config.gameplayBalance = (String(this.config.gameplayBalance).toLowerCase() === 'classic_ecco') ? 'classic_ecco' : 'uwe';
    }
    this.applyLanguageUI();
    this.renderCatalog();

    // Highlighting category toggles
    const hlKeys = [
      { id: 'toggle-hl-items', key: 'hlItems' },
      { id: 'toggle-hl-containers', key: 'hlContainers' },
      { id: 'toggle-hl-empty-cont', key: 'hlEmptyContainers' },
      { id: 'toggle-hl-corpses', key: 'hlCorpses' },
      { id: 'toggle-hl-empty-corp', key: 'hlEmptyCorpses' },
      { id: 'toggle-hl-scenery', key: 'hlScenery' },
      { id: 'toggle-hl-doors', key: 'hlDoors' }
    ];
    hlKeys.forEach(({ id, key }) => {
      const el = document.getElementById(id);
      if (el) el.checked = this.config[key] !== false;
    });
  }

  async saveCurrentSettings(silent = false) {
    if (!this._configLoaded) return false;
    if (!this.syncScaleOptions()) {
      alert(this.isEnglishUI() ? 'Minimum logical resolution: 640×480.' : 'Минимальное разрешение после масштабирования: 640×480.');
      return false;
    }
    const selRes = document.getElementById('select-res');
    const selMode = document.getElementById('select-mode');
    const selScale = document.getElementById('select-scale');
    if (selRes && selScale && !silent) {
      const [rw, rh] = selRes.value.split('x').map(Number);
      const ratio = { '1x': 1, '2x': 2, '4x': 4 }[selScale.value] || 1;
      const lw = Math.floor(rw / ratio);
      const lh = Math.floor(rh / ratio);
      if (lw < 1280 || lh < 720) {
        const msg = this.isEnglishUI()
          ? `Logical resolution ${lw}×${lh} is below 1280×720. The widescreen world map may look small or fall back to 640×480. Save anyway?`
          : `Логическое разрешение ${lw}×${lh} меньше 1280×720. Широкоэкранная карта мира может стать мелкой или откатиться к 640×480. Сохранить всё равно?`;
        if (!confirm(msg)) return false;
      }
    }
    const selFilter = document.getElementById('select-filter');
    const selReShade = document.getElementById('select-reshade');
    const sMusic = document.getElementById('slider-music');
    const sSfx = document.getElementById('slider-sfx');

    if (selRes) this.config.resolution = selRes.value;
    if (selMode) this.config.mode = selMode.value;
    if (selScale) this.config.scale = selScale.value;
    if (selFilter) this.config.filtering = selFilter.value;
    if (selReShade) this.config.reshade = selReShade.value;
    const selFps = document.getElementById('select-fps');
    if (selFps) this.config.fpsLock = selFps.value;
    if (sMusic) this.config.musicVol = parseInt(sMusic.value, 10);
    if (sSfx) this.config.sfxVol = parseInt(sSfx.value, 10);

    const selTarget = document.getElementById('select-target-highlight') || document.getElementById('quick-select-target-highlight');
    if (selTarget) this.config.targetHighlight = parseInt(selTarget.value, 10);

    const chkReload = document.getElementById('toggle-autoreload') || document.getElementById('quick-toggle-autoreload');
    const chkRun = document.getElementById('toggle-alwaysrun') || document.getElementById('quick-toggle-alwaysrun');
    const chkTutorial = document.getElementById('toggle-temple-tutorial') || document.getElementById('quick-toggle-temple-tutorial');
    const chkHlMaster = document.getElementById('toggle-hl-master') || document.getElementById('quick-toggle-hl-master');
    const chkLOS = document.getElementById('toggle-hl-checklos') || document.getElementById('quick-toggle-hl-checklos');
    const chkCritters = document.getElementById('toggle-hl-critters') || document.getElementById('quick-toggle-hl-critters');
    const chkCombatLof = document.getElementById('toggle-hl-combat-lof') || document.getElementById('quick-toggle-hl-combat-lof');
    const chkClickOut = document.getElementById('toggle-qol-clickoutside') || document.getElementById('quick-toggle-qol-clickoutside');
    const chkSkipEmpty = document.getElementById('toggle-hl-skipempty');
    const chkTakeAll = document.getElementById('toggle-qol-closeontakeall');
    const chkAutoDoors = document.getElementById('toggle-autodoors');
    const chkMapBlur = document.getElementById('toggle-mapblur');
    const chkVoices = document.getElementById('toggle-wasteland-voices');
    const chkSurrender = document.getElementById('toggle-laststand-surrender');
    const chkTheft = document.getElementById('toggle-dynamic-theft');
    const chkVariety = document.getElementById('toggle-npc-variety');
    const chkSmoothArrow = document.getElementById('toggle-smooth-arrow');
    const chkTacticalEnc = document.getElementById('toggle-tactical-encounters');
    const chkPartyEquip = document.getElementById('toggle-party-equip');
    const chkRunSpeed = document.getElementById('toggle-run-speed');
    const chkSmooth = document.getElementById('toggle-smooth-scroll');
    const selGameSpeed = document.getElementById('select-game-speed');
    const selLang = document.getElementById('select-game-language');
    const selVoice = document.getElementById('select-voice-language');

    if (chkReload) this.config.autoReload = chkReload.checked;
    if (chkRun) this.config.alwaysRun = chkRun.checked;
    if (chkTutorial) this.config.templeTutorial = chkTutorial.checked;
    if (chkHlMaster) this.config.hlMaster = chkHlMaster.checked;
    if (chkLOS) this.config.hlCheckLOS = chkLOS.checked;
    if (chkCritters) this.config.hlCritters = chkCritters.checked;
    if (chkCombatLof) this.config.hlCombatLof = chkCombatLof.checked;
    if (chkClickOut) this.config.qolClickOutside = chkClickOut.checked;
    if (chkSkipEmpty) this.config.hlSkipEmpty = chkSkipEmpty.checked;
    if (chkTakeAll) this.config.qolCloseOnTakeAll = chkTakeAll.checked;
    if (chkAutoDoors) this.config.autoDoors = chkAutoDoors.checked;
    if (chkMapBlur) this.config.mapBlurFx = chkMapBlur.checked;
    if (chkVoices) this.config.wastelandVoices = chkVoices.checked;
    if (chkSurrender) this.config.lastStandSurrender = chkSurrender.checked;
    if (chkTheft) this.config.dynamicTheft = chkTheft.checked;
    if (chkVariety) this.config.npcVariety = chkVariety.checked;
    if (chkSmoothArrow) this.config.smoothArrow = chkSmoothArrow.checked;
    if (chkTacticalEnc) this.config.tacticalEncounters = chkTacticalEnc.checked;
    if (chkPartyEquip) this.config.partyEquip = chkPartyEquip.checked;
    if (chkRunSpeed) this.config.runSpeed = chkRunSpeed.checked;
    if (chkSmooth) this.config.smoothScroll = chkSmooth.checked;
    if (selGameSpeed) this.config.gameSpeed = selGameSpeed.value;
    if (selLang) this.config.gameLanguage = selLang.value;
    if (selVoice) {
      const vv = String(selVoice.value || 'match').toLowerCase();
      this.config.voiceLanguage = ['match', 'russian', 'english'].includes(vv) ? vv : 'match';
    }

    const hlKeysSave = [
      { id: 'toggle-hl-items', key: 'hlItems' },
      { id: 'toggle-hl-containers', key: 'hlContainers' },
      { id: 'toggle-hl-empty-cont', key: 'hlEmptyContainers' },
      { id: 'toggle-hl-corpses', key: 'hlCorpses' },
      { id: 'toggle-hl-empty-corp', key: 'hlEmptyCorpses' },
      { id: 'toggle-hl-scenery', key: 'hlScenery' },
      { id: 'toggle-hl-doors', key: 'hlDoors' }
    ];
    hlKeysSave.forEach(({ id, key }) => {
      const el = document.getElementById(id);
      if (el) this.config[key] = el.checked;
    });

    const headerRes = document.getElementById('header-res-pill');
    if (headerRes && this.config.resolution) {
      headerRes.textContent = `${this.isEnglishUI() ? 'GAME:' : 'ИГРА:'} ${this.config.resolution}`;
    }

    const btn = document.getElementById('btn-save-settings');
    if (!silent && btn) btn.textContent = 'СОХРАНЕНИЕ...';

    try {
      if (window.pywebview && window.pywebview.api) {
        // Snapshot each change; rapid UI events must reach Python in the same order.
        const request = { ...this.config, quickSaveChanged: Boolean(this.quickSaveChanged), mouseChanged: Boolean(this.mouseChanged) };
        this._saveQueue = (this._saveQueue || Promise.resolve()).catch(() => null)
          .then(() => window.pywebview.api.save_config(request));
        const res = await this._saveQueue;
        if (res?.status !== 'success') throw new Error(res?.message || 'Save failed');
        if (request.quickSaveChanged && request.autoQuickSave === this.config.autoQuickSave && request.autoQuickSavePage === this.config.autoQuickSavePage) this.quickSaveChanged = false;
        if (request.mouseChanged && request.mouseSensitivity === this.config.mouseSensitivity) this.mouseChanged = false;
        this.config.drs = res.drs;
        this.renderConfigDetails();
      } else throw new Error('WebView2');
      if (!silent) {
        if (window.pipAudio) window.pipAudio.playSwitchSnap();
        if (btn) {
          btn.textContent = this.isEnglishUI() ? 'SAVED' : 'НАСТРОЙКИ СОХРАНЕНЫ';
          setTimeout(() => this.applyLanguageUI(), 1800);
        }
      }
      return true;
    } catch (e) {
      this.applyLanguageUI();
      alert(e.message);
      return false;
    }
  }

  switchSavesProfile(profile) {
    if (!this.isProfileInstalled(profile)) return;
    this.savesProfile = profile;
    document.getElementById('btn-saves-profile-gameplay')?.classList.toggle('active', profile === 'gameplay');
    document.getElementById('btn-saves-profile-hd')?.classList.toggle('active', profile === 'hd');
    this.applyInstalledProfilesUI();
    this.loadSavesInfo();
    if (window.pipAudio) window.pipAudio.playRelayClick();
  }

  async loadSavesInfo() {
    try {
      if (window.pywebview && window.pywebview.api) {
        const saves = await window.pywebview.api.get_saves_info(this.savesProfile);
        this.renderSavesGrid(saves);
      }
    } catch (e) {
      console.warn("Could not load saves info", e);
    }
    this.loadBackupsList();
  }

  renderSavesGrid(saves) {
    const container = document.getElementById('saves-slots-container');
    if (!container || !saves) return;

    container.innerHTML = '';
    saves.forEach(s => {
      const card = document.createElement('div');
      card.className = `save-slot-card ${s.hasData ? 'has-data' : 'is-empty'}`;
      card.style.background = s.hasData ? 'rgba(0, 255, 102, 0.04)' : 'rgba(0, 0, 0, 0.4)';
      card.style.border = s.hasData ? '1px solid rgba(0, 255, 102, 0.35)' : '1px solid var(--border-muted)';
      card.style.borderRadius = '4px';
      card.style.padding = '12px';
      card.style.transition = 'all 0.15s ease';

      card.innerHTML = `
        <div class="save-slot-header" style="display: flex; justify-content: space-between; margin-bottom: 6px;">
          <span style="font-family: var(--font-mono); font-weight: bold; color: var(--phosphor-primary);">[СЛОТ ${s.slot}]</span>
          <span style="color: ${s.hasData ? 'var(--phosphor-bright)' : 'var(--phosphor-dim)'}; font-weight: bold; font-size: 11px;">${s.hasData ? '[● ЗАНЯТ]' : '[○ ПУСТО]'}</span>
        </div>
        <div class="save-slot-name" style="color: ${s.hasData ? '#ffffff' : 'var(--phosphor-dim)'}; font-size: 13px; font-weight: bold; margin: 4px 0; letter-spacing: 0.5px;">${s.title || '[Свободный слот]'}</div>
        <div class="save-slot-meta" style="font-size: 11px; color: var(--phosphor-dim);">${s.timestamp ? `Время: ${s.timestamp} | ${s.size}` : 'Данные отсутствуют'}</div>
      `;
      container.appendChild(card);
    });
  }

  async loadBackupsList() {
    const select = document.getElementById('select-backups-list');
    if (!select) return;
    try {
      if (window.pywebview && window.pywebview.api) {
        const requestedProfile = this.savesProfile;
        const backups = await window.pywebview.api.list_backups(requestedProfile);
        if (requestedProfile !== this.savesProfile) return;
        if (backups && backups.length > 0) {
          select.innerHTML = '';
          backups.forEach(b => {
            const opt = document.createElement('option');
            opt.value = b.fileName;
            opt.textContent = `${b.fileName} (${b.date}, ${b.size})`;
            select.appendChild(opt);
          });
        } else {
          select.replaceChildren(new Option(this.isEnglishUI() ? '(No backups for this profile)' : '(Нет архивов для этого профиля)', ''));
        }
      }
    } catch (e) {
      console.warn("Could not load backups list", e);
    }
  }

  async backupSaves() {
    try {
      if (window.pipAudio) window.pipAudio.playSwitchSnap();
      if (window.pywebview && window.pywebview.api) {
        const res = await window.pywebview.api.backup_saves(this.savesProfile);
        if (res.status === 'success') {
          alert(`Резервная копия сохранений (${this.savesProfile.toUpperCase()}) создана:\nФайл: ${res.zipName}\nРазмер: ${res.sizeKb} КБ (${res.fileCount} файлов)`);
          this.loadBackupsList();
        } else {
          alert(`Ошибка бэкапа: ${res.message}`);
        }
      } else {
        alert(this.isEnglishUI() ? 'The launcher cannot create a save backup here.' : 'Лаунчер не может создать резервную копию в этом режиме.');
      }
    } catch (e) {
      alert(`Ошибка бэкапа: ${e}`);
    }
  }

  async restoreSelectedBackup() {
    const select = document.getElementById('select-backups-list');
    const zipName = select ? select.value : '';
    if (!zipName) {
      alert("Выберите файл архива из списка для восстановления.");
      return;
    }
    const targetLabel = this.savesProfile === 'gameplay' ? 'ULTIMATE / EXPANDED' : 'CANON / CLEAN';
    if (!confirm(`Восстановить сохранения из архива "${zipName}" в профиль ${targetLabel}?\n\nВнимание: перед перезаписью будет автоматически сделан резервный снапшот текущих сохранений.`)) {
      return;
    }
    try {
      if (window.pywebview && window.pywebview.api) {
        const res = await window.pywebview.api.restore_save_backup(zipName, this.savesProfile);
        if (res.status === 'success') {
          alert(res.message);
          this.loadSavesInfo();
        } else {
          alert(`Ошибка восстановления: ${res.message}`);
        }
      }
    } catch (e) {
      alert(`Сбой восстановления: ${e}`);
    }
  }

  openSavesDir() {
    if (window.pywebview && window.pywebview.api) {
      window.pywebview.api.open_saves_folder(this.savesProfile);
    }
  }

  openExternal(url) {
    if (window.pywebview && window.pywebview.api) {
      window.pywebview.api.open_external_url(url);
    } else {
      window.open(url, '_blank');
    }
  }

  async refreshModPassport() {
    const badge = document.getElementById('passport-mode-badge');
    const countEl = document.getElementById('passport-dat-count');
    const preview = document.getElementById('report-passport-preview');
    const profileSel = document.getElementById('report-profile');
    if (!preview) return;

    const profile = profileSel ? profileSel.value : 'Ultimate / Expanded';
    try {
      if (window.pywebview && window.pywebview.api && window.pywebview.api.get_mod_passport) {
        const res = await window.pywebview.api.get_mod_passport(profile);
        if (res && res.status === 'success') {
          if (badge) {
            badge.textContent = res.profileKey === 'canon' ? 'CANON / CLEAN' : 'ULTIMATE / EXPANDED';
            badge.classList.toggle('canon', res.profileKey === 'canon');
          }
          if (countEl) {
            countEl.textContent = `${res.activeCount} МОДОВ (.DAT)`;
          }
          preview.textContent = res.passportText || '';
          return;
        }
      }
      if (badge) badge.textContent = profile.toLowerCase().includes('canon') ? 'CANON / CLEAN' : 'ULTIMATE / EXPANDED';
      if (countEl) countEl.textContent = 'СПИСОК';
      preview.textContent = 'Список активных модов (.dat) собирается автоматически при запуске лаунчера.';
    } catch (e) {
      preview.textContent = `Не удалось прочитать mods_order.txt: ${e.message || e}`;
    }
  }

  async getDiagnosticReportContent() {
    const type = document.getElementById('report-type').value;
    const profile = document.getElementById('report-profile').value;
    const msg = document.getElementById('report-text').value.trim();
    const attachDiag = document.getElementById('report-attach-diag')?.checked ?? true;

    try {
      if (window.pywebview && window.pywebview.api) {
        const res = await window.pywebview.api.generate_diagnostic_report(msg, type, profile, attachDiag);
        if (res.status === 'success') {
          return {
            text: res.reportText,
            path: res.savedPath
          };
        }
      }
    } catch (e) {
      console.warn("Backend diagnostic report failed, falling back to local format", e);
    }

    // Client-side fallback
    const passportPreview = document.getElementById('report-passport-preview')?.textContent || '';
    let text = `[ОТЧЕТ FALLOUT 2 ULTIMATE 2026]\n`;
    text += `Тип: ${type}\n`;
    text += `Профиль: ${profile}\n`;
    text += `Сообщение: ${msg || 'Без пояснений'}\n`;
    if (passportPreview) {
      text += `\n--- СПИСОК ПОДКЛЮЧЁННЫХ МОДОВ ---\n${passportPreview}\n`;
    }
    if (attachDiag) {
      text += `\n--- НАСТРОЙКИ И СИСТЕМА ---\n`;
      text += `Экран: ${window.screen.width}x${window.screen.height} (DPI ${window.devicePixelRatio})\n`;
      text += `Конфиг: ${this.config.resolution} (${this.config.mode}, ${this.config.scale}, ${this.config.filtering})\n`;
    }
    return { text, path: null };
  }

  async submitBugReport() {
    const msg = document.getElementById('report-text').value.trim();
    if (!msg) {
      alert("Пожалуйста, напишите пару слов о найденном баге или предложении перед отправкой.");
      return;
    }

    if (window.pipAudio) window.pipAudio.playSwitchSnap();
    
    const diag = await this.getDiagnosticReportContent();
    navigator.clipboard.writeText(diag.text);
    
    let alertMsg = "Отчёт об ошибке сформирован и скопирован в буфер обмена!";
    if (diag.path) {
      alertMsg += `\nФайл отчёта сохранён на диск: ${diag.path}`;
    }
    alertMsg += "\nСейчас откроется Telegram-бот поддержки для отправки отчёта.";
    alert(alertMsg);
    this.openExternal("https://t.me/fallout2_ult_support_bot");
  }

  async copyReportToClipboard() {
    const diag = await this.getDiagnosticReportContent();
    navigator.clipboard.writeText(diag.text);
    let alertMsg = "Отчёт об ошибке скопирован в буфер обмена!\nВы можете вставить его в Telegram, Discord или комментарии Boosty.";
    if (diag.path) {
      alertMsg += `\n\nТакже отчет сохранен в файл: ${diag.path}`;
    }
    alert(alertMsg);
  }

  async runSmartHealthCheck(renderDetails = false) {
    const quickBanner = document.getElementById('quick-health-banner');
    const quickIcon = document.getElementById('quick-health-icon');
    const quickTitle = document.getElementById('quick-health-title');
    const quickDesc = document.getElementById('quick-health-desc');
    const quickIsolateBtn = document.getElementById('btn-quick-isolate');

    const badge = document.getElementById('smart-health-badge');
    const isolateBtn = document.getElementById('btn-isolate-conflicts');
    const resultsContainer = document.getElementById('smart-health-results');

    if (!window.pywebview || !window.pywebview.api || !window.pywebview.api.check_smart_health) {
      if (quickDesc) quickDesc.textContent = "Нет связи с лаунчером";
      return;
    }

    try {
      const res = await window.pywebview.api.check_smart_health();
      if (res.status === 'success') {
        // 1. Update quick banner on Launch screen
        if (quickBanner) {
          quickBanner.className = 'quick-health-bar ' + res.overall;
        }
        if (quickIcon) {
          quickIcon.textContent = res.overall === 'ok' ? '[✓]' : res.overall === 'warning' ? '[!]' : '[✗]';
        }
        if (quickTitle) {
          quickTitle.textContent = this.isEnglishUI() ? res.overall.toUpperCase() : ({ok:'ГОТОВО', warning:'ПРОВЕРЬТЕ ФАЙЛЫ', critical:'ОШИБКА'})[res.overall];
        }
        if (quickDesc) {
          if (res.overall === 'ok') {
            quickDesc.textContent = 'Архивы на месте. Запись доступна.';
          } else if (res.overall === 'warning') {
            quickDesc.textContent = res.has_foreign_mods 
              ? 'Найдены лишние скрипты (' + res.foreign_count + ' шт.) от старых модов.' 
              : 'Есть мелкие замечания по папке игры.';
          } else {
            quickDesc.textContent = 'Есть серьёзные ошибки! Проверьте папку игры.';
          }
        }
        if (quickDesc && this.isEnglishUI()) quickDesc.textContent = res.overall === 'ok' ? 'Archives present. Write access granted.' : 'Check diagnostics.';
        if (res.write_blocked && res.overall !== 'critical') {
          if (quickTitle) quickTitle.textContent = this.isEnglishUI() ? 'READ ONLY' : 'ТОЛЬКО ЧТЕНИЕ';
          if (quickDesc) quickDesc.textContent = this.isEnglishUI()
            ? 'Game or update active, or process check unavailable.'
            : 'Игра запущена, идёт обновление или проверка процессов недоступна.';
        }
        if (quickIsolateBtn) {
          quickIsolateBtn.style.display = res.has_foreign_mods && !res.write_blocked ? 'inline-block' : 'none';
        }

        // 2. Update Doctor section badge and isolate button
        if (badge) {
          badge.style.display = 'inline-block';
          badge.textContent = res.overall === 'ok' ? 'OK' : res.overall === 'warning' ? 'ВНИМАНИЕ' : 'БЛОКИРОВКА';
          badge.className = res.overall === 'ok' ? 'badge badge-canon' : 'badge badge-warning';
        }
        if (isolateBtn) {
          isolateBtn.style.display = res.has_foreign_mods ? 'inline-block' : 'none';
        }

        // 3. Render detailed audit cards if requested or in doctor view
        if (resultsContainer && (renderDetails || resultsContainer.style.display === 'block')) {
          resultsContainer.style.display = 'block';
          let html = '';
          res.checks.forEach(c => {
            const bClass = c.status === 'ok' ? 'badge-ok' : c.status === 'warning' ? 'badge-warn' : c.status === 'critical' ? 'badge-crit' : 'badge-ok';
            html += '<div class="health-audit-item ' + c.status + '">';
            html += '<div class="health-audit-header">';
            html += '<span class="health-audit-name">' + c.title + '</span>';
            html += '<span class="health-audit-badge ' + bClass + '">' + c.badge + '</span>';
            html += '</div>';
            html += '<div class="health-audit-msg">' + c.message + '</div>';
            html += '</div>';
          });
          resultsContainer.innerHTML = html;
        }
      }
    } catch (err) {
      console.warn('Smart health check failed:', err);
    }
  }

  async runIntegrityCheck() {
    const btn = document.getElementById('btn-run-integrity');
    const badge = document.getElementById('integrity-badge');
    const results = document.getElementById('integrity-results');
    if (!btn || !results) return;

    if (window.pipAudio) window.pipAudio.playSwitchSnap();

    btn.disabled = true;
    btn.textContent = '⏳ ПРОВЕРКА ФАЙЛОВ...';
    results.style.display = 'block';
    results.innerHTML = '<div style="color: var(--pip-green);">Проверяем архивы и файлы игры...</div>';

    try {
      if (window.pywebview && window.pywebview.api && window.pywebview.api.verify_integrity) {
        const res = await window.pywebview.api.verify_integrity();
        if (res.status === 'success') {
          let html = `<div style="margin-bottom: 6px; font-weight: bold; color: ${res.overall === 'ok' ? '#00ff66' : '#ffb000'};">`;
          html += `ИТОГ: ${res.passed} из ${res.total} файлов в порядке (Отличия INI: ${res.custom || 0}, Ошибок: ${res.failed}, Не найдено: ${res.missing})</div>`;
          res.details.forEach(item => {
            const color = item.status === 'ok' ? '#00ff66' : ['custom', 'missing'].includes(item.status) ? '#ffb000' : '#ff3333';
            const icon = item.status === 'ok' ? '✓' : item.status === 'custom' ? '≠' : item.status === 'missing' ? '?' : '✗';
            html += `<div style="color: ${color}; margin-top: 2px;">${icon} [${item.name}]: ${item.message}</div>`;
          });
          results.innerHTML = html;
          if (badge) {
            badge.style.display = 'inline-block';
            badge.textContent = res.overall === 'ok' ? 'ВСЁ В ПОРЯДКЕ' : res.failed || res.missing ? 'ЕСТЬ ОШИБКИ' : 'НАСТРОЙКИ ИЗМЕНЕНЫ';
            badge.className = res.overall === 'ok' ? 'badge badge-canon' : 'badge badge-warning';
          }
        } else {
          results.innerHTML = `<div style="color: #ff3333;">Ошибка: ${res.message}</div>`;
        }
      } else {
        results.innerHTML = '<div style="color: #00ff66;">✓ Запустите приложение лаунчера (EXE), чтобы проверить файлы на диске.</div>';
      }
    } catch (e) {
      results.innerHTML = `<div style="color: #ff3333;">Ошибка при проверке: ${e.message}</div>`;
    } finally {
      btn.disabled = false;
      btn.textContent = 'ПРОВЕРИТЬ ФАЙЛЫ ЕЩЁ РАЗ';
      if (window.pipAudio) window.pipAudio.playRelayClick();
    }
  }

  async checkForUpdatesOnStartup() {
    if (this._updateCheckedOnce) return;
    this._updateCheckedOnce = true;

    const btn = document.getElementById('btn-update-action');
    if (btn && !btn.dataset.bound) {
      btn.dataset.bound = '1';
      btn.addEventListener('click', () => this.handleUpdateAction());
    }

    const manualBtn = document.getElementById('btn-manual-check-update');
    if (manualBtn && !manualBtn.dataset.bound) {
      manualBtn.dataset.bound = '1';
      manualBtn.addEventListener('click', () => this.handleManualUpdateCheck());
    }

    const verScreen = document.getElementById('build-version-screen');
    if (verScreen && !verScreen.dataset.bound) {
      verScreen.dataset.bound = '1';
      verScreen.addEventListener('click', () => {
        if (window.pipAudio) window.pipAudio.playRelayClick();
        const st = this._lastUpdateState || {};
        if (['available', 'downloading', 'paused', 'verifying', 'installing', 'restarting', 'done'].includes(st.phase)) {
          this.switchView('launch');
          const banner = document.getElementById('update-banner');
          if (banner) banner.scrollIntoView({ behavior: 'smooth', block: 'nearest' });
        } else {
          this.switchView('feedback');
          const targetBtn = document.getElementById('btn-manual-check-update');
          if (targetBtn) targetBtn.focus({ preventScroll: false });
        }
      });
    }

    const manualStatus = document.getElementById('manual-update-status');
    const en = this.isEnglishUI();

    if (!window.pywebview || !window.pywebview.api || !window.pywebview.api.check_for_updates) {
      this.renderBuildVersionScreen(null, '');
      return;
    }
    try {
      if (window.pywebview.api.get_app_version) {
        const curVer = await window.pywebview.api.get_app_version();
        this._currentAppVersion = curVer;
        this.renderBuildVersionScreen(null, curVer);
        if (manualStatus) {
          manualStatus.textContent = en ? `Build version: v${curVer}` : `Версия сборки: v${curVer}`;
        }
      }
      const st = await window.pywebview.api.check_for_updates();
      if (st && st.current_version) this._currentAppVersion = st.current_version;
      this.renderUpdateBanner(st);
      this.renderBuildVersionScreen(st, this._currentAppVersion);
      if (manualStatus && st) {
        this.renderManualUpdateStatus(st);
      }
    } catch (e) {
      this.renderBuildVersionScreen({ offline: true, current_version: this._currentAppVersion || '' }, this._currentAppVersion);
    }
  }

  renderBuildVersionScreen(st, fallbackVer) {
    const screen = document.getElementById('build-version-screen');
    const kicker = document.getElementById('build-version-kicker');
    const valueEl = document.getElementById('build-version-value');
    const stateEl = document.getElementById('build-version-state');
    if (!screen || !valueEl || !stateEl) return;

    const en = this.isEnglishUI();
    const rawVer = (st && st.current_version) || fallbackVer || this._currentAppVersion || '';
    const verLabel = rawVer ? `v${rawVer}` : 'v—';
    const nextVer = (st && st.latest_version) || '';

    screen.classList.remove('is-update', 'is-muted', 'is-error');
    if (kicker) kicker.textContent = en ? 'BUILD / UWE' : 'СБОРКА / UWE';

    if (!st) {
      if (!rawVer) {
        valueEl.textContent = 'v—';
        stateEl.textContent = en ? 'STANDBY' : 'ОЖИДАНИЕ';
        screen.classList.add('is-muted');
        screen.title = en ? 'Game and launcher version (no updater API).' : 'Версия игры и лаунчера (API обновления недоступен).';
      } else {
        valueEl.textContent = verLabel;
        stateEl.textContent = en ? 'CHECKING' : 'ПРОВЕРКА';
        screen.title = en ? `Installed version ${verLabel}. Checking GitHub Releases...` : `Установлена ${verLabel}. Проверка обновлений на GitHub...`;
      }
      return;
    }

    if (st.phase === 'done') {
      const doneVer = nextVer || rawVer;
      valueEl.textContent = doneVer ? `v${doneVer}` : verLabel;
      stateEl.textContent = en ? 'UPDATED' : 'ОБНОВЛЕНО';
      screen.title = en ? 'Update installed. Ready to play.' : 'Обновление установлено. Можно играть.';
    } else if (st.phase === 'available' && nextVer) {
      valueEl.textContent = `${verLabel}→v${nextVer}`;
      stateEl.textContent = en ? 'UPDATE' : 'ОБНОВИТЬ';
      screen.classList.add('is-update');
      screen.title = en
        ? `Update v${nextVer} available (installed ${verLabel}). Click to open banner.`
        : `Доступна версия v${nextVer} (установлена ${verLabel}). Нажмите, чтобы перейти к обновлению.`;
    } else if (st.phase === 'downloading') {
      const pct = Math.round(Math.min(100, Math.max(0, st.percent || 0)));
      valueEl.textContent = nextVer ? `${verLabel}→v${nextVer}` : verLabel;
      stateEl.textContent = `${pct}%`;
      screen.classList.add('is-update');
    } else if (st.phase === 'paused') {
      valueEl.textContent = nextVer ? `${verLabel}→v${nextVer}` : verLabel;
      stateEl.textContent = en ? 'PAUSED' : 'ПАУЗА';
      screen.classList.add('is-update');
    } else if (['verifying', 'installing', 'restarting'].includes(st.phase)) {
      valueEl.textContent = nextVer ? `v${nextVer}` : verLabel;
      stateEl.textContent = en ? 'INSTALL' : 'УСТАНОВКА';
      screen.classList.add('is-update');
    } else if (st.phase === 'error') {
      valueEl.textContent = verLabel;
      stateEl.textContent = en ? 'ERROR' : 'ОШИБКА';
      screen.classList.add('is-error');
      screen.title = st.error || (en ? 'Update error. Click to inspect.' : 'Ошибка обновления. Нажмите для проверки.');
    } else if (st.denied) {
      valueEl.textContent = verLabel;
      stateEl.textContent = '401/403';
      screen.classList.add('is-muted');
      screen.title = en ? 'GitHub access denied or rate limited. You can play offline.' : 'Доступ к GitHub закрыт или лимит запросов. Можно играть без сети.';
    } else if (st.offline) {
      valueEl.textContent = verLabel;
      stateEl.textContent = en ? 'OFFLINE' : 'ОФФЛАЙН';
      screen.classList.add('is-muted');
      screen.title = en ? `Installed ${verLabel} (GitHub unreachable). Click to retry.` : `Установлена ${verLabel} (нет связи с GitHub). Нажмите, чтобы проверить снова.`;
    } else if (st.no_release) {
      valueEl.textContent = verLabel;
      stateEl.textContent = en ? 'NO REL.' : 'БЕЗ РЕЛ.';
      screen.classList.add('is-muted');
      screen.title = en ? `Installed ${verLabel} (no published GitHub Release yet).` : `Установлена ${verLabel} (онлайн-релиз на GitHub ещё не опубликован).`;
    } else {
      valueEl.textContent = verLabel;
      stateEl.textContent = en ? 'CURRENT' : 'АКТУАЛЬНО';
      screen.title = en ? `Up to date: ${verLabel}. Click to check again.` : `Установлена последняя версия: ${verLabel}. Нажмите для проверки.`;
    }
  }

  renderManualUpdateStatus(st) {
    const manualStatus = document.getElementById('manual-update-status');
    if (!manualStatus || !st) return;
    const en = this.isEnglishUI();
    const curVer = st.current_version || '1.0.0';
    if (st.phase === 'available') {
      manualStatus.style.color = 'var(--pip-green)';
      manualStatus.textContent = en
        ? `Update available: v${st.latest_version} (installed v${curVer}). See Launch tab banner.`
        : `Доступно обновление: v${st.latest_version} (установлена v${curVer}). Баннер открыт на вкладке «Запуск».`;
    } else if (st.phase === 'error') {
      manualStatus.style.color = 'var(--amber-primary)';
      manualStatus.textContent = st.error;
    } else if (st.denied) {
      manualStatus.style.color = 'var(--amber-primary)';
      manualStatus.textContent = en ? '401/403 · Access denied or rate limited. Play offline.' : '401/403 · Доступ закрыт или исчерпан лимит. Можно играть без сети.';
    } else if (st.offline) {
      manualStatus.style.color = 'var(--amber-primary)';
      manualStatus.textContent = en
        ? `Installed: v${curVer} (GitHub unreachable / offline).`
        : `Установлена v${curVer} (нет связи с GitHub / оффлайн).`;
    } else if (st.no_release) {
      manualStatus.style.color = 'var(--phosphor-dim)';
      manualStatus.textContent = en
        ? `Installed: v${curVer} (no GitHub Release published yet).`
        : `Установлена v${curVer} (релиз на GitHub ещё не опубликован).`;
    } else {
      manualStatus.style.color = 'var(--pip-green)';
      manualStatus.textContent = en
        ? `Installed: v${curVer} (up to date).`
        : `Установлена последняя версия: v${curVer}.`;
    }
  }

  async handleManualUpdateCheck() {
    if (!window.pywebview || !window.pywebview.api || !window.pywebview.api.check_for_updates) return;
    if (window.pipAudio) window.pipAudio.playRelayClick();
    const manualStatus = document.getElementById('manual-update-status');
    const en = this.isEnglishUI();
    if (manualStatus) {
      manualStatus.style.color = 'var(--phosphor-dim)';
      manualStatus.textContent = en ? 'Checking GitHub Releases...' : 'Проверка обновлений на GitHub...';
    }
    try {
      const st = await window.pywebview.api.check_for_updates();
      if (st && st.current_version) this._currentAppVersion = st.current_version;
      this.renderUpdateBanner(st);
      this.renderManualUpdateStatus(st);
      this.renderBuildVersionScreen(st, this._currentAppVersion);
    } catch (e) {
      if (manualStatus) {
        manualStatus.style.color = 'var(--amber-primary)';
        manualStatus.textContent = en ? 'Update check failed.' : 'Ошибка проверки обновлений.';
      }
    }
  }

  async handleUpdateAction() {
    if (!window.pywebview || !window.pywebview.api) return;
    if (window.pipAudio) window.pipAudio.playRelayClick();

    const cur = this._lastUpdateState || {};
    if (cur.phase === 'downloading') {
      const st = await window.pywebview.api.pause_game_update();
      this.renderUpdateBanner(st);
      this.startUpdatePolling();
      return;
    }

    const st = await window.pywebview.api.start_game_update();
    this.renderUpdateBanner(st);
    this.startUpdatePolling();
  }

  startUpdatePolling() {
    this.stopUpdatePolling();
    this._updatePollTimer = setInterval(async () => {
      if (!window.pywebview || !window.pywebview.api) return;
      try {
        const st = await window.pywebview.api.get_update_status();
        this.renderUpdateBanner(st);
        if (['paused', 'done', 'error', 'up_to_date'].includes(st.phase)) {
          this.stopUpdatePolling();
        }
      } catch (e) {
        this.stopUpdatePolling();
      }
    }, 300);
  }

  stopUpdatePolling() {
    if (this._updatePollTimer) {
      clearInterval(this._updatePollTimer);
      this._updatePollTimer = null;
    }
  }

  renderUpdateBanner(st) {
    if (!st) return;
    this._lastUpdateState = st;
    if (st.current_version) this._currentAppVersion = st.current_version;
    if (st.phase === 'done' && st.latest_version) this._currentAppVersion = st.latest_version;
    this.renderBuildVersionScreen(st, this._currentAppVersion);
    const banner = document.getElementById('update-banner');
    if (!banner) return;

    const en = this.isEnglishUI();
    if (st.phase === 'unavailable' || st.phase === 'up_to_date' || st.phase === 'idle' || st.phase === 'checking') {
      banner.style.display = 'none';
      return;
    }

    banner.style.display = 'block';
    banner.classList.toggle('is-error', st.phase === 'error');

    const heading = document.getElementById('update-banner-heading');
    const verBadge = document.getElementById('update-version-badge');
    const sizeLabel = document.getElementById('update-size-label');
    const changelogLine = document.getElementById('update-changelog-line');
    const btn = document.getElementById('btn-update-action');
    const progWrap = document.getElementById('update-progress-wrap');
    const progBar = document.getElementById('update-progress-bar');
    const statusText = document.getElementById('update-status-text');
    const percentText = document.getElementById('update-percent-text');

    if (verBadge) verBadge.textContent = `v${st.latest_version || st.current_version}`;
    if (sizeLabel && st.total_bytes > 0) {
      sizeLabel.textContent = `(${(st.total_bytes / (1024 * 1024)).toFixed(1)} MB)`;
    }
    if (changelogLine) {
      changelogLine.textContent = st.error
        ? st.error
        : (st.changelog || (en ? 'Game update ready to install.' : 'Обновление готово к загрузке.'));
    }

    const showProg = ['downloading', 'paused', 'verifying', 'installing', 'restarting', 'done'].includes(st.phase) || st.has_partial;
    if (progWrap) progWrap.style.display = showProg ? 'block' : 'none';
    if (progBar) progBar.style.width = `${Math.min(100, Math.max(0, st.percent || 0))}%`;
    if (percentText) percentText.textContent = `${(st.percent || 0).toFixed(1)}%`;

    if (heading) {
      if (st.phase === 'done') heading.textContent = en ? 'UPDATE INSTALLED' : 'ОБНОВЛЕНИЕ УСТАНОВЛЕНО';
      else if (st.phase === 'error') heading.textContent = en ? 'UPDATE ERROR' : 'ОШИБКА ОБНОВЛЕНИЯ';
      else heading.textContent = en ? 'GAME UPDATE AVAILABLE' : 'ДОСТУПНО ОБНОВЛЕНИЕ ИГРЫ';
    }

    if (statusText) {
      const doneMB = ((st.downloaded_bytes || 0) / (1024 * 1024)).toFixed(1);
      const totMB = ((st.total_bytes || 0) / (1024 * 1024)).toFixed(1);
      if (st.phase === 'downloading') {
        statusText.textContent = `${en ? 'Downloading' : 'Скачивание'}: ${doneMB} / ${totMB} MB (${st.speed_mbps || 0} MB/s)`;
      } else if (st.phase === 'paused') {
        statusText.textContent = `${en ? 'Paused (resume ready)' : 'Пауза (можно продолжить)'}: ${doneMB} / ${totMB} MB`;
      } else if (st.phase === 'verifying') {
        statusText.textContent = en ? 'Verifying SHA-256...' : 'Проверка целостности файлов...';
      } else if (st.phase === 'installing') {
        statusText.textContent = en ? 'Installing update (saves protected)...' : 'Установка обновления (сейвы защищены)...';
      } else if (st.phase === 'restarting') {
        statusText.textContent = en ? 'Restarting launcher...' : 'Перезапуск лаунчера...';
      } else if (st.phase === 'done') {
        statusText.textContent = en ? 'Ready to play!' : 'Готово! Можно запускать игру.';
      } else if (st.has_partial) {
        statusText.textContent = `${en ? 'Saved progress' : 'Сохранена докачка'}: ${doneMB} / ${totMB} MB`;
      }
    }

    if (btn) {
      btn.classList.remove('is-pause');
      btn.disabled = false;
      if (st.phase === 'downloading') {
        btn.textContent = en ? 'PAUSE' : 'ПАУЗА';
        btn.classList.add('is-pause');
      } else if (st.phase === 'paused' || (st.phase === 'available' && st.has_partial)) {
        btn.textContent = en ? 'RESUME UPDATE' : 'ПРОДОЛЖИТЬ ДОКАЧКУ';
      } else if (['verifying', 'installing', 'restarting'].includes(st.phase)) {
        btn.textContent = en ? 'INSTALLING...' : 'УСТАНОВКА...';
        btn.disabled = true;
      } else if (st.phase === 'done') {
        btn.textContent = en ? 'UPDATED ✓' : 'ОБНОВЛЕНО ✓';
        btn.disabled = true;
      } else if (st.phase === 'error') {
        btn.textContent = en ? 'RETRY' : 'ПОВТОРИТЬ';
      } else {
        btn.textContent = en ? 'UPDATE GAME' : 'ОБНОВИТЬ ИГРУ';
      }
    }
  }
}

document.addEventListener('DOMContentLoaded', () => {
  window.app = new LauncherApp();
});
