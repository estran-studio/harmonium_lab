"""021, G2 : références de `bossa` par sous-style (`bossa`, `slow_bossa`, éventuellement `bossa_electrique`).

Usage : `python -m harmonium_lab.styles.bossa_build [--workers N]` ; `make bossa-measures`.

Entrées : les archives et les tranches de résultats (`shards/`) de L2 dans `corpus/<source>/raw/` (cache gitignoré, même
règle de classement : une pièce n'est lue que si L2 l'a acceptée dans `bossa`). Sortie versionnée :

- `references/styles/bossa_<groupe>.json`, au schéma de `bossa.json` (`sources.<id>.{bass,comp,drums,sync}`), plus `sub_style`,
  `engine_variants` (variante `sous_style` du profil), `tempo_nominal`, `vendor_styles` ;
- `references/styles/bossa-sous-styles.json` : effectifs, tempos, verdicts de classement (identifiants de style d'éditeur et
  de pièce, ni titre ni note) ;
- `references/styles/harmonie/bossa_<groupe>.json` : harmonie des mêmes pièces (voir `harmony_sources.py`, mêmes fonctions).

**Règle de classement (explicite)** — une pièce de `bossa` entre dans un sous-style si et seulement si :

1. *style d'éditeur Band-in-a-Box* (Groove2Groove : seule source avec une étiquette de sous-style) : `slow_bossa` si le nom long du
   style contient « slow » ou si le tempo NOMINAL du style est ≤ `SLOW_MAX_BPM` (112, noires par minute) ; sinon `bossa` ;
2. *toute autre source* (MIDI d'amateurs, partitions, GMD, GuitarSet, RWC, McKenzie, WJazzD) : le tempo seul décide, même seuil ;
   un tempo absent classe en `bossa` (le défaut) ;
3. Groove2Groove : un style qui n'est pas dans `train` (60 fichiers de 16 mesures pour BosaLite) est ramené à 16 fichiers au plus,
   pris à pas régulier dans l'ordre des identifiants (même règle que L1) pour qu'un style n'écrase pas les autres.

`bossa_electrique` : voir `bossa-sous-styles.md` (la distinction par le timbre, programmes 4 et 5 du piano d'éditeur, n'est pas
mesurable en symbolique ; le test de séparation est écrit par `--electric-test`).
"""

from __future__ import annotations

import argparse
import glob
import json
import pickle
import statistics
import sys
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any

from ..backing.corpus_cache import ROOT, open_verified, write_json, write_jsonl
from . import build as s1
from .core import Piece, attacks, detect_feel
from .harmony import infer_chords
from .measure import RELIABILITY_RULE, drum_role
from .harmony_report import CAP, LABEL, LICENSE, PROXY_GROUPS, role_of, source_key
from .harmony_sources import DEFAULT_CACHE, read_grids
from .harmony_stats import RELIABILITY_RULE as HARMONY_RULE, HarmonyAcc
from .sources import gmd, groove2groove, guitarset, mckenzie, rwc, wjazzd

STYLE = "bossa"
PROFILE = "gmd_latin_brazilian_bossa"
VERSION = "G2-021-1"
OUT = ROOT / "references" / "styles"
SLOW_MAX_BPM = 112.0
G2G_CAP = 16
G2G_SHA256 = "b4ef60b8d0cf5c510868c1b10d560432a5412f809d47f51a092582158cb41c09"

#: Nom du sous-style (variante `sous_style` du profil) → nom de fichier de la référence.
SUBS = {"bossa": "bossa_medium", "slow_bossa": "bossa_slow"}


def sub_of_tempo(bpm: float | None) -> str:
    return "slow_bossa" if bpm is not None and bpm <= SLOW_MAX_BPM else "bossa"


def vendor_sub(row: dict[str, str]) -> str:
    """Sous-style d'un style Band-in-a-Box : nom long « slow » ou tempo nominal ≤ 112."""
    if "slow" in row["Long Name"].lower():
        return "slow_bossa"
    return sub_of_tempo(float(row["Tempo"]))


def read_shards(source: str) -> list[Piece]:
    """Pièces `bossa` des tranches de L2 (cache de `make styles-measures`)."""
    out: list[Piece] = []
    seen: set[str] = set()
    for path in sorted(glob.glob(str(ROOT / "corpus" / source / "raw" / "shards" / "shard-*.pkl"))):
        _, items = pickle.load(open(path, "rb"))
        for item in items:
            piece = item[0] if isinstance(item, tuple) else item
            if piece is None or STYLE not in piece.styles:
                continue
            md5 = piece.pid.split("/")[-1]
            if source == "lmd" and md5 in seen:
                continue  # même fichier sous plusieurs identifiants de piste MSD : une seule pièce
            seen.add(md5)
            out.append(piece)
    return out


def prepare(piece: Piece, source: str) -> Piece:
    """Accords inférés et feel détecté, comme `build.measure_all.ingest`."""
    if source in ("dubroom", "rwc") and piece.chords is None and piece.comp and piece.bass:
        piece.chords = infer_chords(piece, piece.comp, bass=piece.bass)
        piece.chords_inferred = bool(piece.chords)
    if piece.feel is None:
        onsets = (
            [n.on for n in piece.drums if drum_role(n.pitch) in ("hat_closed", "ride", "hat_open")]
            if piece.drums
            else [a[0].on for a in attacks(piece.comp)]
            if piece.comp
            else [n.on for n in piece.bass]
        )
        piece.feel = detect_feel(onsets)[0]
    return piece


def cap_per_style(pieces: list[Piece]) -> tuple[list[Piece], dict[str, int]]:
    """Règle 3 : au plus `G2G_CAP` fichiers par style d'éditeur, à pas régulier dans l'ordre des identifiants."""
    by_style: dict[str, list[Piece]] = defaultdict(list)
    for p in pieces:
        by_style[p.notes["biab_style"]].append(p)
    kept: list[Piece] = []
    dropped: dict[str, int] = {}
    for style, items in sorted(by_style.items()):
        items.sort(key=lambda p: p.pid)
        if len(items) > G2G_CAP:
            step = len(items) / G2G_CAP
            chosen = [items[int(i * step)] for i in range(G2G_CAP)]
            dropped[style] = len(items) - len(chosen)
            items = chosen
        kept.extend(items)
    return kept, dropped


def collect(workers: int) -> tuple[dict[tuple[str, str, str | None], list[Piece]], dict[str, Any]]:
    """{(sous-style, source, proxy): pièces} et un journal des verdicts."""
    groups: dict[tuple[str, str, str | None], list[Piece]] = defaultdict(list)
    log: dict[str, Any] = {"vendor_styles": {}, "capped": {}, "unclassified": Counter()}

    archive = open_verified(s1.path_of("groove2groove"), G2G_SHA256)
    table = groove2groove._styles_table(archive)
    scan: dict[str, int] = {}
    g2g = [p for p in groove2groove.pieces(archive, workers=workers, counts=scan, cache=s1.shards_of("groove2groove", argparse.Namespace(limit=None)))
           if STYLE in p.styles]
    g2g, log["capped"] = cap_per_style(g2g)
    for p in g2g:
        style = p.notes["biab_style"]
        sub = vendor_sub(table[style])
        row = table[style]
        log["vendor_styles"].setdefault(style, {"sub_style": sub, "tempo_nominal": float(row["Tempo"]), "genres": [row["Genre"], *row["Other Genres"].split(",")], "files": 0})["files"] += 1
        groups[sub, "groove2groove", None].append(prepare(p, "groove2groove"))

    for source in ("lmd", "pdmx"):
        for p in read_shards(source):
            groups[sub_of_tempo(p.bpm), source, None].append(prepare(p, source))

    raw = ROOT / "corpus" / "mckenzie" / "raw"
    rows = mckenzie.fetch_all(raw, ROOT / "corpus" / "mckenzie" / "manifest.jsonl", True)
    for p in mckenzie.pieces(raw, rows, journal=[]):
        if STYLE in p.styles:
            groups[sub_of_tempo(p.bpm), "mckenzie", None].append(prepare(p, "mckenzie"))

    for source, module in (("rwc", rwc), ("guitarset", guitarset), ("gmd", gmd), ("wjazzd", wjazzd)):
        path = open_verified(s1.path_of(source), s1.SOURCES[source]["sha256"])
        for p in module.pieces(path):
            for st in p.styles:
                if st == STYLE:
                    groups[sub_of_tempo(p.bpm), source, None].append(prepare(p, source))
                elif st in s1.PROXIES and s1.PROXIES[st] == STYLE:
                    groups[sub_of_tempo(p.bpm), source, st].append(prepare(p, source))
    return groups, log


def tempo_stats(values: list[float]) -> dict[str, Any]:
    v = sorted(values)
    if not v:
        return {"n": 0}
    q = lambda f: v[min(len(v) - 1, int(round(f * (len(v) - 1))))]
    return {"n": len(v), "p10": round(q(0.1), 1), "p50": round(q(0.5), 1), "p90": round(q(0.9), 1), "min": round(v[0], 1), "max": round(v[-1], 1)}


def entry(pieces: list[Piece], source: str, proxy: str | None) -> dict[str, Any]:
    acc = s1.Acc()
    for p in pieces:
        acc.add(p)
    stat = acc.summary(source)
    stat["source"] = source
    stat["proxy"] = proxy
    meta = s1.meta_of(source)
    stat["license"] = meta["license"]
    stat["archive_sha256"] = meta["sha256"]
    songs = {p.pid.split("/")[0] if source == "lmd" else (p.notes.get("biab_style") or p.performer or p.pid) for p in pieces}
    bank: dict[str, Any] = {"songs": len(songs), "classification": "règle de vote rules.json" if source in s1.CLASSIFIED else "étiquette native de la source"}
    confs = sorted(float(p.notes["confidence"]) for p in pieces if "confidence" in p.notes)
    if confs:
        bank["confidence"] = {"min": confs[0], "median": confs[len(confs) // 2], "mean": sum(confs) / len(confs)}
    stat["bank"] = bank
    stat["tempo_bpm_pieces"] = tempo_stats([p.bpm for p in pieces if p.bpm])
    return stat


def write_harmony(sub_of: dict[tuple[str, str], str], cache: Path) -> dict[str, dict[str, int]]:
    """`references/styles/harmonie/bossa_<groupe>.json` : mêmes grilles et mêmes fonctions que `harmony_report reference`, restreintes aux
    pièces de chaque sous-style (`sub_of` : (source, identifiant de pièce) → sous-style). Chordonomicon (événements d'accord, tag
    « bossa nova » de l'artiste) ne dit rien du tempo : il entre à l'identique dans les deux sous-styles. Les grilles sans verdict de
    sous-style (accords absents du classement) sont ignorées ; GuitarSet reste un témoin (mêmes trois grilles pour tous les styles)."""
    accs: dict[str, dict[str, HarmonyAcc]] = defaultdict(lambda: defaultdict(HarmonyAcc))
    kinds: dict[str, tuple[str, str | None]] = {}
    for path in sorted(cache.glob("*.jsonl")):
        _, rows = read_grids(path)
        for g in rows:
            if g.style != STYLE:
                continue
            subs = list(SUBS) if g.source == "chordonomicon" else [sub_of.get((g.source, g.pid))]
            for sub in subs:
                if sub is None:
                    continue
                accs[sub][source_key(g)].add(g)
                kinds[source_key(g)] = (g.source, g.group)
    counts: dict[str, dict[str, int]] = {}
    for sub, stem in SUBS.items():
        sources: dict[str, Any] = {}
        for key, acc in sorted(accs[sub].items()):
            source, group = kinds[key]
            summary = acc.summary(cap=CAP.get(source))
            if summary is None:
                continue
            summary.update(source=source, group=group, role=role_of(source, group), label_reliability=LABEL.get(source, ""), license=LICENSE.get(source, ""))
            sources[key] = summary
        data = {"style": STYLE, "sub_style": sub, "profile": PROFILE, "version": VERSION, "reliability_rule": HARMONY_RULE, "sources": sources,
                "limits": ["Chordonomicon ne distingue pas les sous-styles : mêmes événements d'accord pour tous ; les sources temporelles sont des MIDI d'amateurs "
                           "à accords inférés (biais : voir harmonie/README.md § 4) classés par le tempo seul, en effectif très faible"]}
        out = OUT / "harmonie" / f"{stem}.json"
        out.write_text(json.dumps(data, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
        counts[sub] = {k: v["pieces"] for k, v in sources.items()}
    return counts


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--workers", type=int, default=3)
    args = ap.parse_args()
    groups, log = collect(args.workers)
    rows = [{"source": source, "proxy": proxy, "id": p.pid, "sub_style": sub, "bpm": round(p.bpm, 1) if p.bpm else None, "vendor_style": p.notes.get("biab_style")}
            for (sub, source, proxy), pieces in groups.items() for p in pieces]
    rows.sort(key=lambda r: (r["source"], r["id"]))
    write_jsonl(OUT / "bossa-classification.jsonl", rows)
    harmony = write_harmony({(r["source"], r["id"]): r["sub_style"] for r in rows if r["source"] != "groove2groove"}, DEFAULT_CACHE)
    summary: dict[str, Any] = {"version": VERSION, "rule": __doc__.split("**Règle de classement (explicite)**")[1].split("`bossa_electrique`")[0].strip(), "slow_max_bpm": SLOW_MAX_BPM,
                               "g2g_cap_per_style": G2G_CAP, "g2g_dropped_files": log["capped"], "sub_styles": {}}
    for sub, stem in SUBS.items():
        sources: dict[str, Any] = {}
        for (bsub, source, proxy), pieces in sorted(groups.items(), key=lambda kv: (kv[0][1], kv[0][2] or "")):
            if bsub != sub or not pieces:
                continue
            sources[source if proxy is None else f"{source}:{proxy}"] = entry(pieces, source, proxy)
        vendor = {k: v for k, v in sorted(log["vendor_styles"].items()) if v["sub_style"] == sub}
        data = {
            "style": STYLE, "sub_style": sub, "profile": PROFILE, "engine_variants": {"sous_style": sub},
            "tier": "E1", "sources": sources, "version": VERSION, "reliability_rule": RELIABILITY_RULE,
            "vendor_styles": {"styles": vendor, "tempo_nominal": tempo_stats([v["tempo_nominal"] for v in vendor.values()]),
                              "note": "styles Band-in-a-Box (éditeur PG Music) : le tempo est celui du style ; une valeur par style, pas par fichier"},
            "limits": [f"{label} : aucune source directe « assez » ; ne pas calibrer un profil sur un proxy"
                       for part, label in (("bass", "basse"), ("comp", "comping"), ("drums", "batterie"))
                       if not any(part in v and v[part]["reliability"] == "assez" and not v.get("proxy") for v in sources.values())],
        }
        write_json(OUT / f"{stem}.json", data)
        summary["sub_styles"][sub] = {
            "file": f"{stem}.json",
            "sources": {k: {"pieces": v.get("bass", v.get("comp", v.get("drums", {}))).get("pieces"), "tempo": v["tempo_bpm_pieces"],
                            "reliability": {p: v[p]["reliability"] for p in ("bass", "comp", "drums") if p in v}} for k, v in sources.items()},
            "vendor_styles": vendor,
        }
    summary["harmony_pieces"] = harmony
    write_json(OUT / "bossa-sous-styles.json", summary)
    print(json.dumps({k: {s: v["sources"][s]["pieces"] for s in v["sources"]} for k, v in summary["sub_styles"].items()}, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
