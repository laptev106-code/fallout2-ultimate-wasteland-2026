"""
Fallout 2 Ultimate Wasteland 2026 // Next-Gen Desktop Launcher
Powered by pywebview (Microsoft Edge WebView2 Hardware-Accelerated Core).
"""
import os
import sys
# Enable seamless autoplay for ambient CRT hum and game sounds in Edge WebView2
os.environ["WEBVIEW2_ADDITIONAL_BROWSER_ARGUMENTS"] = "--autoplay-policy=no-user-gesture-required"
import json
import zipfile
import subprocess
import webbrowser
import shutil
import re
import ctypes
import struct
from datetime import datetime

# Mandatory imports for PyInstaller bundled pywebview HTTP runtime
import email
import email.message
import email.parser
import email.policy
import email.utils
import http
import http.server
import wsgiref
import wsgiref.simple_server

import webview
from pathlib import Path
import updater
from updater import GameUpdater

try:
    ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID("genix106.fallout2.ultimate.launcher.2026.gold13")
except Exception:
    pass

class LauncherBridge:
    def __init__(self, root_dir: str):
        self.root_dir = root_dir
        # Автоопределение: двухдвижковая папка или прямая папка игры
        if any(os.path.isdir(os.path.join(self.root_dir, name)) for name in ("Fallout2_Gameplay", "Fallout2_HD")):
            self.gameplay_dir = os.path.join(self.root_dir, "Fallout2_Gameplay")
            self.hd_dir = os.path.join(self.root_dir, "Fallout2_HD")
        else:
            self.gameplay_dir = self.root_dir
            self.hd_dir = self.root_dir
        self.backups_dir = os.path.join(self.root_dir, "Backups")
        self.config_file = os.path.join(self.root_dir, "launcher_config.json")
        self._window = None
        self.updater = GameUpdater(self.root_dir)
        self._updated = "--updated" in sys.argv and (Path(root_dir)/"_update_staging/transaction.json").exists()
        self._commit_pending = False
        self._last_drs = None
        self._migration_status = None
        self._migration_blocked = False
        self._migration_block_reason = ""
        if updater.is_game_running():
            # Read-only launcher while any supported engine is active. No INI recovery or DRS.
            if self._updated:
                raise RuntimeError("Игра запущена. Изменение файлов заблокировано.")
            return
        if self._updated:
            updater.enlist_config(Path(root_dir))
        ini_mig = updater.migrate_gameplay(root_dir)
        if isinstance(ini_mig, dict) and ini_mig.get("conflicts") and self._updated:
            stage = Path(self.root_dir) / "_update_staging"
            if stage.is_dir():
                try:
                    with (stage / "update_error.log").open("a", encoding="utf-8") as f:
                        for c_msg in ini_mig["conflicts"]:
                            print(datetime.now().isoformat(), f"migrate_gameplay conflict: {c_msg}", file=f)
                except OSError:
                    pass
        mig = updater.migrate_gameplay_order(root_dir)
        self._migration_status = mig
        if isinstance(mig, dict) and mig.get("status") == "blocked":
            self._migration_blocked = True
            self._migration_block_reason = str(mig.get("reason") or "migrate_gameplay_order_blocked")
            if self._updated:
                stage = Path(self.root_dir) / "_update_staging"
                if stage.is_dir():
                    try:
                        with (stage / "update_error.log").open("a", encoding="utf-8") as f:
                            print(datetime.now().isoformat(), f"migrate_gameplay_order blocked: {self._migration_block_reason}", file=f)
                    except OSError:
                        pass
        # The updater merges missing keys. Do not replay global preferences over per-profile INIs.
        for label, profile in self._installed_components():
            if label == "Gameplay" and self._migration_blocked:
                continue
            self._enforce_hardware_thermal_guards(profile)
        if not self._updated and self._installed_components() and not updater.is_game_running():
            self._sync_saved_drs()

    def confirm_ui_ready(self):
        with self.updater.gate:
            if self._migration_blocked or updater.read_balance_recovery_marker(self.root_dir) is not None:
                return False
            if not self._updated or self._commit_pending:
                return True
            root = Path(self.root_dir)
            stage = root/"_update_staging"
            (stage/"ready").touch()
            self._commit_pending = True
        def complete():
            import time
            for _ in range(500):
                if not (stage/"transaction.json").exists():
                    with self.updater.gate:
                        updater.cleanup(root)
                        self._updated = self._commit_pending = False
                        # The driver is outside the rollback journal. Only sync after commit.
                        if not updater.is_game_running():
                            self._sync_saved_drs()
                    return
                time.sleep(.2)
        import threading
        threading.Thread(target=complete, daemon=True).start()
        return True

    def _when_idle(self, operation, *args):
        # Serialize writes and Play, including the gap between preflight and process start.
        with self.updater.gate:
            if self.updater.busy() or self._updated:
                return {"status": "error", "message": "Дождитесь окончания обновления."}
            if updater.is_game_running():
                return {"status": "error", "message": "Игра запущена или проверка процессов недоступна. Закройте игру перед изменением файлов."}
            return operation(*args)

    def _installed_components(self):
        candidates = [("Gameplay", self.gameplay_dir), ("HD", self.hd_dir)]
        if self.gameplay_dir != self.hd_dir:
            names = updater.installed_profiles(self.root_dir)
            return [(label, folder) for label, folder in candidates if "Fallout2_" + label in names]
        # Legacy single-directory layout; no virtual second component.
        marker = Path(self.root_dir)
        if not any((marker/name).is_file() for name in ("fallout2.exe", "dustlight.exe", "master.dat", "ddraw.dll")):
            return []
        return [candidates[1] if marker.name.casefold() == "fallout2_hd" else candidates[0]]

    def _preferences(self):
        path = Path(self.config_file)
        try:
            data = updater.read_json(path)
            if isinstance(data, dict):
                return data
        except (ValueError, UnicodeError):
            pass
        # Preserve corrupt preferences before any later save. Never reset update metadata.
        raw = path.read_bytes()
        import hashlib
        backup = Path(self.backups_dir) / ("launcher_config." + hashlib.sha256(raw).hexdigest()[:16] + ".bad")
        backup.parent.mkdir(exist_ok=True, parents=True)
        if not backup.exists():
            backup.write_bytes(raw)
        if backup.read_bytes() != raw:
            raise OSError("Cannot preserve launcher_config.json")
        return {}

    @staticmethod
    def _recommended_scale(width, height):
        # FIX-215: keep logical resolution >= 1280x720 so worldmap.frm (890x720)
        # and worldmap_wide.frm (1280x720) fit without falling back to 640x480.
        for ratio in (4, 2):
            if width >= 1280 * ratio and height >= 720 * ratio and width % ratio == height % ratio == 0:
                return f"{ratio}x"
        return "1x"

    def _sync_saved_drs(self):
        cfg = self._preferences()
        lock = str(cfg.get("fpsLock", "0"))
        self._last_drs = self._ensure_nvidia_drs_profile(int(lock) if lock in ("0", "60", "120", "144") else 0)
        return self._last_drs

    def save_panel(self, mode, sound, hum, motion=None):
        with self.updater.gate:
            if self.updater.busy() or self._updated or mode not in ("new","classic","off") or updater.is_game_running():
                return False
            cfg = self._preferences()
            updates = {"crtMode": mode, "soundEnabled": bool(sound), "humEnabled": bool(hum)}
            if motion in ("on", "off"):
                updates["pipboyMotion"] = motion
            cfg.update(**updates)
            updater.write_json(Path(self.config_file),cfg)
            return True

    def set_window(self, window):
        self._window = window

    def _validate_and_heal_ini(self, target_dir: str):
        """Самовосстановление поврежденных INI-файлов из золотого эталона (Backups/golden_configs)."""
        golden_dir = os.path.join(self.backups_dir, "golden_configs")
        if not os.path.exists(golden_dir):
            golden_dir = os.path.join(self.root_dir, "templates", "golden_configs")
        if not os.path.exists(golden_dir):
            return

        checks = [
            (os.path.join(target_dir, "ddraw.ini"), os.path.join(golden_dir, "ddraw.ini"), 20000, [b"[Main]", b"[Graphics]", b"[Misc]", b"[Debugging]"]),
            (os.path.join(target_dir, "f2_res.ini"), os.path.join(golden_dir, "f2_res.ini"), 5000, [b"[MAIN]", b"[INPUT]", b"[MAPS]"]),
            (os.path.join(target_dir, "mods", "fo2tweaks.ini"), os.path.join(golden_dir, "fo2tweaks.ini"), 4000, [b"[main]"]),
        ]
        healed = False
        for dst, src, min_size, req_sections in checks:
            if not os.path.exists(src):
                continue
            needs_heal = False
            if not os.path.exists(dst):
                needs_heal = True
            else:
                try:
                    raw = Path(dst).read_bytes()
                    if len(raw) < min_size or b"\x00" in raw or any(sec not in raw for sec in req_sections):
                        needs_heal = True
                except Exception:
                    needs_heal = True
            if needs_heal:
                try:
                    os.makedirs(os.path.dirname(dst), exist_ok=True)
                    if os.path.basename(dst).lower() == "ddraw.ini":
                        # A legacy golden template may itself contain a 7-page override.
                        # Patch a temporary candidate first; never expose that range on disk.
                        import tempfile
                        count, page = self._quick_save_pair(target_dir)
                        if not (re.fullmatch(r"[0-9]|10", count) and re.fullmatch(r"-1|[0-9]{1,2}", page)):
                            count, page = "0", "1"
                        with tempfile.TemporaryDirectory(dir=os.path.dirname(dst)) as tmp:
                            candidate = Path(tmp)/"ddraw.ini"
                            shutil.copyfile(src, candidate)
                            pair = {"AutoQuickSave": count, "AutoQuickSavePage": page}
                            self._safe_write_ini_key(str(candidate), pair, encoding="cp1251",
                                                     section_hints={key: "[Misc]" for key in pair})
                            if self._quick_save_pair(tmp) != (count, page):
                                raise RuntimeError("Восстановление INI: диапазон F5 не подтверждён.")
                            os.replace(candidate, dst)
                    else:
                        shutil.copy2(src, dst)
                    healed = True
                except Exception as e:
                    print(f"Golden INI heal error for {dst}: {e}")
        if healed and os.path.exists(self.config_file):
            try:
                with open(self.config_file, "r", encoding="utf-8") as f:
                    cfg = json.load(f)
                cfg.pop("survivalMedicineRevive", None)
                self.save_config(dict(cfg, quickSaveChanged=False))
            except Exception:
                pass

    def _is_canon_profile_dir(self, target_dir: str) -> bool:
        """True если целевой каталог относится к чистому режиму Canon / Clean (Fallout2_HD)."""
        if not target_dir or not self.hd_dir:
            return False
        if self.hd_dir == self.gameplay_dir:
            return Path(target_dir).name.casefold() == "fallout2_hd"
        return os.path.normcase(os.path.abspath(target_dir)) == os.path.normcase(os.path.abspath(self.hd_dir))

    def _sync_ecco_ddraw_inis(self, ddraw_path: str, enable: bool):
        """Включает или комментирует sfall INI конфиги EcCo строго в секции [Misc] ddraw.ini."""
        if not os.path.exists(ddraw_path):
            return
        keys = {
            "DerivedStats": r"sfall\Stats.ini",
            "SkillsFile": r"sfall\Skills.ini",
            "PerksFile": r"sfall\Perks.ini",
            "BooksFile": r"sfall\Books.ini",
            "DrugsFile": r"sfall\Drugs.ini",
        }
        try:
            with open(ddraw_path, "r", encoding="cp1251", errors="ignore") as f:
                lines = f.readlines()
            new_lines = []
            changed = False
            for line in lines:
                s = line.strip()
                matched = False
                for k, val in keys.items():
                    if re.match(rf"^;?\s*{k}\s*=", s, re.IGNORECASE):
                        target_line = f"{'' if enable else ';'}{k}={val}\n"
                        if line.rstrip("\r\n") + "\n" != target_line:
                            changed = True
                        new_lines.append(target_line)
                        matched = True
                        break
                if not matched:
                    new_lines.append(line.rstrip("\r\n") + "\n")
            if changed:
                tmp_p = ddraw_path + ".tmp"
                with open(tmp_p, "w", encoding="cp1251", errors="ignore", newline="\r\n") as f:
                    f.writelines(new_lines)
                os.replace(tmp_p, ddraw_path)
        except Exception as e:
            print(f"EcCo ddraw INI sync warning for {ddraw_path}: {e}")

    def _enforce_canon_isolation(self, target_dir: str):
        """Гарантирует изоляцию режима Canon / Clean от EcCo и авторских геймплейных модов."""
        if not self._is_canon_profile_dir(target_dir):
            return
        mods_dir = os.path.join(target_dir, "mods")
        order_path = os.path.join(mods_dir, "mods_order.txt")
        canon_excluded = {
            "rpu_y_ecco.dat", "ecco_top_compat.dat", "wasteland_voices.dat",
            "dynamic_theft.dat", "npc_variety.dat", "smooth_arrow.dat",
            "tactical_encounters.dat", "qa_medicine_nagor_revive.dat",
            "qa_ecco_apcost_fix.dat", "qa_balance_phase3.dat",
            "qa_dyn_blk.dat", "qa_phase4_input.dat", "tray_head_fix.dat",
            "combat_ballistics.dat", "party_equip.dat",
        }
        if os.path.isfile(order_path):
            try:
                with open(order_path, "r", encoding="utf-8-sig", errors="ignore") as f:
                    lines = f.readlines()
                changed = False
                new_lines = []
                for line in lines:
                    s = line.strip()
                    if s and not s.startswith(";") and s.lower() in canon_excluded:
                        new_lines.append(f"; [Canon/Clean disabled] {s}\n")
                        changed = True
                    else:
                        new_lines.append(line)
                if changed:
                    tmp_p = order_path + ".tmp"
                    with open(tmp_p, "w", encoding="utf-8") as f:
                        f.writelines(new_lines)
                    os.replace(tmp_p, order_path)
            except Exception as e:
                raise

        self._sync_ecco_ddraw_inis(os.path.join(target_dir, "ddraw.ini"), enable=False)
        for ini_name, kv in [
            ("wasteland_voices.ini", {"EnableMod": 0}),
            ("dynamic_theft.ini", {"Enabled": 0}),
            ("npc_variety.ini", {"Enabled": 0}),
            ("smooth_arrow.ini", {"Enabled": 0}),
            ("tactical_encounters.ini", {"Enabled": 0}),
            ("survival_rest.ini", {"Enabled": 0}),
            ("companion_revive.ini", {"Enabled": 0}),
            ("party_equip.ini", {"Enabled": 0}),
            ("gl_laststand.ini", {"EnableSurrender": 0}),
        ]:
            ini_p = os.path.join(mods_dir, ini_name)
            if os.path.isfile(ini_p):
                self._safe_write_ini_key(ini_p, kv, encoding="utf-8")

    @staticmethod
    def _normalize_voice_language(value) -> str:
        v = str(value or "match").strip().lower()
        return v if v in ("match", "russian", "english") else "match"

    @classmethod
    def _resolve_voice_language(cls, cfg, fallback_lang: str) -> str:
        fb = "english" if str(fallback_lang or "russian").strip().lower() == "english" else "russian"
        if not isinstance(cfg, dict):
            return fb
        choice = cls._normalize_voice_language(cfg.get("voiceLanguage", "match"))
        return fb if choice == "match" else choice

    def _installed_profiles_map(self) -> dict:
        labels = {label for label, _ in self._installed_components()}
        return {"gameplay": "Gameplay" in labels, "hd": "HD" in labels}

    def get_installed_profiles(self) -> dict:
        return self._installed_profiles_map()

    def _voice_availability(self) -> dict:
        dirs = [folder for _, folder in self._installed_components()]
        if not dirs:
            return {"russian": False, "english": False, "profiles": {}}
        profiles = {}
        for _, folder in self._installed_components():
            mods_dir = os.path.join(folder, "mods")
            has_ru = os.path.isfile(os.path.join(mods_dir, "upu_russian_sound.dat"))
            has_en = os.path.isfile(os.path.join(mods_dir, "en_Voice.dat"))
            profiles[os.path.basename(folder)] = {
                "russian": has_ru,
                "english": has_en,
                "cassidyRu": os.path.isfile(os.path.join(mods_dir, "cassidy_voice_joey_bracken_hq.dat")),
                "cassidyEn": os.path.isfile(os.path.join(mods_dir, "en_Cassidy_Voice.dat")),
                "armoredRu": os.path.isfile(os.path.join(mods_dir, "armored_talking_heads_speech.dat")),
            }
        return {
            "russian": all(p["russian"] for p in profiles.values()),
            "english": all(p["english"] for p in profiles.values()),
            "profiles": profiles,
        }

    def _sync_language_voice_mods(self, target_dir: str, voice_lang: str):
        """Переключает архивы озвучки (RU / EN) через единый чистый рендерер mods_order.txt."""
        import update_scope
        mods_dir = os.path.join(target_dir, "mods")
        order_path = os.path.join(mods_dir, "mods_order.txt")
        if not os.path.isfile(order_path):
            return
        if os.path.isfile(os.path.join(mods_dir, "mods_order.ini")):
            return
        raw = Path(order_path).read_bytes()
        avail = {name for name in os.listdir(mods_dir)} if os.path.isdir(mods_dir) else set()
        try:
            updated = update_scope.render_mods_order(raw, voice=voice_lang, balance=None, available_files=avail)
        except ValueError:
            # Не перезаписываем пользовательский или повреждённый список.
            return
        if updated != raw:
            tmp_p = order_path + ".tmp"
            with open(tmp_p, "wb") as f:
                f.write(updated)
            os.replace(tmp_p, order_path)

    def _has_patchfile_conflict(self, target_dir: str, dat_name: str) -> str:
        ddraw_path = os.path.join(target_dir, "ddraw.ini")
        if not os.path.isfile(ddraw_path):
            return ""
        raw = Path(ddraw_path).read_bytes()
        for line in raw.splitlines():
            s = line.strip()
            if not s or s.startswith((b";", b"#")) or b"=" not in s:
                continue
            k, v = s.split(b"=", 1)
            kl = k.strip().lower()
            if kl.startswith(b"patchfile") and dat_name.encode("ascii") in v.strip().lower():
                return k.strip().decode("latin1", errors="ignore")
        return ""

    def _gameplay_balance_state(self) -> dict:
        """Read effective and persisted Gameplay balance mode directly from disk."""
        import update_scope
        labels = {label for label, _ in self._installed_components()}
        if "Gameplay" not in labels:
            return {
                "available": False,
                "mode": "hd_canon",
                "persistedMode": "hd_canon",
                "effectiveMode": "hd_canon",
                "voice": "unknown",
                "reason": "hd_only",
            }
        gp_dir = self.gameplay_dir
        mods_dir = os.path.join(gp_dir, "mods")
        order_path = os.path.join(mods_dir, "mods_order.txt")
        ini_path = os.path.join(mods_dir, "rpg_balance_2026.ini")
        try:
            prefs = self._preferences()
        except Exception:
            prefs = {}
        persisted_raw = str(prefs.get("gameplayBalance", "")).strip().lower()
        persisted = persisted_raw if persisted_raw in update_scope.BALANCE_MODES else "uwe"

        recovery = updater.read_balance_recovery_marker(self.root_dir)
        if recovery is not None:
            failed_list = recovery.get("rollback_failed") or []
            failed_txt = ", ".join(str(x) for x in failed_list) if failed_list else str(recovery.get("reason") or "неполный откат")
            return {
                "available": False,
                "mode": "blocked",
                "persistedMode": persisted,
                "effectiveMode": "blocked",
                "voice": "unknown",
                "recoveryRequired": True,
                "recoveryMarker": updater.BALANCE_RECOVERY_REL,
                "reason": f"Требуется восстановление после неполного отката баланса ({failed_txt}). Сверьте файлы с Backups/balance_switch_last/.",
            }
        if getattr(self, "_migration_blocked", False):
            return {
                "available": False,
                "mode": "blocked",
                "persistedMode": persisted,
                "effectiveMode": "blocked",
                "voice": "unknown",
                "migrationBlocked": True,
                "reason": f"Миграция порядка модов заблокирована: {self._migration_block_reason}",
            }

        if os.path.isfile(os.path.join(mods_dir, "mods_order.ini")):
            return {"available": False, "mode": "custom", "persistedMode": persisted, "effectiveMode": "custom",
                    "voice": "unknown", "reason": "Обнаружен конкурирующий файл mods_order.ini."}
        patch_conflict = self._has_patchfile_conflict(gp_dir, update_scope.BALANCE_DAT)
        if patch_conflict:
            return {"available": False, "mode": "custom", "persistedMode": persisted, "effectiveMode": "custom",
                    "voice": "unknown", "reason": f"Конфликт в ddraw.ini: активный ключ {patch_conflict} ссылается на {update_scope.BALANCE_DAT}."}
        required_active = ("rpu.dat", "rpu_y_ecco.dat", "ecco_top_compat.dat", "qa_medicine_nagor_revive.dat")
        for req in (update_scope.BALANCE_DAT, *required_active):
            if not os.path.exists(os.path.join(mods_dir, req)):
                return {"available": False, "mode": "custom", "persistedMode": persisted, "effectiveMode": "custom",
                        "voice": "unknown", "reason": f"Отсутствует обязательный модуль {req}."}
        if not os.path.isfile(order_path):
            return {"available": False, "mode": "custom", "persistedMode": persisted, "effectiveMode": "custom",
                    "voice": "unknown", "reason": "Не найден файл mods/mods_order.txt."}
        try:
            raw_order = Path(order_path).read_bytes()
        except OSError as exc:
            return {"available": False, "mode": "custom", "persistedMode": persisted, "effectiveMode": "custom",
                    "voice": "unknown", "reason": f"Не удалось прочитать mods_order.txt: {exc}"}

        st = update_scope.detect_order_state(raw_order)
        if not st["valid"] or st["balance"] not in update_scope.BALANCE_MODES:
            return {"available": False, "mode": "custom", "persistedMode": persisted, "effectiveMode": "custom",
                    "voice": st["voice"], "reason": st["reason"] or "Нестандартный порядок модов."}
        parsed_order = update_scope.parse_mods_order(raw_order)
        by_key = parsed_order["by_key"]
        for req in required_active:
            entry = by_key.get(req.casefold())
            if entry is None:
                return {"available": False, "mode": "custom", "persistedMode": persisted, "effectiveMode": "custom",
                        "voice": st["voice"], "reason": f"Обязательный модуль {req} отсутствует в mods_order.txt."}
            if entry[2]:
                return {"available": False, "mode": "custom", "persistedMode": persisted, "effectiveMode": "custom",
                        "voice": st["voice"], "reason": f"Обязательный модуль {req} отключён в mods_order.txt."}
        if not (by_key["rpu.dat"][0] < by_key["rpu_y_ecco.dat"][0] < by_key["ecco_top_compat.dat"][0] < by_key[update_scope.BALANCE_DAT][0]):
            return {"available": False, "mode": "custom", "persistedMode": persisted, "effectiveMode": "custom",
                    "voice": st["voice"], "reason": "Нарушен порядок загрузки обязательных слоёв Gameplay в mods_order.txt."}

        ini_mode = "uwe"
        if os.path.isfile(ini_path):
            try:
                raw_ini = Path(ini_path).read_bytes()
                cc_raw = update_scope.read_ini_key_bytes(raw_ini, "BalanceMode", "ClassicCombat", None)
                if cc_raw is None:
                    ini_mode = "uwe"
                else:
                    cc_str = str(cc_raw).strip()
                    if cc_str not in ("0", "1"):
                        return {
                            "available": False,
                            "mode": "blocked",
                            "persistedMode": persisted,
                            "effectiveMode": st["balance"],
                            "iniMode": "invalid",
                            "voice": st["voice"],
                            "reason": f"Некорректное значение [BalanceMode] ClassicCombat={cc_str!r} в rpg_balance_2026.ini (допустимо 0 или 1).",
                        }
                    ini_mode = "classic_ecco" if cc_str == "1" else "uwe"
            except Exception as exc:
                return {"available": False, "mode": "custom", "persistedMode": persisted, "effectiveMode": st["balance"],
                        "voice": st["voice"], "reason": f"Не удалось прочитать rpg_balance_2026.ini: {exc}"}

        effective = st["balance"]
        if effective != ini_mode:
            return {
                "available": True,
                "mode": "custom",
                "persistedMode": persisted,
                "effectiveMode": effective,
                "iniMode": ini_mode,
                "voice": st["voice"],
                "reason": "Порядок модов и rpg_balance_2026.ini расходятся. Выберите режим повторно для синхронизации.",
            }
        # Only report persisted default "uwe" cleanly when key is absent on canonical order.
        if persisted_raw not in update_scope.BALANCE_MODES:
            persisted = effective
        elif persisted != effective:
            return {
                "available": True,
                "mode": "custom",
                "persistedMode": persisted,
                "effectiveMode": effective,
                "iniMode": ini_mode,
                "voice": st["voice"],
                "reason": "Сохранённый выбор лаунчера расходится с активным режимом модов. Выберите режим повторно для синхронизации.",
            }
        return {
            "available": True,
            "mode": effective,
            "persistedMode": persisted,
            "effectiveMode": effective,
            "iniMode": ini_mode,
            "voice": st["voice"],
            "reason": "",
        }

    def get_gameplay_balance(self) -> dict:
        """Public read-only API returning Gameplay balance mode status."""
        return self._gameplay_balance_state()

    def set_gameplay_balance(self, mode: str) -> dict:
        """Atomically switch Gameplay combat balance between 'uwe' and 'classic_ecco'."""
        return self._when_idle(self._set_gameplay_balance_locked, mode)

    def _set_gameplay_balance_locked(self, mode: str) -> dict:
        import update_scope

        target_mode = str(mode or "").strip().lower()
        if target_mode not in update_scope.BALANCE_MODES:
            return {"status": "error", "message": f"Недопустимый режим баланса: {mode}"}

        labels = {label for label, _ in self._installed_components()}
        if "Gameplay" not in labels:
            return {"status": "error", "message": "Профиль Gameplay не установлен."}

        try:
            with updater.balance_lock(self.root_dir):
                return self._set_gameplay_balance_under_lock(target_mode)
        except BlockingIOError:
            return {"status": "error", "message": "Переключение уже выполняется в другом окне лаунчера."}

    def _set_gameplay_balance_under_lock(self, target_mode: str) -> dict:
        import hashlib
        import update_scope
        try:
            cur = self._gameplay_balance_state()
            if not cur.get("available"):
                return {"status": "error", "message": cur.get("reason") or "Переключение недоступно.", "state": cur}

            gp_dir = Path(self.gameplay_dir)
            mods_dir = gp_dir / "mods"
            order_path = mods_dir / "mods_order.txt"
            ini_path = mods_dir / "rpg_balance_2026.ini"
            prefs_path = Path(self.config_file)

            if not ini_path.is_file():
                return {"status": "error", "message": "Отсутствует mods/rpg_balance_2026.ini.", "state": cur}

            old_order = order_path.read_bytes()
            old_ini = ini_path.read_bytes()
            old_prefs_raw = prefs_path.read_bytes() if prefs_path.is_file() else None
            prefs_obj = dict(self._preferences()) if old_prefs_raw is not None else {}

            avail = {p.name for p in mods_dir.iterdir()}
            new_order = update_scope.render_mods_order(old_order, voice=None, balance=target_mode, available_files=avail)
            cc_val = "1" if target_mode == "classic_ecco" else "0"
            new_ini = update_scope.patch_ini_key_bytes(old_ini, "BalanceMode", "ClassicCombat", cc_val)
            prefs_obj["gameplayBalance"] = target_mode
            new_prefs_raw = (json.dumps(prefs_obj, ensure_ascii=False, indent=2) + "\n").encode("utf-8")

            # Recheck running processes and source SHAs immediately before commit.
            if updater.is_game_running():
                return {"status": "error", "message": "Игра запущена. Закройте игру перед переключением режима.", "state": cur}

            plan = [
                (ini_path, old_ini, new_ini),
                (order_path, old_order, new_order),
                (prefs_path, old_prefs_raw, new_prefs_raw),
            ]
            for p, old_b, _ in plan:
                cur_b = p.read_bytes() if p.is_file() else None
                if cur_b != old_b:
                    return {"status": "error", "message": f"Файл {p.name} изменился во время операции. Повторите попытку.", "state": cur}

            def _atomic_write(dst: Path, payload: bytes):
                updater._atomic_write_bytes(dst, payload)

            # Backup pre-state in Backups/balance_switch_last/ and write pending journal (P1-27).
            bak_dir = Path(self.backups_dir) / "balance_switch_last"
            bak_dir.mkdir(parents=True, exist_ok=True)
            for p, old_b, _ in plan:
                if old_b is not None:
                    _atomic_write(bak_dir / p.name, old_b)
            root_p = Path(self.root_dir).resolve()
            journal_files = []
            for p, old_b, new_b in plan:
                try:
                    rel_s = p.resolve().relative_to(root_p).as_posix()
                except ValueError:
                    rel_s = p.name
                journal_files.append({
                    "rel": rel_s,
                    "old_sha": hashlib.sha256(old_b).hexdigest() if old_b is not None else None,
                    "new_sha": hashlib.sha256(new_b).hexdigest(),
                })
            updater.write_balance_pending(self.root_dir, {
                "target_mode": target_mode,
                "files": journal_files,
                "timestamp": datetime.now().isoformat(),
            })

            written = []
            try:
                for p, old_b, new_b in plan:
                    if old_b == new_b:
                        continue
                    _atomic_write(p, new_b)
                    written.append((p, old_b, new_b))
                    if not p.is_file() or p.read_bytes() != new_b:
                        raise RuntimeError(f"Ошибка проверки записи {p.name}")
                final_state = self._gameplay_balance_state()
                if (
                    not final_state.get("available")
                    or final_state.get("effectiveMode") != target_mode
                    or final_state.get("mode") != target_mode
                    or final_state.get("persistedMode") != target_mode
                ):
                    raise RuntimeError(final_state.get("reason") or "Не удалось подтвердить режим после записи.")
                updater.clear_balance_pending(self.root_dir)
            except Exception as write_err:
                rollback_failed = []
                for p, old_b, new_b in reversed(written):
                    try:
                        cur_b = p.read_bytes() if p.is_file() else None
                        if cur_b == old_b:
                            continue
                        if cur_b is not None and hashlib.sha256(cur_b).digest() == hashlib.sha256(new_b).digest():
                            if old_b is None:
                                p.unlink(missing_ok=True)
                            else:
                                _atomic_write(p, old_b)
                            after_b = p.read_bytes() if p.is_file() else None
                            if after_b != old_b:
                                rollback_failed.append(f"{p.name}: ошибка проверки после отката")
                        elif cur_b is None and old_b is not None:
                            rollback_failed.append(f"{p.name}: файл исчез до отката")
                        else:
                            rollback_failed.append(f"{p.name}: файл изменён параллельно, откат пропущен")
                    except Exception as rb_exc:
                        rollback_failed.append(f"{p.name}: {rb_exc}")

                if rollback_failed:
                    marker_path, marker_err = updater.write_balance_recovery_marker(
                        self.root_dir,
                        source="set_gameplay_balance",
                        error=str(write_err),
                        rollback_failed=rollback_failed,
                        target_mode=target_mode,
                    )
                    details = "; ".join(rollback_failed)
                    marker_note = (
                        f" Записан маркер восстановления: {marker_path}."
                        if marker_path
                        else f" Не удалось записать маркер восстановления: {marker_err}."
                    )
                    return {
                        "status": "error",
                        "rolledBack": False,
                        "rollbackFailed": rollback_failed,
                        "recoveryMarker": marker_path,
                        "message": f"Сбой переключения, откат НЕ завершён ({details}). Исходная ошибка: {write_err}.{marker_note}",
                        "state": self._gameplay_balance_state(),
                    }

                return {
                    "status": "error",
                    "rolledBack": True,
                    "rollbackFailed": [],
                    "message": f"Сбой переключения (выполнен откат): {write_err}",
                    "state": self._gameplay_balance_state(),
                }
            label = "Классический EcCo" if target_mode == "classic_ecco" else "Баланс UWE"
            return {"status": "success", "message": f"Включён режим: {label}", **final_state}
        except Exception as exc:
            return {"status": "error", "message": f"Ошибка переключения режима: {exc}", "state": self._gameplay_balance_state()}

    def _normalize_ddraw_sections(self, ddraw_path: str):
        """Приводит ddraw.ini к схеме sFall 5.1.5.1: переносит [System]-ключи и убирает устаревшие."""
        if not os.path.exists(ddraw_path):
            return
        sys_keys = {"singlecore", "processoridle", "overrideartcachesize"}
        dead_keys = {"graphicsmode", "gpusync"}
        try:
            with open(ddraw_path, "r", encoding="cp1251", errors="ignore") as f:
                lines = f.readlines()

            current_sec = ""
            has_system = False
            cleaned = []
            changed = False
            migrated = {"singlecore": "0", "processoridle": "1", "overrideartcachesize": "1"}

            for line in lines:
                raw = line.rstrip("\r\n")
                s = raw.strip()
                if s.startswith("[") and s.endswith("]"):
                    current_sec = s.lower()
                    if current_sec == "[system]":
                        has_system = True
                    cleaned.append(raw + "\n")
                    continue

                if "=" in s and not s.startswith(";"):
                    k_raw, v_raw = s.split("=", 1)
                    k = k_raw.strip().lower()
                    if k in dead_keys:
                        cleaned.append(f"; [migrated] {raw}\n")
                        changed = True
                        continue
                    if k in sys_keys and current_sec != "[system]":
                        migrated[k] = v_raw.strip()
                        changed = True
                        continue
                cleaned.append(raw + "\n")

            if not has_system:
                final_lines = []
                inserted = False
                for ln in cleaned:
                    if not inserted and ln.strip().lower() == "[misc]":
                        final_lines.append("[System]\n")
                        final_lines.append(f"SingleCore={migrated['singlecore']}\n")
                        final_lines.append(f"ProcessorIdle={migrated['processoridle']}\n")
                        final_lines.append(f"OverrideArtCacheSize={migrated['overrideartcachesize']}\n\n")
                        inserted = True
                    final_lines.append(ln)
                if not inserted:
                    final_lines.append(
                        f"\n[System]\nSingleCore={migrated['singlecore']}\n"
                        f"ProcessorIdle={migrated['processoridle']}\n"
                        f"OverrideArtCacheSize={migrated['overrideartcachesize']}\n"
                    )
                cleaned = final_lines
                changed = True

            if changed:
                tmp_p = ddraw_path + ".tmp"
                with open(tmp_p, "w", encoding="cp1251", errors="ignore", newline="\r\n") as f:
                    f.writelines(cleaned)
                os.replace(tmp_p, ddraw_path)
        except Exception as e:
            print(f"Normalize ddraw sections warning for {ddraw_path}: {e}")

    def _ensure_nvidia_drs_profile(self, fps_cap: int = 0):
        """Apply and verify the dedicated NVAPI DRS profile. Never move a foreign association."""
        try:
            nvapi = ctypes.WinDLL("nvapi64.dll")
        except (OSError, AttributeError):
            return {"status": "unavailable", "message": "NVIDIA DRS недоступен."}
        h = ctypes.c_void_p()
        destroy_session = None
        try:
            nvapi.nvapi_QueryInterface.restype = ctypes.c_void_p
            nvapi.nvapi_QueryInterface.argtypes = [ctypes.c_uint32]

            def fn(qid, restype, argtypes):
                a = nvapi.nvapi_QueryInterface(qid)
                return ctypes.CFUNCTYPE(restype, *argtypes)(a) if a else None

            init = fn(0x0150E828, ctypes.c_int, [])
            create_sess = fn(0x0694D52E, ctypes.c_int, [ctypes.POINTER(ctypes.c_void_p)])
            destroy_session = fn(0xDAD9CFF8, ctypes.c_int, [ctypes.c_void_p])
            load = fn(0x375DBD6B, ctypes.c_int, [ctypes.c_void_p])
            save = fn(0xFCBC7E14, ctypes.c_int, [ctypes.c_void_p])
            find_prof = fn(0x7E4A9A0B, ctypes.c_int, [ctypes.c_void_p, ctypes.c_wchar_p, ctypes.POINTER(ctypes.c_void_p)])
            create_prof = fn(0xCC176068, ctypes.c_int, [ctypes.c_void_p, ctypes.c_void_p, ctypes.POINTER(ctypes.c_void_p)])
            create_app = fn(0x4347A9DE, ctypes.c_int, [ctypes.c_void_p, ctypes.c_void_p, ctypes.c_void_p])
            find_app = fn(0xEEE566B2, ctypes.c_int, [ctypes.c_void_p, ctypes.c_wchar_p, ctypes.POINTER(ctypes.c_void_p), ctypes.c_void_p])
            get_setting = fn(0x73BF8338, ctypes.c_int, [ctypes.c_void_p, ctypes.c_void_p, ctypes.c_uint32, ctypes.c_void_p])
            set_setting = fn(0x577DD202, ctypes.c_int, [ctypes.c_void_p, ctypes.c_void_p, ctypes.c_void_p])
            if not all([init, create_sess, destroy_session, load, save, find_prof, create_prof, create_app, find_app, get_setting, set_setting]):
                raise RuntimeError("NVAPI: неполный набор функций DRS")

            def checked(status, action):
                if status != 0:
                    raise RuntimeError(f"{action}: NVAPI {status}")

            checked(init(), "Initialize")
            checked(create_sess(ctypes.byref(h)), "CreateSession")
            if not h.value:
                raise RuntimeError("CreateSession: отсутствует дескриптор")
            checked(load(h), "LoadSettings")

            class NVDRS_PROFILE_V1(ctypes.Structure):
                _fields_ = [
                    ("version", ctypes.c_uint32),
                    ("profileName", ctypes.c_wchar * 2048),
                    ("gpuSupport", ctypes.c_uint32),
                    ("isPredefined", ctypes.c_uint32, 1),
                    ("reserved", ctypes.c_uint32, 31),
                    ("numOfApps", ctypes.c_uint32),
                    ("numOfSettings", ctypes.c_uint32),
                ]

            APP_SZ = 12296
            SET_SZ = 12320
            prof_name = "Fallout 2 Ultimate Wasteland"
            prof = ctypes.c_void_p()
            dirty = False

            rc = find_prof(h, prof_name, ctypes.byref(prof))
            if rc == -163:  # NVAPI_PROFILE_NOT_FOUND
                pinfo = NVDRS_PROFILE_V1()
                pinfo.version = (1 << 16) | ctypes.sizeof(NVDRS_PROFILE_V1)
                pinfo.profileName = prof_name
                checked(create_prof(h, ctypes.byref(pinfo), ctypes.byref(prof)), "CreateProfile")
                dirty = True
            else:
                checked(rc, "FindProfileByName")
            if not prof.value:
                raise RuntimeError("DRS: профиль не определён")

            def verify_apps(allow_create):
                changed = False
                for exe in ("fallout2.exe", "dustlight.exe", "fallout2-ce.exe"):
                    ab = (ctypes.c_ubyte * APP_SZ)()
                    struct.pack_into("<I", ab, 0, (1 << 16) | APP_SZ)
                    p_ex = ctypes.c_void_p()
                    rc = find_app(h, exe, ctypes.byref(p_ex), ctypes.byref(ab))
                    if rc == -166 and allow_create:  # NVAPI_EXECUTABLE_NOT_FOUND
                        ab_new = (ctypes.c_ubyte * APP_SZ)()
                        struct.pack_into("<I", ab_new, 0, (1 << 16) | APP_SZ)
                        enc1 = exe.encode("utf-16le")
                        ab_new[8:8 + len(enc1)] = enc1
                        enc2 = prof_name.encode("utf-16le")
                        ab_new[4104:4104 + len(enc2)] = enc2
                        checked(create_app(h, prof, ctypes.byref(ab_new)), f"CreateApplication {exe}")
                        changed = True
                    else:
                        checked(rc, f"FindApplication {exe}")
                        if p_ex.value != prof.value:
                            raise RuntimeError(f"{exe}: назначен другой профиль NVIDIA, привязка сохранена")
                return changed

            dirty = verify_apps(True) or dirty
            target_frl = int(fps_cap)
            # FIX-119 (sfall-FAQ): внешний драйверный FRL и буфер >1 кадра в DX9 тормозят курсор при прицеливании
            # (тройной буфер + ожидание 8.3мс внутри Present() в combat_input). Держим FRL=0 (по умолчанию),
            # MaxPreRenderedFrames=1 и ThreadedOptimization=Off, а простой ввода гасит [System] ProcessorIdle=1.
            target_vsync = 0x60925292
            desired = [
                (0x10835002, target_frl),      # Frame Rate Limiter (0 = OFF per sFall FAQ)
                (0x00A879CF, target_vsync),    # Vertical Sync (App Controlled)
                (0x1057EB71, 5),               # Power management mode = Normal
                (0x007BA09E, 1),               # Maximum pre-rendered frames = 1 (no 3-frame cursor queue)
                (0x20C1221E, 2),               # Threaded optimization = Off (single-thread DX9 stability)
            ]
            def current(sid):
                rb = (ctypes.c_ubyte * SET_SZ)()
                struct.pack_into("<I", rb, 0, (1 << 16) | SET_SZ)
                rc = get_setting(h, prof, sid, ctypes.byref(rb))
                if rc == -160:  # NVAPI_SETTING_NOT_FOUND
                    return None
                checked(rc, f"GetSetting {sid:#x}")
                return struct.unpack_from("<I", rb, 8220)[0]

            for sid, val in desired:
                if current(sid) != val:
                    sb = (ctypes.c_ubyte * SET_SZ)()
                    struct.pack_into("<I", sb, 0, (1 << 16) | SET_SZ)
                    struct.pack_into("<I", sb, 4100, sid)
                    struct.pack_into("<I", sb, 8220, val)
                    checked(set_setting(h, prof, ctypes.byref(sb)), f"SetSetting {sid:#x}")
                    dirty = True

            if dirty:
                checked(save(h), "SaveSettings")
                checked(load(h), "ReloadSettings")
                prof = ctypes.c_void_p()
                checked(find_prof(h, prof_name, ctypes.byref(prof)), "RecheckProfile")
                if not prof.value:
                    raise RuntimeError("DRS: профиль не подтверждён")
                verify_apps(False)
                for sid, val in desired:
                    if current(sid) != val:
                        raise RuntimeError(f"DRS: параметр {sid:#x} не подтверждён")
            result = {"status": "verified", "fps": target_frl}
        except Exception as exc:
            result = {"status": "warning", "message": str(exc)}
        finally:
            if h.value and destroy_session:
                try:
                    checked(destroy_session(h), "DestroySession")
                except Exception as exc:
                    result = {"status": "warning", "message": str(exc)}
        if result["status"] != "verified":
            print("NVIDIA DRS profile sync warning:", result["message"])
        return result

    def _enforce_hardware_thermal_guards(self, target_dir: str):
        """Аппаратный сторож: автовосстановление эталонных INI и фиксация защиты от перегрева GPU перед запуском."""
        if updater.is_game_running():
            raise RuntimeError("Игра запущена. Изменение файлов заблокировано.")
        self._validate_and_heal_ini(target_dir)
        self._enforce_canon_isolation(target_dir)
        try:
            is_canon = self._is_canon_profile_dir(target_dir)
            ddraw_path = os.path.join(target_dir, "ddraw.ini")
            if os.path.exists(ddraw_path):
                self._normalize_ddraw_sections(ddraw_path)
                ddraw_guards = {
                    "LimitFPS": 0,
                    "SingleCore": 0,
                    # FIX-119: в sFall 5.1.5.1 ProcessorIdle=0 вызывает Sleep(0) спин-флуд в combat_input; 1 гасит флуд без f2_res CPU_USAGE_FIX
                    "ProcessorIdle": 1,
                    "OverrideArtCacheSize": 1,
                    "AnimationsAtOnceLimit": 120,
                    "TimeLimit": -3,
                    "EnableMusicInDialogue": 1,
                    "OverrideMusicDir": 2,
                    "NumSoundBuffers": 32,
                    "AllowDShowSound": 1,
                    "CritterInvSizeLimitMode": 0
                }
                ddraw_guards["AllowUnsafeScripting"] = 2
                self._safe_write_ini_key(ddraw_path, ddraw_guards, encoding="cp1251", section_hints={
                    "LimitFPS": "[Graphics]",
                    "SingleCore": "[System]",
                    "ProcessorIdle": "[System]",
                    "OverrideArtCacheSize": "[System]"
                })
            fallout_cfg_path = os.path.join(target_dir, "fallout2.cfg")
            if os.path.exists(fallout_cfg_path):
                guard_lang = self._read_ini_flag(fallout_cfg_path, "language", "russian")
                try:
                    saved_for_voice = self._preferences()
                except Exception:
                    saved_for_voice = {}
                effective_voice = self._resolve_voice_language(saved_for_voice, guard_lang)
                self._sync_language_voice_mods(target_dir, effective_voice)
                self._safe_write_ini_key(fallout_cfg_path, {
                    "language": guard_lang,
                    "music_path1": "data\\sound\\music\\",
                    "music_path2": "data\\sound\\music\\"
                }, encoding="utf-8")
            f2_res_path = os.path.join(target_dir, "f2_res.ini")
            if os.path.exists(f2_res_path):
                try:
                    cur_scr_w = int(self._read_ini_flag(f2_res_path, "SCR_WIDTH", "1280") or 1280)
                except Exception:
                    cur_scr_w = 1280
                self._safe_write_ini_key(f2_res_path, {
                    "EXTRA_WIN_MSG_CHECKS": 1,
                    "ALT_MOUSE_INPUT": 0,
                    "SCALE_BUTTONS_AND_TEXT_MENU": 1,
                    "IFACE_BAR_WIDTH": 800 if cur_scr_w >= 800 else 640,
                    "IFACE_BAR_SIDE_ART": 6,
                    # FIX-118: CPU_USAGE_FIX=1 в f2_res вызывает лаги скролла, бега и курсора (MsgWait в цикле ввода)
                    # FIX-135: SCALE_2X=0 — в DX9 (HiResMode=1) при половинных SCR_WIDTH/SCR_HEIGHT апскейл 2x делает GPU (RTX 2060S), без 4x софтверного буфера CPU
                    # FIX-176: REFRESH_RATE=0 (driver default) — иначе read_config() путает HRP REFRESH_RATE=60 с NVIDIA DRS fpsLock=60
                    "SCALE_2X": 0,
                    "REFRESH_RATE": 0,
                    "CPU_USAGE_FIX": 0,
                    "FOG_OF_WAR": 0
                }, encoding="cp1251")
            if not is_canon and os.path.isfile(ddraw_path):
                has_ecco_sfall = os.path.isfile(os.path.join(target_dir, "sfall", "perks.ini"))
                self._sync_ecco_ddraw_inis(ddraw_path, enable=has_ecco_sfall)
            fo2tweaks_path = os.path.join(target_dir, "mods", "fo2tweaks.ini")
            if os.path.exists(fo2tweaks_path):
                f2t_guards = {"highlighting": 0}
                if not is_canon and os.path.isfile(os.path.join(target_dir, "mods", "rpu_y_ecco.dat")):
                    f2t_guards.update({"no_drop_items_on_death": 0, "no_scope_penalty": 0})
                self._safe_write_ini_key(fo2tweaks_path, f2t_guards, encoding="utf-8")
        except Exception as e:
            raise RuntimeError(f"{target_dir}: {e}") from e

    def launch_profile(self, profile: str) -> dict:
        return self._when_idle(self._launch_profile, profile)

    def _launch_profile(self, profile):
        try:
            if profile not in ("gameplay", "hd"):
                raise ValueError(f"Unknown profile: {profile}")
            installed = self._installed_profiles_map()
            if not installed.get(profile):
                return {"status": "error", "message": "Профиль не установлен."}
            # 2. Выбор целевого исполняемого файла
            if profile == "gameplay":
                if getattr(self, "_migration_blocked", False):
                    return {
                        "status": "error",
                        "message": f"Запуск Gameplay заблокирован: миграция порядка модов не завершена ({self._migration_block_reason}).",
                    }
                bal_state = self._gameplay_balance_state()
                if not bal_state.get("available") or bal_state.get("mode") not in ("uwe", "classic_ecco"):
                    reason = bal_state.get("reason") or "несогласованное состояние режима баланса"
                    return {
                        "status": "error",
                        "message": f"Запуск Gameplay заблокирован: {reason}",
                    }
                target_exe = os.path.join(self.gameplay_dir, "fallout2.exe")
                target_cwd = self.gameplay_dir
            else:
                f2_exe = os.path.join(self.hd_dir, "fallout2.exe")
                dust_exe = os.path.join(self.hd_dir, "dustlight.exe")
                hd_engine = "dustlight"
                try:
                    saved_cfg = self._preferences()
                    if isinstance(saved_cfg, dict):
                        candidate = str(saved_cfg.get("hdEngine", "dustlight")).strip().lower()
                        if candidate in ("dustlight", "sfall"):
                            hd_engine = candidate
                except Exception:
                    hd_engine = "dustlight"

                target_exe = f2_exe if hd_engine == "sfall" else dust_exe
                target_cwd = self.hd_dir

            if not os.path.exists(target_exe):
                return {
                    "status": "error",
                    "message": f"Исполняемый файл не найден на диске: {target_exe}"
                }

            # Принудительная аппаратная верификация термопрофиля перед запуском движка
            self._enforce_hardware_thermal_guards(target_cwd)
            self._sync_saved_drs()

            # 3. Запуск дочернего процесса
            subprocess.Popen([target_exe], cwd=target_cwd)

            # 4. Автоматическое безопасное закрытие лаунчера (разгрузка CPU/RAM и отключение звука)
            import threading, time
            def delayed_exit():
                time.sleep(1.2)
                try:
                    if self._window:
                        self._window.destroy()
                except Exception:
                    pass
                os._exit(0)

            threading.Thread(target=delayed_exit, daemon=True).start()

            return {"status": "success", "profile": profile, "exe": os.path.basename(target_exe), "drs": self._last_drs}
        except Exception as e:
            return {"status": "error", "message": f"Критический сбой запуска: {str(e)}"}

    @property
    def _settings_dir(self):
        installed = self._installed_components()
        return installed[0][1] if installed else self.gameplay_dir

    def _read_perf_settings(self) -> dict:
        """FIX-104: дочитывает скорость/простой из INI для ключей, отсутствующих в launcher_config.json."""
        res = {}
        ddraw_path = os.path.join(self._settings_dir, "ddraw.ini")
        if os.path.isfile(ddraw_path):
            try:
                with open(ddraw_path, "r", encoding="cp1251", errors="ignore") as f:
                    for line in f:
                        s = line.strip()
                        if s.startswith("SpeedMultiInitial=") or s.startswith("SpeedMultiInitial ="):
                            v = s.split("=", 1)[1].strip()
                            if v.isdigit():
                                res["gameSpeed"] = v
                        elif s.startswith("ProcessorIdle=") or s.startswith("ProcessorIdle ="):
                            v = s.split("=", 1)[1].strip()
                            if v in ("0", "1"):
                                res["smoothScroll"] = (v == "1")
            except Exception:
                pass
        tweaks = os.path.join(self._settings_dir, "mods", "fo2tweaks.ini")
        if os.path.isfile(tweaks):
            try:
                with open(tweaks, "r", encoding="utf-8", errors="ignore") as f:
                    for line in f:
                        s = line.strip()
                        if s.startswith("run_speed=") or s.startswith("run_speed ="):
                            v = s.split("=", 1)[1].strip()
                            res["runSpeed"] = (v == "1")
                            break
            except Exception:
                pass
        fcfg = os.path.join(self._settings_dir, "fallout2.cfg")
        if os.path.isfile(fcfg):
            try:
                with open(fcfg, "r", encoding="utf-8", errors="ignore") as f:
                    for line in f:
                        s = line.strip()
                        if s.startswith("language="):
                            v = s.split("=", 1)[1].strip().lower()
                            if v in ("russian", "english"):
                                res["gameLanguage"] = v
                            break
            except Exception:
                pass
        return res

    @staticmethod
    def _ini_section(path, section):
        """Read ASCII keys without depending on the language/encoding of comments."""
        result = {}
        try:
            active = False
            for raw in Path(path).read_bytes().decode("utf-8-sig", "replace").splitlines():
                line = raw.partition(";")[0].strip()
                if line.startswith("["):
                    active = line.casefold() == "[" + section.casefold() + "]"
                elif active and "=" in line:
                    key, value = line.split("=", 1)
                    result.setdefault(key.strip().casefold(), value.strip())
        except OSError:
            pass
        return result

    def _quick_save_pair(self, folder):
        misc = self._ini_section(Path(folder)/"ddraw.ini", "Misc")
        return misc.get("autoquicksave", "0"), misc.get("autoquicksavepage", "?")

    def _quick_save_patch(self, request):
        # The disk, not a stale launcher_config.json, owns the save range. Only a
        # user's explicit choice may replace a multi-page or per-profile setting.
        changed = request.get("quickSaveChanged")
        if changed is False or "autoQuickSave" not in request:
            return {}
        count = str(request["autoQuickSave"])
        page = str(request.get("autoQuickSavePage", ""))
        if changed is None and (count, page) == self._quick_save_pair(self._settings_dir):
            return {}
        if "autoQuickSavePage" not in request and count in ("7", "8", "9"):
            count, page = "1", count  # old JS sent the page, not the count
        if count == "0":
            return {"AutoQuickSave": 0}  # retain each profile's previous start
        if not (re.fullmatch(r"[1-9]|10", count) and re.fullmatch(r"[0-9]{1,2}", page)
                and int(count) + int(page) <= 100):
            raise ValueError("F5: 1–10 страниц, начало 0–99, без выхода за страницу 99.")
        return {"AutoQuickSave": int(count), "AutoQuickSavePage": int(page)}

    def _medicine_status(self):
        # These are observed INI and load-order flags, not a claim about live hooks.
        if ("Gameplay", self.gameplay_dir) not in self._installed_components():
            return None
        folder = Path(self.gameplay_dir)
        mods = folder/"mods"
        try:
            order = {row.partition(";")[0].strip().casefold()
                     for row in (mods/"mods_order.txt").read_text("utf-8-sig", "replace").splitlines()}
        except OSError:
            order = set()
        def listed(name):
            return name.casefold() in order and (mods/name).is_file()
        def flag(path, section, key):
            return {"0": False, "1": True}.get(self._ini_section(path, section).get(key))
        med = listed("qa_medicine_nagor_revive.dat")
        ecco = listed("rpu_y_ecco.dat")
        return {
            "rest": med and flag(mods/"survival_rest.ini", "General", "enabled"),
            "revive": med and flag(mods/"companion_revive.ini", "General", "enabled"),
            "healing": med and ecco and flag(folder/"ecco_config/misc.ini", "HEALING_SKILLS", "skill_use_mod"),
            "apCost": ecco and listed("qa_ecCo_apcost_fix.dat"),
        }

    def read_config(self) -> dict:
        """Считывание сохраненных настроек из launcher_config.json с синхронизацией из INI при первом запуске."""
        # Определение физического разрешения монитора Windows (с учетом DPI scaling)
        native_res = "1920x1080"
        try:
            try:
                ctypes.windll.shcore.SetProcessDpiAwareness(1)
            except Exception:
                try:
                    ctypes.windll.user32.SetProcessDPIAware()
                except Exception:
                    pass
            user32 = ctypes.windll.user32
            sw = user32.GetSystemMetrics(0)
            sh = user32.GetSystemMetrics(1)
            if sw > 0 and sh > 0:
                native_res = f"{sw}x{sh}"
        except Exception:
            pass

        default_cfg = {
            "resolution": native_res,
            "nativeResolution": native_res,
            "mouseSensitivity": 100,
            "mode": "fullscreen",
            "scale": "2x",
            "filtering": "point",
            "musicVol": 80,
            "sfxVol": 80,
            "alwaysRun": True,
            "autoReload": True,
            "templeTutorial": True,
            "autoQuickSave": "0",
            "autoQuickSavePage": "1",
            "autoDoors": True,
            "gameLanguage": "russian",
            "voiceLanguage": "match",
            "hdEngine": "dustlight",
            "crtMode": "new",
            "pipboyMotion": "on",
            "soundEnabled": True,
            "humEnabled": True,
            "runSpeed": True,
            "smoothScroll": True,
            "gameSpeed": "175",
            # sFall 5.1.5.1 has no set_shader_type(shader, 4) for a background layer
            # below the UI, so the DX9 blur covers the whole frame (menus included). OFF by default.
            "mapBlurFx": False,
            "wastelandVoices": True,
            "lastStandSurrender": True,
            "dynamicTheft": True,
            "npcVariety": True,
            "smoothArrow": True,
            "tacticalEncounters": True,
            "partyEquip": True,
            "reshade": "off",
            "fpsLock": "0",
            "targetHighlight": 2,
            "hlMaster": True,
            "hlCheckLOS": True,
            "hlCritters": True,
            "hlCombatLof": True,
            "hlSkipEmpty": False,
            "qolClickOutside": True,
            "qolCloseOnTakeAll": True,
            "hlItems": True,
            "hlContainers": True,
            "hlEmptyContainers": True,
            "hlCorpses": True,
            "hlEmptyCorpses": True,
            "hlScenery": True,
            "hlDoors": True
        }

        saved = self._preferences()
        if not isinstance(saved, dict):
            raise ValueError("launcher_config.json")
        default_cfg.update(saved)
        default_cfg["voiceLanguage"] = self._normalize_voice_language(default_cfg.get("voiceLanguage", "match"))
        if str(default_cfg.get("hdEngine", "dustlight")).strip().lower() not in ("dustlight", "sfall"):
            default_cfg["hdEngine"] = "dustlight"
        else:
            default_cfg["hdEngine"] = str(default_cfg.get("hdEngine", "dustlight")).strip().lower()
        if str(default_cfg.get("crtMode", "new")).strip().lower() not in ("new", "classic", "off"):
            default_cfg["crtMode"] = "new"
        else:
            default_cfg["crtMode"] = str(default_cfg.get("crtMode", "new")).strip().lower()
        if str(default_cfg.get("pipboyMotion", "on")).strip().lower() not in ("on", "off"):
            default_cfg["pipboyMotion"] = "on"
        else:
            default_cfg["pipboyMotion"] = str(default_cfg.get("pipboyMotion", "on")).strip().lower()
        default_cfg["nativeResolution"] = native_res
        default_cfg["recommendedScale"] = self._recommended_scale(*map(int, native_res.split("x")))
        cfg = default_cfg.copy()
        try:
            cfg["gameplayBalanceState"] = self._gameplay_balance_state()
            if cfg["gameplayBalanceState"].get("mode") in ("uwe", "classic_ecco"):
                cfg["gameplayBalance"] = cfg["gameplayBalanceState"]["mode"]
        except Exception:
            pass

        # fallout2.cfg
        fallout_cfg = os.path.join(self._settings_dir, "fallout2.cfg")
        if os.path.exists(fallout_cfg):
            try:
                with open(fallout_cfg, "r", encoding="utf-8", errors="ignore") as f:
                    for line in f:
                        line_s = line.strip()
                        if line_s.startswith("language="):
                            lv = line_s.split("=", 1)[1].strip().lower()
                            if lv in ("russian", "english"):
                                cfg["gameLanguage"] = lv
                        elif line_s.startswith("music_volume="):
                            val = line_s.split("=")[1].strip()
                            if val.isdigit(): cfg["musicVol"] = min(100, round((int(val) / 32767.0) * 100))
                        elif line_s.startswith("sndfx_volume="):
                            val = line_s.split("=")[1].strip()
                            if val.isdigit(): cfg["sfxVol"] = min(100, round((int(val) / 32767.0) * 100))
                        elif line_s.startswith("running="):
                            cfg["alwaysRun"] = (line_s.split("=")[1].strip() == "1")
                        elif line_s.startswith("target_highlight="):
                            val = line_s.split("=")[1].strip()
                            if val.isdigit(): cfg["targetHighlight"] = int(val)
                        elif line_s.startswith("item_highlight="):
                            val = line_s.split("=")[1].strip()
                            if val.isdigit(): cfg["hlMaster"] = (val == "1")
            except Exception:
                pass

        # fo2tweaks.ini
        fo2tweaks_cfg = os.path.join(self._settings_dir, "mods", "fo2tweaks.ini")
        if os.path.exists(fo2tweaks_cfg):
            try:
                with open(fo2tweaks_cfg, "r", encoding="utf-8", errors="ignore") as f:
                    for line in f:
                        line_s = line.strip()
                        if line_s.startswith("auto_reload=") or line_s.startswith("auto_reload ="):
                            val = line_s.split("=")[1].strip()
                            cfg["autoReload"] = (val == "1")
                        # Note: fo2tweaks highlighting is permanently disabled (0); hlMaster is managed by gl_highlighting.ini and launcher
                        elif line_s.startswith("check_los=") or line_s.startswith("check_los ="):
                            val = line_s.split("=")[1].strip()
                            cfg["hlCheckLOS"] = (val == "1")
                        elif line_s.startswith("skip_empty=") or line_s.startswith("skip_empty ="):
                            val = line_s.split("=")[1].strip()
                            cfg["hlSkipEmpty"] = (val == "1")
                        elif line_s.startswith("autodoors=") or line_s.startswith("autodoors ="):
                            val = line_s.split("=")[1].strip()
                            cfg["autoDoors"] = (val == "1")
                        elif line_s.startswith("run_speed=") or line_s.startswith("run_speed ="):
                            val = line_s.split("=")[1].strip()
                            cfg["runSpeed"] = (val == "1")
            except Exception:
                pass

        # gl_qol_interface.ini
        qol_cfg = os.path.join(self._settings_dir, "mods", "gl_qol_interface.ini")
        if os.path.exists(qol_cfg):
            try:
                with open(qol_cfg, "r", encoding="utf-8", errors="ignore") as f:
                    for line in f:
                        line_s = line.strip()
                        if line_s.startswith("ClickOutsideClosesInventory="):
                            val = line_s.split("=")[1].strip()
                            cfg["qolClickOutside"] = (val == "1")
                        elif line_s.startswith("AutoCloseEmptyContainers=") or line_s.startswith("CloseOnTakeAllKey="):
                            val = line_s.split("=")[1].strip()
                            cfg["qolCloseOnTakeAll"] = (val == "1")
            except Exception:
                pass

        # gl_highlighting.ini
        hl_cfg = os.path.join(self._settings_dir, "mods", "gl_highlighting.ini")
        if os.path.exists(hl_cfg):
            try:
                hl_map = {
                    "Items": "hlItems",
                    "Containers": "hlContainers",
                    "EmptyContainers": "hlEmptyContainers",
                    "Corpses": "hlCorpses",
                    "EmptyCorpses": "hlEmptyCorpses",
                    "Scenery": "hlScenery",
                    "Doors": "hlDoors",
                    "CheckLOS": "hlCheckLOS",
                    "Critters": "hlCritters",
                    "CombatLofHighlight": "hlCombatLof",
                    "SkipEmpty": "hlSkipEmpty",
                }
                with open(hl_cfg, "r", encoding="utf-8", errors="ignore") as f:
                    for line in f:
                        line_s = line.strip()
                        if "=" in line_s and not line_s.startswith(";"):
                            k, v = line_s.split("=", 1)
                            k = k.strip()
                            if k in hl_map:
                                cfg[hl_map[k]] = (v.strip() == "1")
            except Exception:
                pass

        # tactical_encounters.ini
        tenc_cfg = os.path.join(self._settings_dir, "mods", "tactical_encounters.ini")
        if os.path.exists(tenc_cfg):
            try:
                with open(tenc_cfg, "r", encoding="utf-8", errors="ignore") as f:
                    for line in f:
                        line_s = line.strip()
                        if line_s.startswith("Enabled=") or line_s.startswith("Enabled ="):
                            cfg["tacticalEncounters"] = (line_s.split("=")[1].strip() == "1")
                            break
            except Exception:
                pass

        # party_equip.ini
        pe_cfg = os.path.join(self._settings_dir, "mods", "party_equip.ini")
        if os.path.exists(pe_cfg):
            try:
                with open(pe_cfg, "r", encoding="utf-8", errors="ignore") as f:
                    for line in f:
                        line_s = line.strip()
                        if line_s.startswith("Enabled=") or line_s.startswith("Enabled ="):
                            cfg["partyEquip"] = (line_s.split("=")[1].strip() == "1")
                            break
            except Exception:
                pass

        cfg.pop("survivalMedicineRevive", None)
        cfg.pop("quickSaveChanged", None)
        cfg["medicineStatus"] = self._medicine_status()
        cfg["voiceAvailability"] = self._voice_availability()
        cfg["installedProfiles"] = self._installed_profiles_map()
        cfg["drs"] = self._last_drs
        cfg["autoQuickSave"], cfg["autoQuickSavePage"] = self._quick_save_pair(self._settings_dir)
        pairs = (self._quick_save_pair(folder) for _, folder in self._installed_components())
        cfg["quickSaveMixed"] = len({(n, page if n != "0" else None) for n, page in pairs}) > 1

        # f2_res.ini (scale, mode)
        f2_vals = {}
        f2_res_cfg = os.path.join(self._settings_dir, "f2_res.ini")
        if os.path.exists(f2_res_cfg):
            try:
                f2_vals = {}
                with open(f2_res_cfg, "r", encoding="cp1251", errors="ignore") as f:
                    for line in f:
                        line_s = line.strip()
                        if "=" in line_s and not line_s.startswith(";"):
                            k, v = line_s.split("=", 1)
                            f2_vals[k.strip().upper()] = v.partition(";")[0].strip()
                sc = f2_vals.get("SCALE_2X", "1")
                cfg["scale"] = "4x" if sc == "2" else ("2x" if sc == "1" else "1x")
                if f2_vals.get("WINDOWED_FULLSCREEN") == "1":
                    cfg["mode"] = "borderless"
                elif f2_vals.get("WINDOWED") == "1":
                    cfg["mode"] = "windowed"
                else:
                    cfg["mode"] = "fullscreen"
                # FIX-176: f2_res.ini REFRESH_RATE (по умолчанию 60 у HRP) — это частота DirectDraw, а не лимит кадров NVIDIA DRS.
                # Не перезаписываем cfg["fpsLock"] значением REFRESH_RATE, иначе включается FRL=60 и тормозит DX9 Present() (sFall FAQ).
            except Exception:
                pass

        # ddraw.ini (TempleTutorial, AutoQuickSave, TextureFilter, GraphicsWidth/Height, LimitFPS)
        ddraw_cfg = os.path.join(self._settings_dir, "ddraw.ini")
        if os.path.exists(ddraw_cfg):
            try:
                gw = gh = None
                factory_display = False
                with open(ddraw_cfg, "r", encoding="cp1251", errors="ignore") as f:
                    for line in f:
                        line_s = line.strip()
                        if line_s == "; UWE AutoDisplay v1":
                            factory_display = True
                        elif re.match(r"MouseSensitivity\s*=", line_s, re.I):
                            value = line_s.split("=", 1)[1].partition(";")[0].strip()
                            if re.fullmatch(r"-?\d{1,5}", value):
                                cfg["mouseSensitivity"] = int(value)
                        elif line_s.startswith("TempleTutorial=") or line_s.startswith("TempleTutorial ="):
                            val = line_s.split("=")[1].strip()
                            cfg["templeTutorial"] = (val == "1")
                        elif line_s.startswith("TextureFilter="):
                            cfg["filtering"] = "bilinear" if line_s.split("=")[1].strip() == "2" else "point"
                        elif re.match(r"GraphicsWidth\s*=", line_s, re.I):
                            gw = line_s.split("=", 1)[1].partition(";")[0].strip()
                        elif re.match(r"GraphicsHeight\s*=", line_s, re.I):
                            gh = line_s.split("=", 1)[1].partition(";")[0].strip()
                        elif line_s.startswith("SpeedMultiInitial="):
                            val = line_s.split("=")[1].strip()
                            if val.isdigit():
                                cfg["gameSpeed"] = val
                        elif line_s.startswith("ProcessorIdle="):
                            val = line_s.split("=")[1].strip()
                            cfg["smoothScroll"] = (val == "1")
                if gw and gh and gw.isdigit() and gh.isdigit() and int(gw) > 0 and int(gh) > 0:
                    cfg["resolution"] = f"{gw}x{gh}"
                    for ratio in (1, 2, 4):
                        if (int(gw)//ratio, int(gh)//ratio) == (int(f2_vals["SCR_WIDTH"]), int(f2_vals["SCR_HEIGHT"])):
                            cfg["scale"] = f"{ratio}x"
                    if (factory_display and not saved.get("resolution") and cfg["mode"] == "borderless"
                            and (gw, gh, f2_vals.get("SCR_WIDTH"), f2_vals.get("SCR_HEIGHT"), sc)
                            == ("1280", "720", "1280", "720", "0")):
                        cfg.update(resolution=native_res, scale=cfg["recommendedScale"])
                elif cfg["mode"] == "windowed" and gw == gh == "0":
                    # Mode 5 intentionally stores zero in GraphicsWidth/Height.
                    # Only trust the JSON scale if it matches the actual logical dimensions.
                    logical = int(f2_vals["SCR_WIDTH"]), int(f2_vals["SCR_HEIGHT"])
                    physical = str(saved.get("resolution", ""))
                    ratio = {"1x": 1, "2x": 2, "4x": 4}.get(saved.get("scale"))
                    if (ratio and re.fullmatch(r"[0-9]{1,5}x[0-9]{1,5}", physical)
                            and tuple(int(v)//ratio for v in physical.split("x")) == logical):
                        cfg["resolution"], cfg["scale"] = physical, saved["scale"]
                    else:
                        cfg["resolution"] = f"{logical[0]}x{logical[1]}"
                        cfg["scale"] = "1x"
            except Exception:
                pass

        # gl_map_blur_fx.ini
        blur_cfg = os.path.join(self._settings_dir, "mods", "gl_map_blur_fx.ini")
        if os.path.exists(blur_cfg):
            try:
                with open(blur_cfg, "r", encoding="utf-8", errors="ignore") as f:
                    for line in f:
                        line_s = line.strip()
                        if line_s.startswith("Enable=") or line_s.startswith("Enable ="):
                            cfg["mapBlurFx"] = (line_s.split("=")[1].strip() == "1")
                            break
            except Exception:
                pass

        # wasteland_voices.ini
        voices_cfg = os.path.join(self._settings_dir, "mods", "wasteland_voices.ini")
        if os.path.exists(voices_cfg):
            try:
                with open(voices_cfg, "r", encoding="utf-8", errors="ignore") as f:
                    for line in f:
                        line_s = line.strip()
                        if line_s.startswith("EnableMod=") or line_s.startswith("EnableMod ="):
                            cfg["wastelandVoices"] = (line_s.split("=")[1].strip() == "1")
                            break
            except Exception:
                pass

        laststand_cfg = Path(self._settings_dir)/"mods/gl_laststand.ini"
        surrender = self._ini_section(laststand_cfg, "Settings").get("enablesurrender")
        if surrender in ("0", "1"):
            cfg["lastStandSurrender"] = surrender == "1"

        # dynamic_theft.ini (строго CP1251)
        theft_cfg = os.path.join(self._settings_dir, "mods", "dynamic_theft.ini")
        if os.path.exists(theft_cfg):
            try:
                with open(theft_cfg, "r", encoding="cp1251", errors="ignore") as f:
                    for line in f:
                        line_s = line.strip()
                        if line_s.startswith("Enabled=") or line_s.startswith("Enabled ="):
                            cfg["dynamicTheft"] = (line_s.split("=")[1].strip() == "1")
                            break
            except Exception:
                pass

        # npc_variety.ini
        variety_cfg = os.path.join(self._settings_dir, "mods", "npc_variety.ini")
        if os.path.exists(variety_cfg):
            try:
                with open(variety_cfg, "r", encoding="cp1251", errors="ignore") as f:
                    for line in f:
                        line_s = line.strip()
                        if line_s.startswith("Enabled=") or line_s.startswith("Enabled ="):
                            cfg["npcVariety"] = (line_s.split("=")[1].strip() == "1")
                            break
            except Exception:
                pass

        # smooth_arrow.ini
        arrow_cfg = os.path.join(self._settings_dir, "mods", "smooth_arrow.ini")
        if os.path.exists(arrow_cfg):
            try:
                with open(arrow_cfg, "r", encoding="utf-8", errors="ignore") as f:
                    for line in f:
                        line_s = line.strip()
                        if line_s.startswith("Enabled=") or line_s.startswith("Enabled ="):
                            cfg["smoothArrow"] = (line_s.split("=")[1].strip() == "1")
                            break
            except Exception:
                pass

        # Reading settings (including --updated and read-only launch) must not write files.
        if not os.path.isfile(os.path.join(self._settings_dir, "d3d9.dll")):
            cfg["reshade"] = "off"
        if not cfg.get("hlMaster"):
            for key in ("hlItems","hlContainers","hlEmptyContainers","hlCorpses","hlEmptyCorpses","hlScenery","hlDoors","hlCritters"):
                if key in saved:
                    cfg[key] = saved[key]
        cfg["smoothScroll"] = True
        if cfg.get("hlSkipEmpty"):
            cfg["hlEmptyContainers"] = cfg["hlEmptyCorpses"] = False
        return cfg

    def _ensure_ini_section(self, file_path: str, section_header: str, encoding="utf-8"):
        """Гарантирует наличие заголовка секции в INI (исправляет плоские INI без секции)."""
        os.makedirs(os.path.dirname(file_path), exist_ok=True)
        if not os.path.exists(file_path):
            with open(file_path, "w", encoding=encoding, newline="\r\n") as f:
                f.write(f"{section_header}\n")
            return
        with open(file_path, "r", encoding=encoding, errors="ignore") as f:
            raw = f.read()
        if section_header.lower() not in raw.lower():
            cleaned_lines = [ln.rstrip("\r\n") for ln in raw.splitlines() if ln.strip() and not ln.strip().startswith("; Added by Fallout 2 Next-Gen Launcher")]
            with open(file_path, "w", encoding=encoding, errors="ignore", newline="\r\n") as f:
                f.write(f"{section_header}\n")
                for ln in cleaned_lines:
                    f.write(ln + "\n")

    def _safe_write_ini_key(self, file_path: str, key_values: dict, encoding="utf-8", section_hints: dict | None = None):
        """Безопасная запись параметров в INI: обновление существующих ключей или вставка в нужную секцию."""
        if not os.path.exists(file_path):
            return

        # Edit ASCII keys byte-for-byte, preserving legacy comments and BOM.
        path = Path(file_path)
        raw = path.read_bytes()
        bom = b"\xef\xbb\xbf" if raw.startswith(b"\xef\xbb\xbf") else b""
        lines = raw[len(bom):].decode("latin1").split("\n")
        name = path.name.lower()
        hints = dict(section_hints or {})
        defaults = {"gl_map_blur_fx.ini":"Settings", "gl_laststand.ini":"Settings",
                    "npc_variety.ini":"General", "dynamic_theft.ini":"General",
                    "smooth_arrow.ini":"SmoothArrow", "tactical_encounters.ini":"General",
                    "survival_rest.ini":"General", "companion_revive.ini":"General",
                    "party_equip.ini":"General", "wasteland_voices.ini":"General",
                    "status_hud_bleeding.ini":"General"}
        if name == "ddraw.ini":
            hints.update(MouseSensitivity="[Input]", AllowUnsafeScripting="[Debugging]", Mode="[Graphics]", GraphicsWidth="[Graphics]",
                         GraphicsHeight="[Graphics]", TextureFilter="[Graphics]")
        if name == "fo2tweaks.ini":
            hints.update({k:("[highlighting]" if k in ("skip_empty","check_los") else "[main]") for k in key_values})
        if name in defaults:
            hints.update({k:f"[{defaults[name]}]" for k in key_values})
        nl = "\r" if b"\r\n" in raw else ""
        for key, value in key_values.items():
            wanted = hints.get(key,"").lower()
            section, end, found = "", None, False
            for index, line in enumerate(lines):
                stripped = line.strip()
                if stripped.startswith("["):
                    section = stripped.split("]",1)[0].lower()+"]"
                if wanted and section != wanted:
                    continue
                end = index+1
                if "=" in line and line.split("=",1)[0].strip().lower() == key.lower():
                    found = True
                    if line.split("=",1)[1].split(";",1)[0].strip() != str(value):
                        comment = " ;"+line.split(";",1)[1] if ";" in line else nl
                        lines[index] = f"{key}={value}"+comment
            if not found:
                if end is None:
                    lines.append(hints[key]+nl)
                    end = len(lines)
                while end and not lines[end-1].strip():
                    end -= 1
                lines.insert(end, f"{key}={value}"+nl)
        data = bom + "\n".join(lines).encode("latin1")
        if data != raw:
            tmp = path.with_name(path.name+".tmp")
            tmp.write_bytes(data)
            os.replace(tmp, path)

    def save_config(self, cfg: dict) -> dict:
        return self._when_idle(self._apply_config, cfg)

    def _apply_config(self, cfg, persist=True):
        try:
            if persist and "survivalMedicineRevive" in cfg:
                raise ValueError("Частичное переключение Медицины V3 небезопасно для сохранённых нокаутов.")
            quick_patch = self._quick_save_patch(cfg) if persist else {}
            mouse_patch = {}
            if persist and cfg.get("mouseChanged"):
                sensitivity = int(cfg["mouseSensitivity"])
                if not 10 <= sensitivity <= 200:
                    raise ValueError("Mouse sensitivity: 10–200%")
                mouse_patch["MouseSensitivity"] = sensitivity
            cfg = dict(self._preferences(), **cfg)
            for runtime_key in ("mouseChanged", "recommendedScale", "quickSaveChanged", "quickSaveMixed", "medicineStatus", "survivalMedicineRevive", "drs", "voiceAvailability", "installedProfiles", "gameplayBalanceState", "gameplayBalance"):
                cfg.pop(runtime_key, None)
            existing_balance = self._preferences().get("gameplayBalance")
            if existing_balance in ("uwe", "classic_ecco"):
                cfg["gameplayBalance"] = existing_balance
            if cfg.get("hlSkipEmpty"):
                cfg["hlEmptyContainers"] = cfg["hlEmptyCorpses"] = False
            cfg["smoothScroll"] = True
            cfg["voiceLanguage"] = self._normalize_voice_language(cfg.get("voiceLanguage", "match"))
            hd_engine = str(cfg.get("hdEngine", "dustlight")).strip().lower()
            cfg["hdEngine"] = hd_engine if hd_engine in ("dustlight", "sfall") else "dustlight"
            target_dirs = [folder for _, folder in self._installed_components()]
            if not target_dirs:
                raise ValueError("Установленный профиль игры не найден.")
            for target_dir in target_dirs:
                for required in ("ddraw.ini", "f2_res.ini", "fallout2.cfg"):
                    if not os.path.isfile(os.path.join(target_dir, required)):
                        raise ValueError(f"{os.path.basename(target_dir)}: {required}")
            if ("Gameplay", self.gameplay_dir) not in self._installed_components():
                cfg["reshade"] = "off"
            reshade_choice = cfg.get("reshade", "off")
            if reshade_choice not in ("off", "soft", "cinema"):
                raise ValueError("ReShade: " + str(reshade_choice))
            curr_dir = os.path.dirname(os.path.abspath(__file__))
            presets_reshade = os.path.join(curr_dir, "presets", "reshade")
            if not os.path.isdir(presets_reshade):
                presets_reshade = os.path.join(self.root_dir, "launcher_nextgen", "presets", "reshade")
            if reshade_choice != "off":
                selected_preset = "preset_cinema_88.ini" if reshade_choice == "cinema" else "preset_soft_163.ini"
                lut = "lut_cinema.png" if reshade_choice == "cinema" else "lut_soft.png"
                needed = ("d3d9.dll", "ReShade.ini", selected_preset, os.path.join("reshade-shaders", "Textures", lut))
                for required in needed:
                    if not os.path.isfile(os.path.join(presets_reshade, required)):
                        raise ValueError(f"ReShade: {required}")
            res_val = str(cfg.get("resolution", "1920x1080"))
            if not re.fullmatch(r"[0-9]{1,5}x[0-9]{1,5}", res_val):
                raise ValueError(f"Resolution: {res_val}")
            w, h = map(int, res_val.split("x"))
            scale_choice = cfg.get("scale", "2x")
            mode = cfg.get("mode", "fullscreen")
            fps_choice = str(cfg.get("fpsLock", "0"))
            if mode not in ("windowed", "borderless", "fullscreen"):
                raise ValueError(f"Mode: {mode}")
            if fps_choice not in ("0", "60", "120", "144"):
                raise ValueError(f"FPS: {fps_choice}")
            ratio = {"1x": 1, "2x": 2, "4x": 4}.get(scale_choice)
            if not ratio or w//ratio < 640 or h//ratio < 480:
                raise ValueError(f"{w}×{h} / {scale_choice}: минимум 640×480 после масштабирования.")
            cfg.update(resolution=res_val, scale=scale_choice, mode=mode, fpsLock=fps_choice)
            # sFall 5.1.5.1 LimitFPS=1 держит 8мс (125 FPS) пост-фактум и рендерит DX9 на каждом GetDeviceState();
            # держим LimitFPS=0 и [System] ProcessorIdle=1 (при CPU_USAGE_FIX=0), а драйверный FRL по умолчанию 0 (sFall FAQ).
            # В f2_res.ini (GRAPHICS_MODE=0) держим REFRESH_RATE=0 (по умолчанию драйвера), не смешивая с NVIDIA FRL.
            limit_fps_val = 0
            refresh_rate_val = 0

            # Вычисление параметров масштабирования под монитор (FIX-135: SCALE_2X=0 для DX9 — аппаратный апскейл на GPU)
            if scale_choice == "2x":
                f2_w = w // 2
                f2_h = h // 2
                f2_scale_2x = 0
                ce_scale = 2
            elif scale_choice == "4x":
                f2_w = w // 4
                f2_h = h // 4
                f2_scale_2x = 0
                ce_scale = 3
            else: # 1x
                f2_w = w
                f2_h = h
                f2_scale_2x = 0
                ce_scale = 1

            filter_val = 2 if cfg.get("filtering") == "bilinear" else 0
            music_vol = int((cfg.get("musicVol", 80) / 100.0) * 32767)
            sfx_vol = int((cfg.get("sfxVol", 80) / 100.0) * 32767)

            if mode == "windowed":
                f2_windowed = 1
                f2_borderless = 0
                ddraw_mode = 5
                cfg_windowed = 1
                gfx_w = 0
                gfx_h = 0
            elif mode == "borderless":
                # В режиме Mode=4 видеокарта не поддерживает нестандартные половинные режимы вроде 960x540
                f2_windowed = 1
                f2_borderless = 1
                ddraw_mode = 6
                cfg_windowed = 0
                gfx_w = w
                gfx_h = h
            else:  # fullscreen (эксклюзивный DX9 Mode=4 для аппаратного VSync 60 FPS без перегрева GPU)
                f2_windowed = 0
                f2_borderless = 0
                ddraw_mode = 4
                cfg_windowed = 0
                gfx_w = w
                gfx_h = h

            auto_reload_val = 1 if cfg.get("autoReload", False) else 0
            running_val = 1 if cfg.get("alwaysRun", True) else 0
            temple_tut_val = 1 if cfg.get("templeTutorial", True) else 0
            auto_doors_val = 1 if cfg.get("autoDoors", True) else 0
            map_blur_val = 1 if cfg.get("mapBlurFx", False) else 0
            wasteland_voices_val = 1 if cfg.get("wastelandVoices", True) else 0
            last_stand_surrender_val = 1 if cfg.get("lastStandSurrender", True) else 0
            dynamic_theft_val = 1 if cfg.get("dynamicTheft", True) else 0
            npc_variety_val = 1 if cfg.get("npcVariety", True) else 0
            smooth_arrow_val = 1 if cfg.get("smoothArrow", True) else 0
            tactical_enc_val = 1 if cfg.get("tacticalEncounters", True) else 0
            party_equip_val = 1 if cfg.get("partyEquip", True) else 0
            run_speed_val = 1 if cfg.get("runSpeed", True) else 0
            proc_idle_val = 1
            raw_gspeed = str(cfg.get("gameSpeed", "145"))
            game_speed_val = int(raw_gspeed) if raw_gspeed.isdigit() else 145
            target_highlight_val = int(cfg.get("targetHighlight", 2))
            hl_master_val = 1 if cfg.get("hlMaster", True) else 0
            hl_checklos_val = 1 if cfg.get("hlCheckLOS", True) else 0
            hl_critters_val = 1 if cfg.get("hlCritters", True) else 0
            hl_combat_lof_val = 1 if cfg.get("hlCombatLof", True) else 0
            hl_skipempty_val = 1 if cfg.get("hlSkipEmpty", False) else 0
            qol_clickoutside_val = 1 if cfg.get("qolClickOutside", True) else 0
            qol_closeontakeall_val = 1 if cfg.get("qolCloseOnTakeAll", True) else 0

            for target_dir in target_dirs:
                is_canon_dir = self._is_canon_profile_dir(target_dir)
                # FIX-104: Canon / Clean не получает Ultimate-разгон скорости и бега
                dir_game_speed = 100 if is_canon_dir else game_speed_val
                dir_run_speed = 0 if is_canon_dir else run_speed_val
                # 1. f2_res.ini
                f2_res_path = os.path.join(target_dir, "f2_res.ini")
                self._safe_write_ini_key(f2_res_path, {
                    "GRAPHICS_MODE": 0,
                    "SCR_WIDTH": f2_w,
                    "SCR_HEIGHT": f2_h,
                    "SCALE_2X": f2_scale_2x,
                    "SCALE_BUTTONS_AND_TEXT_MENU": 1,
                    "IFACE_BAR_WIDTH": 800 if f2_w >= 800 else 640,
                    "IFACE_BAR_SIDE_ART": 6,
                    "WINDOWED": f2_windowed,
                    "WINDOWED_FULLSCREEN": f2_borderless,
                    "COLOUR_BITS": 32,
                    "REFRESH_RATE": refresh_rate_val,
                    "EXTRA_WIN_MSG_CHECKS": 1,
                    "ALT_MOUSE_INPUT": 0,
                    "CPU_USAGE_FIX": 0,
                    "FOG_OF_WAR": 0
                }, encoding="cp1251")

                # 2. ddraw.ini
                ddraw_path = os.path.join(target_dir, "ddraw.ini")
                self._normalize_ddraw_sections(ddraw_path)
                self._safe_write_ini_key(ddraw_path, {
                    "Mode": ddraw_mode,
                    "LimitFPS": limit_fps_val,
                    "SingleCore": 0,
                    "ProcessorIdle": proc_idle_val,
                    "SpeedMultiInitial": dir_game_speed,
                    "OverrideArtCacheSize": 1,
                    "AnimationsAtOnceLimit": 120,
                    "TimeLimit": -3,
                    "AllowUnsafeScripting": 2,
                    "EnableMusicInDialogue": 1,
                    "OverrideMusicDir": 2,
                    "NumSoundBuffers": 32,
                    "AllowDShowSound": 1,
                    "ExpandInventory": 1,
                    "ExpandWorldMap": 1,
                    "WideWorldMap": 1,
                    "WorldMapTravelMarkers": 1,
                    "WorldMapBlackTranslucency": 1,
                    "WorldMapFontPatch": 1,
                    "GraphicsWidth": gfx_w,
                    "GraphicsHeight": gfx_h,
                    "TextureFilter": filter_val,
                    "WindowData": 0,
                    "BackgroundKeyboard": 1,
                    "BackgroundMouse": 1,
                    **mouse_patch,
                    "InstantWeaponEquip": 0,
                    "Lockpick": 478,
                    "Steal": 479,
                    "Traps": 480,
                    "FirstAid": 481,
                    "Doctor": 482,
                    "Science": 483,
                    "Repair": 484,
                    "SpeedInventoryPCRotation": 300,
                    "CombatPanelAnimDelay": 90,
                    "WorldMapEncounterFix": 1,
                    "WorldMapEncounterRate": 28,
                    "WorldMapSlots": 21,
                    "ActionPointsBar": 1,
                    "StackEmptyWeapons": 1,
                    "DisplayKarmaChanges": 1,
                    "DisplayCityReputation": 1,
                    "DisplayBonusDamage": 1,
                    "DisplayElectricalResist": 1,
                    "DisplaySwiftLearnerExp": 1,
                    "PartyMemberExtraInfo": 1,
                    "PartyMemberTakeOffItem": 1,
                    "NPCAutoLevel": 1,
                    "NPCPoisonDamage": 1,
                    "FastShotFix": 1,
                    "SmallFrameFix": 1,
                    "PathfinderFix": 1,
                    "GhostPerkTweak": 1,
                    "EncounterCombatSetupFix": 1,
                    "StartGDialogFix": 1,
                    "SkipCompatModeCheck": 1,
                    "ExtraCRC": "0xffd65e6d,0xe1680293,0xf18aa577",
                    "BoostScriptDialogLimit": 1,
                    "HiResMode": 1,
                    "TempleTutorial": temple_tut_val,
                    **quick_patch,
                    "CritterInvSizeLimitMode": 0
                }, encoding="cp1251", section_hints={
                    "LimitFPS": "[Graphics]",
                    "SingleCore": "[System]",
                    "ProcessorIdle": "[System]",
                    "SpeedMultiInitial": "[Speed]",
                    "OverrideArtCacheSize": "[System]",
                    "TempleTutorial": "[Misc]",
                    "AutoQuickSave": "[Misc]",
                    "AutoQuickSavePage": "[Misc]"
                })

                # 3. fallout2.cfg
                game_lang = "english" if str(cfg.get("gameLanguage", "russian")).lower() == "english" else "russian"
                fallout_cfg = os.path.join(target_dir, "fallout2.cfg")
                cfg_updates = {
                    "language": game_lang,
                    "music_path1": "data\\sound\\music\\",
                    "music_path2": "data\\sound\\music\\",
                    "music_volume": music_vol,
                    "sndfx_volume": sfx_vol,
                    "speech_volume": sfx_vol,
                    "combat_speed": 50,
                    "player_speedup": 1,
                    "cycle_speed_factor": "1.550000",
                    "running": running_val,
                    "target_highlight": target_highlight_val,
                    "item_highlight": hl_master_val
                }
                if os.path.exists(fallout_cfg):
                    try:
                        raw_cfg_txt = Path(fallout_cfg).read_text(encoding="utf-8", errors="ignore")
                        if "[screen]" in raw_cfg_txt.lower():
                            cfg_updates.update({
                                "resolution_x": w,
                                "resolution_y": h,
                                "scale": ce_scale,
                                "windowed": cfg_windowed,
                            })
                    except Exception:
                        pass
                self._safe_write_ini_key(fallout_cfg, cfg_updates, encoding="utf-8")
                effective_voice = self._resolve_voice_language(cfg, game_lang)
                self._sync_language_voice_mods(target_dir, effective_voice)

                # 4. fo2tweaks.ini
                fo2tweaks_path = os.path.join(target_dir, "mods", "fo2tweaks.ini")
                if os.path.exists(fo2tweaks_path):
                    self._safe_write_ini_key(fo2tweaks_path, {
                        "auto_reload": auto_reload_val,
                        "autodoors": auto_doors_val,
                        "run_speed": dir_run_speed,
                        "highlighting": 0,
                        "check_los": hl_checklos_val,
                        "skip_empty": hl_skipempty_val
                    }, encoding="utf-8")

                # 4.1. gl_highlighting.ini (Настройка категорий подсветки)
                gl_high_path = os.path.join(target_dir, "mods", "gl_highlighting.ini")
                self._ensure_ini_section(gl_high_path, "[Highlighting]", encoding="utf-8")
                master_mult = 1 if cfg.get("hlMaster", True) else 0
                hl_settings = {
                    "Items": (1 if cfg.get("hlItems", True) else 0) * master_mult,
                    "Containers": (1 if cfg.get("hlContainers", True) else 0) * master_mult,
                    "EmptyContainers": (1 if cfg.get("hlEmptyContainers", True) else 0) * master_mult,
                    "Corpses": (1 if cfg.get("hlCorpses", True) else 0) * master_mult,
                    "EmptyCorpses": (1 if cfg.get("hlEmptyCorpses", True) else 0) * master_mult,
                    "Scenery": (1 if cfg.get("hlScenery", True) else 0) * master_mult,
                    "Doors": (1 if cfg.get("hlDoors", True) else 0) * master_mult,
                    "CheckLOS": hl_checklos_val,
                    "Critters": hl_critters_val * master_mult,
                    "CombatLofHighlight": hl_combat_lof_val,
                    "SkipEmpty": hl_skipempty_val
                }
                self._safe_write_ini_key(gl_high_path, hl_settings, encoding="utf-8", section_hints={k: "[Highlighting]" for k in hl_settings})

                # 4.2. gl_qol_interface.ini (Закрытие кликом вне окна и быстрый забор)
                gl_qol_path = os.path.join(target_dir, "mods", "gl_qol_interface.ini")
                if os.path.exists(gl_qol_path):
                    self._ensure_ini_section(gl_qol_path, "[Settings]", encoding="utf-8")
                    self._safe_write_ini_key(gl_qol_path, {
                        "ClickOutsideClosesInventory": qol_clickoutside_val,
                        "AutoCloseEmptyContainers": qol_closeontakeall_val,
                        "CloseOnTakeAllKey": qol_closeontakeall_val
                    }, encoding="utf-8", section_hints={
                        "ClickOutsideClosesInventory": "[Settings]",
                        "AutoCloseEmptyContainers": "[Settings]",
                        "CloseOnTakeAllKey": "[Settings]"
                    })

                # 4.3. gl_map_blur_fx.ini (Размытие фона в окнах)
                blur_path = os.path.join(target_dir, "mods", "gl_map_blur_fx.ini")
                if os.path.exists(blur_path):
                    self._safe_write_ini_key(blur_path, {
                        "Enable": map_blur_val
                    }, encoding="utf-8")

                is_canon = self._is_canon_profile_dir(target_dir)

                # 4.4. wasteland_voices.ini (только для Ultimate / Expanded)
                voices_path = os.path.join(target_dir, "mods", "wasteland_voices.ini")
                if os.path.exists(voices_path):
                    self._safe_write_ini_key(voices_path, {
                        "EnableMod": 0 if is_canon else wasteland_voices_val
                    }, encoding="utf-8")

                # 4.5. gl_laststand.ini (только для Ultimate / Expanded)
                laststand_path = os.path.join(target_dir, "mods", "gl_laststand.ini")
                if os.path.exists(laststand_path):
                    self._safe_write_ini_key(laststand_path, {
                        "EnableSurrender": 0 if is_canon else last_stand_surrender_val
                    }, encoding="utf-8")

                # 4.6. dynamic_theft.ini (только для Ultimate / Expanded, строго CP1251)
                theft_path = os.path.join(target_dir, "mods", "dynamic_theft.ini")
                if os.path.exists(theft_path):
                    self._safe_write_ini_key(theft_path, {
                        "Enabled": 0 if is_canon else dynamic_theft_val
                    }, encoding="cp1251")

                # 4.7. npc_variety.ini (только для Ultimate / Expanded)
                variety_path = os.path.join(target_dir, "mods", "npc_variety.ini")
                if os.path.exists(variety_path):
                    self._safe_write_ini_key(variety_path, {
                        "Enabled": 0 if is_canon else npc_variety_val
                    }, encoding="cp1251")

                # 4.8. smooth_arrow.ini (только для Ultimate / Expanded)
                arrow_path = os.path.join(target_dir, "mods", "smooth_arrow.ini")
                if os.path.exists(arrow_path):
                    self._safe_write_ini_key(arrow_path, {
                        "Enabled": 0 if is_canon else smooth_arrow_val
                    }, encoding="utf-8")

                # 4.9. tactical_encounters.ini (только для Ultimate / Expanded)
                tenc_path = os.path.join(target_dir, "mods", "tactical_encounters.ini")
                if os.path.exists(tenc_path):
                    self._safe_write_ini_key(tenc_path, {
                        "Enabled": 0 if is_canon else tactical_enc_val
                    }, encoding="utf-8")

                # 4.10. party_equip.ini (только для Ultimate / Expanded)
                pe_path = os.path.join(target_dir, "mods", "party_equip.ini")
                if os.path.exists(pe_path):
                    self._safe_write_ini_key(pe_path, {
                        "Enabled": 0 if is_canon else party_equip_val
                    }, encoding="utf-8")

                # V2 has independent rest/KO and EcCo skill/AP hooks. Never orphan
                # a saved KO by switching just the two INIs while other hooks stay active.
                if is_canon:
                    self._enforce_canon_isolation(target_dir)
                elif os.path.isfile(ddraw_path):
                    self._sync_ecco_ddraw_inis(ddraw_path, enable=os.path.isfile(os.path.join(target_dir, "sfall", "perks.ini")))

            # 5. Управление ReShade для Direct3D 9 в Gameplay-профиле
            gameplay_d3d9 = os.path.join(self.gameplay_dir, "d3d9.dll")
            gameplay_d3d9_off = os.path.join(self.gameplay_dir, "d3d9.dll.off")

            if ("Gameplay", self.gameplay_dir) not in self._installed_components():
                pass
            elif reshade_choice == "off":
                if os.path.exists(gameplay_d3d9):
                    try:
                        if os.path.exists(gameplay_d3d9_off):
                            os.remove(gameplay_d3d9_off)
                        os.rename(gameplay_d3d9, gameplay_d3d9_off)
                    except Exception as re_err:
                        raise
            else:
                src_d3d9 = os.path.join(presets_reshade, "d3d9.dll")
                if os.path.exists(src_d3d9):
                    try:
                        shutil.copy2(src_d3d9, gameplay_d3d9)
                        if os.path.exists(gameplay_d3d9_off):
                            os.remove(gameplay_d3d9_off)
                    except Exception as re_err:
                        raise

                src_ini = os.path.join(presets_reshade, "ReShade.ini")
                if os.path.exists(src_ini):
                    try:
                        shutil.copy2(src_ini, os.path.join(self.gameplay_dir, "ReShade.ini"))
                    except Exception:
                        raise

                preset_file = "preset_cinema_88.ini" if reshade_choice == "cinema" else "preset_soft_163.ini"
                src_preset = os.path.join(presets_reshade, preset_file)
                if os.path.exists(src_preset):
                    try:
                        shutil.copy2(src_preset, os.path.join(self.gameplay_dir, "ReShadePreset.ini"))
                    except Exception:
                        raise

                src_shaders = os.path.join(presets_reshade, "reshade-shaders")
                dest_shaders = os.path.join(self.gameplay_dir, "reshade-shaders")
                if os.path.exists(src_shaders):
                    try:
                        os.makedirs(dest_shaders, exist_ok=True)
                        shutil.copytree(src_shaders, dest_shaders, dirs_exist_ok=True)
                        lut_src_name = "lut_cinema.png" if reshade_choice == "cinema" else "lut_soft.png"
                        lut_src = os.path.join(src_shaders, "Textures", lut_src_name)
                        lut_dst = os.path.join(dest_shaders, "Textures", "lut.png")
                        if os.path.isfile(lut_src):
                            shutil.copy2(lut_src, lut_dst)
                    except Exception:
                        raise

            if persist:
                cfg["autoQuickSave"], cfg["autoQuickSavePage"] = self._quick_save_pair(self._settings_dir)
                updater.write_json(Path(self.config_file), cfg)
                self._last_drs = self._ensure_nvidia_drs_profile(int(fps_choice))
            return {
                "status": "success",
                "drs": self._last_drs,
                "message": f"Конфигурация успешно сохранена: {w}x{h}, {mode}, Scale {scale_choice}, бег={running_val}, автоперезарядка={auto_reload_val}, обучение={temple_tut_val}."
            }
        except Exception as e:
            return {"status": "error", "message": f"Ошибка сохранения настроек: {str(e)}"}

    def get_saves_info(self, profile="gameplay") -> list:
        """Сбор информации о слотах сохранений выбранного профиля с глубоким парсингом SAVE.DAT."""
        if profile not in ("gameplay", "hd") or not self._installed_profiles_map().get(profile):
            return []
        target_dir = self.gameplay_dir if profile == "gameplay" else self.hd_dir
        saves_dir = os.path.join(target_dir, "DATA", "SAVEGAME")
        slots = []

        MAP_LABELS = {
            "ARCAVES": "Арройо // Священные пещеры",
            "ARTEMPLE": "Арройо // Храм Испытаний",
            "ARVILLAG": "Деревня Арройо",
            "ARBRIDGE": "Великий мост Арройо",
            "KLADWTWN": "Клэмат // Центр города",
            "KLAGRAZ": "Клэмат // Пастбища браминов",
            "KLACANYN": "Клэмат // Токсичный каньон",
            "KLAMAL": "Клэмат // Охотничьи угодья",
            "DENBUS1": "Дыра (Ден) // Деловой район",
            "DENBUS2": "Дыра (Ден) // Жилой район",
            "MOUNTN6": "Пустошь // Горная встреча",
            "MODMAIN": "Модок // Главная улица",
            "MODINN": "Модок // Гостиница Розы",
            "V13ENT": "Убежище 13 // Вход",
            "V15ENT": "Убежище 15",
            "NCENT": "Нью-Рено // Вход в город",
            "NCBISH": "Нью-Рено // Клуб Бишопа",
            "NCWRIGHT": "Нью-Рено // Особняк Райтов",
            "BROKEN1": "Брокен Хиллз // Центр",
            "REDMENT": "Реддинг // Главная улица",
            "SFCHIN": "Сан-Франциско // Чайнатаун",
            "NAVARRO": "Военная база Наварро",
            "SIERRA1": "Армейский склад Сьерра"
        }

        for i in range(1, 11):
            slot_name = f"SLOT{i:02d}"
            slot_path = os.path.join(saves_dir, slot_name)
            save_dat = os.path.join(slot_path, "SAVE.DAT")
            has_data = os.path.exists(save_dat)
            meta = "[Пустой слот]"
            char_name = ""
            location = ""
            size_kb = 0
            mtime_str = ""

            if has_data:
                try:
                    total_bytes = sum(
                        os.path.getsize(os.path.join(slot_path, f)) 
                        for f in os.listdir(slot_path) 
                        if os.path.isfile(os.path.join(slot_path, f))
                    )
                    size_kb = total_bytes // 1024
                    mtime = os.path.getmtime(save_dat)
                    mtime_str = datetime.fromtimestamp(mtime).strftime("%d.%m.%Y %H:%M")

                    # Парсинг заголовка SAVE.DAT
                    with open(save_dat, "rb") as sf:
                        raw_head = sf.read(160)
                        if len(raw_head) >= 60 and raw_head.startswith(b"FALLOUT SAVE FILE"):
                            desc_raw = raw_head[0x1C:0x1C+30].split(b"\x00")[0]
                            char_name = desc_raw.decode("cp1251", errors="replace").strip()
                            if char_name.startswith("R") and len(char_name) > 1:
                                char_name = char_name[1:].strip()
                            
                            import re
                            m_map = re.search(rb'([A-Za-z0-9_]+)\.sav', raw_head, re.IGNORECASE)
                            if m_map:
                                map_code = m_map.group(1).decode("ascii").upper()
                                location = MAP_LABELS.get(map_code, f"Пустошь ({map_code})")

                    if char_name and location:
                        meta = f"{char_name} — {location}"
                    elif char_name:
                        meta = f"{char_name} (Сейв {i})"
                    else:
                        meta = f"Сейв {i} ({size_kb} КБ)"
                except Exception as ex:
                    print(f"Error parsing save {slot_name}:", ex)

            slots.append({
                "slot": f"{i:02d}",
                "hasData": has_data,
                "title": meta,
                "character": char_name,
                "location": location,
                "timestamp": mtime_str,
                "size": f"{size_kb} КБ" if has_data else "0 КБ"
            })
        return slots

    def backup_saves(self, profile="gameplay") -> dict:
        return self._when_idle(self._backup_saves, profile)

    def _backup_saves(self, profile):
        """Создание резервной ZIP-копии папки SAVEGAME."""
        try:
            if profile not in ("gameplay", "hd"):
                raise ValueError(f"Unknown save profile: {profile}")
            target_dir = self.gameplay_dir if profile == "gameplay" else self.hd_dir
            saves_dir = os.path.join(target_dir, "DATA", "SAVEGAME")
            if not os.path.exists(saves_dir):
                return {"status": "error", "message": "Папка сохранений не найдена."}

            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S_%f")
            zip_name = f"Fallout2_{profile}_{timestamp}.zip"
            os.makedirs(self.backups_dir, exist_ok=True)
            zip_path = os.path.join(self.backups_dir, zip_name)

            file_count = 0
            with zipfile.ZipFile(zip_path, 'w', zipfile.ZIP_DEFLATED) as zipf:
                for root, _, files in os.walk(saves_dir):
                    for file in files:
                        full_p = os.path.join(root, file)
                        rel_p = os.path.relpath(full_p, saves_dir)
                        zipf.write(full_p, rel_p)
                        file_count += 1

            size_kb = os.path.getsize(zip_path) // 1024
            return {
                "status": "success",
                "zipName": zip_name,
                "sizeKb": size_kb,
                "fileCount": file_count,
                "path": zip_path
            }
        except Exception as e:
            return {"status": "error", "message": str(e)}

    def list_backups(self, profile=None) -> list:
        """Получение списка существующих архивов резервных копий."""
        if not os.path.isdir(self.backups_dir) or profile not in (None, "gameplay", "hd"):
            return []
        prefixes = (f"fallout2_{profile}_",) if profile else ("fallout2_gameplay_", "fallout2_hd_")
        res = []
        for f in sorted(os.listdir(self.backups_dir), reverse=True):
            if f.lower().startswith(prefixes) and f.lower().endswith(".zip"):
                fp = os.path.join(self.backups_dir, f)
                if not os.path.isfile(fp):
                    continue
                size_kb = os.path.getsize(fp) // 1024
                mtime = os.path.getmtime(fp)
                mtime_str = datetime.fromtimestamp(mtime).strftime("%d.%m.%Y %H:%M")
                res.append({
                    "fileName": f,
                    "size": f"{size_kb} КБ",
                    "date": mtime_str
                })
        return res

    def restore_save_backup(self, zip_name: str, profile="gameplay") -> dict:
        return self._when_idle(self._restore_save_backup, zip_name, profile)

    def _restore_save_backup(self, zip_name, profile):
        """Безопасное восстановление сохранений из бэкапа с предварительным автобэкапом."""
        try:
            if profile not in ("gameplay", "hd"):
                raise ValueError(f"Unknown save profile: {profile}")
            if zip_name not in {x["fileName"] for x in self.list_backups(profile)}:
                raise ValueError(f"Archive does not belong to selected profile ({profile}): {zip_name}")
            zip_path = os.path.join(self.backups_dir, zip_name)
            if not os.path.exists(zip_path):
                return {"status": "error", "message": f"Архив бэкапа не найден: {zip_name}"}

            target_dir = self.gameplay_dir if profile == "gameplay" else self.hd_dir
            saves_dir = os.path.join(target_dir, "DATA", "SAVEGAME")

            # Verify and stage complete slots before touching existing saves.
            import tempfile
            import update_scope
            target = Path(saves_dir)
            root = Path(target_dir).resolve()
            if target.resolve() != root / "DATA" / "SAVEGAME":
                raise ValueError("Invalid save location")
            target.parent.mkdir(parents=True, exist_ok=True)
            with tempfile.TemporaryDirectory(dir=target.parent) as temp:
                staged = Path(temp)
                seen = set()
                with zipfile.ZipFile(zip_path) as archive:
                    for member in archive.infolist():
                        rel = member.filename.replace("\\", "/").rstrip("/")
                        if not update_scope.valid_relative(rel) or rel.casefold() in seen:
                            raise ValueError("Invalid or duplicate save entry")
                        seen.add(rel.casefold())
                        if not member.is_dir():
                            archive.extract(member, staged)
                items = list(staged.iterdir())
                if not any(item.is_dir() and re.fullmatch(r"SLOT\d+", item.name, re.I)
                           and (item / "SAVE.DAT").is_file() for item in items):
                    raise ValueError("No complete save slots")
                for item in items:
                    if item.is_dir() and (not re.fullmatch(r"SLOT\d+", item.name, re.I)
                                          or not (item / "SAVE.DAT").is_file()):
                        raise ValueError("Incomplete save slot")
                    dest = target / item.name
                    if dest.resolve() != dest or (dest.exists() and dest.is_dir() != item.is_dir()):
                        raise ValueError("Invalid save destination")
                if target.exists():
                    safety = self.backup_saves(profile=profile)
                    if safety["status"] != "success":
                        return safety
                target.mkdir(exist_ok=True)
                previous = Path(tempfile.mkdtemp(dir=target.parent, prefix="restore_previous_"))
                moved, installed = [], []
                try:
                    for item in items:
                        dest = target / item.name
                        if dest.exists():
                            dest.rename(previous / item.name)
                            moved.append(dest)
                        item.rename(dest)
                        installed.append(dest)
                except Exception:
                    # If rollback itself fails keep previous on disk for recovery.
                    for dest in reversed(installed):
                        dest.rename(staged / dest.name)
                    for dest in reversed(moved):
                        (previous / dest.name).rename(dest)
                    previous.rmdir()
                    raise
                shutil.rmtree(previous)
            return {"status": "success", "message": f"Сейвы успешно восстановлены из {zip_name}!"}
        except Exception as e:
            return {"status": "error", "message": f"Сбой восстановления: {str(e)}"}

    def _resolve_profile_dir(self, profile: str) -> tuple:
        """Возвращает (target_dir, normalized_key) для Ultimate/Expanded или Canon/Clean."""
        p_low = (profile or "").lower()
        if "canon" in p_low or "clean" in p_low or p_low == "hd" or "hd community" in p_low or "rework hd" in p_low:
            return self.hd_dir, "canon"
        return self.gameplay_dir, "ultimate"

    @staticmethod
    def _read_ini_flag(ini_path: str, key: str, default: str = "n/a") -> str:
        if not os.path.isfile(ini_path):
            return default
        try:
            with open(ini_path, "r", encoding="utf-8", errors="ignore") as f:
                for line in f:
                    s = line.strip()
                    if not s or s.startswith(";"):
                        continue
                    if s.startswith(f"{key}=") or s.startswith(f"{key} ="):
                        return s.split("=", 1)[1].strip()
        except Exception:
            pass
        return default

    def get_mod_passport(self, profile: str = "ultimate") -> dict:
        """Формирует паспорт прохождения: режим, список активных .dat из mods_order.txt и статусы модов."""
        try:
            target_dir, profile_key = self._resolve_profile_dir(profile)
            inst_key = "hd" if profile_key == "canon" else "gameplay"
            if not self._installed_profiles_map().get(inst_key):
                return {"status": "error", "message": "Профиль не установлен.", "profileKey": profile_key, "activeCount": 0, "passportText": ""}
            mods_dir = os.path.join(target_dir, "mods")
            order_path = os.path.join(mods_dir, "mods_order.txt")

            active_mods = []
            disabled_mods = []
            if os.path.isfile(order_path):
                with open(order_path, "r", encoding="utf-8-sig", errors="ignore") as f:
                    for raw in f:
                        line = raw.strip()
                        if not line:
                            continue
                        if line.startswith(";"):
                            cand = line.lstrip(";").strip()
                            if cand.lower().endswith(".dat") or "[canon/clean disabled]" in cand.lower():
                                disabled_mods.append(cand.replace("[Canon/Clean disabled]", "").strip())
                            continue
                        entry_path = os.path.join(mods_dir, line)
                        exists = os.path.exists(entry_path)
                        is_dir = os.path.isdir(entry_path)
                        if is_dir:
                            size_label = "DIR"
                        elif exists:
                            sz = os.path.getsize(entry_path)
                            size_label = f"{sz / (1024 * 1024):.1f} МБ" if sz >= 1024 * 1024 else f"{max(1, sz // 1024)} КБ"
                        else:
                            size_label = "ОТСУТСТВУЕТ"
                        active_mods.append({
                            "name": line,
                            "exists": exists,
                            "isDir": is_dir,
                            "size": size_label
                        })

            active_names_lower = {str(m["name"]).lower() for m in active_mods}
            has_ecco = "rpu_y_ecco.dat" in active_names_lower

            wv_flag = self._read_ini_flag(os.path.join(mods_dir, "wasteland_voices.ini"), "EnableMod", "n/a")
            dt_flag = self._read_ini_flag(os.path.join(mods_dir, "dynamic_theft.ini"), "Enabled", "n/a")
            nv_flag = self._read_ini_flag(os.path.join(mods_dir, "npc_variety.ini"), "Enabled", "n/a")
            sa_flag = self._read_ini_flag(os.path.join(mods_dir, "smooth_arrow.ini"), "Enabled", "n/a")
            te_flag = self._read_ini_flag(os.path.join(mods_dir,"tactical_encounters.ini"),"Enabled")
            sr_flag = self._read_ini_flag(os.path.join(mods_dir,"survival_rest.ini"),"Enabled","n/a")
            cr_flag = self._read_ini_flag(os.path.join(mods_dir,"companion_revive.ini"),"Enabled","n/a")
            pe_flag = self._read_ini_flag(os.path.join(mods_dir,"party_equip.ini"),"Enabled","n/a")
            shb_flag = self._read_ini_flag(os.path.join(mods_dir,"status_hud_bleeding.ini"),"Enabled","n/a")
            lof_flag = self._read_ini_flag(os.path.join(mods_dir,"gl_highlighting.ini"),"CombatLofHighlight")
            ls_en = self._read_ini_flag(os.path.join(mods_dir, "gl_laststand.ini"), "Enabled", "1")
            ls_sur = self._read_ini_flag(os.path.join(mods_dir, "gl_laststand.ini"), "EnableSurrender", "n/a")
            hl_items = self._read_ini_flag(os.path.join(mods_dir, "gl_highlighting.ini"), "Items", "n/a")

            if has_ecco or ("wasteland_voices.dat" in active_names_lower) or ("dynamic_theft.dat" in active_names_lower):
                mode_label = "Ultimate / Expanded (EcCo + авторские моды)" if has_ecco else "Expanded (без EcCo + авторские моды)"
            else:
                mode_label = "Canon / Clean (RPU без EcCo)"

            scripts_dir = os.path.join(target_dir, "DATA", "scripts")
            loose_scripts = []
            if os.path.isdir(scripts_dir):
                loose_scripts = sorted([f for f in os.listdir(scripts_dir) if f.lower().endswith(".int")])

            lines = [
                f"Режим: {mode_label}",
                f"Профиль: {os.path.basename(target_dir)} ({target_dir})",
                f"Подключённые моды ({len(active_mods)} из mods_order.txt):"
            ]
            for idx, m in enumerate(active_mods, 1):
                mark = "OK" if m["exists"] else "MISSING"
                lines.append(f"  {idx:02d}. {m['name']} [{m['size']}] ({mark})")
            lines.append(
                f"Авторские модули [INI]: WastelandVoices={wv_flag}, DynamicTheft={dt_flag}, "
                f"NPCVariety={nv_flag}, SmoothArrow={sa_flag}, TacticalEncounters={te_flag}, SurvivalRest={sr_flag}, CompanionRevive={cr_flag}, PartyEquip={pe_flag}, StatusHudBleed={shb_flag}, CombatLofHighlight={lof_flag}, "
                f"LastStand={ls_en} (Surrender={ls_sur}), HighlightItems={hl_items}"
            )
            lines.append(
                f"Loose-скрипты DATA/scripts: {'чисто (0 шт.)' if not loose_scripts else ', '.join(loose_scripts)}"
            )
            lines.append(
                "Движок: fallout2.exe + sFall 5.1.5.1. dustlight.exe (CE) не исполняет sFall-скрипты и ddraw.ini"
                if profile_key == "canon" else "Движок: fallout2.exe + sFall 5.1.5.1"
            )

            return {
                "status": "success",
                "profileKey": profile_key,
                "mode": mode_label,
                "hasEcco": has_ecco,
                "activeCount": len(active_mods),
                "activeMods": active_mods,
                "disabledMods": disabled_mods,
                "looseScripts": loose_scripts,
                "iniFlags": {
                    "wastelandVoices": wv_flag,
                    "dynamicTheft": dt_flag,
                    "npcVariety": nv_flag,
                    "smoothArrow": sa_flag,
                    "tacticalEncounters": te_flag,
                    "partyEquip": pe_flag,
                    "hlCombatLof": lof_flag,
                    "lastStandEnabled": ls_en,
                    "lastStandSurrender": ls_sur,
                    "highlightItems": hl_items
                },
                "passportText": "\n".join(lines)
            }
        except Exception as e:
            return {"status": "error", "message": str(e), "passportText": f"Ошибка формирования паспорта: {e}"}

    def generate_diagnostic_report(self, user_text: str, category: str, profile: str, attach_diag: bool = True) -> dict:
        """Генерация комплексного пакета телеметрии и паспорта прохождения для поддержки."""
        try:
            target_dir, _ = self._resolve_profile_dir(profile)
            passport = self.get_mod_passport(profile)

            report = [
                "============================================================",
                "   FALLOUT 2 ULTIMATE WASTELAND 2026 // DIAGNOSTIC REPORT   ",
                "============================================================",
                f"Время формирования: {datetime.now().strftime('%d.%m.%Y %H:%M:%S')}",
                f"Категория: {category}",
                f"Выбранный профиль: {profile}",
                f"Сообщение игрока: {user_text.strip() or 'Без комментария'}",
                "",
                "--- ПАСПОРТ ПРОХОЖДЕНИЯ (АКТИВНЫЕ .DAT И РЕЖИМ) ---",
                passport.get("passportText", "(Паспорт недоступен)"),
            ]

            if attach_diag:
                files_status = {}
                for f in ["fallout2.exe", "ddraw.dll", "ddraw.ini", "f2_res.ini", "fallout2.cfg", "dustlight.exe"]:
                    fp = os.path.join(target_dir, f)
                    files_status[f] = "ЕСТЬ" if os.path.exists(fp) else "ОТСУТСТВУЕТ"

                log_lines = []
                for log_name in ["sfall-log.txt", "ddraw.log", "debug.log", "f2_res.log"]:
                    lp = os.path.join(target_dir, log_name)
                    if os.path.exists(lp):
                        try:
                            with open(lp, "r", encoding="utf-8", errors="ignore") as lf:
                                last_lines = lf.readlines()[-15:]
                                log_lines.append(f"=== {log_name} (последние {len(last_lines)} строк) ===\n" + "".join(last_lines))
                        except Exception:
                            pass

                report.extend([
                    "",
                    "--- СОСТОЯНИЕ ФАЙЛОВОЙ СИСТЕМЫ ---",
                    *[f"  [{status}] {name}" for name, status in files_status.items()],
                    "",
                    "--- СРЕЗ КОНФИГУРАЦИИ ---",
                    json.dumps(self.read_config(), indent=2, ensure_ascii=False),
                    "",
                    "--- ЖУРНАЛЫ И ЛОГИ СИСТЕМЫ ---",
                    *(log_lines if log_lines else ["(Логи пусты или еще не сформированы движком)"]),
                ])

            report.append("============================================================")
            full_text = "\n".join(report)
            report_path = os.path.join(self.backups_dir, "diagnostic_report.txt")
            with open(report_path, "w", encoding="utf-8") as rf:
                rf.write(full_text)

            return {
                "status": "success",
                "reportText": full_text,
                "savedPath": report_path,
                "passport": passport
            }
        except Exception as e:
            return {"status": "error", "message": str(e)}

    def _component_checksums(self):
        candidates = [Path(self.root_dir)/"checksums.json"]
        bundle = getattr(sys, "_MEIPASS", None)
        if bundle:
            candidates.append(Path(bundle)/"checksums.json")
        candidates.append(Path(__file__).with_name("checksums.json"))
        source = next((p for p in candidates if p.is_file()), None)
        if not source:
            raise ValueError("Файл контрольных сумм (checksums.json) не найден.")
        if source != candidates[0]:
            self._checksums_fallback_warning = f"Используется резервный checksums.json из бандла ({source.name}), корневой файл отсутствует."
        else:
            self._checksums_fallback_warning = ""
        manifest = json.loads(source.read_text("utf-8-sig"))
        selected = {}
        installed = {"fallout2_" + label.casefold() for label, _ in self._installed_components()}
        if not installed:
            raise ValueError("Установленный профиль игры не найден.")
        direct = self.gameplay_dir == self.hd_dir
        seen = set()
        for rel_path, row in manifest.items():
            name = rel_path.replace("\\", "/")
            prefix, sep, rest = name.partition("/")
            component = prefix.casefold()
            if sep and component in ("fallout2_gameplay", "fallout2_hd"):
                if component not in installed:
                    continue
                seen.add(component)
                if direct:
                    name = rest
            if (not name or Path(name).is_absolute() or ":" in name or ".." in name.split("/")
                    or name in selected):
                raise ValueError(f"Недопустимый путь checksums.json: {name}")
            selected[name] = row
        if not selected or (not direct and seen != installed):
            raise ValueError("В checksums.json нет записей для установленного профиля.")
        return selected

    def verify_integrity(self) -> dict:
        """Проверка SHA-256 общих файлов и фактически установленных компонентов."""
        import hashlib
        try:
            import update_scope
            manifest = self._component_checksums()
            custom = 0
            total = len(manifest)
            passed = 0
            failed = 0
            missing = 0
            details = []

            for rel_path, expected in manifest.items():
                abs_path = os.path.join(self.root_dir, rel_path.replace("/", os.sep))
                item_name = os.path.basename(rel_path)
                if not os.path.exists(abs_path):
                    missing += 1
                    details.append({"file": rel_path, "name": item_name, "status": "missing", "message": "Файл отсутствует"})
                    continue

                sha = hashlib.sha256()
                try:
                    with open(abs_path, "rb") as bf:
                        while chunk := bf.read(1024 * 1024):
                            sha.update(chunk)
                    actual_digest = sha.hexdigest()
                    actual_size = os.path.getsize(abs_path)
                    if update_scope.matching_order_variant(expected, actual_digest, actual_size):
                        passed += 1
                        details.append({"file": rel_path, "name": item_name, "status": "ok", "message": "Файл в порядке"})
                    elif update_scope.is_mutable_order(rel_path) and actual_size > 0:
                        raw_ord = Path(abs_path).read_bytes()
                        st_ord = update_scope.detect_order_state(raw_ord)
                        if not st_ord["valid"]:
                            failed += 1
                            details.append({"file": rel_path, "name": item_name, "status": "corrupted", "message": st_ord["reason"] or "Повреждённый порядок модов"})
                        else:
                            custom += 1
                            details.append({"file": rel_path, "name": item_name, "status": "custom", "message": "Пользовательский порядок модов"})
                    elif (update_scope.personalized(rel_path) or update_scope.is_migrated_config(rel_path)) and rel_path.casefold().endswith(".ini") and actual_size:
                        raw_ini = Path(abs_path).read_bytes()
                        if (b"\0" in raw_ini or not re.search(rb"(?m)^\s*\[[^\]\r\n]+\]", raw_ini.removeprefix(b"\xef\xbb\xbf"))
                                or not re.search(rb"(?m)^\s*[A-Za-z0-9_]+\s*=", raw_ini)):
                            raise ValueError("Invalid INI structure")
                        custom += 1
                        details.append({"file": rel_path, "name": item_name, "status": "custom", "message": "Настройки отличаются от шаблона"})
                    else:
                        failed += 1
                        details.append({"file": rel_path, "name": item_name, "status": "corrupted", "message": "Файл изменён или повреждён"})
                except Exception as e:
                    failed += 1
                    details.append({"file": rel_path, "name": item_name, "status": "error", "message": str(e)})

            overall_status = "ok" if (failed == 0 and missing == 0 and custom == 0) else "warning" if failed == 0 else "error"
            return {
                "status": "success",
                "overall": overall_status,
                "total": total,
                "passed": passed,
                "custom": custom,
                "failed": failed,
                "missing": missing,
                "details": details
            }
        except Exception as e:
            return {"status": "error", "message": f"Ошибка проверки файлов: {str(e)}"}

    def check_smart_health(self) -> dict:
        """
        Умная диагностика готовности без душноты:
        1. Права доступа и системная изоляция (Program Files vs Games).
        2. Базовые архивы (master.dat, critter.dat) — наличие и DAT2 сигнатуры.
        3. Совместимость ядра (fallout2.exe US 1.02d + sfall ddraw.dll).
        4. Конфликты старых/чужих модов в DATA/scripts.
        5. Не блокирует игру по мелочам: второстепенные файлы не вызывают панику.
        """
        import struct
        checks = []
        is_blocked = False
        has_warnings = False

        target_dir = self._settings_dir

        # 1. Проверка прав записи и системной папки UAC
        norm_path = os.path.normpath(target_dir).lower()
        in_program_files = "program files" in norm_path or "program files (x86)" in norm_path
        write_ok = False
        with self.updater.gate:
            blocked_write = self._updated or self.updater.busy() or updater.is_game_running()
            if not blocked_write:
                try:
                    import tempfile
                    with tempfile.TemporaryFile(dir=target_dir) as test:
                        test.write(b"ok")
                    write_ok = True
                except OSError:
                    pass

        if blocked_write:
            has_warnings = True
            checks.append(dict(id="write_access", title="ПРОВЕРКА ЗАПИСИ", status="warning", badge="ПРОПУЩЕНО",
                               message="Игра запущена, идёт обновление или проверка процессов недоступна. Запись заблокирована."))
        elif not write_ok:
            is_blocked = True
            checks.append({
                "id": "write_access",
                "title": "ПРАВА ЗАПИСИ (UAC / WINDOWS)",
                "status": "critical",
                "badge": "БЛОКИРОВКА",
                "message": "Каталог игры защищен Windows от записи. Сохранения и настройки не смогут записаться на диск. Запустите лаунчер от имени администратора или перенесите папку игры."
            })
        elif in_program_files:
            has_warnings = True
            checks.append({
                "id": "write_access",
                "title": "СИСТЕМНЫЙ КАТАЛОГ (PROGRAM FILES)",
                "status": "warning",
                "badge": "ВНИМАНИЕ",
                "message": "Игра установлена в системную папку Program Files. Рекомендуется перенести игру в корень диска (например C:\\Games или D:\\Games), чтобы избежать скрытых сбоев UAC."
            })
        else:
            checks.append({
                "id": "write_access",
                "title": "ПРАВА ЗАПИСИ И UAC",
                "status": "ok",
                "badge": "ДОСТУПНО",
                "message": "Полный доступ на запись. Конфликтов UAC и системных ограничений нет."
            })

        # 2. Проверка базовых архивов (master.dat и critter.dat)
        dat_errors = []
        for dat_name in ["master.dat", "CRITTER.DAT"]:
            dp = os.path.join(target_dir, dat_name)
            if not os.path.exists(dp):
                dp_lower = os.path.join(target_dir, dat_name.lower())
                if os.path.exists(dp_lower):
                    dp = dp_lower
            if not os.path.exists(dp):
                dat_errors.append(f"Отсутствует {dat_name}")
            else:
                sz = os.path.getsize(dp)
                if sz < 10 * 1024 * 1024:
                    dat_errors.append(f"{dat_name} поврежден ({sz // 1024} КБ)")
                else:
                    try:
                        with open(dp, "rb") as df:
                            df.seek(-8, os.SEEK_END)
                            dir_sz, tot_sz = struct.unpack("<II", df.read(8))
                            if tot_sz != sz:
                                dat_errors.append(f"{dat_name} поврежден (сбой сигнатуры DAT2)")
                    except Exception:
                        pass

        if dat_errors:
            is_blocked = True
            checks.append({
                "id": "base_dats",
                "title": "ОРИГИНАЛЬНЫЕ АРХИВЫ (MASTER & CRITTER)",
                "status": "critical",
                "badge": "ОШИБКА",
                "message": "; ".join(dat_errors) + ". Без них движок Fallout 2 не сможет загрузить базовые спрайты и карты."
            })
        else:
            checks.append({
                "id": "base_dats",
                "title": "ОРИГИНАЛЬНЫЕ АРХИВЫ",
                "status": "ok",
                "badge": "НА МЕСТЕ",
                "message": "Размеры и подписи DAT2 базовых архивов проверены. Для полной сверки запустите проверку SHA-256."
            })

        # 3. Проверка исполняемого ядра (fallout2.exe + sfall ddraw.dll)
        exe_path = os.path.join(target_dir, "fallout2.exe")
        ddraw_path = os.path.join(target_dir, "ddraw.dll")

        if not os.path.exists(exe_path):
            is_blocked = True
            checks.append({
                "id": "engine_exe",
                "title": "ИСПОЛНЯЕМЫЙ ФАЙЛ FALLOUT2.EXE",
                "status": "critical",
                "badge": "ОТСУТСТВУЕТ",
                "message": "Основной файл fallout2.exe не найден в директории игры."
            })
        else:
            exe_size = os.path.getsize(exe_path)
            if exe_size == 1189888:
                exe_status = "ok"
                exe_msg = "Оригинальный файл игры US 1.02d (1 189 888 байт)."
            elif exe_size in [1185792, 1186304, 1187840]:
                has_warnings = True
                exe_status = "warning"
                exe_msg = f"Обнаружена устаревшая версия fallout2.exe ({exe_size} байт, вероятно v1.00 или v1.01). Рекомендуется обновить до US 1.02d для стабильной работы sFall."
            else:
                exe_status = "ok"
                exe_msg = f"Исполняемый файл найден ({exe_size // 1024} КБ)."

            if not os.path.exists(ddraw_path):
                has_warnings = True
                checks.append({
                    "id": "engine_exe",
                    "title": "ДВИЖОК SFALL (DDRAW.DLL)",
                    "status": "warning",
                    "badge": "ОТСУТСТВУЕТ",
                    "message": "Библиотека sFall (ddraw.dll) не найдена. Модификации скриптов и высокое разрешение не будут активны."
                })
            else:
                checks.append({
                    "id": "engine_exe",
                    "title": "ЯДРО ДВИЖКА И SFALL",
                    "status": exe_status,
                    "badge": "ГОТОВО" if exe_status == "ok" else "ВНИМАНИЕ",
                    "message": f"{exe_msg} sFall (ddraw.dll) активен."
                })

        try:
            checksums = {name.casefold(): row for name, row in self._component_checksums().items()}
        except (OSError, ValueError, TypeError, AttributeError) as exc:
            checksums = {}
            has_warnings = True
            checks.append(dict(id="checksums", title="SHA-256", status="warning", badge="!", message=str(exc)))
        for label, folder in self._installed_components():
            mods = Path(folder)/"mods"
            order = mods/"mods_order.txt"
            missing = [name for name in ("fallout2.exe", "master.dat", "critter.dat")
                       if not (Path(folder)/name).is_file()]
            if order.is_file():
                missing += [line.strip() for line in order.read_text("utf-8-sig").splitlines()
                           if line.strip().lower().endswith(".dat") and not line.strip().startswith(";")
                           and not (mods/line.strip()).exists()]
            else:
                missing.append(order.name)
            dll = Path(folder)/"ddraw.dll"
            expected = checksums.get(dll.relative_to(self.root_dir).as_posix().casefold(), {})
            if not dll.is_file() or updater.sha256_file(str(dll)) != str(expected.get("sha256", "")).lower():
                missing.append("ddraw.dll")
            if missing:
                has_warnings = True
            checks.append(dict(id=label, title=label+" / sFall 5.1.5.1", status="warning" if missing else "ok",
                               badge="!" if missing else "OK", message=", ".join(missing) or "mods_order.txt · DAT · ddraw.dll"))

        # 4. Проверка на посторонние скрипты / старые сборки (Megamod, чужие паки)
        scripts_dir = os.path.join(target_dir, "DATA", "scripts")
        known_canonical_scripts = {
            "aibkdor.int", "dcjoey.int", "dcsmitty.int", "gl_glasses.int", 
            "gl_molotov.int", "gl_pariah_fix.int", "gl_pbs_useobjon_sneak.int", 
            "kcdunton.int", "kctorr.int", "mccornel.int", "mcfarrel.int", 
            "mcmiria.int", "nctray.int", "nibasdor.int", "vccasidy.int", "vcdrtroy.int",
            "gl_temple_hints.int", "gl_ammomod.int", "gl_highlighting_build.int", "gl_laststand.int"
        }

        foreign_scripts = []
        if os.path.exists(scripts_dir):
            try:
                for f in os.listdir(scripts_dir):
                    if f.lower().endswith(".int") and f.lower() not in known_canonical_scripts:
                        foreign_scripts.append(f)
            except Exception:
                pass

        if foreign_scripts:
            has_warnings = True
            sample = ", ".join(foreign_scripts[:4])
            if len(foreign_scripts) > 4:
                sample += f" и ещё {len(foreign_scripts) - 4} шт."
            checks.append({
                "id": "foreign_mods",
                "title": "СТОРОННИЕ СКРИПТЫ В ПАПКЕ DATA",
                "status": "warning",
                "badge": f"НАЙДЕНО: {len(foreign_scripts)}",
                "message": f"Обнаружены посторонние скрипты от других модов ({sample}). Они могут вызывать вылеты и конфликты. Рекомендуется изолировать их в архив.",
                "foreign_count": len(foreign_scripts),
                "can_isolate": True
            })
        else:
            checks.append({
                "id": "foreign_mods",
                "title": "ЧИСТОТА ПАПКИ СКРИПТОВ",
                "status": "ok",
                "badge": "ЧИСТО",
                "message": "В DATA/scripts не обнаружены посторонние INT-файлы."
            })

        # 5. Второстепенные файлы (Никакой душноты! Не блокируют игру)
        checks.append({
            "id": "minor_files",
            "title": "ДОПОЛНИТЕЛЬНЫЕ МОДУЛИ",
            "status": "info",
            "badge": "ИНФО",
            "message": "Полная проверка файлов по SHA-256 доступна отдельно."
        })

        overall_status = "critical" if is_blocked else ("warning" if has_warnings else "ok")
        status_text = (
            "ЕСТЬ КРИТИЧЕСКИЕ ОШИБКИ" if is_blocked else
            "ТОЛЬКО ЧТЕНИЕ" if blocked_write else
            "СИСТЕМА ГОТОВА К ЗАПУСКУ" if overall_status == "ok" else
            "СБОРКА РАБОТАЕТ (ЕСТЬ ЗАМЕЧАНИЯ)"
        )

        return {
            "status": "success",
            "overall": overall_status,
            "can_launch": not is_blocked and not blocked_write,
            "write_blocked": blocked_write,
            "status_text": status_text,
            "checks": checks,
            "has_foreign_mods": len(foreign_scripts) > 0,
            "foreign_count": len(foreign_scripts)
        }

    def isolate_legacy_conflicts(self) -> dict:
        return self._when_idle(self._isolate_legacy_conflicts)

    def _isolate_legacy_conflicts(self):
        """Безопасная изоляция посторонних скриптов старых сборок в ZIP-бэкап."""
        try:
            target_dir = self._settings_dir
            scripts_dir = os.path.join(target_dir, "DATA", "scripts")
            if not os.path.exists(scripts_dir):
                return {"status": "success", "message": "Папка DATA/scripts чиста."}

            known_canonical_scripts = {
                "aibkdor.int", "dcjoey.int", "dcsmitty.int", "gl_glasses.int", 
                "gl_molotov.int", "gl_pariah_fix.int", "gl_pbs_useobjon_sneak.int", 
                "kcdunton.int", "kctorr.int", "mccornel.int", "mcfarrel.int", 
                "mcmiria.int", "nctray.int", "nibasdor.int", "vccasidy.int", "vcdrtroy.int",
                "gl_temple_hints.int", "gl_ammomod.int", "gl_highlighting_build.int", "gl_laststand.int"
            }

            foreign_files = []
            for f in os.listdir(scripts_dir):
                if f.lower().endswith(".int") and f.lower() not in known_canonical_scripts:
                    foreign_files.append(f)

            if not foreign_files:
                return {"status": "success", "message": "Посторонних файлов не обнаружено."}

            ts = datetime.now().strftime("%Y%m%d_%H%M%S")
            zip_name = f"legacy_mods_backup_{ts}.zip"
            os.makedirs(self.backups_dir, exist_ok=True)
            zip_path = os.path.join(self.backups_dir, zip_name)

            with zipfile.ZipFile(zip_path, 'w', compression=zipfile.ZIP_DEFLATED) as zipf:
                for f in foreign_files:
                    fp = os.path.join(scripts_dir, f)
                    zipf.write(fp, arcname=f)
            with zipfile.ZipFile(zip_path) as check:
                if check.testzip():
                    raise IOError(zip_name)
            for f in foreign_files:
                os.remove(os.path.join(scripts_dir, f))

            return {
                "status": "success",
                "message": f"Успешно изолировано {len(foreign_files)} скриптов в архив {zip_name}!",
                "isolatedCount": len(foreign_files),
                "zipName": zip_name
            }
        except Exception as e:
            return {"status": "error", "message": f"Сбой при изоляции: {str(e)}"}

    def open_saves_folder(self, profile="gameplay"):
        return self._when_idle(self._open_saves_folder, profile)

    def _open_saves_folder(self, profile):
        """Открытие папки сохранений выбранного профиля в проводнике Windows."""
        target_dir = self.gameplay_dir if profile == "gameplay" else self.hd_dir
        saves_dir = os.path.join(target_dir, "DATA", "SAVEGAME")
        if target_dir not in [folder for _, folder in self._installed_components()]:
            return {"status": "error", "message": "Профиль не установлен."}
        os.makedirs(saves_dir, exist_ok=True)
        os.startfile(saves_dir)

    def get_changelog_text(self) -> str:
        """Считывание полного текстового журнала изменений CHANGELOG_2026.txt."""
        candidates = [
            os.path.join(self.root_dir, "CHANGELOG_2026.txt"),
            os.path.join(self.gameplay_dir, "CHANGELOG_2026.txt"),
            os.path.join(os.path.dirname(self.root_dir), "CHANGELOG_2026.txt")
        ]
        for c in candidates:
            if os.path.exists(c):
                try:
                    with open(c, "r", encoding="utf-8", errors="ignore") as f:
                        return f.read()
                except Exception as e:
                    return f"Ошибка чтения журнала изменений: {str(e)}"
        return "Журнал изменений CHANGELOG_2026.txt не найден на диске."

    def open_changelog_file(self) -> dict:
        """Открытие файла CHANGELOG_2026.txt в текстовом редакторе Windows."""
        candidates = [
            os.path.join(self.root_dir, "CHANGELOG_2026.txt"),
            os.path.join(self.gameplay_dir, "CHANGELOG_2026.txt"),
            os.path.join(os.path.dirname(self.root_dir), "CHANGELOG_2026.txt")
        ]
        for c in candidates:
            if os.path.exists(c):
                try:
                    os.startfile(c)
                    return {"status": "success", "file": c}
                except Exception as e:
                    return {"status": "error", "message": f"Ошибка открытия файла: {str(e)}"}
        return {"status": "error", "message": "Файл CHANGELOG_2026.txt не найден на диске."}

    def open_external_url(self, url: str):
        """Открытие внешней ссылки в системном браузере по умолчанию."""
        webbrowser.open(url)

    def get_app_version(self) -> str:
        """Возвращает текущую установленную версию сборки."""
        return self.updater.get_local_version()

    def check_for_updates(self) -> dict:
        """Проверяет наличие обновлений на GitHub Releases."""
        return self.updater.check_for_updates()

    def start_game_update(self) -> dict:
        """Запускает скачивание (или докачку) и установку обновления."""
        if self._updated:
            return {"phase": "error", "error": "Дождитесь окончания обновления."}
        return self.updater.start_update()

    def pause_game_update(self) -> dict:
        """Ставит загрузку обновления на паузу с сохранением прогресса докачки."""
        return self.updater.pause_update()

    def get_update_status(self) -> dict:
        """Возвращает текущий прогресс загрузки и установки обновления."""
        return self.updater.get_status()


def show_webview_error():
    """Системное диалоговое окно при отсутствии Microsoft Edge WebView2."""
    msg = (
        "Для работы лаунчера Pip-Boy требуется компонент Microsoft Edge WebView2 Runtime.\n\n"
        "Нажмите 'ОК', чтобы открыть страницу официальной загрузки от Microsoft, "
        "или запустите игру напрямую через ярлыки в папках профилей."
    )
    title = "Fallout 2 Ultimate Wasteland // Требуется WebView2"
    MB_OKCANCEL = 0x01
    MB_ICONWARNING = 0x30
    IDOK = 1
    
    try:
        ret = ctypes.windll.user32.MessageBoxW(0, msg, title, MB_OKCANCEL | MB_ICONWARNING)
        if ret == IDOK:
            webbrowser.open("https://go.microsoft.com/fwlink/p/?LinkId=2124703")
    except Exception:
        webbrowser.open("https://go.microsoft.com/fwlink/p/?LinkId=2124703")


def main():
    current_dir = os.path.dirname(os.path.abspath(__file__))
    if getattr(sys, 'frozen', False):
        exe_dir = os.path.dirname(os.path.abspath(sys.executable))
    else:
        exe_dir = current_dir

    possible_roots = [
        exe_dir,
        os.path.abspath(os.path.join(exe_dir, "..")),
        os.path.abspath(os.path.join(exe_dir, "..", "Fallout2_Ultimate")),
        os.path.abspath(os.path.join(exe_dir, "..", "..", "Fallout2_Ultimate")),
    ]
    root_dir = exe_dir
    for r in possible_roots:
        if any(os.path.isdir(os.path.join(r, name)) for name in ("Fallout2_Gameplay", "Fallout2_HD")) or os.path.isfile(os.path.join(r, "master.dat")):
            root_dir = r
            break

    stage = Path(root_dir)/"_update_staging"
    if "--updated" not in sys.argv and (stage/"transaction.json").exists():
        if updater.is_game_running():
            ctypes.windll.user32.MessageBoxW(0, "Закройте игру перед восстановлением обновления.", "Обновление", 48)
            return
        updater.recover(Path(root_dir))
        return
    if "--rolled-back" in sys.argv:
        ctypes.windll.user32.MessageBoxW(0, "Предыдущая версия восстановлена. Журнал: "+str(stage/"update_error.log"), "Ошибка обновления", 16)
    try:
        bridge = LauncherBridge(root_dir)
    except Exception as exc:
        if "--updated" in sys.argv:
            raise
        ctypes.windll.user32.MessageBoxW(0, f"Ошибка чтения настроек / Configuration error:\n{exc}",
                                        "Fallout 2 Ultimate", 0x10)
        return
    external_ui = os.path.abspath(os.path.join(root_dir, "launcher_nextgen", "ui"))
    local_ui = os.path.join(current_dir, "ui")
    bundle_dir = getattr(sys, "_MEIPASS", None)

    if bundle_dir:
        ui_dir = os.path.join(bundle_dir, "ui")
    elif os.path.exists(os.path.join(external_ui, "index.html")):
        ui_dir = external_ui
    elif os.path.exists(os.path.join(local_ui, "index.html")):
        ui_dir = local_ui
    else:
        ui_dir = external_ui

    index_path = os.path.join(ui_dir, "index.html")

    try:
        window = webview.create_window(
            title="Fallout 2 Ultimate Wasteland Edition 2026 // Pip-Boy 2000 Plus",
            url=index_path,
            js_api=bridge,
            width=1280,
            height=820,
            min_size=(1024, 720),
            background_color="#050806",
            text_select=False
        )
        if window is None:
            raise RuntimeError("WebView2: окно не создано.")
        bridge.set_window(window)
        def can_close():
            return bridge.updater.get_status()["phase"] not in ("installing","restarting")
        window.events.closing += can_close

        import threading, time
        def apply_window_icon():
            candidate_paths = [
                os.path.join(ui_dir, "assets", "vault13_icon.ico"),
                os.path.join(bundle_dir, "ui", "assets", "vault13_icon.ico") if bundle_dir else "",
                os.path.join(ui_dir, "assets", "app_icon.ico"),
            ]
            ico_path = None
            for p in candidate_paths:
                if p and os.path.exists(p):
                    ico_path = p
                    break
            if not ico_path:
                return
            IMAGE_ICON = 1
            LR_LOADFROMFILE = 0x00000010
            WM_SETICON = 0x0080
            GCLP_HICON = -14
            GCLP_HICONSM = -34

            found_hwnds = []
            def enum_cb(h, _):
                length = ctypes.windll.user32.GetWindowTextLengthW(h)
                if length > 0:
                    buf = ctypes.create_unicode_buffer(length + 1)
                    ctypes.windll.user32.GetWindowTextW(h, buf, length + 1)
                    if "Fallout 2 Ultimate" in buf.value:
                        found_hwnds.append(h)
                return True

            EnumWindowsProc = ctypes.WINFUNCTYPE(ctypes.c_bool, ctypes.c_void_p, ctypes.c_void_p)
            proc = EnumWindowsProc(enum_cb)

            for _ in range(25):
                time.sleep(0.2)
                try:
                    found_hwnds.clear()
                    hwnd_direct = ctypes.windll.user32.FindWindowW(None, "Fallout 2 Ultimate Wasteland Edition 2026 // Pip-Boy 2000 Plus")
                    if hwnd_direct:
                        found_hwnds.append(hwnd_direct)
                    ctypes.windll.user32.EnumWindows(proc, 0)
                    if found_hwnds:
                        h_icon_big = ctypes.windll.user32.LoadImageW(0, ico_path, IMAGE_ICON, 48, 48, LR_LOADFROMFILE)
                        h_icon_small = ctypes.windll.user32.LoadImageW(0, ico_path, IMAGE_ICON, 16, 16, LR_LOADFROMFILE)
                        for h in set(found_hwnds):
                            if h_icon_big:
                                ctypes.windll.user32.SendMessageW(h, WM_SETICON, 1, h_icon_big)
                                try:
                                    ctypes.windll.user32.SetClassLongPtrW(h, GCLP_HICON, h_icon_big)
                                except Exception:
                                    pass
                            if h_icon_small:
                                ctypes.windll.user32.SendMessageW(h, WM_SETICON, 0, h_icon_small)
                                try:
                                    ctypes.windll.user32.SetClassLongPtrW(h, GCLP_HICONSM, h_icon_small)
                                except Exception:
                                    pass
                        break
                except Exception:
                    pass

        threading.Thread(target=apply_window_icon, daemon=True).start()

        webview.start(gui="edgechromium", debug=False)
    except Exception as e:
        import traceback
        tb_text = traceback.format_exc()
        print("WebView2 initialization error:", e)
        print(tb_text)
        log_dir = os.environ.get("LOCALAPPDATA") or os.environ.get("TEMP") or root_dir
        log_path = os.path.join(log_dir, "f2_launcher_error.log")
        try:
            with open(log_path, "w", encoding="utf-8") as lf:
                lf.write(tb_text)
        except Exception:
            pass

        has_webview2 = False
        try:
            import winreg
            subkeys = [
                (winreg.HKEY_LOCAL_MACHINE, r"SOFTWARE\WOW6432Node\Microsoft\EdgeUpdate\Clients\{F3017226-FE2A-4295-8BDF-00C3A9A7E4C5}"),
                (winreg.HKEY_LOCAL_MACHINE, r"SOFTWARE\Microsoft\EdgeUpdate\Clients\{F3017226-FE2A-4295-8BDF-00C3A9A7E4C5}"),
                (winreg.HKEY_CURRENT_USER, r"Software\Microsoft\EdgeUpdate\Clients\{F3017226-FE2A-4295-8BDF-00C3A9A7E4C5}"),
            ]
            for hive, sk in subkeys:
                try:
                    with winreg.OpenKey(hive, sk) as k:
                        pv, _ = winreg.QueryValueEx(k, "pv")
                        if pv and str(pv) != "0.0.0.0":
                            has_webview2 = True
                            break
                except OSError:
                    pass
        except Exception:
            pass

        if not has_webview2:
            show_webview_error()
        else:
            err_msg = (
                "Не удалось инициализировать окно лаунчера Pip-Boy "
                "(WebView2 Runtime установлен в системе).\n\n"
                f"Ошибка: {e}\n\n"
                f"Подробности сохранены в:\n{log_path}"
            )
            ctypes.windll.user32.MessageBoxW(
                0,
                err_msg,
                "Fallout 2 Ultimate Wasteland // Ошибка запуска лаунчера",
                0x10,
            )

if __name__ == "__main__":
    if "--finish-update" in sys.argv:
        updater.finish()
    else:
        try:
            main()
        except Exception:
            import traceback
            (Path(os.environ["LOCALAPPDATA"])/"f2_launcher_error.log").write_text(traceback.format_exc(), encoding="utf-8")
            raise
