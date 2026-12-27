# Матрица настроек лаунчера

Windows: настоящий Python-бэкенд, отдельные профили. 38 проверок в файлах и повторном чтении. NVIDIA DRS в тесте перехвачен, чтобы не менять настройки компьютера. Озвучка и эффекты используют общий ползунок. LimitFPS=0, ProcessorIdle=1 и SCALE_2X=0 — защищенные инварианты.

| HTML ID / проверка | Файл | Секция | Ключ | После сохранения | После повторного запуска бэкенда |
|---|---|---|---|---|---|
| select-res | f2_res.ini | [MAIN] | SCR_WIDTH | 960 | 960 |
| select-res | f2_res.ini | [MAIN] | SCR_HEIGHT | 540 | 540 |
| select-fps | f2_res.ini | [MAIN] | REFRESH_RATE | 120 | 120 |
| Инвариант | f2_res.ini | [MAIN] | SCALE_2X | 0 | 0 |
| select-filter | ddraw.ini | [Graphics] | TextureFilter | 2 | 2 |
| select-mode | ddraw.ini | [Graphics] | Mode | 6 | 6 |
| slider-music | fallout2.cfg | [sound] | music_volume | 23592 | 23592 |
| slider-sfx | fallout2.cfg | [sound] | sndfx_volume | 14089 | 14089 |
| slider-sfx | fallout2.cfg | [sound] | speech_volume | 14089 | 14089 |
| select-game-language | fallout2.cfg | [system] | language | english | english |
| toggle-alwaysrun | fallout2.cfg | [preferences] | running | 0 | 0 |
| toggle-autoreload | mods/fo2tweaks.ini | [main] | auto_reload | 1 | 1 |
| toggle-temple-tutorial | ddraw.ini | [Misc] | TempleTutorial | 0 | 0 |
| toggle-autodoors | mods/fo2tweaks.ini | [main] | autodoors | 0 | 0 |
| select-quicksave | ddraw.ini | [Misc] | AutoQuickSave | 8 | 8 |
| toggle-mapblur | mods/gl_map_blur_fx.ini | [Settings] | Enable | 1 | 1 |
| toggle-wasteland-voices | mods/wasteland_voices.ini | [General] | EnableMod | 1 | 1 |
| toggle-laststand-surrender | mods/gl_laststand.ini | [Settings] | EnableSurrender | 0 | 0 |
| toggle-dynamic-theft | mods/dynamic_theft.ini | [General] | Enabled | 0 | 0 |
| toggle-npc-variety | mods/npc_variety.ini | [General] | Enabled | 0 | 0 |
| toggle-smooth-arrow | mods/smooth_arrow.ini | [SmoothArrow] | Enabled | 1 | 1 |
| toggle-tactical-encounters | mods/tactical_encounters.ini | [General] | Enabled | 1 | 1 |
| toggle-hl-checklos | mods/gl_highlighting.ini | [Highlighting] | CheckLOS | 0 | 0 |
| toggle-hl-critters | mods/gl_highlighting.ini | [Highlighting] | Critters | 0 | 0 |
| toggle-hl-combat-lof | mods/gl_highlighting.ini | [Highlighting] | CombatLofHighlight | 0 | 0 |
| toggle-hl-skipempty | mods/gl_highlighting.ini | [Highlighting] | SkipEmpty | 1 | 1 |
| toggle-hl-items | mods/gl_highlighting.ini | [Highlighting] | Items | 0 | 0 |
| toggle-hl-containers | mods/gl_highlighting.ini | [Highlighting] | Containers | 1 | 1 |
| toggle-hl-empty-cont | mods/gl_highlighting.ini | [Highlighting] | EmptyContainers | 0 | 0 |
| toggle-hl-corpses | mods/gl_highlighting.ini | [Highlighting] | Corpses | 1 | 1 |
| toggle-hl-empty-corp | mods/gl_highlighting.ini | [Highlighting] | EmptyCorpses | 0 | 0 |
| toggle-hl-scenery | mods/gl_highlighting.ini | [Highlighting] | Scenery | 0 | 0 |
| toggle-hl-doors | mods/gl_highlighting.ini | [Highlighting] | Doors | 1 | 1 |
| toggle-qol-clickoutside | mods/gl_qol_interface.ini | [Settings] | ClickOutsideClosesInventory | 0 | 0 |
| toggle-qol-closeontakeall | mods/gl_qol_interface.ini | [Settings] | AutoCloseEmptyContainers | 0 | 0 |
| select-target-highlight | fallout2.cfg | [preferences] | target_highlight | 1 | 1 |
| Проверка API / engine-invariant | ddraw.ini | [Graphics] | LimitFPS | 0 | 0 |
| Проверка API / engine-invariant | ddraw.ini | [System] | ProcessorIdle | 1 | 1 |

Сквозной WebView2: Quick ↔ Full проверены переключатель автоперезарядки и выпадающий выбор подсветки; RU ↔ EN и журнал читаются через Python.
Режимы дисплея, скорость и графические эффекты не считаются подтверждёнными в движке только по записи INI.
