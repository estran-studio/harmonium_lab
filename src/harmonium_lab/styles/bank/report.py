"""Tableaux avant/après de la banque (021/L2) : `references/styles/bank/tables.md` (généré, déterministe).

« Avant » : `before-s1.json` (S1, phase 020). « Après » : `references/styles/<style>.json` régénérés.
Effectifs = pièces ; mesures = mesures non vides ; chaque source reste séparée (aucune moyenne fusionnée).
"""

from __future__ import annotations

import json
from pathlib import Path

from ...backing.corpus_cache import ROOT
from ..build import ALL_STYLES, STYLE_PROFILE

ROLES = (("bass", "B"), ("comp", "C"), ("drums", "D"))
STYLES_DIR = ROOT / "references" / "styles"
TIER_TITLE = {
    "E1": "Les 13 styles d'E1",
    "hors_liste": "Styles hors liste",
    "candidat": "Candidats de nouveaux styles",
}


def _roles(src: dict) -> dict[str, tuple[int, int, str]]:
    out = {}
    for role, _ in ROLES:
        if role in src:
            r = src[role]
            out[role] = (r["pieces"], r.get("bars_non_empty") or 0, r["reliability"])
    return out


def _cell(before: dict | None, after: dict | None, role: str) -> str:
    b = (before or {}).get(role)
    a = (after or {}).get(role)
    if not b and not a:
        return ""
    def f(x):
        return f"{x[0]} ({x[2][0]})" if x else "0"
    return f"{f(b)} → {f(a)}" if b != a else f(a)


def rules_table() -> list[str]:
    rules = json.loads(Path(__file__).with_name("rules.json").read_text())
    lines = [
        "| Style | Palier | Mètre | Feel | Tempo (BPM) | Groupes d'étiquettes utilisés |",
        "|---|---|---|---|---|---|",
    ]
    groups = list(rules["groups"])
    for name, spec in rules["styles"].items():
        feel = "/".join(spec["feel"]) + (" (dur)" if spec.get("feel_hard") else "")
        used = ", ".join(g for g in groups if spec.get(g))
        lines.append(
            f"| `{name}` | {spec['tier']} | {', '.join(spec['meter'])} | {feel} | {spec['tempo'][0]}–{spec['tempo'][1]} | {used} |"
        )
    return lines


def classification_tables() -> list[str]:
    path = STYLES_DIR / "bank" / "summary.json"
    if not path.exists():
        return []
    summary = json.loads(path.read_text())["sources"]
    reasons = sorted({r for v in summary.values() for r in v["reasons"]})
    lines = [
        "| Source | Parcourus | Sans signal d'étiquette | Analysés | " + " | ".join(reasons) + " |",
        "|---|---|---|---|" + "---|" * len(reasons),
    ]
    for src, v in summary.items():
        sc = v["scan"]
        lines.append(
            f"| {src} | {sc.get('scanned', sc.get('files', ''))} | {sc.get('no_label_signal', '')} | {sc.get('analysed', '')} | "
            + " | ".join(str(v["reasons"].get(r, "")) for r in reasons)
            + " |"
        )
    lines += ["", "Pièces acceptées par style et par source :", ""]
    styles = sorted({st for v in summary.values() for st in v["accepted_by_style"]})
    lines += [
        "| Style | " + " | ".join(summary) + " |",
        "|---|" + "---|" * len(summary),
    ]
    for st in styles:
        lines.append(
            f"| `{st}` | " + " | ".join(str(v["accepted_by_style"].get(st, "")) for v in summary.values()) + " |"
        )
    agree = summary.get("lmd", {}).get("agreement_taxonomy_vs_tags")
    if agree:
        cols = sorted({c for row in agree.values() for c in row})
        lines += [
            "",
            "Accord entre familles d'étiquettes indépendantes sur les pièces LMD acceptées "
            "(lignes : style que donneraient tagtraum + AllMusic seuls ; colonnes : style que donneraient Last.fm + titre + texte MIDI seuls ; `none` = la famille ne décide pas) :",
            "",
            "| taxonomie ↓ / tags → | " + " | ".join(cols) + " | total |",
            "|---|" + "---|" * (len(cols) + 1),
        ]
        for a, row in sorted(agree.items()):
            lines.append(f"| `{a}` | " + " | ".join(str(row.get(c, "")) for c in cols) + f" | {sum(row.values())} |")
    return lines


def render() -> str:
    before = json.loads((STYLES_DIR / "bank" / "before-s1.json").read_text())["styles"]
    lines = [
        "<!-- Généré par `python -m harmonium_lab.styles.bank.report` ; ne pas éditer à la main. -->",
        "",
        "Cellule = pièces (fiabilité : a = assez, j = juste, p = peu) ; `avant → après` quand l'effectif change.",
        "",
    ]
    tot_rows = []
    per_style_sections = []
    for style in ALL_STYLES:
        path = STYLES_DIR / f"{style}.json"
        if not path.exists():
            continue
        after = json.loads(path.read_text())
        tier = after.get("tier", "E1")
        b_src = before.get(style, {})
        names = sorted(set(b_src) | set(after["sources"]))
        rows = []
        totals = {r: [[0, 0], [0, 0]] for r, _ in ROLES}  # [avant, après] × [pièces, mesures]
        for name in names:
            b = _roles(b_src.get(name, {})) if name in b_src else None
            a = _roles(after["sources"][name]) if name in after["sources"] else None
            if b is None:
                b = {}
            # b_src[name] a la forme {role: {pieces, bars, reliability}}
            if name in b_src:
                b = {
                    r: (v["pieces"], v["bars"] or 0, v["reliability"])
                    for r, v in b_src[name].items()
                }
            if a is None:
                a = {}
            songs = after["sources"].get(name, {}).get("bank", {}).get("songs", "")
            rows.append(
                f"| {name} | {_cell(b, a, 'bass')} | {_cell(b, a, 'comp')} | {_cell(b, a, 'drums')} | {songs} |"
            )
            is_proxy = ":" in name
            for role, _ in ROLES:
                if is_proxy:
                    continue
                for i, d in enumerate((b, a)):
                    if role in d:
                        totals[role][i][0] += d[role][0]
                        totals[role][i][1] += d[role][1]
        section = [
            f"#### `{style}`" + (f" (profil `{STYLE_PROFILE[style]}`)" if style in STYLE_PROFILE else f" ({TIER_TITLE[tier].lower()})"),
            "",
            "| Source | Basse | Comping | Batterie | Morceaux/styles distincts (après) |",
            "|---|---|---|---|---|",
            *rows,
            "",
        ]
        per_style_sections.append((tier, section))
        tot_rows.append(
            (
                tier,
                f"| `{style}` | "
                + " | ".join(
                    f"{totals[r][0][0]} → {totals[r][1][0]} ({totals[r][1][1]:,} mes.)".replace(",", " ")
                    for r, _ in ROLES
                )
                + " |",
            )
        )
    for tier in ("E1", "hors_liste", "candidat"):
        lines += [
            f"### Effectifs totaux — {TIER_TITLE[tier]}",
            "",
            "Somme des sources directes (proxys exclus), pièces avant → après (mesures non vides après).",
            "",
            "| Style | Basse | Comping | Batterie |",
            "|---|---|---|---|",
            *[row for t, row in tot_rows if t == tier],
            "",
        ]
    lines += ["### Contraintes et groupes par style (`rules.json`)", "", *rules_table(), ""]
    ct = classification_tables()
    if ct:
        lines += ["### Classement : parcourus, rejets, acceptés, accord entre familles", "", *ct, ""]
    lines += ["### Détail par style et par source", ""]
    for tier in ("E1", "hors_liste", "candidat"):
        lines += [f"### {TIER_TITLE[tier]}", ""]
        for t, section in per_style_sections:
            if t == tier:
                lines += section
    return "\n".join(lines) + "\n"


if __name__ == "__main__":
    out = STYLES_DIR / "bank" / "tables.md"
    out.write_text(render(), encoding="utf-8")
    print(out)
