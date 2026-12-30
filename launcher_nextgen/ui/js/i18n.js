/**
 * Fallout 2: Author's Build 2026 // Bilingual UI Dictionary & Switcher (RU / EN)
 * Translates visible launcher labels without modifying element IDs, CSS, or option values.
 */
(function () {
  const TEXT_BY_SELECTOR = {
    '#btn-quick-doctor': {ru:'ДИАГНОСТИКА', en:'DIAGNOSTICS'},
    '#btn-run-smart-health': {ru:'ПРОВЕРИТЬ ПРОФИЛИ', en:'CHECK PROFILES'},
    '#btn-quick-isolate': {ru:'ИЗОЛИРОВАТЬ', en:'ISOLATE'},
    '#btn-isolate-conflicts': {ru:'ИЗОЛИРОВАТЬ СКРИПТЫ', en:'ISOLATE SCRIPTS'},
    '#toggle-smooth-scroll + span': {ru:'Плавный ввод · всегда включён (ProcessorIdle=1)', en:'Smooth input · always on (ProcessorIdle=1)'},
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
      ru: '248 записей говорящих голов, музыка 44.1 кГц и перевод 18+ без цензуры.',
      en: '248 talking-head entries, 44.1 kHz soundtrack, and uncensored 1998-style tone.'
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
      ru: 'RPU v28 без EcCo · выбор движка Dustlight CE / sFall',
      en: 'RPU v28 without EcCo · Dustlight CE / sFall engine switch'
    },
    '#view-launch .profile-card:nth-child(2) .story-lead': {
      ru: 'Оригинальный баланс Fallout 2 на базе Restoration Project.',
      en: 'Original 1998 Fallout 2 balance on top of Restoration Project Updated.'
    },
    '#view-launch .profile-card:nth-child(2) .profile-story p:nth-child(2)': {
      ru: 'Исправления багов RPU, перевод 18+ без цензуры, 248 записей говорящих голов (включая Коннара №70) и музыка 44.1 кГц. Без экономики EcCo, крафта, изменённой боёвки, медицины и нового воровства.',
      en: 'RPU bugfixes, uncensored dialogue, 248 talking-head entries (incl. Connor #70), and 44.1 kHz soundtrack. Excludes EcCo economy, crafting, reworked combat, medicine, and new stealth/theft.'
    },
    '#view-launch .profile-card:nth-child(2) .profile-story p:nth-child(3)': {
      ru: 'Для тех, кто хочет классический баланс 1998 года без лишних усложнений.',
      en: 'For players who want authentic 1998 rules and economy.'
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
    '#btn-save-settings': { ru: 'СОХРАНИТЬ И ПРИМЕНИТЬ НАСТРОЙКИ', en: 'SAVE & APPLY SETTINGS' },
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
    '#btn-backup-saves': { ru: 'СОЗДАТЬ РЕЗЕРВНУЮ КОПИЮ (ZIP)', en: 'CREATE BACKUP ARCHIVE (ZIP)' },
    '#btn-open-saves-dir': { ru: 'ОТКРЫТЬ ПАПКУ СОХРАНЕНИЙ', en: 'OPEN SAVES FOLDER' },
    '#btn-restore-save': { ru: '♻ ВОССТАНОВИТЬ ИЗ АРХИВА', en: '♻ RESTORE FROM BACKUP' },

    // Feedback View
    '.social-links-panel .section-title': { ru: 'СООБЩЕСТВО И ПОДДЕРЖКА', en: 'SUPPORT & COMMUNITY' },
    '.social-links-panel .section-desc': {
      ru: 'Живые каналы связи, поддержка и проверка файлов игры.',
      en: 'Live support channels and game archive verification.'
    },
    '#card-tg-bot h4': { ru: 'TELEGRAM SUPPORT BOT', en: 'TELEGRAM SUPPORT BOT' },
    '#card-tg-bot p': {
      ru: 'Отправка сообщений об ошибках, логов и предложений автору',
      en: 'Send bug reports, crash logs, and suggestions directly to the author'
    },
    '#card-boosty h4': { ru: 'BOOSTY АВТОРА', en: 'AUTHOR BOOSTY' },
    '#card-boosty p': {
      ru: 'Новости разработки, заметки по обновлениям и поддержка проекта',
      en: 'Development updates, patch notes, and optional project support'
    },
    '#card-threads h4': { ru: 'THREADS (@genix106)', en: 'THREADS (@genix106)' },
    '#card-threads p': {
      ru: 'Дневник разработки, скриншоты, опросы и обратная связь',
      en: 'Dev diary, screenshots, polls, and direct feedback'
    },
    '.integrity-card span:first-child': { ru: 'ПРОВЕРКА ФАЙЛОВ И ОБНОВЛЕНИЙ', en: 'FILE INTEGRITY & AUTO-UPDATES' },
    '.integrity-card p': {
      ru: 'Проверка целостности архивов и ручной запрос патчей сборки с GitHub Releases.',
      en: 'Verifies archive checksums and checks GitHub Releases for new build patches.'
    },
    '#btn-run-integrity': { ru: 'ПРОВЕРИТЬ ФАЙЛЫ ИГРЫ', en: 'VERIFY GAME FILES' },
    '#btn-manual-check-update': { ru: 'ПРОВЕРИТЬ ОБНОВЛЕНИЯ', en: 'CHECK FOR UPDATES' },
    '.report-form-panel .section-title': { ru: 'ФОРМА БАГ-РЕПОРТА И ОБРАТНОЙ СВЯЗИ', en: 'BUG REPORT & FEEDBACK FORM' },
    '.report-form-panel .section-desc': {
      ru: 'Нашли ошибку или хотите предложить улучшение? Заполните форму — лаунчер сам приложит нужные логи.',
      en: 'Found a bug or want to suggest a tweak? Fill out the form — the launcher attaches your mod list and logs.'
    },
    '#btn-submit-report': { ru: 'ОТПРАВИТЬ В TELEGRAM', en: 'SEND TO TELEGRAM BOT' },
    '#btn-copy-report': { ru: 'СКОПИРОВАТЬ ОТЧЁТ', en: 'COPY REPORT' },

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

  const settingsText = new Map(Object.entries({
  "ДИСПЛЕЙ И ВИДЕОРЕЖИМ": "DISPLAY & VIDEO",
  "Настройки сразу сохраняются в конфигах игры.": "Changes are saved to the game configuration.",
  "1. РАЗРЕШЕНИЕ ЭКРАНА:": "1. SCREEN RESOLUTION",
  "Родное разрешение вашего монитора, чтобы картинка была чёткой и не расплывалась.": "Select your display's native resolution.",
  "1920x1080 (Full HD 1080p — Рекомендуется)": "1920x1080 (Full HD)",
  "2. РЕЖИМ ОТОБРАЖЕНИЯ:": "2. DISPLAY MODE",
  "Для быстрого переключения между окнами выберите режим без рамок.": "Use borderless mode to switch windows quickly.",
  "На весь экран": "Fullscreen",
  "Окно без рамок (Borderless)": "Borderless",
  "Оконный режим (Windowed)": "Windowed",
  "3. МАСШТАБ ИНТЕРФЕЙСА (SCALE):": "3. INTERFACE SCALE",
  "Недоступны масштабы, при которых остаётся меньше 640×480.": "Scales below a logical resolution of 640×480 are disabled.",
  "2X (Крупный чёткий интерфейс — для Full HD и 2K)": "2× · Full HD and QHD",
  "1X (Мелкий оригинальный интерфейс без увеличения)": "1× · Original size",
  "4X (Очень крупный интерфейс — для 4K)": "4× · Ultra HD",
  "4. СГЛАЖИВАНИЕ КАРТИНКИ:": "4. TEXTURE FILTERING",
  "Сохранить чёткие края пикселей или сгладить их.": "Keep pixel edges sharp or soften them.",
  "Чёткие пиксели (резкий пиксель-арт и шрифты)": "Sharp pixels",
  "Мягкое сглаживание (билинейное)": "Bilinear",
  "5. ЦВЕТОКОРРЕКЦИЯ И ЭФФЕКТЫ (RESHADE):": "5. RESHADE",
  "Необязательные фильтры изображения. Включаются только по желанию.": "Optional effects for Gameplay.",
  "Выключено (оригинальная картинка, самые чёткие шрифты)": "Off",
  "Мягкий пресет #163 (дебандинг и тёплый LUT)": "Soft #163 · warm tones",
  "Контрастный пресет #88 (дебандинг и глубокие тени LUT)": "Cinema #88 · deep shadows",
  "6. ОГРАНИЧЕНИЕ КАДРОВ (FPS LOCK):": "6. FRAME RATE",
  "Лимит драйвера NVIDIA. В sFall остаётся LimitFPS=0.": "NVIDIA driver limit. sFall keeps LimitFPS=0.",
  "Без ограничения (Рекомендуется · sFall FAQ)": "Unlimited (Recommended · sFall FAQ)",
  "60 FPS (Ограничитель драйвера — может вызывать лаги DX9)": "60 FPS (Driver cap · may stutter in DX9)",
  "120 FPS (Для экранов 120 Гц)": "120 FPS",
  "144 FPS (Для мониторов 144 Гц)": "144 FPS",
  "ЗВУК И МУЗЫКАЛЬНЫЙ БАЛАНС": "AUDIO",
  "Громкость музыки Марка Моргана (44.1 кГц) и игровых звуков.": "Music and effects",
  "ЧУВСТВИТЕЛЬНОСТЬ МЫШИ": "MOUSE SENSITIVITY",
  "Для sFall. 100% — обычная скорость. Меняется в обоих установленных профилях.": "sFall only. 100% is normal speed. Changes apply to both installed profiles.",
  "РЕКОМЕНДУЕМЫЕ НАСТРОЙКИ ЭКРАНА": "RECOMMENDED DISPLAY SETTINGS",
  "МУЗЫКАЛЬНЫЕ КОМПОЗИЦИИ:": "MUSIC",
  "Громкость фоновой музыки локаций.": "Ambient music volume",
  "ЗВУКОВЫЕ ЭФФЕКТЫ (SFX):": "EFFECTS",
  "Громкость выстрелов, шагов и взрывов.": "Sound effects and speech volume",
  "ИГРОВОЙ ПРОЦЕСС И УДОБСТВО": "GAMEPLAY",
  "Удобные мелочи, которые экономят время в игре.": "Preferences",
  "Автоматическая перезарядка оружия после боя (пополнение патронов из рюкзака)": "Reload after combat",
  "Всегда бегать (Auto-Run по умолчанию)": "Always run",
  "Обучающие подсказки в Храме Испытаний (советы по механике, клавишам и выживанию)": "Temple of Trials hints",
  "Автоматически открывать незапертые двери при подходе персонажа": "Open unlocked doors automatically",
  "Закрывать инвентарь и сундуки кликом по пустому месту экрана": "Click outside to close inventory and containers",
  "Автоматически закрывать пустой контейнер после кнопки «Забрать всё»": "Close empty containers after Take All",
  "Мягкое размытие фона за меню Паузы, Персонажа и Pip-Boy (диалоги и инвентарь чёткие)": "Blur the background behind menus",
  "Фоновые реплики жителей и напарников (Wasteland Voices, в расширенном режиме)": "Ambient NPC and companion chatter (Wasteland Voices) [TESTING]",
  "Раненые противники могут сдаться [ТЕСТИРУЕТСЯ]": "Wounded enemies may surrender [TESTING]",
  "Новое воровство и реакция свидетелей [ТЕСТИРУЕТСЯ] (в расширенном режиме)": "Theft and witness reactions [TESTING]",
  "Разнообразие внешности массовки [ТЕСТИРУЕТСЯ] (в расширенном режиме)": "NPC appearance variety [TESTING]",
  "Плавное движение по клику вне боя [ТЕСТИРУЕТСЯ]": "Smooth movement outside combat [TESTING]",
  "Тактические встречи: Скиталец + Скрытность [ТЕСТИРУЕТСЯ]": "Tactical encounters [TESTING]",
  "Ручная экипировка напарников (клавиша E) [ТЕСТИРУЕТСЯ]": "Manual companion equipment (E key) [TESTING]",
  "Только просмотр. Частичное отключение может оставить напарника в нокауте после загрузки.": "Read only. Partially disabling the system can leave a companion knocked out after loading.",
  "Ускоренный бег героя и напарников (убирает черепаший шаг в броне)": "Faster running for the player and companions",
  "Плавный ввод · всегда включён (ProcessorIdle=1)": "Smooth input · always on (ProcessorIdle=1)",
  "ЯЗЫК ИГРЫ И ЛАУНЧЕРА (RU / EN):": "LANGUAGE",
  "Язык меню, диалогов и субтитров роликов.": "Menu, dialogue and cutscene subtitle language.",
  "Русский (1С + Фаргус, CP1251)": "Russian (1C + Fargus)",
  "ЯЗЫК ОЗВУЧКИ (VOICE):": "VOICE LANGUAGE",
  "Независимо от текста. В русской дорожке 32 реплики диктора и 1 Сулика берутся из оригинала (master.dat). Wasteland Voices настраивается отдельно выше.": "Independent from text. Russian pack falls back to master.dat for 32 narrator and 1 Sulik line. Wasteland Voices is toggled separately above.",
  "Как в игре": "Match game language",
  "Русская (14 базовых + броня)": "Russian (14 base + armored)",
  "English (25 папок, incl. броня)": "English (25 folders, incl. armored)",
  "СКОРОСТЬ ИГРЫ И АНИМАЦИЙ (sFall):": "GAME SPEED",
  "В классическом профиле скорость всегда равна 100%.": "The Canon profile always runs at 100%.",
  "100% — Классика 1998": "100% · Classic",
  "125% — Комфортно": "125% · Moderate",
  "145% — Быстро": "145% · Fast",
  "175% — Ускорено (по умолчанию)": "175% · Faster",
  "200% — Турбо": "200% · Turbo",
  "БЫСТРЫЕ СОХРАНЕНИЯ ПО КРУГУ:": "ROTATING QUICKSAVES",
  "Быстрое сохранение использует 10 слотов одной страницы. Выбор меняет оба установленных профиля. Свои диапазоны сохраняются до нового выбора.": "QuickSave rotates through 10 slots on one page. Your selection applies to all installed profiles. Custom ranges stay intact until you change them.",
  "Ротация отключена": "Rotation off",
  "Страница 7 · 10 слотов": "Page 7 · 10 slots",
  "Страница 8 · 10 слотов": "Page 8 · 10 slots",
  "Страница 9 · 10 слотов": "Page 9 · 10 slots",
  "ПОДСВЕТКА ПРЕДМЕТОВ И ВРАГОВ (Shift / Caps Lock)": "HIGHLIGHTS",
  "Что именно подсвечивать на земле, в ящиках и во время боя.": "Object highlights",
  "ВЫДЕЛЕНИЕ ВРАГОВ В БОЮ:": "COMBAT TARGETS",
  "Красная обводка вокруг противников во время боя.": "Red outlines during combat",
  "Все цели в бою (Красный контур)": "All targets",
  "Цель под курсором (Фокус)": "Target under cursor",
  "Отключено": "Off",
  "Общая подсветка (Shift / Caps Lock)": "Enable highlights (Shift / Caps Lock)",
  "Только в поле зрения": "Only in line of sight",
  "Противники до начала боя (оранжевый)": "Enemies before combat (orange)",
  "Линия огня в бою": "Line of fire in combat",
  "Скрыть пустые ящики и тела": "Hide empty containers and bodies",
  "Предметы на земле (Желтый)": "Ground items (yellow)",
  "Контейнеры с лутом (Зеленый)": "Containers with loot (green)",
  "Пустые контейнеры (Серый)": "Empty containers (grey)",
  "Тела с добычей (Желтый)": "Bodies with loot (yellow)",
  "Пустые тела (Серый)": "Empty bodies (grey)",
  "Терминалы, лестницы и люки (Фиолетовый)": "Terminals, ladders and hatches (purple)",
  "Запертые двери (Красный)": "Locked doors (red)",
  "ПАМЯТКА ПО УПРАВЛЕНИЮ И ГОРЯЧИМ КЛАВИШАМ": "HOTKEYS",
  "Основные клавиши управления в сборке.": "Common controls",
  "ОСНОВНЫЕ ДЕЙСТВИЯ И УДОБСТВО": "ACTIONS",
  "Постоянная подсветка (тумблер: включил и бегаешь)": "Toggle persistent highlights",
  "Shift (зажать):": "Hold Shift",
  "Временная подсветка предметов и сундуков": "Temporary highlights",
  "Ctrl + клик:": "Ctrl + click",
  "Быстрый перенос предмета (без перетаскивания)": "Move one item",
  "Shift + клик:": "Shift + click",
  "Перенос всей пачки предметов сразу": "Move the entire stack",
  "Колёсико мыши:": "Mouse wheel",
  "Прокрутка рюкзака и торговли": "Scroll inventory or trade lists",
  "СКМ (средняя кнопка):": "Middle button",
  "Быстрое переключение руки / оружия (B)": "Switch active hand",
  "Карта местности (Automap)": "Automap",
  "СОХРАНЕНИЯ И ПРИКАЗЫ СПУТНИКАМ": "SAVES AND COMPANION COMMANDS",
  "Быстрое сохранение (QuickSave)": "Quick save",
  "Быстрая загрузка (QuickLoad)": "Quick load",
  "Загрузка / Помощь / Памятка": "Load / Help / Reference",
  "Приказ напарникам убрать оружие": "Tell companions to holster weapons",
  "Лечиться / Обыскать трупы": "Heal / Search bodies",
  "Ко мне / Рассредоточиться / Лутать землю": "Regroup / Spread out / Collect items",
  "Переключение патронов у напарников (AP / JHP)": "Switch companion ammo (AP / JHP)"
}));
  const original = new WeakMap();
  window.GAMEPLAY_BALANCE_I18N = {
    ru: {
      label: 'Боевой баланс:',
      uweTitle: 'Баланс UWE',
      uweTag: 'Полная боевая система',
      classicTitle: 'Классический EcCo',
      classicTag: 'Бой EcCo, фиксы остаются',
      noteUwe: 'Полная боевая система UWE: баллистика, прицельные зоны, укрытия, ночь, «Стойка и манёвр» и боевые бонусы CH/EN.',
      noteClassic: 'Боевые правила EcCo. Исправления квестов, лечения, экономики, массовки и напарников сохраняются.',
      noteHdOnly: 'Классический RPU (без EcCo)',
      noteCustomDefault: 'Обнаружен нестандартный порядок модов. Переключение заблокировано.',
      warning: 'Сохранитесь вне боя и закройте игру. Уровень, инвентарь и квесты сохраняются. Боевые сейвы после смены режима пока не поддерживаются.',
      btnConfirm: 'Переключить',
      btnCancel: 'Отмена',
      busy: 'Переключение режима...',
      okUwe: 'Включён режим: Баланс UWE',
      okClassic: 'Включён режим: Классический EcCo',
      errGeneric: 'Не удалось переключить режим.'
    },
    en: {
      label: 'Combat balance:',
      uweTitle: 'UWE Balance',
      uweTag: 'Full combat system',
      classicTitle: 'Classic EcCo',
      classicTag: 'EcCo combat, fixes kept',
      noteUwe: 'Full UWE combat system: ballistics, aimed zones, cover, night penalties, Stance & Maneuver, and CH/EN combat bonuses.',
      noteClassic: 'EcCo combat rules. Quest, medicine, economy, NPC variety, and companion fixes stay active.',
      noteHdOnly: 'Classic RPU (no EcCo)',
      noteCustomDefault: 'Custom mod load order detected. Switching is disabled.',
      warning: 'Save outside combat and close the game. Level, inventory, and quests are kept. Mid-combat saves are not supported after switching.',
      btnConfirm: 'Switch',
      btnCancel: 'Cancel',
      busy: 'Switching mode...',
      okUwe: 'Active mode: UWE Balance',
      okClassic: 'Active mode: Classic EcCo',
      errGeneric: 'Failed to switch mode.'
    }
  };

  window.applyLauncherLanguage = function (lang, totalModsCount, activeModsCount) {
    const isEn = (String(lang || 'russian').toLowerCase() === 'english');
    const code = isEn ? 'en' : 'ru';
    document.documentElement.lang = code;
    const walker = document.createTreeWalker(document.getElementById('view-settings'), NodeFilter.SHOW_TEXT);
    while (walker.nextNode()) {
      const node = walker.currentNode;
      const ru = original.get(node) || node.data.trim();
      if (settingsText.has(ru)) {
        original.set(node, ru);
        node.data = isEn ? settingsText.get(ru) : ru;
      }
    }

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

    const total = totalModsCount ?? 0;
    const active = activeModsCount ?? 0;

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
        ? `ECCO + CUSTOM MODS (${active} INCLUDED)`
        : `ECCO + АВТОРСКИЕ МОДЫ (${active} В СОСТАВЕ СБОРКИ)`;
    }

    const storyDesc = document.getElementById('gameplay-story-desc');
    if (storyDesc) {
      storyDesc.textContent = isEn
        ? 'Builds on Restoration Project with reworked combat (AP/JHP ballistics, aimed shots, cover), economy and 44 crafting recipes, medicine with companion rescue, witness-based stealth and guards, manual companion gear, and dozens of quest fixes.'
        : 'Поверх Restoration Project переработаны перестрелки (баллистика патронов, прицельные попадания и укрытия), экономика и крафт (44 рецепта), медицина со спасением напарников, стелс со свидетелями и охраной, ручная экипировка спутников и десятки квестовых исправлений.';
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
        ? 'Search: Kaga, Arroyo, medicine, highlight, barter...'
        : 'Поиск: Кага, Арройо, медицина, подсветка, бартер...';
    }
  };
})();
