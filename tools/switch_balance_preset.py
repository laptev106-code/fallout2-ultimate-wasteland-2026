import os
import sys
import shutil
import subprocess

PROJECT_DIR = r"E:\FALLOUT Ult pjt"
LIVE_GAMEPLAY_DIR = r"E:\Fallout2_Ultimate\Fallout2_Gameplay"
PRESETS_DIR = os.path.join(PROJECT_DIR, "balance_presets")

BASELINE_DIR = os.path.join(PRESETS_DIR, "baseline_verified")
REWORK_DIR = os.path.join(PRESETS_DIR, "rework_2026")

def ensure_presets_exist():
    os.makedirs(BASELINE_DIR, exist_ok=True)
    os.makedirs(REWORK_DIR, exist_ok=True)

def copy_preset_to_gameplay(source_preset_dir, preset_name):
    if not os.path.exists(source_preset_dir) or not os.listdir(source_preset_dir):
        print(f"[ERROR] Пресет '{preset_name}' пуст или отсутствует: {source_preset_dir}")
        return False

    print(f"[*] Применяем пресет баланса: '{preset_name}' -> {LIVE_GAMEPLAY_DIR}")
    # If switching to baseline, remove extra ecco_config INIs that didn't exist in baseline
    if preset_name == "baseline_verified":
        for extra_ini in ("combat.ini", "barter.ini", "loot.ini"):
            ep = os.path.join(LIVE_GAMEPLAY_DIR, "ecco_config", extra_ini)
            if os.path.isfile(ep):
                os.remove(ep)
                print(f"    [-] Удален {os.path.join('ecco_config', extra_ini)}")

    for root, dirs, files in os.walk(source_preset_dir):
        rel_path = os.path.relpath(root, source_preset_dir)
        target_dir = os.path.join(LIVE_GAMEPLAY_DIR, rel_path) if rel_path != "." else LIVE_GAMEPLAY_DIR
        os.makedirs(target_dir, exist_ok=True)
        for f in files:
            src_file = os.path.join(root, f)
            dst_file = os.path.join(target_dir, f)
            shutil.copy2(src_file, dst_file)
            print(f"    [+] {os.path.join(rel_path, f)}")

    # Record active preset tag
    tag_file = os.path.join(LIVE_GAMEPLAY_DIR, "current_balance_preset.txt")
    with open(tag_file, "w", encoding="utf-8") as f:
        f.write(preset_name)

    print(f"[SUCCESS] Пресет '{preset_name}' успешно установлен в Fallout2_Gameplay!")
    return True

def save_current_to_rework():
    """Сохраняет текущее состояние Gameplay как пресет rework_2026."""
    os.makedirs(REWORK_DIR, exist_ok=True)
    items_to_save = [
        ('sfall', 'sfall'),
        ('ecco_config', 'ecco_config'),
        ('ddraw.ini', 'ddraw.ini'),
        ('mods/AmmoGlovz.ini', 'mods/AmmoGlovz.ini'),
        ('mods/AmmoYAAM.ini', 'mods/AmmoYAAM.ini'),
        ('mods/fo2tweaks.ini', 'mods/fo2tweaks.ini'),
        ('mods/gl_laststand.ini', 'mods/gl_laststand.ini'),
        ('mods/dynamic_theft.ini', 'mods/dynamic_theft.ini'),
        ('mods/party_orders.ini', 'mods/party_orders.ini'),
        ('mods/rpg_balance_2026.ini', 'mods/rpg_balance_2026.ini'),
        ('mods/ecco_top_compat.dat', 'mods/ecco_top_compat.dat'),
    ]
    for src_rel, dst_rel in items_to_save:
        s = os.path.join(LIVE_GAMEPLAY_DIR, src_rel)
        d = os.path.join(REWORK_DIR, dst_rel)
        if os.path.isdir(s):
            if os.path.exists(d):
                shutil.rmtree(d)
            shutil.copytree(s, d)
        elif os.path.isfile(s):
            os.makedirs(os.path.dirname(d), exist_ok=True)
            shutil.copy2(s, d)
    print(f"[SAVED] Текущее состояние сохранено в пресет 'rework_2026'.")

def get_current_preset():
    tag_file = os.path.join(LIVE_GAMEPLAY_DIR, "current_balance_preset.txt")
    if os.path.exists(tag_file):
        with open(tag_file, "r", encoding="utf-8") as f:
            return f.read().strip()
    return "baseline_verified (по умолчанию)"

def main():
    if len(sys.argv) < 2:
        print(f"Текущий активный баланс: {get_current_preset()}")
        print("Использование: py switch_balance_preset.py [baseline | rework | save_rework | status]")
        sys.exit(0)

    cmd = sys.argv[1].lower()
    ensure_presets_exist()

    if cmd == "baseline":
        copy_preset_to_gameplay(BASELINE_DIR, "baseline_verified")
    elif cmd == "rework":
        copy_preset_to_gameplay(REWORK_DIR, "rework_2026")
    elif cmd == "save_rework":
        save_current_to_rework()
    elif cmd == "status":
        print(f"Текущий активный баланс: {get_current_preset()}")
    else:
        print(f"Неизвестная команда: {cmd}")
        sys.exit(1)

    # Запуск верификации активного профиля
    if cmd == "baseline" or (cmd == "status" and "baseline" in get_current_preset()):
        audit_script = os.path.join(PROJECT_DIR, "tools", "engine_full_audit.py")
        if os.path.exists(audit_script):
            print("\n[*] Запуск аудита движка для базового пресета...")
            res = subprocess.run([sys.executable, audit_script, "--profile", LIVE_GAMEPLAY_DIR], capture_output=True, text=True, encoding="utf-8", errors="replace")
            print(res.stdout[-1500:] if len(res.stdout) > 1500 else res.stdout)
            if res.returncode != 0:
                print(res.stderr)
    else:
        audit_script = os.path.join(PROJECT_DIR, "tools", "deep_balance_audit.py")
        if os.path.exists(audit_script):
            print("\n[*] Запуск контрольного аудита баланса...")
            res = subprocess.run([sys.executable, audit_script], capture_output=True, text=True, encoding="utf-8", errors="replace")
            print(res.stdout)

if __name__ == "__main__":
    main()
