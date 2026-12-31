#!/usr/bin/env python3
"""Portable repository and live Fallout2_Gameplay path resolution for UWE tools/tests."""

from __future__ import annotations

import os
from pathlib import Path
from typing import Optional

REPO_ROOT = Path(__file__).resolve().parents[1]


def resolve_game_root(explicit: Optional[str | Path] = None) -> Path:
    """Resolve Fallout2_Ultimate root directory across Home PC (E:) and Work PC (C:)."""
    candidates = []
    if explicit:
        p = Path(explicit)
        if p.name.lower() == "fallout2_gameplay":
            return p.parent
        return p
    env_gp = os.environ.get("UWE_GAMEPLAY_DIR")
    if env_gp:
        p = Path(env_gp)
        return p.parent if p.name.lower() == "fallout2_gameplay" else p
    env_root = os.environ.get("UWE_GAME_ROOT")
    if env_root:
        return Path(env_root)

    candidates.extend([
        REPO_ROOT.parent / "Fallout2_Ultimate",
        Path(r"E:\Games\Fallout2_Ultimate"),
        Path(r"C:\AG Projekt\Fallout2_Ultimate"),
    ])
    for cand in candidates:
        if (cand / "Fallout2_Gameplay").is_dir():
            return cand
    return candidates[0]


def resolve_gameplay_dir(explicit: Optional[str | Path] = None) -> Path:
    """Resolve Fallout2_Gameplay directory from CLI/env or known PC locations."""
    if explicit:
        p = Path(explicit)
        if (p / "Fallout2_Gameplay").is_dir():
            return p / "Fallout2_Gameplay"
        return p
    env_gp = os.environ.get("UWE_GAMEPLAY_DIR")
    if env_gp:
        return Path(env_gp)
    return resolve_game_root() / "Fallout2_Gameplay"
