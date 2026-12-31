# Задание для Antigravity на домашнем ПК: финал выпуска UWE v1.1.5

> **От кого:** Antigravity (Work PC) по поручению владельца, `2026-12-31 13:45 UTC`.
> **Базовый коммит:** `main` (после `1fad0fd`).
> **Полное ТЗ Codex:** [UWE_PUBLIC_RELEASE_BRIEF_20261231_RU.md](UWE_PUBLIC_RELEASE_BRIEF_20261231_RU.md).

## Что уже сделано и выложено с рабочего ПК (повторять НЕ нужно)

1. **Google Диск (`bboygenix@gmail.com`, папка `1gN7yytTzJigFZbeRVnTQLg7kRpRVydLA`):**
   - `3. ПАТЧ 1.1.5 (ВСЕ ВКЛЮЧЕНО - включает 1.1.2-1.1.5, распакуй и запусти Apply_Patch.bat).zip` (`ID: 1I6-YzTuD3Mr3ZTlyjuDsP9CyDotkRZIh`, `114 120 166` Б, SHA `aff30d281836b92c5019c40ac2fa3e7e29cfbd7c12018f4b17716648debc3963`) - внутри чистый QHD-лаунчер `e87cd0a6c049`, `FIX-219b`, обновлённый `checksums.json`, `CHANGELOG_2026.txt` и PDF.
   - `Fallout2_UWE_vs_RPU_Guide_RU.pdf` (`ID: 1cesteBxndC9f0PWROWlfm8wV-aOquVBb`, `9` стр., `1 969 248` Б, SHA `39f8b48a29e45c3ad83e1c6fa3582e0abcf7504b6425c2cc49f77bfaf07cf301`).
   - `1. ПРОЧТИ ПЕРЕД УСТАНОВКОЙ (Инструкция по шагам).txt` (`ID: 1YqMIVlGy-VlhRHLJB5x-dQodwiAaMUgW`) и `6. Проверка файлов (SHA256SUMS - для желающих).txt` (`ID: 1xV7jF7hgUZ_tAziDGzL4gm66kuHDz0bs`).
2. **GitHub Releases (`v1.1.5`, пока `Pre-release`, чтобы не ломать `Latest = v1.1.3` без подписи):**
   - https://github.com/laptev106-code/fallout2-ultimate-wasteland-2026/releases/tag/v1.1.5
   - Приложены `Patch_UWE_v1.1.5_Manual.zip`, `Fallout2_UWE_vs_RPU_Guide_RU.pdf`, `SHA256SUMS.txt` и описание из `installer/release_kit/GITHUB_RELEASE_BODY_RU.md`.
3. **В репозитории (`main`):**
   - Канонический `launcher_nextgen/Fallout2_NextGen_Launcher.spec`, комплект текстов `installer/release_kit/` (`7` файлов), пересобранный PDF, обновлённый `CHANGELOG_2026.txt`, закрыт `DEC-022` (шаблоны INI и `ddraw.ini`).

## Твоя задача на домашнем ПК (сразу после `git pull`)

Сначала коротко спроси владельца:
> «Вижу задание с рабочего ПК (`Agent_Bridge/HOME_PC_ANTIGRAVITY_TASK_115_FINAL_RU.md`). Патч 1.1.5, PDF и инструкции уже на Google Диске и в GitHub Pre-release `v1.1.5`. Доделываем сейчас финал: свежий полный установщик с `E:` + подпись `manifest.json` для автообновления и перевод `v1.1.5` в `Latest`?»

После подтверждения владельца выполни последовательно:

1. **Пересборка чистого QHD-лаунчера и сверка `E:\Games\Fallout2_Ultimate\`:**
   - Убедись, что на `E:\Games\Fallout2_Ultimate\` стоят актуальные `FIX-219b` (`qa_phase4_input.dat 4a27fcda03df`), `CHANGELOG_2026.txt`, `Docs/Fallout2_UWE_vs_RPU_Guide_RU.pdf` и чистые INI.
   - Пересобери `Fallout2_NextGen_Launcher.exe` из актуального `main` (`fb77a38` + `launcher_nextgen/Fallout2_NextGen_Launcher.spec`) и проверь bundle через `CArchiveReader` (`fitQhdLauncher`, `ИГРА:`, `GAME:`).
   - Обнови обе копии `checksums.json` (без `patch098.dat`, `patch099.dat`, `UWE_Analytics/`, сейвов и ключей).
2. **Сборка свежего полного установщика `v1.1.5` (оба профиля `Gameplay` + `HD`) и модпака без лаунчера:**
   - Собери `Setup_Fallout2_Ultimate_2026.exe` + `Setup_Fallout2_Ultimate_2026-1.bin` через `ISCC.exe` и проверь распаковку (`innounp` / `innoextract --test`).
   - Собери актуальный модпак без базовой игры и лаунчера (для папки `5. ТОЛЬКО МОД`), строго проверив `0` запрещённых файлов (`master.dat`, `critter.dat`, `fallout2.exe`, `patch098/099`, `UWE_Analytics`, `savegame`).
   - Загрузи/обнови на месте файлы в папке `2. СКАЧАТЬ ИГРУ` (`1OAgn1B3WllQ9I_7zVTSCf6KaWobCYwzm`) и при необходимости `5. ТОЛЬКО МОД` (`1abUzioXDqocGP-iWdECA4oQjeGgEqAKD`), обнови контрольные суммы в `6. Проверка файлов (SHA256SUMS)` (`1xV7jF7hgUZ_tAziDGzL4gm66kuHDz0bs`).
3. **Подпись автообновления (`Ed25519`) и перевод `v1.1.5` в `Latest`:**
   - Собери и подпиши `manifest.json` + `manifest.json.sig` ключом `D:\Fallout2_Release_Keys\release_signer_ed25519.pem`.
   - Проверь подпись через `tools/test_update_signatures.py` и верификатор `update_trust.py`.
   - Доложи подписанный пакет автообновления (`manifest.json`, `manifest.json.sig` и payload-архивы) в GitHub Release `v1.1.5` и переведи `v1.1.5` из `Pre-release` в `Latest`.
4. **Завершение:**
   - Обнови `1. ПРОЧТИ ПЕРЕД УСТАНОВКОЙ.txt` (убери указание про старую базу `1.1.1`, так как в папке `2` будет уже свежая `1.1.5`).
   - Прогони `check_docs_health.py --strict`, `check_patch_board.py`, запиши 5-строчный паспорт в `Fallout.md §0`, закоммить и запушь в `origin/main`.
   - Выдай владельцу итоговые прямые ссылки и готовый анонс из `installer/release_kit/PLAYER_ANNOUNCEMENT_RU.md`.
