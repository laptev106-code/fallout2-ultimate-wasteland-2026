#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Quest & Systems Design Auditor for Fallout 2 (Ultimate Wasteland Edition 2026).
Scans SSL scripts for game design anti-patterns:
- Forced combat traps without peaceful alternatives.
- Single-option dialog bottlenecks (zero player agency).
- Commented-out designer intents (unrealized original skill checks).
- Underdog skill underutilization (Outdoorsman, Traps, Doctor, Science, Repair).
- Overly restrictive stat gates (e.g. INT >= 6 for basic actions).
"""

import sys
import os
import re
import json

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
if hasattr(sys.stderr, "reconfigure"):
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")


def audit_ssl_script(file_path):
    with open(file_path, "r", encoding="latin1", errors="replace") as f:
        content = f.read()

    report = {
        "file": os.path.basename(file_path),
        "path": file_path,
        "nodes_analyzed": 0,
        "issues": [],
        "commented_designer_intents": [],
        "skills_checked": [],
        "stats_checked": [],
        "verdict": "CLEAN",
    }

    for m in re.finditer(r"//\s*(if\s*\(.*?(has_skill|STAT_|SKILL_|do_check).*?\))", content, re.IGNORECASE):
        report["commented_designer_intents"].append(m.group(1).strip())

    skills_found = set(re.findall(r"SKILL_([A-Z_]+)", content))
    stats_found = set(re.findall(r"STAT_([a-z_]+)", content))
    report["skills_checked"] = sorted(list(skills_found))
    report["stats_checked"] = sorted(list(stats_found))

    nodes = re.findall(r"procedure\s+(Node\w+)\s+begin(.*?)end", content, re.DOTALL)
    report["nodes_analyzed"] = len(nodes)

    for node_name, node_body in nodes:
        options = re.findall(r"(NLowOption|NOption|BOption|GOption|GLowOption|BLowOption)\s*\((.*?)\);", node_body)

        if len(options) == 1 and "Node999" not in options[0][1] and "floater" not in node_body:
            target_proc = options[0][1].split(",")
            if len(target_proc) >= 2:
                report["issues"].append({
                    "node": node_name,
                    "type": "SINGLE_OPTION_BOTTLENECK",
                    "detail": f"Only 1 response option leading to {target_proc[1].strip()}. Zero player agency.",
                })

        if "Node998" in node_body or "call Node998" in node_body:
            has_peaceful = any("Node999" in opt[1] or "Node0" in opt[1] for opt in options)
            if not has_peaceful and len(options) <= 1:
                report["issues"].append({
                    "node": node_name,
                    "type": "FORCED_COMBAT_TRAP",
                    "detail": "Forced combat (Node998) without retreat or alternative resolution.",
                })

        for _opt_type, opt_args in options:
            args = [a.strip() for a in opt_args.split(",")]
            if len(args) >= 3:
                try:
                    int_req = int(args[2])
                    if int_req >= 6:
                        report["issues"].append({
                            "node": node_name,
                            "type": "HIGH_INT_GATE",
                            "detail": f"Option {args[0]} requires INT >= {int_req}. Review if action is basic common sense.",
                        })
                except ValueError:
                    pass

    underdog_skills = {"OUTDOORSMAN", "DOCTOR", "FIRST_AID", "TRAPS", "SCIENCE", "REPAIR", "GAMBLING", "BARTER"}
    used_underdogs = underdog_skills.intersection(skills_found)
    report["underdog_skills_used"] = sorted(list(used_underdogs))
    report["underdog_skills_missing"] = sorted(list(underdog_skills - used_underdogs))

    if report["issues"]:
        report["verdict"] = "NEEDS_DESIGN_ATTENTION"

    return report


def main():
    if len(sys.argv) < 2:
        print("Usage: py quest_designer_audit.py <path_to_ssl_or_dir>")
        sys.exit(1)

    target = sys.argv[1]
    results = []

    if os.path.isfile(target):
        results.append(audit_ssl_script(target))
    elif os.path.isdir(target):
        for root, _, files in os.walk(target):
            for f in files:
                if f.endswith(".ssl"):
                    results.append(audit_ssl_script(os.path.join(root, f)))

    print(json.dumps(results, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
