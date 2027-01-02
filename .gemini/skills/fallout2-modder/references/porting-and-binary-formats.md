# Сравнение сборок, хирургический перенос и бинарные форматы (.PRO / DAT2)

## 1. Правила заимствования из внешних сборок

Источники:
- **Донор Foxx (`ReBuild by Foxx v19.03.26`):** `E:\Games\Fallout 2 (Expansion Version)\` (`master.dat`, `critter.dat` — монолитная упаковка, русские тексты хранятся внутри `text\english\` внутри `master.dat`).
- **Сторонние конверсии в очереди (Трек В):** `Fallout_Sonora_v1.16.4_Complete.zip`, `Fallout_Nevada_Extended_HD_v2.0.3.4.exe`, `Megamod`.

### Железный запрет слепого копирования (Anti-Blind-Copy)
Категорически запрещено накатывать `master.dat`, целые `.pro` или `.msg` поверх нашей сборки:
1. Убьет баланс патронов, цен и урона `rpu_y_ecco.dat`.
2. Затрет наши квестовые ветки (Смитти, Джоуи, Корнелиус, Дантоны, Трой, Т-Рэй, Кэссиди) и `{LipTag}` говорящих голов Talking Heads.
3. Занесет посторонние строки меню вроде реликта *«Fallout: Nevada»* в `scrnset.msg` (FIX-46).
4. Сломает 64-bit совместимость с `dustlight.exe`.

### Алгоритм хирургического переноса
1. Запустить CLI-движок сравнения:
   - Диалоги: `py "$env:USERPROFILE\.gemini\config\skills\fallout2-modder\scripts\diff_engine.py" msg <npc_name>`
   - Прототипы: `py "$env:USERPROFILE\.gemini\config\skills\fallout2-modder\scripts\diff_engine.py" pro <PID>`
   - Поиск текста у донора: `py "$env:USERPROFILE\.gemini\config\skills\fallout2-modder\scripts\diff_engine.py" search "<фраза>"`
2. Выбрать только нужные дельты (например, недостающие женские реплики `{10000}+` / `dialog_female`, ассеты анимаций `HMR*`, карты EPA).
3. Проверить через фильтр Black Isle 1998 и `CP1251`, сохранить наши `{LipTag}`, `%d`/`%s` и характеристики EcCo.
4. Упаковать в верхний слой (`mods/rpu_russian_uncensored.dat` или целевой `.dat` трибьюта), проверить по 7 шагам конвейера.

---

## 2. Бинарная спецификация `.PRO` (ТОЧНАЯ ПРОВЕРЕННАЯ РАЗМЕТКА!)

Все файлы `.pro` в Fallout 2 хранятся строго в порядке байтов **Big-Endian (`>`)**.
**Критическое предупреждение (почему часто ошибаются парсеры):** общие поля предмета занимают **21 байт (`0x24..0x38`)**, где последнее поле `SoundID` занимает **ровно 1 байт (`uint8` по `0x38`)**. Поэтому данные конкретного типа (Оружие, Броня, Патроны и др.) начинаются **ровно со смещения `0x39` (57-й байт)**!

### Заголовок любого Item `.PRO` (`0x00 .. 0x38`, 57 байт)
| Смещение | Тип | Поле | Описание |
|---|---|---|---|
| `0x00` | `uint32_be` | `PID` | ID прототипа |
| `0x04` | `int32_be` | `TextID` | Базовый номер в `pro_item.msg` (`PID * 100`) |
| `0x08` | `uint32_be` | `FID` | Спрайт на земле (`.frm`) |
| `0x0C` | `uint32_be` | `LightRadius` | Радиус освещения |
| `0x10` | `uint32_be` | `LightIntensity` | Яркость освещения |
| `0x14` | `uint32_be` | `Flags` | Флаги предмета |
| `0x18` | `uint32_be` | `FlagsExt` | Расширенные флаги |
| `0x1C` | `int32_be` | `SID` | Script ID (`-1` = нет) |
| `0x20` | `uint32_be` | `TypeID` | `0`=Armor, `1`=Container, `2`=Drug, `3`=Weapon, `4`=Ammo, `5`=Misc, `6`=Key |
| `0x24` | `uint32_be` | `MaterialID` | Материал (металл, дерево, пластик и т.д.) |
| `0x28` | `uint32_be` | `Size` | Объем |
| `0x2C` | `uint32_be` | `Weight` | Вес (в фунтах) |
| `0x30` | `uint32_be` | `Cost` | Базовая цена |
| `0x34` | `uint32_be` | `InvFID` | Спрайт в инвентаре |
| `0x38` | **`uint8`** | `SoundID` | **1 байт! Сдвигает всё далее на +1 байт** |

### Поля Оружия (`TypeID = 3`, итого 122 байта, старт с `0x39`)
| Смещение | Тип | Поле |
|---|---|---|
| `0x39` | `uint32_be` | `AnimCode` (например `0x0D` = 13 для кастомной анимации винтовки RPU) |
| `0x3D` | `uint32_be` | `MinDmg` |
| `0x41` | `uint32_be` | `MaxDmg` |
| `0x45` | `uint32_be` | `DmgType` (`0`=Normal..`6`=Explosion) |
| `0x49` | `uint32_be` | `MaxRangePrimary` |
| `0x4D` | `uint32_be` | `MaxRangeSecondary` |
| `0x51` | `int32_be` | `ProjPID` |
| `0x55` | `uint32_be` | `MinST` |
| `0x59` | `uint32_be` | `AP_Primary` |
| `0x5D` | `uint32_be` | `AP_Secondary` |
| `0x61` | `uint32_be` | `CritFailTable` |
| `0x65` | `int32_be` | `Perk` (`-1` = нет) |
| `0x69` | `uint32_be` | `BurstRounds` |
| `0x6D` | `uint32_be` | `Caliber` |
| `0x71` | `int32_be` | `AmmoPID` |
| `0x75` | `uint32_be` | `MaxAmmo` |
| `0x79` | `uint8` | `AttackSoundID` |

### Поля Брони (`TypeID = 0`, итого 129 байт, старт с `0x39`)
| Смещение | Тип | Поле |
|---|---|---|
| `0x39` | `int32_be` | `AC` |
| `0x3D` | `int32_be[7]` | `DR[0..6]` (28 байт) |
| `0x59` | `int32_be[7]` | `DT[0..6]` (28 байт) |
| `0x75` | `int32_be` | `Perk` |
| `0x79` | `uint32_be` | `MaleFID` |
| `0x7D` | `uint32_be` | `FemaleFID` |

*(Примечание: индексация в `items.lst` 1-основная: PID 1 соответствует строке 1 = `00000003.pro`, а не обязательно `00000001.pro`! Всегда резолвить имя файла `.pro` через `proto/items/items.lst`!)*

---

## 3. Бинарный формат архива DAT2 (Interplay)
- Сжатые/несжатые блоки данных с начала файла.
- Каталог файлов (File Tree) в конце архива: `<uint32_le FileCount>`, далее для каждой записи `<uint32_le NameLen><ASCII Name с '\'><uint8 IsCompressed><uint32_le RealSize><uint32_le PackedSize><uint32_le Offset>`.
- Последние 8 байт архива: `<uint32_le TreeSize><uint32_le TotalFileSize>`.
- Для упаковки использовать `tools/pack_dat.py` или метод из `diff_engine.py`.
