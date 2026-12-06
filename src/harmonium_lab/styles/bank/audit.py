"""Contrôle manuel d'un échantillon de la banque (021/L2) : lit les métadonnées, jamais d'écoute.

`python -m harmonium_lab.styles.bank.audit lmd 8` tire, par style, `n` pièces acceptées (tirage déterministe :
tri par SHA256 de `graine:id`) et écrit `/tmp/bank-audit-<source>.txt` avec artiste, titre, étiquettes et
décision. Ce fichier n'est **pas versionné** (titres/artistes). Seuls les verdicts (`id`, `style`, `confiance`,
`verdict`, `note`) sont versionnés dans `references/styles/bank/audit-sample.jsonl`.
"""

from __future__ import annotations

import hashlib
import json
import sys
from collections import defaultdict
from pathlib import Path

from ...backing.corpus_cache import ROOT
from . import labels as L

SEED = "021-l2"


def draw(rows: list[dict], per_style: int) -> list[dict]:
    by_style: dict[str, list[dict]] = defaultdict(list)
    for r in rows:
        if r.get("style"):
            by_style[r["style"]].append(r)
    out = []
    for style, items in sorted(by_style.items()):
        items.sort(key=lambda r: hashlib.sha256(f"{SEED}:{r['id']}".encode()).hexdigest())
        out += items[:per_style]
    return out


def main(source: str, per_style: int) -> None:
    path = Path(source) if Path(source).exists() else ROOT / "corpus" / source / "classification.jsonl"
    text = path.read_text()
    rows = json.loads(text) if path.suffix == ".json" else [json.loads(line) for line in text.splitlines()]
    source = path.stem if path.suffix == ".json" else source
    sample = draw(rows, per_style)
    raw = ROOT / "corpus" / "msd-genres" / "raw"
    tids = {r["id"].split("/")[0] for r in sample}
    meta: dict[str, tuple[str, str]] = {}
    with (raw / "unique_tracks.txt").open(encoding="utf-8", errors="replace") as f:
        for line in f:
            p = line.rstrip("\n").split("<SEP>")
            if len(p) >= 4 and p[0] in tids:
                meta[p[0]] = (p[2], p[3])
    lab = L.load_msd_labels(raw, ROOT / "corpus" / "lmd" / "raw" / "match_scores.json", 0.70, 3)
    lines = []
    for r in sample:
        tid = r["id"].split("/")[0]
        sig = lab.signals(tid)
        artist, title = meta.get(tid, ("?", "?"))
        tags = sorted(((v, k) for k, v in sig.lf.items() if v >= 40), reverse=True)[:6]
        lines.append(
            f"{r['style']:14s} conf={r['confidence']:.2f} {r['meter']} {r['bpm']:.0f}bpm {r['feel']:8s} groups={','.join(r['groups'])}\n"
            f"   {r['id']}\n   {artist} — {title}\n   tt={dict(sig.tt)} magd={sorted(sig.aa_magd)} masd={sorted(sig.aa_masd)} lf={tags}"
        )
    Path(f"/tmp/bank-audit-{source}.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(len(sample), "pièces ->", f"/tmp/bank-audit-{source}.txt")


if __name__ == "__main__":
    main(sys.argv[1], int(sys.argv[2]))
