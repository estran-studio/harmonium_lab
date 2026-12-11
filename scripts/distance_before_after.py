"""021/R1 : distances de couche avant / après la même correction de mesure, même moteur, mêmes graines.

Usage : python scripts/distance_before_after.py <dossier distance avant> <dossier distance après> [-o fichier.md]
Lit `<profil>.json` et `<profil>__<variante>.json` (grille par défaut et grille utilisateur) ; compare la distance de chaque couche
(moyenne des sources) et celle de la batterie par source.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path


def f(x: float | None) -> str:
    return "—" if x is None else f"{x:.2f}".replace(".", ",")


def pair(a: float | None, b: float | None) -> str:
    if a is None or b is None:
        return f(b if a is None else a)
    return f(a) if abs(a - b) < 0.005 else f"{f(a)} → **{f(b)}**"


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("before", type=Path)
    ap.add_argument("after", type=Path)
    ap.add_argument("-o", "--out", type=Path)
    args = ap.parse_args()
    lines = [
        "| profil (variante) | style de référence | basse | comping | batterie | mise en place | moyenne (défaut) | grille utilisateur | batterie par source (défaut) |",
        "|---|---|---|---|---|---|---|---|---|",
    ]
    for pa in sorted(args.after.glob("*.json")):
        if pa.name == "sous_styles.json":
            continue
        pb = args.before / pa.name
        if not pb.exists():
            continue
        a, b = json.loads(pa.read_text()), json.loads(pb.read_text())
        name = pa.stem.replace("__", " [") + ("]" if "__" in pa.stem else "")
        ga, gb = a["grids"]["default"], b["grids"]["default"]
        la, lb = ga["layers"], gb["layers"]
        def layer(k: str) -> str:
            return pair(lb.get(k, {}).get("distance"), la.get(k, {}).get("distance"))
        ua, ub = a["grids"].get("user"), b["grids"].get("user")
        src = []
        da = la.get("drums", {}).get("per_source", {})
        db = lb.get("drums", {}).get("per_source", {})
        for s in sorted(set(da) | set(db)):
            src.append(f"{s} {pair((db.get(s) or {}).get('distance'), (da.get(s) or {}).get('distance'))}")
        lines.append(
            f"| `{name}` | `{a['style']}` | {layer('bass')} | {layer('comp')} | {layer('drums')} | {layer('timing')} | "
            f"{pair(gb['distance'], ga['distance'])} | {pair(ub['distance'] if ub else None, ua['distance'] if ua else None)} | {', '.join(src)} |"
        )
    text = "\n".join(lines) + "\n"
    if args.out:
        args.out.write_text(text)
    print(text)


if __name__ == "__main__":
    main()
