# Графика, шейдеры, FRM/PAL и рендереры Fallout 2 (sFall DX9 & Dustlight CE)

## 1. Два графических конвейера сборки

| Конвейер | Профили | API и особенности | Где конфиги и ресурсы |
|---|---|---|---|
| **sFall 5.1.5.1 DX9** | `Fallout2_Gameplay`, `Fallout2_HD\fallout2.exe` | `Mode=6` (DX9 Borderless) / `Mode=4` (Fullscreen), `GPUBlt=1`, `TextureFilter=2`, `Use32BitHeadGraphics=1`, `HiResMode=1` (`SCALE_2X=1`). Поддержка HLSL `.fx` (SM 2.0/3.0) и ReShade DX9 (`d3d9.dll`). | `ddraw.ini`, `f2_res.ini`, `DATA\shaders\*.fx`, `reshade-shaders\`, `launcher_nextgen\presets\reshade\` |
| **Dustlight 0.9.4-beta** | `Fallout2_HD\dustlight.exe` | Открытый C++ движок CE (SDL2 + DirectX 11). Внешние HD-ассеты `hd\` (`2x`/`3x`/`4x`), динамический свет `[hd_light]`, пост-эффекты `[hd_post]`, HD UI `[hd]`. Если мод меняет оригинальный `.frm`, кадр откатывается к оригиналу. | `fallout2.cfg` (секции `[screen]`, `[hd_light]`, `[hd_post]`, `[hd]`), папка `hd\` |

---

## 2. Шейдеры в sFall DX9 (`.fx` + SSL)

1. **Глобальные пост-процесс шейдеры (`ddraw.ini`):**
   - `GlobalShaderFile=shader1.fx,shader2.fx` — файлы из `<GameRoot>\DATA\shaders\` (или внутри `.dat` в папке `shaders\`).
   - Встроенные переменные от sFall: `sampler s0` (экранный буфер), `int w`, `int h`, `float2 rcpres` (`1.0 / resolution`), `int tickcount`.
2. **Контекстные шейдеры через скрипты (`.ssl`):**
   - Управляются нативными опкодами sFall (с проверкой `graphics_funcs_available`):
     - `sid := load_shader("MapBlur.fx");`
     - `set_shader_mode(sid, ...);` — привязка к режимам игры (карта мира, диалог, инвентарь, меню, бой; режим bitmask — см. `sfall.h`).
     - `activate_shader(sid);` / `deactivate_shader(sid);`
     - `set_shader_float(sid, "param", val);` / `set_shader_int(sid, "param", val);`
   - Эталон в проекте: `mods/MapBlurFX.dat/shaders/MapBlur.fx` + `gl_map_blur_fx.ssl` (9 выборок на пиксель, защита `graphics_funcs_available`).
3. **ReShade DX9:**
   - Подключается через `d3d9.dll` и пресеты в `launcher_nextgen\presets\reshade\`. Позволяет вешать `LUT.fx` (цветокоррекция), `Deband.fx`, `UIMask.fx` (маскирование HUD, чтобы эффекты не портили шрифты и интерфейс), `LumaSharpen.fx`.

---

## 3. Бинарные форматы графики и палитра

1. **Палитра `color.pal` (256 цветов, 6-bit RGB `0..63`):**
   - Все стандартные `.frm` используют индексированную 8-битную палитру.
   - **Индекс `0`** — прозрачный фон.
   - **Индексы `229..254`** — зарезервированные анимированные цвета движка (слизь, огонь, пульсирующие экраны, мигающие индикаторы). При квантовании новых спрайтов через `PIL`/`numpy` эти индексы **строго исключать** из палитры обычных пикселей, иначе текстура начнет мигать в игре!
2. **Спрайты `.frm` (и `.fr0..fr5` для 6 изометрических ракурсов):**
   - Заголовок `0x3E` (62 байта, Big-Endian): версия, FPS, ActionFrame, кол-во кадров на направление, смещения осей `X/Y` для каждого из 6 направлений, далее блоки кадров (`width`, `height`, `size`, `offsetX`, `offsetY`, `pixels`).
   - В `art/critters/` действует правило 6 направлений; в `art/inven/`, `art/items/`, `art/intrface/` — 1 направление.
3. **32-bit графика (sFall DX9):**
   - `Use32BitHeadGraphics=1` снимает 256-цветный потолок для говорящих голов (`art/heads/`), позволяя использовать 32-bit ARGB без бандинга на лицах.
   - В сборке уже подключены `fo2_interface_upscaled.dat` и `talking_heads.dat`.
4. **Интерфейс и шрифты:**
   - `art/intrface/` — панели HUD, инвентарь, Pip-Boy, главное меню, сплеш-экраны (`splash*.rix` / PNG-оверрайды). Кнопки в движке привязаны к фиксированным координатам (для нестандартного сдвига нужны правки через `f2_res` или `sfall` UI-хуки).

---

## 4. Правила производства и защиты

1. **Стиль Black Isle 1998:** при генерации концептов/иконок/сплешей (`image-generator` + `PIL`) — ржавый металл, бакелит, ЭЛТ-фосфор (зеленый/янтарный), зернистая пререндер-стилистика 90-х, без современного неона и глянцевого AI-слопа.
2. **Launcher-First Lock:** любые изменения `ddraw.ini`, `f2_res.ini`, `fallout2.cfg` или пресетов ReShade обязательно дублировать в `launcher_nextgen/main.py` и пересобирать `Fallout2_NextGen_Launcher.exe`.
3. **GPU Thermal Guard (RTX 2060S):** не вешать тяжелые многопроходные шейдеры без проверки `LimitFPS=0`, `ProcessorIdle=1`, NVIDIA DRS `120 FPS` и `REFRESH_RATE=60`. В `sFall 5.1.5.1` отсутствует `set_shader_type(shader, 4)` для отделения фона от UI, поэтому полноэкранные шейдеры размытия (`MapBlurFX` и аналоги) держатся выключенными.
