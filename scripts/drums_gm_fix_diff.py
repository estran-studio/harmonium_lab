"""021/R1 : écarts de batterie avant / après le correctif GM 35 / 41 de `styles.measure.drum_role`.

Usage : python scripts/drums_gm_fix_diff.py <references/styles avant> <references/styles après> -o <fichier.md> [--json <fichier.json>]

Lit les JSON `<style>.json`, `afrocuban_*.json` et `country_*.json` des deux dossiers (statistiques seules) et écrit,
par style × source : coups de grosse caisse par mesure, part de mesures sans grosse caisse (motif de grosse caisse
vide, lu dans `kick_patterns`, donc minimum si le motif vide n'est pas listé), motif de grosse caisse et de caisse claire
dominants, toms par mesure, vélocité moyenne de la grosse caisse et des toms. Les cibles qui changent nettement
(écart relatif > 0,1 sur les coups par mesure, ou part sans grosse caisse qui bouge de plus de 0,1, ou motif dominant
différent) sont marquées.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any


def empty_kick_share(drums: dict[str, Any]) -> float | None:
    pats = drums.get("kick_patterns")
    if pats is None:
        return None
    return round(sum(p["share"] for p in pats if "x" not in p["pattern"]), 3)


def dominant(patterns: list[dict[str, Any]] | None) -> str:
    if not patterns:
        return "—"
    top = patterns[0]
    grid = top["grid"].replace(" (", " ").replace(" pas)", "p")
    return f"`{top['pattern']}` {grid}, {str(top['share']).replace('.', ',')}"


def row_of(drums: dict[str, Any]) -> dict[str, Any]:
    hits = drums.get("hits_per_bar_by_role", {})
    vel = drums.get("velocity_by_role", {})
    return {
        "pieces": drums.get("pieces"),
        "bars": drums.get("bars_non_empty"),
        "kick": hits.get("kick", 0.0),
        "tom": hits.get("tom", 0.0),
        "no_kick": empty_kick_share(drums),
        "kick_pat": dominant(drums.get("kick_patterns")),
        "kick_pat_raw": (drums.get("kick_patterns") or [{}])[0].get("pattern"),
        "snare_pat": dominant(drums.get("snare_patterns")),
        "snare_pat_raw": (drums.get("snare_patterns") or [{}])[0].get("pattern"),
        "kick_vel": (vel.get("kick") or {}).get("mean"),
        "tom_vel": (vel.get("tom") or {}).get("mean"),
        "snare": hits.get("snare", 0.0),
    }


def names(root: Path) -> list[str]:
    out = []
    for p in sorted(root.glob("*.json")):
        stem = p.stem
        if stem in ("country-motifs", "country-sous-groupes") or "classification" in stem or "selection" in stem:
            continue
        out.append(stem)
    return out


def fmt(v: Any) -> str:
    if v is None:
        return "—"
    if isinstance(v, float):
        return f"{v:.2f}".replace(".", ",")
    return str(v)


def pair(a: Any, b: Any) -> str:
    if a == b:
        return fmt(a)
    return f"{fmt(a)} → **{fmt(b)}**"


def changed(a: dict[str, Any], b: dict[str, Any]) -> list[str]:
    why = []
    if a["pieces"] != b["pieces"]:
        why.append("pièces")
    ka, kb = a["kick"] or 0.0, b["kick"] or 0.0
    if abs(kb - ka) > 0.1 * max(ka, kb, 0.5):
        why.append("coups de grosse caisse")
    if a["no_kick"] is not None and b["no_kick"] is not None and abs(a["no_kick"] - b["no_kick"]) > 0.1:
        why.append("mesures sans grosse caisse")
    if a["kick_pat_raw"] != b["kick_pat_raw"]:
        why.append("motif de grosse caisse dominant")
    if a["snare_pat_raw"] != b["snare_pat_raw"]:
        why.append("motif de caisse claire dominant")
    ta, tb = a["tom"] or 0.0, b["tom"] or 0.0
    if abs(tb - ta) > 0.1 * max(ta, tb, 0.2):
        why.append("toms")
    return why


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("before", type=Path)
    ap.add_argument("after", type=Path)
    ap.add_argument("-o", "--out", type=Path, required=True)
    ap.add_argument("--json", type=Path)
    args = ap.parse_args()
    rows: list[dict[str, Any]] = []
    for name in sorted(set(names(args.before)) | set(names(args.after))):
        pb, pa = args.before / f"{name}.json", args.after / f"{name}.json"
        if not (pb.exists() and pa.exists()):
            continue
        db, da = json.loads(pb.read_text()), json.loads(pa.read_text())
        sb, sa = db.get("sources", {}), da.get("sources", {})
        for src in sorted(set(sb) | set(sa)):
            xb, xa = sb.get(src, {}).get("drums"), sa.get(src, {}).get("drums")
            if not xb or not xa:
                if xb or xa:
                    rows.append({"style": name, "source": src, "before": row_of(xb) if xb else None,
                                 "after": row_of(xa) if xa else None, "why": ["source de batterie apparue ou disparue"]})
                continue
            b, a = row_of(xb), row_of(xa)
            rows.append({"style": name, "source": src, "before": b, "after": a, "why": changed(b, a)})
    if args.json:
        args.json.write_text(json.dumps(rows, ensure_ascii=False, indent=1) + "\n")
    lines = [
        "| style | source | pièces | grosse caisse / mesure | mesures sans grosse caisse | motif de grosse caisse dominant | motif de caisse claire dominant | toms / mesure | vél. grosse caisse | vél. toms | change nettement |",
        "|---|---|---|---|---|---|---|---|---|---|---|",
    ]
    for r in rows:
        b, a = r["before"], r["after"]
        if b is None or a is None:
            lines.append(f"| `{r['style']}` | {r['source']} | | | | | | | | | {', '.join(r['why'])} |")
            continue
        if (b["kick"], b["tom"], b["no_kick"], b["kick_pat"], b["snare_pat"], b["kick_vel"], b["tom_vel"], b["pieces"]) == (
            a["kick"], a["tom"], a["no_kick"], a["kick_pat"], a["snare_pat"], a["kick_vel"], a["tom_vel"], a["pieces"]
        ):
            continue
        kp = b["kick_pat"] if b["kick_pat"] == a["kick_pat"] else f"{b['kick_pat']} → **{a['kick_pat']}**"
        sp = b["snare_pat"] if b["snare_pat"] == a["snare_pat"] else f"{b['snare_pat']} → **{a['snare_pat']}**"
        lines.append(
            f"| `{r['style']}` | {r['source']} | {pair(b['pieces'], a['pieces'])} | {pair(b['kick'], a['kick'])} | "
            f"{pair(b['no_kick'], a['no_kick'])} | {kp} | {sp} | {pair(b['tom'], a['tom'])} | "
            f"{pair(b['kick_vel'], a['kick_vel'])} | {pair(b['tom_vel'], a['tom_vel'])} | {', '.join(r['why']) or '—'} |"
        )
    args.out.write_text("\n".join(lines) + "\n")
    print(f"{len(rows)} paires style × source, {len(lines) - 2} lignes modifiées → {args.out}")


if __name__ == "__main__":
    main()
