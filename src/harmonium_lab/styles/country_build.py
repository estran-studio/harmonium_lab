"""021, N1 : mesures de `country_bluegrass` par sous-groupe de style Band-in-a-Box.

Usage : `python -m harmonium_lab.styles.country_build` (cache vérifié avant lecture) ; `make country-measures`.

Entrée : l'archive Groove2Groove de `corpus/groove2groove/raw/` (cache gitignoré) et ses tranches de résultats de L2
(`corpus/groove2groove/raw/shards/`, mêmes règles de classement : une pièce n'est lue que si L2 l'a acceptée dans
`country_bluegrass`). Sortie versionnée : `references/styles/country_<sous_groupe>.json`, au schéma des autres
références (`sources.groove2groove.{bass,comp,drums,sync}`) plus `sub_style`, `feel`, `biab_styles` (identifiants des
styles d'éditeur du groupe, ni titre ni note) `tempo_nominal`, et, pour les groupes droits, `profile` et `engine_variants` (variante `sous_style` du profil) ; et `references/styles/country-sous-groupes.json`
(résumé : effectifs, tempos nominaux, parts de grille droite et ternaire).

Un style Band-in-a-Box porte un genre, des genres secondaires, un tempo nominal et un feel déclaré (`EvSw` : `ev8` et `ev16`
droits, `sw8` et `sw16` ternaires) dans `styles.tsv` : c'est l'étiquette fine que XMIDI et MidiCaps n'ont pas. Le sous-groupe
d'un style est le premier de la liste qui s'applique aux genres du style (voir `sub_group`). Le tempo de chaque pièce
est le tempo NOMINAL du style (tous les fichiers sont rendus à 120 BPM, voir `sources/groove2groove.py`).
"""

from __future__ import annotations

import argparse
import csv
import io
import json
import tarfile
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any

from ..backing.corpus_cache import ROOT, open_verified, write_json
from . import build as s1
from .core import Piece, attacks, monophonic_bass
from .measure import bars_by_index, chord_at_step, degree_class, drum_role, grid_for, pattern_key, place
from .sources import groove2groove

STYLE = "country_bluegrass"
PROFILE = "gmd_country"
VERSION = "N1-021-1"
OUT = ROOT / "references" / "styles"
G2G_SHA256 = "b4ef60b8d0cf5c510868c1b10d560432a5412f809d47f51a092582158cb41c09"

#: Sous-groupes, du plus précis au plus général : (nom, genres de l'éditeur qui le désignent).
GROUPS: list[tuple[str, tuple[str, ...]]] = [
    ("bluegrass", ("bluegrass",)),
    ("boom_chick", ("boom chick",)),
    ("ballad", ("country ballad",)),
    ("classic", ("country classic",)),
    ("contemporary", ("country contemporary",)),
]


#: Sous-groupe de la banque → variante `sous_style` du profil moteur (groupes à feel droit seulement : le profil est en 16 pas).
ENGINE_VARIANT = {"bluegrass": "bluegrass", "train_beat": "train_beat", "ballad": "ballad", "classic": "two_step", "contemporary": "contemporary"}

#: Groupes transversaux (021/P4) : un style d'éditeur y entre par son NOM LONG (« Vince - Medium Tempo Train Beat »), en plus de son
#: groupe de genre (un style peut être dans les deux : le groupe de genre, donc les références `classic` et `contemporary`, ne bouge pas).
#: Règle : l'éditeur écrit lui-même « train beat » dans le nom du style. `boom_chick` (genre de l'éditeur : Chet Atkins, Judds,
#: « Contemporary Country Brushes ») n'est PAS un train beat (aucune caisse claire en doubles croches) : il reste une référence sans profil.
OVERLAYS: list[tuple[str, tuple[str, ...]]] = [("train_beat", ("train beat", "train-beat"))]
OVERLAY_VERSION = "P4-021-1"
#: Styles d'éditeur distincts qui doivent porter un motif d'une mesure pour qu'il soit retenu : 2 (règle de N1), sauf le groupe
#: `train_beat`, qui n'a que deux styles aux motifs de batterie différents (caisse claire en doubles croches ou en croches) : 1.
MIN_STYLES = {"train_beat": 1}


def sub_group(genres: set[str]) -> str:
    for name, words in GROUPS:
        if any(w in genres for w in words):
            return name
    return "autre"


def overlays_of(row: dict[str, str]) -> list[str]:
    name = row["Long Name"].lower()
    return [group for group, words in OVERLAYS if any(w in name for w in words)]


def style_genres(row: dict[str, str]) -> set[str]:
    return {g.strip().lower() for g in [row["Genre"], *row["Other Genres"].split(",")] if g.strip()}


def read_table(archive: Path) -> dict[str, dict[str, str]]:
    return groove2groove._styles_table(archive)


def classified_styles(table: dict[str, dict[str, str]]) -> dict[str, str]:
    """Styles Band-in-a-Box acceptés dans `country_bluegrass` par L2 → sous-groupe."""
    out: dict[str, str] = {}
    for line in (ROOT / "corpus" / "groove2groove" / "classification.jsonl").read_text().splitlines():
        r = json.loads(line)
        if r["style"] != STYLE or r["reason"] != "accepted":
            continue
        name = r["id"].split("/")[1].rsplit("_", 1)[0]
        row = table.get(name)
        if row:
            out[name] = sub_group(style_genres(row))
    return out


class Motifs:
    """Motifs d'une mesure de 16 pas, avec ce que `rhythm_patterns` ne dit pas : degré, vélocité et durée de chaque pas.

    Basse : par motif (`x.` des pas joués), à chaque pas, part de chaque degré (fondamentale, quinte, tierce, autre),
    vélocité moyenne, durée moyenne en pas. Comping : à chaque pas, nombre de notes, vélocité, durée médiane en pas.
    Batterie : par mesure, pas de la grosse caisse, de la caisse claire (avec cross-stick), de la charleston fermée et du
    ride, avec la vélocité moyenne de chaque rôle ; la mesure est la clé. Un motif n'est compté que s'il est vu dans
    plusieurs pièces (même règle que `rhythm_patterns`).
    """

    def __init__(self) -> None:
        self.bass: dict[str, dict] = defaultdict(lambda: {"n": 0, "who": set(), "steps": defaultdict(lambda: {"deg": Counter(), "vel": [], "dur": []})})
        self.comp: dict[str, dict] = defaultdict(lambda: {"n": 0, "who": set(), "steps": defaultdict(lambda: {"notes": [], "vel": [], "dur": []})})
        self.drum: dict[str, dict] = defaultdict(lambda: {"n": 0, "who": set(), "vel": defaultdict(list)})
        self.bars = {"bass": 0, "comp": 0, "drums": 0}

    def add(self, piece: Piece) -> None:
        pid = piece.notes.get("biab_style", piece.pid)
        grid = grid_for(piece)
        if grid.steps != 16:
            return
        bass = monophonic_bass(piece.bass)
        if len(bass) >= 8:
            for b, items in bars_by_index(bass, grid).items():
                items.sort(key=lambda it: it[1].on)
                pat = pattern_key([s for s, _, _ in items], 16)
                e = self.bass[pat]
                e["n"] += 1
                e["who"].add(pid)
                self.bars["bass"] += 1
                for step, n, _ in items:
                    chord = chord_at_step(piece, grid, b, step)
                    st = e["steps"][step]
                    if chord is not None:
                        st["deg"][degree_class(n.pitch, chord)] += 1
                    if n.vel is not None:
                        st["vel"].append(n.vel)
                    st["dur"].append(n.dur * grid.spb)
        groups = attacks(piece.comp)
        if len(groups) >= 8:
            by_bar: dict[int, list] = defaultdict(list)
            for g in groups:
                if g[0].on >= 0:
                    b, step, _ = place(g[0].on, grid)
                    by_bar[b].append((step, g))
            for b, items in by_bar.items():
                pat = pattern_key(sorted({s for s, _ in items}), 16)
                e = self.comp[pat]
                e["n"] += 1
                e["who"].add(pid)
                self.bars["comp"] += 1
                for step, g in items:
                    st = e["steps"][step]
                    st["notes"].append(len({n.pitch for n in g}))
                    st["dur"].append(sorted(n.dur for n in g)[len(g) // 2] * grid.spb)
                    st["vel"].extend(n.vel for n in g if n.vel is not None)
        hits = [(n, drum_role(n.pitch)) for n in piece.drums]
        hits = [(n, r) for n, r in hits if r]
        if len(hits) >= 16:
            by_bar2: dict[int, dict[str, dict[int, list[int]]]] = defaultdict(lambda: defaultdict(lambda: defaultdict(list)))
            for n, role in hits:
                if n.on < 0:
                    continue
                b, step, _ = place(n.on, grid)
                by_bar2[b][role][step].append(n.vel if n.vel is not None else 0)
            for b, roles in by_bar2.items():
                kick = sorted(roles.get("kick", {}))
                snare = sorted(set(roles.get("snare", {})) | set(roles.get("sidestick", {})))
                hat = sorted(set(roles.get("hat_closed", {})) | set(roles.get("hat_open", {})))
                ride = sorted(set(roles.get("ride", {})) | set(roles.get("ride_bell", {})))
                key = f"K{pattern_key(kick, 16)}|S{pattern_key(snare, 16)}|H{pattern_key(hat, 16)}|R{pattern_key(ride, 16)}"
                e = self.drum[key]
                e["n"] += 1
                e["who"].add(pid)
                self.bars["drums"] += 1
                for role, by_step in roles.items():
                    for vs in by_step.values():
                        e["vel"][role].extend(v for v in vs if v)

    def summary(self, top: int = 14, min_styles: int = 2) -> dict[str, Any]:
        def mean(xs: list[float]) -> float | None:
            return round(sum(xs) / len(xs), 1) if xs else None

        out: dict[str, Any] = {"bars": dict(self.bars)}
        total = max(1, self.bars["bass"])
        out["bass"] = [
            {
                "pattern": pat, "bars": e["n"], "share": round(e["n"] / total, 4), "styles": len(e["who"]),
                "steps": {
                    str(s): {
                        "n": len(v["dur"]), "degrees": {k: round(c / max(1, sum(v["deg"].values())), 3) for k, c in v["deg"].most_common(4)},
                        "vel": mean(v["vel"]), "dur_steps": mean(v["dur"]),
                    } for s, v in sorted(e["steps"].items())
                },
            }
            for pat, e in sorted(self.bass.items(), key=lambda kv: -kv[1]["n"])
            if len(e["who"]) >= min_styles
        ][:top]
        total = max(1, self.bars["comp"])
        out["comp"] = [
            {
                "pattern": pat, "bars": e["n"], "share": round(e["n"] / total, 4), "styles": len(e["who"]),
                "steps": {
                    str(s): {"n": len(v["dur"]), "notes": mean(v["notes"]), "vel": mean(v["vel"]), "dur_steps": mean(v["dur"])}
                    for s, v in sorted(e["steps"].items())
                },
            }
            for pat, e in sorted(self.comp.items(), key=lambda kv: -kv[1]["n"])
            if len(e["who"]) >= min_styles
        ][:top]
        total = max(1, self.bars["drums"])
        out["drums"] = [
            {"pattern": pat, "bars": e["n"], "share": round(e["n"] / total, 4), "styles": len(e["who"]),
             "vel": {r: mean(v) for r, v in sorted(e["vel"].items())}}
            for pat, e in sorted(self.drum.items(), key=lambda kv: -kv[1]["n"])
            if len(e["who"]) >= min_styles
        ][:top]
        return out


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--workers", type=int, default=3)
    args = ap.parse_args()
    archive = open_verified(ROOT / "corpus" / "groove2groove" / "raw" / s1.SOURCES["groove2groove"]["archive"], G2G_SHA256)
    table = read_table(archive)
    group_of = classified_styles(table)
    overlay_of = {b: overlays_of(table[b]) for b in group_of}
    accs: dict[str, s1.Acc] = defaultdict(s1.Acc)
    motifs: dict[str, Motifs] = defaultdict(Motifs)
    feel_of: dict[str, str] = {}
    pieces_of: dict[str, set[str]] = defaultdict(set)
    scan: dict[str, int] = {}
    shards = ROOT / "corpus" / "groove2groove" / "raw" / "shards"
    for p in groove2groove.pieces(archive, workers=args.workers, counts=scan, cache=shards):
        biab = p.notes.get("biab_style", "")
        if STYLE not in p.styles or biab not in group_of:
            continue
        for group in [group_of[biab], *overlay_of[biab]]:
            key = f"{group}:{p.feel}"
            accs[key].add(p)
            motifs[key].add(p)
            pieces_of[key].add(biab)
            feel_of[key] = p.feel or ""
    summary: dict[str, Any] = {}
    for key, acc in sorted(accs.items()):
        sub, feel = key.split(":")
        stat = acc.summary("groove2groove")
        stat["source"] = "groove2groove"
        stat["proxy"] = None
        stat["license"] = s1.meta_of("groove2groove")["license"]
        stat["archive_sha256"] = G2G_SHA256
        tempos = sorted(float(table[b]["Tempo"]) for b in pieces_of[key])
        stat["bank"] = {"songs": len(pieces_of[key]), "classification": "genres de l'éditeur (styles.tsv), via la règle de vote de L2"}
        data = {
            "style": f"country_{sub}_{feel}",
            "sub_style": sub,
            "feel": feel,
            "tier": "candidat",
            "sources": {"groove2groove": stat},
            "biab_styles": sorted(pieces_of[key]),
            "tempo_nominal": {
                "n": len(tempos),
                "p10": tempos[int(0.1 * (len(tempos) - 1))],
                "p50": tempos[len(tempos) // 2],
                "p90": tempos[int(round(0.9 * (len(tempos) - 1)))],
                "min": tempos[0],
                "max": tempos[-1],
            },
            "version": OVERLAY_VERSION if sub in dict(OVERLAYS) else VERSION,
            "limits": [
                "Band-in-a-Box : motifs d'arrangeur d'un seul éditeur, pas un jeu humain ; tempo = tempo nominal du style",
                "une seule source (groove2groove), `juste` au mieux ; les sous-groupes à feel ternaire n'ont pas de profil (D1 : autre nombre de pas)",
            ],
        }
        if sub in dict(OVERLAYS):
            data["limits"].append(
                "groupe transversal (P4) : styles dont le nom long de l'éditeur dit « train beat » ET classés `country_bluegrass` par L2 ; "
                "`NR_DIRK+` (« Train-Beat Nashville Rock ») est classé `rock` par L2 : exclu ; la moitié des pièces ont une confiance de 0,60 (genre de l'éditeur seul)"
            )
        if feel == "straight" and sub in ENGINE_VARIANT:
            # Référence de sous-style : comparée à des graines rendues avec `--force-variant sous_style=<nom>` (moteur 021/M1 ou plus
            # récent) ; sans cette option le banc la signale en échec (code 3) sans arrêter les autres références.
            data["profile"] = PROFILE
            data["engine_variants"] = {"sous_style": ENGINE_VARIANT[sub]}
        write_json(OUT / f"country_{sub}_{feel}.json", data)
        summary[key] = {
            "styles": len(pieces_of[key]),
            "pieces": stat.get("bass", {}).get("pieces"),
            "tempo_nominal": data["tempo_nominal"],
        }
    write_json(OUT / "country-motifs.json", {"version": VERSION, "note": "motifs d'une mesure de 16 pas vus dans au moins 2 styles Band-in-a-Box (1 pour `train_beat`, qui n'en compte que 2) ; part = part des mesures du groupe", "groupes": {k: v.summary(min_styles=MIN_STYLES.get(k.split(":")[0], 2)) for k, v in sorted(motifs.items())}})
    write_json(OUT / "country-sous-groupes.json", {"version": VERSION, "groupes": summary, "regle": [[n, list(w)] for n, w in GROUPS]})
    print(json.dumps(summary, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
