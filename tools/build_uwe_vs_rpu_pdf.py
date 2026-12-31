"""Build an illustrated, Fallout 2 (1998 Black Isle) editorial PDF guide from Docs/UWE_VS_RPU_GUIDE_RU.md.

Uses Chrome or Edge headless --print-to-pdf. Zero external PDF libraries required.
"""
from __future__ import annotations

import html
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SRC_MD = ROOT / "Docs" / "UWE_VS_RPU_GUIDE_RU.md"
ASSETS_DIR = ROOT / "Docs" / "guide_assets"
OUT_HTML = ROOT / "Docs" / "Fallout2_UWE_vs_RPU_Guide_RU.html"
OUT_PDF = ROOT / "Docs" / "Fallout2_UWE_vs_RPU_Guide_RU.pdf"

CHAPTER_ART: dict[int, tuple[str, str, str]] = {
    1: ("sec_balance_switch.jpg", "ПРОФИЛИ И ЗАПУСК", "Расширенный режим, классический канон и переключатель боевого баланса"),
    2: ("sec_combat_ballistics.jpg", "БОЕВАЯ СИСТЕМА И ИИ", "Баллистика V3.2, укрытия, ночная точность, поведение врагов и спутников"),
    3: ("sec_weapons.jpg", "МЕТАНИЕ И СНАРЯЖЕНИЕ", "Дальность бросков, обычные ножи, быстрый подбор и цена перезарядки"),
    4: ("sec_survival_medicine_revive.jpg", "ВЫЖИВАНИЕ И МЕДИЦИНА", "Кровотечение, яд, бомба, полевой отдых, врачи и торговля"),
    5: ("sec_perks_special_revival.jpg", "РОЛЕВАЯ СИСТЕМА", "Характеристики в бою, книги навыков, новые и усиленные перки"),
    6: ("sec_dynamic_theft.jpg", "МИР, КВЕСТЫ И ЗАКОН", "Сюжетные выходы, разнообразие жителей, встречи и правила воровства"),
    7: ("sec_talking_heads.jpg", "ГРАФИКА, ЗВУК И ПЕРЕВОД", "Движок, интерфейс, перевод 18+, 3D-головы, озвучка и музыка 44.1 кГц"),
    8: ("sec_worldmap.jpg", "ДОРОЖНАЯ КАРТА", "Ближайшие обновления, крупные механики в работе и дальний ящик"),
}


def find_browser() -> Path:
    candidates = [
        Path(r"C:\Program Files\Google\Chrome\Application\chrome.exe"),
        Path(r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe"),
        Path(r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"),
        Path(r"C:\Program Files\Microsoft\Edge\Application\msedge.exe"),
    ]
    for c in candidates:
        if c.exists():
            return c
    raise FileNotFoundError("Chrome or Edge executable not found")


def asset_uri(filename: str) -> str:
    fp = ASSETS_DIR / filename
    if not fp.exists():
        raise FileNotFoundError(f"Missing guide asset: {fp}")
    return fp.as_uri()


def _badge_html(label: str) -> str:
    low = label.lower()
    if "тестируется" in low:
        cls = "badge badge-test"
    elif "эксперимент" in low:
        cls = "badge badge-exp"
    elif "в планах" in low:
        cls = "badge badge-plan"
    else:
        cls = "badge badge-ok"
    return f'<span class="{cls}">{html.escape(label)}</span>'


def inline_md(text: str) -> str:
    esc = html.escape(text, quote=False)
    # Turn italic status markers like *(1.1.5, Тестируется)* into compact typographic stamps
    esc = re.sub(
        r"\*\(([^)]*(?:Тестируется|Эксперимент|В планах)[^)]*)\)\*",
        lambda m: _badge_html(m.group(1)),
        esc,
    )
    esc = re.sub(r"`([^`]+)`", r"<code>\1</code>", esc)
    esc = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", esc)
    esc = re.sub(r"\*([^*]+)\*", r"<em>\1</em>", esc)
    return esc


def parse_sections(md_text: str) -> tuple[str, str, list[tuple[str, list[str]]]]:
    """Split markdown into (title, intro_lines, [(heading, lines), ...])."""
    title = ""
    intro: list[str] = []
    sections: list[tuple[str, list[str]]] = []
    cur_h: str | None = None
    cur_lines: list[str] = []

    for raw in md_text.splitlines():
        if raw.startswith("# "):
            title = raw[2:].strip()
            continue
        if raw.startswith("## "):
            if cur_h is not None:
                sections.append((cur_h, cur_lines))
            cur_h = raw[3:].strip()
            cur_lines = []
            continue
        if cur_h is None:
            intro.append(raw)
        else:
            cur_lines.append(raw)
    if cur_h is not None:
        sections.append((cur_h, cur_lines))
    return title, "\n".join(intro), sections


def render_blocks(lines: list[str]) -> str:
    out: list[str] = []
    in_ul = False
    in_table = False

    def close_ul():
        nonlocal in_ul
        if in_ul:
            out.append("</ul>")
            in_ul = False

    def close_table():
        nonlocal in_table
        if in_table:
            out.append("</tbody></table>")
            in_table = False

    for raw in lines:
        s = raw.strip()
        if not s or s == "---":
            close_ul()
            close_table()
            continue

        if s.startswith("|") and s.endswith("|"):
            close_ul()
            cells = [c.strip() for c in s[1:-1].split("|")]
            if all(re.fullmatch(r":?-{3,}:?", c) for c in cells):
                continue
            if not in_table:
                out.append(
                    "<table><thead><tr>"
                    + "".join(f"<th>{inline_md(c)}</th>" for c in cells)
                    + "</tr></thead><tbody>"
                )
                in_table = True
            else:
                out.append("<tr>" + "".join(f"<td>{inline_md(c)}</td>" for c in cells) + "</tr>")
            continue
        else:
            close_table()

        if s.startswith("### "):
            close_ul()
            out.append(f"<h3>{inline_md(s[4:].strip())}</h3>")
        elif s.startswith("> "):
            close_ul()
            out.append(f'<div class="callout">{inline_md(s[2:].strip())}</div>')
        elif s.startswith("- "):
            if not in_ul:
                out.append('<ul class="clean-list">')
                in_ul = True
            out.append(f"<li>{inline_md(s[2:].strip())}</li>")
        else:
            close_ul()
            out.append(f"<p>{inline_md(s)}</p>")

    close_ul()
    close_table()
    return "\n".join(out)


def build_cover(lead_quote: str) -> str:
    cover_img = asset_uri("cover_wasteland.jpg")
    return f"""
<section class="cover-page">
  <div class="cover-frame">
    <div class="cover-top-bar">
      <span>ULTIMATE WASTELAND EDITION</span>
      <span>СПРАВОЧНИК ИГРОКА · 2026</span>
    </div>

    <div class="cover-hero">
      <img src="{cover_img}" alt="Пустоши Северной Калифорнии" />
    </div>

    <div class="cover-title-block">
      <div class="cover-edition">ПОЛНЫЙ ПУТЕВОДИТЕЛЬ ПО СБОРКЕ · v1.1.5</div>
      <h1 class="cover-title">Fallout 2:<br/>Ultimate Wasteland Edition</h1>
      <div class="cover-sub">Все отличия от базового Restoration Project Updated (RPU v28)</div>
      <p class="cover-lead">{html.escape(lead_quote)}</p>
    </div>

    <div class="cover-stats">
      <div class="stat-cell">
        <div class="stat-num">2</div>
        <div class="stat-lbl">режима игры</div>
      </div>
      <div class="stat-cell">
        <div class="stat-num">57</div>
        <div class="stat-lbl">карточек модулей</div>
      </div>
      <div class="stat-cell">
        <div class="stat-num">248</div>
        <div class="stat-lbl">слотов 3D-голов</div>
      </div>
      <div class="stat-cell">
        <div class="stat-num">517</div>
        <div class="stat-lbl">реплик 18+</div>
      </div>
    </div>

    <div class="cover-footer">
      <div class="cover-legend">
        <span><span class="badge badge-ok">Работает</span> стабильная часть</span>
        <span><span class="badge badge-test">Тестируется</span> на обкатке</span>
        <span><span class="badge badge-exp">Эксперимент</span> по желанию</span>
        <span><span class="badge badge-plan">В планах</span> на будущее</span>
      </div>
      <div class="cover-meta">КАНОН BLACK ISLE 1998 · АВТООБНОВЛЯЕМОЕ ИЗДАНИЕ</div>
    </div>
  </div>
</section>
"""


def build_toc(sections: list[tuple[str, list[str]]], status_lines: list[str]) -> str:
    equip_img = asset_uri("banner_equipment.jpg")
    toc_items = []
    for h, _ in sections:
        m = re.match(r"^(\d+)\.\s+(.*)$", h)
        if not m:
            continue
        num = int(m.group(1))
        name = m.group(2)
        _, _, desc = CHAPTER_ART.get(num, ("", "", ""))
        toc_items.append(
            f"""
            <div class="toc-item">
              <div class="toc-num">{num:02d}</div>
              <div class="toc-body">
                <div class="toc-name">{html.escape(name)}</div>
                <div class="toc-desc">{html.escape(desc)}</div>
              </div>
            </div>
            """
        )

    status_html = []
    for line in status_lines:
        s = line.strip()
        if s.startswith("- "):
            raw = s[2:]
            m = re.match(r"^\*\*([^*]+)\*\*:\s*(.*)$", raw)
            if m:
                lbl, desc = m.group(1), m.group(2)
                status_html.append(
                    f'<div class="status-row">{_badge_html(lbl)}<span>{html.escape(desc)}</span></div>'
                )

    return f"""
<section class="toc-page">
  <div class="toc-banner">
    <img src="{equip_img}" alt="Снаряжение путника" />
  </div>

  <div class="toc-heading-row">
    <h2>Содержание</h2>
    <span class="toc-tag">РЕДАКЦИЯ v1.1.5</span>
  </div>

  <div class="toc-grid">
    {''.join(toc_items)}
  </div>

  <div class="legend-panel">
    <div class="legend-title">Как читать статусы в этом справочнике</div>
    <div class="status-grid">
      {''.join(status_html)}
    </div>
  </div>

  <div class="note-strip">
    Этот справочник собирается из единого исходника и обновляется после крупных правок.
    Здесь нет служебных кодов, имён файлов и лишних терминов: только то, что реально меняется в игре.
  </div>
</section>
"""


def build_chapter(num: int, heading: str, lines: list[str]) -> str:
    art_file, kicker, caption = CHAPTER_ART.get(num, ("", "", ""))
    # Enrich Chapter 5's dense perk buff line into a clean readable mini-table without altering source MD
    if num == 5:
        enhanced_lines: list[str] = []
        for l in lines:
            if "Усилены слабые перки:" in l:
                enhanced_lines.append("### Усиление слабых перков")
                enhanced_lines.append("| Перк | Прибавка / условие | Перк | Прибавка / условие |")
                enhanced_lines.append("| --- | --- | --- | --- |")
                enhanced_lines.append("| Мастер воровства | `+25%` | Торгаш | `+30%` |")
                enhanced_lines.append("| Призрак | `+40%` | Безобидный | `+30%` |")
                enhanced_lines.append("| Выживальщик | `+30%` | Мастер на все руки | `+15%` |")
                enhanced_lines.append("| Рейнджер | `+20%` | Медик | `+15%` |")
                enhanced_lines.append("| Сапёр | `+20%` | Пироман | `+10%`, Метание `75%` |")
                enhanced_lines.append("| Переговорщик | `+15%` | Осторожный | `+5%` |")
                enhanced_lines.append("- **Убийца:** теперь открывается через Холодное `80%` или Рукопашную `80%`.")
            else:
                enhanced_lines.append(l)
        lines = enhanced_lines
    body_html = render_blocks(lines)
    # Remove leading number from heading for cleaner editorial header
    clean_title = re.sub(r"^\d+\.\s+", "", heading)
    # Compact 2-column layout ONLY for long flat bullet chapters (7)
    body_cls = "chapter-body chapter-body-cols" if num == 7 else "chapter-body"
    if num in (2, 3):
        body_cls += " chapter-body-tight"
    # Clean page starts for balanced 9-page layout: P3(Ch1), P4-5(Ch2+Ch3), P6(Ch4), P7(Ch5), P8(Ch6), P9(Ch7+Ch8)
    brk_cls = "chapter-break" if num in (1, 2, 4, 5, 6, 7) else "chapter-flow"
    art_html = ""
    if art_file:
        hero_cls = "chapter-hero chapter-hero-compact" if num == 3 else "chapter-hero"
        art_html = f"""
        <div class="{hero_cls}">
          <img src="{asset_uri(art_file)}" alt="{html.escape(clean_title)}" />
          <div class="chapter-hero-shade"></div>
          <div class="chapter-hero-text">
            <div class="chapter-kicker">ГЛАВА {num:02d} · {html.escape(kicker)}</div>
            <h2>{html.escape(clean_title)}</h2>
            <div class="chapter-caption">{html.escape(caption)}</div>
          </div>
        </div>
        """
    return f"""
<section class="chapter {brk_cls}">
  {art_html}
  <div class="{body_cls}">
    {body_html}
  </div>
</section>
"""


CSS = r"""
@page {
  size: A4;
  margin: 15mm 14mm 15mm 14mm;
  background: #f5f0e5;
  @top-left {
    content: "FALLOUT 2 · ULTIMATE WASTELAND EDITION";
    font-family: Consolas, "Courier New", monospace;
    font-size: 7pt;
    letter-spacing: 0.08em;
    color: #6b685e;
    border-bottom: 0.5pt solid #cfc6b2;
    padding-bottom: 4pt;
    margin-bottom: 6pt;
    white-space: nowrap;
    vertical-align: bottom;
  }
  @top-center {
    content: "";
    border-bottom: 0.5pt solid #cfc6b2;
    padding-bottom: 4pt;
    margin-bottom: 6pt;
  }
  @top-right {
    content: "ПУТЕВОДИТЕЛЬ VS RPU v28";
    font-family: Consolas, "Courier New", monospace;
    font-size: 7pt;
    letter-spacing: 0.08em;
    color: #6b685e;
    border-bottom: 0.5pt solid #cfc6b2;
    padding-bottom: 4pt;
    margin-bottom: 6pt;
    white-space: nowrap;
    vertical-align: bottom;
  }
  @bottom-left {
    content: "РАБОЧАЯ СБОРКА v1.1.5 · КАНОН 1998";
    font-family: Consolas, "Courier New", monospace;
    font-size: 7pt;
    letter-spacing: 0.06em;
    color: #6b685e;
    border-top: 0.5pt solid #cfc6b2;
    padding-top: 4pt;
    white-space: nowrap;
    vertical-align: top;
  }
  @bottom-center {
    content: "";
    border-top: 0.5pt solid #cfc6b2;
    padding-top: 4pt;
  }
  @bottom-right {
    content: "СТР. " counter(page) " / " counter(pages);
    font-family: Consolas, "Courier New", monospace;
    font-size: 7pt;
    letter-spacing: 0.06em;
    color: #3f443d;
    border-top: 0.5pt solid #cfc6b2;
    padding-top: 4pt;
    white-space: nowrap;
    vertical-align: top;
  }
}

@page :first {
  margin: 0;
  background: #1a201b;
  @top-left { content: none; border: none; }
  @top-center { content: none; border: none; }
  @top-right { content: none; border: none; }
  @bottom-left { content: none; border: none; }
  @bottom-center { content: none; border: none; }
  @bottom-right { content: none; border: none; }
}

* { box-sizing: border-box; }

html, body {
  margin: 0;
  padding: 0;
  background: #f5f0e5;
  color: #222520;
  font-family: "Segoe UI", Arial, sans-serif;
  font-size: 9pt;
  line-height: 1.46;
  -webkit-print-color-adjust: exact;
  print-color-adjust: exact;
}

/* ==================== COVER PAGE ==================== */
.cover-page {
  width: 210mm;
  height: 297mm;
  background: #1a201b;
  color: #eee6d3;
  padding: 13mm 14mm 12mm 14mm;
  display: flex;
  flex-direction: column;
  page-break-after: always;
}

.cover-frame {
  flex: 1;
  border: 0.75pt solid rgba(201, 143, 50, 0.48);
  padding: 9mm 10mm 8mm 10mm;
  display: flex;
  flex-direction: column;
  justify-content: space-between;
}

.cover-top-bar {
  display: flex;
  justify-content: space-between;
  font-family: Consolas, "Courier New", monospace;
  font-size: 8pt;
  letter-spacing: 0.14em;
  color: #c98f32;
  padding-bottom: 5mm;
  border-bottom: 0.5pt solid rgba(201, 143, 50, 0.35);
}

.cover-hero {
  margin: 6mm 0 7mm 0;
  border: 0.75pt solid rgba(201, 143, 50, 0.55);
  overflow: hidden;
  background: #111612;
}

.cover-hero img {
  display: block;
  width: 100%;
  height: 92mm;
  object-fit: cover;
}

.cover-title-block {
  margin-bottom: 6mm;
}

.cover-edition {
  font-family: Consolas, "Courier New", monospace;
  font-size: 8pt;
  letter-spacing: 0.14em;
  color: #c98f32;
  margin-bottom: 3mm;
}

.cover-title {
  font-family: Georgia, "Times New Roman", serif;
  font-size: 27pt;
  font-weight: 700;
  line-height: 1.12;
  letter-spacing: -0.015em;
  color: #f3ecdc;
  margin: 0 0 3.5mm 0;
}

.cover-sub {
  font-size: 12pt;
  font-weight: 400;
  color: #d6cbb3;
  margin-bottom: 4.5mm;
}

.cover-lead {
  font-size: 9.4pt;
  line-height: 1.54;
  color: #c4bba6;
  margin: 0;
  max-width: 158mm;
  padding-top: 3.5mm;
  border-top: 0.5pt solid rgba(238, 230, 211, 0.2);
}

.cover-stats {
  display: table;
  width: 100%;
  border-top: 0.5pt solid rgba(201, 143, 50, 0.35);
  border-bottom: 0.5pt solid rgba(201, 143, 50, 0.35);
  padding: 4.5mm 0;
  margin-bottom: 5mm;
}

.stat-cell {
  display: table-cell;
  width: 25%;
  text-align: center;
  border-right: 0.5pt solid rgba(238, 230, 211, 0.16);
}

.stat-cell:last-child { border-right: none; }

.stat-num {
  font-family: Georgia, "Times New Roman", serif;
  font-size: 19pt;
  font-weight: 700;
  color: #e6b25b;
  font-variant-numeric: tabular-nums;
  line-height: 1.1;
}

.stat-lbl {
  font-family: Consolas, "Courier New", monospace;
  font-size: 7.2pt;
  letter-spacing: 0.06em;
  color: #bfb59e;
  margin-top: 1.5mm;
  text-transform: uppercase;
}

.cover-footer {
  display: flex;
  flex-direction: column;
  gap: 3mm;
}

.cover-legend {
  display: flex;
  justify-content: space-between;
  flex-wrap: wrap;
  gap: 2mm;
  font-size: 7.8pt;
  color: #c8bfaa;
}

.cover-meta {
  font-family: Consolas, "Courier New", monospace;
  font-size: 7.2pt;
  letter-spacing: 0.12em;
  color: #8f8a7d;
  text-align: center;
  padding-top: 2.5mm;
  border-top: 0.5pt solid rgba(238, 230, 211, 0.14);
}

/* ==================== TOC PAGE ==================== */
.toc-page {
  page-break-after: always;
}

.toc-banner {
  border: 0.75pt solid #b8ae96;
  overflow: hidden;
  margin-bottom: 7mm;
}

.toc-banner img {
  display: block;
  width: 100%;
  height: 62mm;
  object-fit: cover;
}

.toc-heading-row {
  display: flex;
  justify-content: space-between;
  align-items: baseline;
  border-bottom: 1.5pt solid #262e27;
  padding-bottom: 2.5mm;
  margin-bottom: 5mm;
}

.toc-heading-row h2 {
  font-family: Georgia, "Times New Roman", serif;
  font-size: 18pt;
  color: #1b221c;
  margin: 0;
}

.toc-tag {
  font-family: Consolas, "Courier New", monospace;
  font-size: 7.8pt;
  letter-spacing: 0.1em;
  color: #8f6218;
}

.toc-grid {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 4mm 7mm;
  margin-bottom: 8mm;
}

.toc-item {
  display: flex;
  gap: 3.5mm;
  padding: 2.8mm 0;
  border-bottom: 0.5pt solid #d2c9b5;
  align-items: flex-start;
}

.toc-num {
  font-family: Consolas, "Courier New", monospace;
  font-size: 12pt;
  font-weight: 700;
  color: #8f6218;
  font-variant-numeric: tabular-nums;
  line-height: 1.15;
  min-width: 8mm;
}

.toc-name {
  font-family: Georgia, "Times New Roman", serif;
  font-size: 10pt;
  font-weight: 700;
  color: #1c231d;
  margin-bottom: 0.8mm;
}

.toc-desc {
  font-size: 8.1pt;
  line-height: 1.38;
  color: #525148;
}

.legend-panel {
  background: #ede6d6;
  border: 0.6pt solid #c9bfa7;
  padding: 4.5mm 5.5mm;
  margin-bottom: 5mm;
}

.legend-title {
  font-family: Georgia, "Times New Roman", serif;
  font-size: 10.5pt;
  font-weight: 700;
  color: #1f2620;
  margin-bottom: 3mm;
}

.status-grid {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 2.5mm 5mm;
}

.status-row {
  display: flex;
  align-items: center;
  gap: 2.5mm;
  font-size: 8.4pt;
  color: #343731;
}

.note-strip {
  font-size: 8.3pt;
  line-height: 1.45;
  color: #4f4e45;
  padding: 3.5mm 4.5mm;
  border: 0.5pt dashed #b8ae96;
  background: #faf6ed;
}

/* ==================== CHAPTERS ==================== */
.chapter-break {
  page-break-before: always;
}

.chapter-flow {
  margin-top: 6mm;
}

.chapter-hero {
  position: relative;
  width: 100%;
  height: 36mm;
  border: 0.75pt solid #b2a78e;
  overflow: hidden;
  margin-bottom: 4.5mm;
  page-break-inside: avoid;
  page-break-after: avoid;
  background: #1b211c;
}

.chapter-hero img {
  display: block;
  width: 100%;
  height: 100%;
  object-fit: cover;
  object-position: center 35%;
}

.chapter-hero-compact {
  height: 29mm;
  margin-bottom: 3mm;
}

.chapter-hero-shade {
  position: absolute;
  inset: 0;
  background:
    linear-gradient(180deg, rgba(16, 21, 17, 0.72) 0%, rgba(16, 21, 17, 0.25) 45%, rgba(16, 21, 17, 0.88) 100%),
    linear-gradient(90deg, rgba(16, 21, 17, 0.94) 0%, rgba(16, 21, 17, 0.74) 60%, rgba(16, 21, 17, 0.28) 100%);
}

.chapter-hero-text {
  position: absolute;
  left: 5.5mm;
  right: 12mm;
  bottom: 4.2mm;
  color: #f4ecdb;
}

.chapter-kicker {
  font-family: Consolas, "Courier New", monospace;
  font-size: 7.2pt;
  letter-spacing: 0.13em;
  color: #e2ae56;
  margin-bottom: 1.2mm;
}

.chapter-hero-text h2 {
  font-family: Georgia, "Times New Roman", serif;
  font-size: 15.5pt;
  font-weight: 700;
  line-height: 1.15;
  color: #f8f2e4;
  margin: 0 0 1.2mm 0;
  border: none;
  padding: 0;
}

.chapter-caption {
  font-size: 8.1pt;
  color: #ddd4bf;
  line-height: 1.3;
}

.chapter-body h3 {
  font-family: Georgia, "Times New Roman", serif;
  font-size: 10.2pt;
  font-weight: 700;
  color: #1f2720;
  margin: 4mm 0 1.6mm 0;
  padding-bottom: 1mm;
  border-bottom: 0.6pt solid #cfc6b2;
  page-break-after: avoid;
}

.chapter-body p {
  margin: 0 0 2mm 0;
  text-wrap: pretty;
}

.clean-list {
  margin: 0 0 2.5mm 0;
  padding-left: 4.8mm;
}

.clean-list li {
  margin: 0 0 1.45mm 0;
  padding-left: 0.4mm;
  break-inside: avoid;
  page-break-inside: avoid;
}

.clean-list li::marker {
  color: #8f6218;
}

.chapter-body-tight {
  font-size: 8.3pt;
  line-height: 1.38;
}

.chapter-body-tight h3 {
  margin: 2.8mm 0 1.2mm 0;
  font-size: 9.6pt;
}

.chapter-body-tight .clean-list li {
  margin: 0 0 1.0mm 0;
}

.chapter-body-cols {
  column-count: 2;
  column-gap: 6mm;
  font-size: 8.5pt;
  line-height: 1.42;
}

.callout {
  background: #ece5d5;
  border: 0.6pt solid #c4b99f;
  padding: 2.5mm 3.5mm;
  margin: 2.2mm 0 3mm 0;
  font-size: 8.4pt;
  color: #353831;
  page-break-inside: avoid;
}

code {
  font-family: Consolas, "Courier New", monospace;
  font-size: 8pt;
  background: #e9e2d2;
  color: #202520;
  padding: 0.3pt 2.4pt;
  border-radius: 1.5pt;
  font-variant-numeric: tabular-nums;
}

/* ==================== TABLES ==================== */
table {
  width: 100%;
  border-collapse: collapse;
  margin: 2.5mm 0 4mm 0;
  font-size: 8.4pt;
  page-break-inside: avoid;
}

th, td {
  border: 0.5pt solid #c9bfa7;
  padding: 1.9mm 2.8mm;
  text-align: left;
  vertical-align: top;
}

thead th {
  background: #252e26;
  color: #f3ecdc;
  font-family: "Segoe UI", Arial, sans-serif;
  font-weight: 600;
  font-size: 8pt;
  letter-spacing: 0.02em;
}

tbody tr:nth-child(even) td {
  background: #eee8da;
}

tbody tr:nth-child(odd) td {
  background: #faf6ed;
}

/* ==================== STATUS BADGES ==================== */
.badge {
  display: inline-block;
  font-family: Consolas, "Courier New", monospace;
  font-size: 6.7pt;
  font-weight: 700;
  letter-spacing: 0.04em;
  text-transform: uppercase;
  padding: 0.6pt 3pt;
  border-radius: 1.5pt;
  white-space: nowrap;
  vertical-align: middle;
  line-height: 1.35;
}

.badge-ok {
  background: #dde5da;
  color: #2b422d;
  border: 0.5pt solid #9db09a;
}

.badge-test {
  background: #f0e3c7;
  color: #704b10;
  border: 0.5pt solid #cfa863;
}

.badge-exp {
  background: #dce3e6;
  color: #31444e;
  border: 0.5pt solid #9ab0ba;
}

.badge-plan {
  background: #e7e3da;
  color: #514e47;
  border: 0.5pt solid #bdb7a8;
}

.colophon {
  margin-top: 7mm;
  padding-top: 3mm;
  border-top: 0.75pt solid #c9bfa7;
  font-family: Consolas, "Courier New", monospace;
  font-size: 7.4pt;
  color: #6b685e;
  display: flex;
  justify-content: space-between;
  page-break-inside: avoid;
}
"""


def main() -> int:
    md_text = SRC_MD.read_text(encoding="utf-8")
    _, intro, sections = parse_sections(md_text)

    # Extract cover lead quote cleanly
    lead_match = re.search(r">\s*\*\*Коротко:\*\*\s*(.+)", intro)
    lead_quote = lead_match.group(1).strip() if lead_match else ""
    if lead_quote:
        lead_quote = lead_quote[0].upper() + lead_quote[1:]

    status_lines: list[str] = []
    chapters: list[tuple[int, str, list[str]]] = []
    for h, lines in sections:
        m = re.match(r"^(\d+)\.\s+", h)
        if m:
            chapters.append((int(m.group(1)), h, lines))
        elif "статусы" in h.lower():
            status_lines = lines

    parts = [
        build_cover(lead_quote),
        build_toc(sections, status_lines),
    ]
    for num, h, lines in chapters:
        parts.append(build_chapter(num, h, lines))

    parts.append(
        '<div class="colophon">'
        '<span>Fallout 2: Ultimate Wasteland Edition (2026) · База: RPU v28</span>'
        '<span>Справочник обновляется автоматически при крупных версиях</span>'
        '</div>'
    )

    full_html = (
        '<!doctype html><html lang="ru"><head><meta charset="utf-8"/>'
        "<title>Fallout 2 UWE vs RPU v28</title>"
        f"<style>{CSS}</style></head><body>"
        + "\n".join(parts)
        + "</body></html>"
    )
    OUT_HTML.write_text(full_html, encoding="utf-8")

    browser = find_browser()
    cmd = [
        str(browser),
        "--headless=new",
        "--disable-gpu",
        "--allow-file-access-from-files",
        "--no-pdf-header-footer",
        f"--print-to-pdf={OUT_PDF}",
        OUT_HTML.as_uri(),
    ]
    res = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=90)
    if res.returncode != 0 or not OUT_PDF.exists():
        print("PDF generation failed:", res.returncode, res.stderr, file=sys.stderr)
        return 1
    data = OUT_PDF.read_bytes()
    if not data.startswith(b"%PDF-"):
        print("Output is not a valid PDF", file=sys.stderr)
        return 1
    pages = len(re.findall(rb"/Type\s*/Page\b", data))
    print(f"OK: {OUT_PDF} | {len(data):,} bytes | {pages} pages | browser={browser.name}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
