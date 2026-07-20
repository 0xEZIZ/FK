"""
Ýönekeý .env ýükleýji (goşmaça kitaphana gerek däl).
Import edilende repo kökündäki .env faýlyny os.environ-a ýükleýär
(bu faýl tools/ içinde — .env bir ýokarda, repo kökünde).
Eýýäm bar bolan gurşaw üýtgeýjilerini üýtgetmeýär (setdefault).
"""
import os
from pathlib import Path


def load_env(path=None):
    p = Path(path) if path else Path(__file__).resolve().parent.parent / ".env"
    if not p.exists():
        return
    for line in p.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, _, value = line.partition("=")
        os.environ.setdefault(key.strip(), value.strip())


load_env()
