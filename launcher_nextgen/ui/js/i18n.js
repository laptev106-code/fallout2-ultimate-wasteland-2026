/**
 * Fallout 2: Author's Build 2026 // Bilingual UI Dictionary & Switcher (RU / EN)
 * Translates visible launcher labels without modifying element IDs, CSS, or option values.
 */
(function () {
  const TEXT_BY_SELECTOR = {
    // Header & Sidebar
    '.brand-section > span:last-child': {
      ru: '// АВТОРСКАЯ СБОРКА 2026',
      en: '// AUTHOR BUILD 2026'
    },
    '.header-status-pills .status-pill:first-child span:last-child': {
      ru: 'ДВИЖОК: SFALL 5.1.5.1',
      en: 'ENGINE: SFALL 5.1.5.1'
    },
    '.nav-item[data-view="launch"] span:last-child': { ru: 'ЗАПУСК ИГРЫ', en: 'LAUNCH GAME' },
    '.nav-item[data-view="settings"] span:last-child': { ru: 'НАСТРОЙКИ ИГРЫ', en: 'GAME SETTINGS' },
    '.nav-item[data-view="saves"] span:last-child': { ru: 'СОХРАНЕНИЯ', en: 'SAVEGAMES' },
    '.nav-item[data-view="feedback"] span:last-child': { ru: 'СВЯЗЬ И БАГ-РЕПОРТ', en: 'SUPPORT & FEEDBACK' },
    '.nav-item[data-view="changelog"] span:last-child': { ru: 'ЖУРНАЛ ИЗМЕНЕНИЙ', en: 'CHANGELOG' },

    // Launch View
    '#view-launch .profile-card:nth-child(1) .profile-subtitle': {
      ru: 'RPU v28 + баланс EcCo + авторские моды (sFall 5.1.5.1)',
      en: 'RPU v28 + EcCo Balance + Custom Modules (sFall 5.1.5.1)'
    },
    '#view-launch .profile-card:nth-child(1) .story-lead': {
      ru: 'Расширенный режим со всеми модами и переработанным балансом.',
      en: 'Expanded edition with all active modules and rebalanced progression.'
    },
    '#view-launch .profile-card:nth-child(1) .story-tail': {
      ru: 'Перевод без цензуры 1С — в духе классики 1998 года.',
      en: 'Uncensored classic 1998 Fallout 2 tone and strict Black Isle canon.'
    },
    '#btn-launch-gameplay span': {
      ru: '▶ ЗАПУСК ULTIMATE / EXPANDED',
      en: '▶ LAUNCH ULTIMATE / EXPANDED'
    },
    '#view-launch .profile-card:nth-child(2) .profile-badge-overlay': {
      ru: 'RPU БЕЗ ECCO // CANON & CLEAN',
      en: 'RPU NO ECCO // CANON & CLEAN'
    },
    '#view-launch .profile-card:nth-child(2) .profile-title': {
      ru: 'CANON / CLEAN (КЛАССИКА)',
      en: 'CANON / CLEAN (CLASSIC)'
    },
    '#view-launch .profile-card:nth-child(2) .profile-subtitle': {
      ru: 'Чистый RPU v28 без EcCo и экспериментальных модов',
      en: 'Pure RPU v28 without EcCo or experimental gameplay mods'
    },
    '#view-launch .profile-card:nth-child(2) .story-lead': {
      ru: 'Оригинальный баланс Fallout 2 на базе Restoration Project.',
      en: 'Original 1998 Fallout 2 balance on top of Restoration Project Updated.'
    },
    '#view-launch .profile-card:nth-child(2) .profile-story p:nth-child(2)': {
      ru: 'Исправления багов оригинала, перевод 18+ без цензуры, 248 говорящих голов, музыка 44.1 кГц и базовые удобства (колесо мыши, подсветка по Shift). Без экономики EcCo, крафта, Last Stand, живых голосов и нового воровства.',
      en: '1,200+ bugfixes, uncensored dialogue, 248 talking heads, 44.1 kHz soundtrack, and basic QoL (mouse wheel, Shift item highlight). Excludes EcCo economy, crafting, Last Stand, Wasteland Voices, and Dynamic Theft.'
    },
    '#view-launch .profile-card:nth-child(2) .profile-story p:nth-child(3)': {
      ru: 'Для тех, кто хочет классический баланс 1998 года без лишних усложнений.',
      en: 'For players who want authentic 1998 rules and economy.'
    },
    '#view-launch .profile-card:nth-child(2) .profile-story p:nth-child(4)': {
      ru: 'Внимание: dustlight.exe (Fallout 2 CE) не исполняет sFall-модули (.int) и не читает ddraw.ini — для полного набора правок запускайте профиль из лаунчера (fallout2.exe).',
      en: 'Note: dustlight.exe (Fallout 2 CE) does not run sFall scripts (.int) or ddraw.ini — launch from the launcher (fallout2.exe) for all fixes.'
    },
    '#btn-launch-hd span': {
      ru: '▶ ЗАПУСК CANON / CLEAN',
      en: '▶ LAUNCH CANON / CLEAN'
    },
    '.qol-panel-title span:last-child': {
      ru: 'БЫСТРЫЕ НАСТРОЙКИ ИГРЫ (ДЛЯ ОБОИХ РЕЖИМОВ)',
      en: 'QUICK GAMEPLAY TOGGLES (BOTH PROFILES)'
    },

    // Quick QoL toggles
    '#quick-toggle-alwaysrun ~ .qol-label-desc .qol-label-text': { ru: 'Всегда бегать (Auto-Run)', en: 'Always Run (Auto-Run)' },
    '#quick-toggle-alwaysrun ~ .qol-label-desc .qol-subtext': {
      ru: 'Персонаж передвигается бегом по умолчанию без удержания Shift',
      en: 'Character runs by default without holding Shift'
    },
    '#quick-toggle-autoreload ~ .qol-label-desc .qol-label-text': { ru: 'Автоперезарядка оружия', en: 'Post-Combat Auto-Reload' },
    '#quick-toggle-autoreload ~ .qol-label-desc .qol-subtext': {
      ru: 'Автоматически пополняет боезапас из рюкзака после окончания боя',
      en: 'Automatically reloads equipped weapons from inventory after combat ends'
    },
    '#quick-toggle-hl-master ~ .qol-label-desc .qol-label-text': { ru: 'Подсветка предметов (Shift / Caps)', en: 'Item Highlighting (Shift / Caps)' },
    '#quick-toggle-hl-master ~ .qol-label-desc .qol-subtext': {
      ru: 'Цветные контуры предметов, сундуков и тел при зажатом Shift',
      en: 'Color outlines for items, containers, and corpses when holding Shift'
    },
    '#quick-toggle-hl-checklos ~ .qol-label-desc .qol-label-text': { ru: 'Линия видимости', en: 'Line of Sight Check' },
    '#quick-toggle-hl-checklos ~ .qol-label-desc .qol-subtext': {
      ru: 'Честный режим: скрывать подсветку за глухими стенами без рентгена',
      en: 'Hide highlights behind solid walls instead of X-ray vision'
    },
    '#quick-toggle-hl-critters ~ .qol-label-desc .qol-label-text': { ru: 'Враги и существа заранее (Shift / Caps)', en: 'Pre-Combat Critter Outlines' },
    '#quick-toggle-hl-critters ~ .qol-label-desc .qol-subtext': {
      ru: 'Оранжевый контур живых целей в прямой видимости ещё до начала боя',
      en: 'Orange outlines on visible targets before combat begins'
    },
    '#quick-toggle-qol-clickoutside ~ .qol-label-desc .qol-label-text': {
      ru: 'Закрытие инвентаря кликом вне окна',
      en: 'Click Outside Closes Loot/Inventory'
    },
    '#quick-toggle-qol-clickoutside ~ .qol-label-desc .qol-subtext': {
      ru: 'Клик в свободную область экрана закрывает инвентарь или сундук',
      en: 'Clicking outside the inventory or container panel closes it cleanly'
    },
    '#quick-toggle-temple-tutorial ~ .qol-label-desc .qol-label-text': {
      ru: 'Обучение в Храме Испытаний',
      en: 'Temple of Trials Tutorial Hints'
    },
    '#quick-toggle-temple-tutorial ~ .qol-label-desc .qol-subtext': {
      ru: 'Подсказки старейшин в храме по тактике боя, ловушкам и выживанию',
      en: 'Starter survival, combat, and trap hints in the Temple of Trials'
    },

    // Catalog filters
    '.filter-pill[data-filter="КВЕСТЫ"]': { ru: 'КВЕСТЫ И МИР', en: 'QUESTS & WORLD' },
    '.filter-pill[data-filter="ВИЗУАЛ"]': { ru: 'ВИЗУАЛ И АНИМАЦИИ', en: 'VISUALS & ANIM' },
    '.filter-pill[data-filter="СПУТНИКИ"]': { ru: 'НАПАРНИКИ', en: 'COMPANIONS' },
    '.filter-pill[data-filter="ГЕЙМПЛЕЙ"]': { ru: 'ГЕЙМПЛЕЙ И УДОБСТВО', en: 'GAMEPLAY & QOL' },
    '.filter-pill[data-filter="КОМЬЮНИТИ"]': { ru: 'КОМЬЮНИТИ (ФОКС)', en: 'FOXX TRIBUTE' },
    '.filter-pill[data-filter="ТЕСТИРУЕТСЯ"]': { ru: '[✓] ТЕСТИРУЮТСЯ (ВКЛЮЧЕНЫ)', en: '[✓] ACTIVE · TESTING' },
    '.filter-pill[data-filter="В ПЛАНАХ"]': { ru: '[◷] В ПЛАНАХ (НЕ ВКЛЮЧЕНЫ)', en: '[◷] PLANNED (INACTIVE)' },
    '.filter-pill[data-filter="ЗВУК"]': { ru: 'ЗВУК 44.1 КГЦ', en: 'AUDIO 44.1 KHZ' },
    '.filter-pill[data-filter="ДВИЖОК"]': { ru: 'ДВИЖОК И ЯДРО', en: 'ENGINE & CORE' },
    '.filter-pill[data-filter="ПЕРЕВОД"]': { ru: 'ПЕРЕВОД 18+', en: 'LOCALIZATION' },

    // Settings View Section Titles & Key Controls
    '#view-settings .section-box:nth-child(1) .section-title': { ru: 'ДИСПЛЕЙ И ВИДЕОРЕЖИМ', en: 'DISPLAY & VIDEO MODE' },
    '#view-settings .section-box:nth-child(1) .section-desc': { ru: 'Настройки сразу сохраняются в конфигах игры.', en: 'Changes are saved directly to game INI files.' },
    '#view-settings .section-box:nth-child(2) .section-title': { ru: 'ЗВУК И МУЗЫКАЛЬНЫЙ БАЛАНС', en: 'AUDIO & MUSIC VOLUME' },
    '#view-settings .section-box:nth-child(2) .section-desc': { ru: 'Громкость музыки Марка Моргана (44.1 кГц) и игровых звуков.', en: 'Mark Morgan 44.1 kHz ambient music and sound effects.' },
    '#view-settings .section-box:nth-child(3) .section-title': { ru: 'ИГРОВОЙ ПРОЦЕСС И УДОБСТВО', en: 'GAMEPLAY, LANGUAGE & QOL' },
    '#view-settings .section-box:nth-child(3) .section-desc': { ru: 'Язык игры, скорость и удобные настройки.', en: 'Game language, pacing, and quality-of-life options.' },
    '#view-settings .section-box:nth-child(4) .section-title': { ru: 'ПОДСВЕТКА ПРЕДМЕТОВ И ВРАГОВ (Shift / Caps Lock)', en: 'OBJECT & ENEMY HIGHLIGHTING (Shift / Caps Lock)' },
    '#view-settings .section-box:nth-child(4) .section-desc': { ru: 'Что именно подсвечивать на земле, в ящиках и во время боя.', en: 'Choose which objects and targets highlight on maps and in combat.' },
    '#view-settings .section-box:nth-child(5) .section-title': { ru: 'ПАМЯТКА ПО УПРАВЛЕНИЮ И ГОРЯЧИМ КЛАВИШАМ', en: 'CONTROLS & HOTKEYS CHEATSHEET' },
    '#btn-save-settings': { ru: '💾 СОХРАНИТЬ И ПРИМЕНИТЬ НАСТРОЙКИ', en: '💾 SAVE & APPLY SETTINGS' },
    '.settings-autosave-hint': { ru: 'Изменения применяются автоматически', en: 'Changes are auto-saved on edit' },

    // Settings language selector labels
    '#label-game-language-title': { ru: 'ЯЗЫК ИГРЫ И ЛАУНЧЕРА (RU / EN):', en: 'GAME & LAUNCHER LANGUAGE (RU / EN):' },
    '#label-game-language-hint': {
      ru: 'Переключает язык диалогов в самой игре (fallout2.cfg) и интерфейс лаунчера.',
      en: 'Switches in-game text/dialogue language (fallout2.cfg) and the launcher UI.'
    },

    // Saves View
    '#btn-saves-profile-gameplay': { ru: 'РЕЖИМ: ULTIMATE / EXPANDED', en: 'PROFILE: ULTIMATE / EXPANDED' },
    '#btn-saves-profile-hd': { ru: 'РЕЖИМ: CANON / CLEAN', en: 'PROFILE: CANON / CLEAN' },
    '#btn-backup-saves': { ru: '📦 СОЗДАТЬ РЕЗЕРВНУЮ КОПИЮ (ZIP)', en: '📦 CREATE BACKUP ARCHIVE (ZIP)' },
    '#btn-open-saves-dir': { ru: '📂 ОТКРЫТЬ ПАПКУ СОХРАНЕНИЙ', en: '📂 OPEN SAVES FOLDER' },
    '#btn-restore-save': { ru: '♻ ВОССТАНОВИТЬ ИЗ АРХИВА', en: '♻ RESTORE FROM BACKUP' },

    // Feedback View
    '.social-links-panel .section-title': { ru: 'СООБЩЕСТВО И ПОДДЕРЖКА', en: 'SUPPORT & COMMUNITY' },
    '.social-links-panel .section-desc': {
      ru: 'Живые каналы связи, поддержка и проверка файлов игры.',
      en: 'Live support channels and game archive verification.'
    },
    '#card-tg-bot h4': { ru: '🤖 TELEGRAM SUPPORT BOT', en: '🤖 TELEGRAM SUPPORT BOT' },
    '#card-tg-bot p': {
      ru: 'Отправка сообщений об ошибках, логов и предложений автору',
      en: 'Send bug reports, crash logs, and suggestions directly to the author'
    },
    '#card-boosty h4': { ru: '⭐ BOOSTY АВТОРА', en: '⭐ AUTHOR BOOSTY' },
    '#card-boosty p': {
      ru: 'Новости разработки, заметки по обновлениям и поддержка проекта',
      en: 'Development updates, patch notes, and optional project support'
    },
    '.integrity-card span:first-child': { ru: '🛡️ ПРОВЕРКА ФАЙЛОВ ИГРЫ', en: '🛡️ GAME FILE INTEGRITY CHECK' },
    '.integrity-card p': {
      ru: 'Проверка файлов игры: покажет, если какой-то архив или мод повреждён.',
      en: 'Verifies core game archives and detects missing or corrupted mod files.'
    },
    '#btn-run-integrity': { ru: '🔍 ПРОВЕРИТЬ ФАЙЛЫ ИГРЫ', en: '🔍 VERIFY GAME FILES' },
    '.report-form-panel .section-title': { ru: 'ФОРМА БАГ-РЕПОРТА И ОБРАТНОЙ СВЯЗИ', en: 'BUG REPORT & FEEDBACK FORM' },
    '.report-form-panel .section-desc': {
      ru: 'Нашли ошибку или хотите предложить улучшение? Заполните форму — лаунчер сам приложит нужные логи.',
      en: 'Found a bug or want to suggest a tweak? Fill out the form — the launcher attaches your mod list and logs.'
    },
    '#btn-submit-report': { ru: '🚀 ОТПРАВИТЬ В TELEGRAM', en: '🚀 SEND TO TELEGRAM BOT' },
    '#btn-copy-report': { ru: '📋 СКОПИРОВАТЬ ОТЧЁТ', en: '📋 COPY REPORT' },

    // Changelog View
    '#view-changelog .panel-header .section-title': {
      ru: 'ЖУРНАЛ ИЗМЕНЕНИЙ // ЧТО ИСПРАВЛЕНО В СБОРКЕ',
      en: 'CHANGELOG // WHAT WAS FIXED & IMPROVED'
    },
    '#view-changelog .panel-header .section-desc': {
      ru: 'Полный список правок квестов, боёвки, перевода и интерфейса.',
      en: 'Complete log of quest, combat, localization, and launcher fixes.'
    },
    '#btn-open-changelog-file': { ru: '[≡] ОТКРЫТЬ В БЛОКНОТЕ', en: '[≡] OPEN IN NOTEPAD' },
    '#btn-copy-changelog': { ru: '[+] СКОПИРОВАТЬ', en: '[+] COPY ALL' },
    '#btn-reset-changelog-search': { ru: 'СБРОС', en: 'RESET' },

    // Footer & Modal
    '.app-footer > div:first-child': { ru: 'PIP-BOY 2000 // СИСТЕМА ГОТОВА', en: 'PIP-BOY 2000 // SYSTEM READY' },
    '.app-footer > div:nth-child(2) > span:nth-child(1)': { ru: 'СБОРКА: ', en: 'BUILD: ' },
    '.app-footer > div:nth-child(2) > span:nth-child(2)': { ru: 'АВТОРСКАЯ СБОРКА 2026', en: "AUTHOR'S BUILD 2026" },
    '.footer-link': { ru: 'ОБРАТНАЯ СВЯЗЬ', en: 'SUPPORT' },
    '#modal-overlay .modal-body > .section-title': { ru: 'ОСНОВНЫЕ ХАРАКТЕРИСТИКИ:', en: 'KEY FEATURES:' }
  };

  window.applyLauncherLanguage = function (lang, totalModsCount, activeModsCount) {
    const isEn = (String(lang || 'russian').toLowerCase() === 'english');
    const code = isEn ? 'en' : 'ru';
    document.documentElement.lang = code;

    Object.entries(TEXT_BY_SELECTOR).forEach(([sel, pair]) => {
      const el = document.querySelector(sel);
      if (el && pair[code]) {
        el.textContent = pair[code];
      }
    });

    const btnLang = document.getElementById('btn-toggle-lang');
    if (btnLang) {
      btnLang.textContent = isEn ? 'LANG: EN' : 'LANG: RU';
    }

    const total = totalModsCount || 48;
    const active = activeModsCount || 36;

    const navCatalog = document.getElementById('nav-catalog-label');
    if (navCatalog) {
      navCatalog.textContent = isEn ? `MOD CATALOG (${total})` : `КАТАЛОГ МОДОВ (${total})`;
    }

    const filterAll = document.querySelector('.filter-pill[data-filter="ALL"]');
    if (filterAll) {
      filterAll.textContent = isEn ? `ALL (${total})` : `ВСЕ (${total} МОДОВ)`;
    }

    const badgeOverlay = document.getElementById('badge-gameplay-mods');
    if (badgeOverlay) {
      badgeOverlay.textContent = isEn
        ? `ECCO + CUSTOM MODS (${active} ACTIVE)`
        : `ECCO + АВТОРСКИЕ МОДЫ (${active} МОДУЛЕЙ)`;
    }

    const storyDesc = document.getElementById('gameplay-story-desc');
    if (storyDesc) {
      storyDesc.textContent = isEn
        ? `Adds ${active} active modules on top of Restoration Project: EcCo economy & crafting (44 recipes), realistic AP/JHP ballistics, witness stealth & knockout disarm, tactical combat AI [TESTING], reactive Wasteland Voices, 248 talking heads, and 44.1 kHz stereo music.`
        : `К Restoration Project добавлены ${active} активных модулей: экономика и крафт EcCo (44 рецепта), честная баллистика патронов, новое воровство и поведение врагов [ТЕСТИРУЕТСЯ], живые голоса городов, 248 говорящих голов и музыка в стерео 44.1 кГц.`;
    }

    const reportText = document.getElementById('report-text');
    if (reportText) {
      reportText.placeholder = isEn
        ? 'Describe the location, quest, or steps that caused the issue...'
        : 'Опишите, в какой локации произошла ошибка, какие действия привели к ней, или поделитесь впечатлениями...';
    }

    const searchInput = document.getElementById('changelog-search-input');
    if (searchInput) {
      searchInput.placeholder = isEn
        ? 'Search: FIX-104, Kaga, barter, highlight, crash...'
        : 'Поиск: FIX-63, Кага, бартер, подсветка, вылет...';
    }
  };
})();
