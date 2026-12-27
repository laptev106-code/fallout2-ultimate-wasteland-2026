# UWE 1.1.1 RC195 — Сверка поставки, D: (игрок) и E: (рабочая игра)

- **Версия слепка:** `stage0-rc195-v1.0` (2026-12-25T17:34:04Z)
- **Эталон поставки (Цель A):** `installer/release_stage/manifest.json` + `files.iss` (`E:\Projects\Fallout2_Dist\UWE_1.1.1_RC195`, сборка 2026-12-24 21:17)
- **Основной объект анализа поведения игрока (Цель B):** `D:\Games\Fallout2_Ultimate\Fallout2_Gameplay`
- **Рабочая игра владельца:** `E:\Games\Fallout2_Ultimate\Fallout2_Gameplay`
- **Отдельные пакеты локализации в Dist:** `Localization_RC195_4x4` (25.12 11:13), `Localization_RC195_5x5` (`Setup_UWE_RC195_Localization_v2.exe`, 25.12 12:18). Нового полного инсталлятора от Dot новее `UWE_1.1.1_RC195` (24.12 21:17) не обнаружено.

## 1. Сводная таблица расхождений (Поставка / D: / E:)

| Компонент | Поставка RC195 (A) | Установлено D: (B) | Рабочая E: | Влияние на баланс | Что требует повторной проверки |
|---|---|---|---|---|---|
| `mods/combat_ballistics.dat` | `5b3062fd8d46` (18 записей) | `5b3062fd8d46` (совпадает с RC195) | `b71c17aabf0b` (**отличается**) | **Критическое (прямое боевое):** в E: другая версия `combat_ballistics.dat` (1 изменённых, 0 только в RC195/D, 0 только в E) | Аудит вести строго по RC195/D; результаты живых тестов на E: нельзя переносить на RC195 без сверки `gl_combat_ballistics.int` |
| `mods/mods_order.txt` | 43 слоёв | 45 слоёв (+`loc_voice_1c.dat`, +`loc_text_1c.dat`) | 44 слоёв (+`uwe_voice_1c_override.dat`) | **Нулевое по числам (проверено ниже):** локализационные слои на D: и E: не содержат `.int`, `.pro`, `.ini` или `data/*` | Проверить отсутствие сбитых текстов описаний перков/оружия в `loc_text_1c.dat` |
| Loose `data/` (без `SAVEGAME`) | Только `worldmap.dat` и звуки/карты поставки | 43 файлов (11 не-звуковых) | 36 файлов (4 не-звуковых) | Проверено по списку ниже: loose-скриптов (`DATA/scripts/*.int`) и loose-прототипов не обнаружено (только кеш `worldmap.dat`, шейдеры, `maps/*.sav`/звуки) | Убедиться, что `worldmap.dat` пересобирается при старте |

## 2. Детальный разбор `mods/combat_ballistics.dat` (RC195 & D: vs E:)

- **RC195 / D: SHA-256:** `5b3062fd8d4656203bc31824890aad0e2bfb25b335ec1e0d06bc87232fe78429`
- **E: SHA-256:** `b71c17aabf0b676d0f616029b121cb498125e0625387b3f3a1dea6174732ed0a`
- **Идентичных записей:** 16
- **Только в RC195 / D:** нет
- **Только в E:** нет

| Запись внутри `combat_ballistics.dat` | RC195 / D: (размер, SHA-12) | E: (размер, SHA-12) |
|---|---|---|
| `scripts\gl_combat_ballistics.int` | 86980 B (`74d8c53dc6e3`) | 86682 B (`70d76a762706`) |

## 3. Локализация: пересечения с игровыми ресурсами и скриптами

| Архив локализации | SHA-256 (12) | Записей | Распределение по каталогам | Пересечения вне `text/sound/art` |
|---|---|---|---|---|
| `D_loc_text_1c.dat` | `38a44a1439c7` | 509 | `{'text': 509}` | 0 (нет) |
| `D_loc_voice_1c.dat` | `7e8f63f3c388` | 2160 | `{'sound': 2160}` | 0 (нет) |
| `E_uwe_voice_1c_override.dat` | `7e8f63f3c388` | 2160 | `{'sound': 2160}` | 0 (нет) |

## 4. Расхождения INI-файлов (байтовые vs активные ключи)

| INI файл | RC195 | D: | E: | Отличия активных ключей RC195 vs D: | Отличия активных ключей RC195 vs E: |
|---|---|---|---|---|---|
| `ddraw.ini` | `41cf411d6884` | `29a7bfbb6ffd` | `4bd0a0011421` | `[graphics]graphicsheight`: 720→1440; `[graphics]graphicswidth`: 1280→2560; `[graphics]mode`: 6→4; `[input]mousesensitivity`: 100→30 | `[graphics]graphicsheight`: 720→1440; `[graphics]graphicswidth`: 1280→2560; `[input]mousesensitivity`: 100→65; `[misc]autoquicksavepage`: 0→1 |
| `f2_res.ini` | `b15ddcdafd6c` | `3ae175c2beef` | `26bf413a9de1` | `[main]windowed`: 1→0; `[main]windowed_fullscreen`: 1→0 | только байты/комментарии |
| `fallout2.cfg` | `0f87c099a4ee` | `2c91cc204d9c` | `b171edf75014` | `[system]splash`: 1→5 | `[system]splash`: 1→4 |
| `mods/companion_revive.ini` | `3ce3684a5393` | `3ce3684a5393` | `1c056e8e53b2` | совпадает | только байты/комментарии |
| `mods/gl_highlighting.ini` | `4034ddb1761e` | `4034ddb1761e` | `b0f68bdba376` | совпадает | `[highlighting]critters`: 1→0; `[highlighting]emptycorpses`: 1→0 |

## 5. Расхождения архивов `mods/*.dat` (все файлы в каталоге `mods/`)

| Мод `.dat` | Активен A/D/E | RC195 | D: | E: |
|---|---|---|---|---|
| `combat_ballistics.dat` | Y/Y/Y | `5b3062fd8d46` | `5b3062fd8d46` | `b71c17aabf0b` |
| `fo2_interface_upscaled.dat` | Y/Y/Y | `NONE/DIR` | `DIR` | `DIR` |
| `fo2_pip_timers.dat` | Y/Y/Y | `NONE/DIR` | `DIR` | `DIR` |
| `inventoryfilter.dat` | Y/Y/Y | `NONE/DIR` | `DIR` | `DIR` |
| `loc_text_1c.dat` | -/Y/- | `NONE/DIR` | `38a44a1439c7` | `NONE` |
| `loc_text_en.dat` | -/-/- | `NONE/DIR` | `f4273a5d57e6` | `NONE` |
| `loc_text_farg.dat` | -/-/- | `NONE/DIR` | `fd516b6b6bac` | `NONE` |
| `loc_text_levcorp.dat` | -/-/- | `NONE/DIR` | `675c1a2589c4` | `NONE` |
| `loc_voice_1c.dat` | -/Y/- | `NONE/DIR` | `7e8f63f3c388` | `NONE` |
| `loc_voice_en.dat` | -/-/- | `NONE/DIR` | `d231cb6595f8` | `NONE` |
| `loc_voice_farg.dat` | -/-/- | `NONE/DIR` | `50b283583910` | `NONE` |
| `loc_voice_levcorp.dat` | -/-/- | `NONE/DIR` | `55b278eae7d9` | `NONE` |
| `rpu_russian_uncensored.dat` | Y/Y/Y | `NONE/DIR` | `DIR` | `DIR` |
| `uwe_voice_1c_override.dat` | -/-/Y | `NONE/DIR` | `NONE` | `7e8f63f3c388` |
