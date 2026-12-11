"""021, G4 : références par sous-style reggae (`one_drop`, `rockers`, `steppers`).

Usage : `python -m harmonium_lab.styles.reggae_build [--refresh] [--base-out DIR]` ; `make reggae-measures`.

Entrée : les pièces classées `reggae` par L2 (tranches de résultats de `corpus/{lmd,groove2groove,midicaps}/raw/shards/`,
mêmes règles de vote), les 106 séquences Dubroom, les 3 morceaux RWC `RM-G043–045` et les `beat` du GMD (4 fichiers) ;
le tout est mis en cache (`REGGAE_CACHE`, défaut `~/orca/harmonium-cache/reggae`), `--refresh` le refait.
Aucune pièce n'est étiquetée par sous-style dans ces sources (Band-in-a-Box : « Reggae 3 », « Ska » ; Lakh, Dubroom : genre) :
le sous-style est **lu dans la grosse caisse de la pièce**, comme les guides de batterie le définissent
(https://lumbeat.com/drum-machine/patterns/reggae/ : « chaque grand motif reggae se distingue par l'endroit où tombe la grosse
caisse ») :

- `one_drop` : pas de grosse caisse sur le temps 1 ni sur les temps 2 et 4 ; grosse caisse ou caisse claire / cross-stick sur le temps 3 ;
- `rockers` : grosse caisse sur les temps 1 et 3, pas sur 2 et 4 ;
- `steppers` : grosse caisse sur au moins trois temps dont le 3 (à chaque noire) ;
- autre (grosse caisse sur le seul temps 1, sur 2 et 4, absente…) : ni l'un ni l'autre, **écartée** (comptée dans le résumé).

« Sur un temps » = au moins la moitié des mesures non vides de la pièce (grille droite de 16 pas ; les feels ternaires sont écartés,
comme dans le profil). `roots` et `dancehall` ne sont pas séparés : aucune source ne les étiquette et la grosse caisse seule ne
les distingue pas (voir `references/styles/reggae-sous-styles.json`, `non_separes`).

Sortie versionnée (statistiques seules, principe VII) : `references/styles/reggae_<sous_style>.json` (schéma de `reggae.json` +
`sub_style`, `profile`, `engine_variants`, `tempo_sources`, `classification`), `reggae-sous-styles.json` (effectifs par source,
règle, séparations), `reggae-motifs.json` (motifs d'une mesure : basse avec degrés et vélocités, comping, batterie). Avec
`--base-out DIR`, réécrit aussi `reggae.json` (mêmes accumulateurs que `styles.build`) dans DIR (par défaut : pas écrit ; la banque
du style entier est régénérée par `make styles-measures`).
"""

from __future__ import annotations

import argparse
import json
import os
import pickle
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any

from ..backing.corpus_cache import ROOT, write_json
from . import build as s1
from .core import Piece, attacks, detect_feel
from .harmony import infer_chords
from .measure import bars_by_index, chord_at_step, degree_class, drum_role, grid_for, pattern_key, place
from .core import monophonic_bass
from .sources import dubroom, rwc
from .sources import gmd as gmd_source

STYLE = "reggae"
PROFILE = "gmd_reggae"
VERSION = "G4-021-1"
OUT = ROOT / "references" / "styles"
CACHE = Path(os.environ.get("REGGAE_CACHE", Path.home() / "orca" / "harmonium-cache" / "reggae"))
SUB_STYLES = ("one_drop", "rockers", "steppers")
SHARDED = ("lmd", "groove2groove", "midicaps")
BEAT_ON = 0.5          # part des mesures non vides où la grosse caisse (ou le coup) tombe sur un temps pour qu'on dise « il y est »
MIN_BARS = 8           # mesures non vides minimales pour classer une pièce

RULE = {
    "one_drop": "grosse caisse < 0,5 sur les temps 1, 2 et 4 (pas 0, 4, 12) et (grosse caisse, caisse claire ou cross-stick) ≥ 0,5 sur le temps 3 (pas 8)",
    "rockers": "grosse caisse ≥ 0,5 sur les temps 1 et 3 (pas 0 et 8), < 0,5 sur 2 et 4 (pas 4 et 12)",
    "steppers": "grosse caisse ≥ 0,5 sur au moins trois temps (pas 0, 4, 8, 12) dont le 3",
}
NOT_SEPARATED = {
    "roots": "aucune source ne l'étiquette ; une pièce roots est un one drop ou un rockers à tempo lent, ce que le tempo et la grosse caisse ne tranchent pas",
    "dancehall": "aucune source symbolique ne l'étiquette (le dembow est un motif de grosse caisse et de caisse claire sur machine, absent des sources) ; GMD `latin/reggaeton` est un autre style de la banque",
}


# ── Pièces ─────────────────────────────────────────────────────────────────────────────────────

def _from_shards(source: str) -> list[Piece]:
    found = []
    directory = ROOT / "corpus" / source / "raw" / "shards"
    for path in sorted(directory.glob("shard-*.pkl")):
        with path.open("rb") as fh:
            _, results = pickle.load(fh)
        found += [p for p, _ in results if p is not None and STYLE in p.styles]
        del results
    return found


def load_pool(refresh: bool = False) -> list[Piece]:
    """Toutes les pièces `reggae` de la banque, sources séparées ; mises en cache (pickle hors dépôt)."""
    cache = CACHE / "pool.pkl"
    if cache.is_file() and not refresh:
        return pickle.loads(cache.read_bytes())
    pool: list[Piece] = []
    for source in SHARDED:
        pool += _from_shards(source)
    pool += list(dubroom.pieces(ROOT / "corpus" / "dubroom" / "raw" / "dubroom_midi_files.zip"))
    pool += [p for p in rwc.pieces(ROOT / "corpus" / "rwc" / "raw" / "RWC-website.zip") if STYLE in p.styles]
    pool += [p for p in gmd_source.pieces(ROOT / "corpus" / "gmd" / "raw" / "groove-v1.0.0-midionly.zip") if STYLE in p.styles]
    for p in pool:
        ingest(p)
    CACHE.mkdir(parents=True, exist_ok=True)
    tmp = cache.with_suffix(".tmp")
    tmp.write_bytes(pickle.dumps(pool, protocol=pickle.HIGHEST_PROTOCOL))
    os.replace(tmp, cache)
    return pool


def ingest(p: Piece) -> None:
    """Mêmes préparations que `styles.build.measure_all.ingest` (accords inférés des sources sans accords, feel)."""
    if p.source in ("dubroom", "rwc") and p.chords is None and p.comp and p.bass:
        p.chords = infer_chords(p, p.comp, bass=p.bass)
        p.chords_inferred = bool(p.chords)
    if p.feel is None:
        onsets = ([n.on for n in p.drums if drum_role(n.pitch) in ("hat_closed", "ride", "hat_open")] if p.drums
                  else [a[0].on for a in attacks(p.comp)] if p.comp else [n.on for n in p.bass])
        p.feel = detect_feel(onsets)[0]


# ── Classement ─────────────────────────────────────────────────────────────────────────────────

def beat_shares(p: Piece) -> dict[str, Any] | None:
    """Part des mesures non vides où la grosse caisse tombe sur chaque temps, et caisse claire / cross-stick sur le 3 (grille droite de 16 pas)."""
    grid = grid_for(p)
    if grid.steps != 16 or not p.drums:
        return None
    bars: dict[int, dict[str, set[int]]] = defaultdict(lambda: defaultdict(set))
    for n in p.drums:
        role = drum_role(n.pitch)
        if role is None or n.on < 0:
            continue
        bar, step, _ = place(n.on, grid)
        bars[bar][role].add(step)
    bars = {b: roles for b, roles in bars.items() if roles}
    if len(bars) < MIN_BARS:
        return None
    n = len(bars)

    def share(roles: tuple[str, ...], step: int) -> float:
        return sum(1 for b in bars.values() if any(step in b[r] for r in roles)) / n

    return {
        "bars": n,
        "kick": [share(("kick",), s) for s in (0, 4, 8, 12)],
        "three": share(("kick", "snare", "sidestick"), 8),
        "backbeat": max(share(("snare", "sidestick"), s) for s in (4, 12)),
    }


def classify(p: Piece) -> tuple[str | None, dict[str, Any] | None]:
    f = beat_shares(p)
    if f is None:
        return None, None
    k0, k4, k8, k12 = f["kick"]
    if sum(k >= BEAT_ON for k in f["kick"]) >= 3 and k8 >= BEAT_ON:
        return "steppers", f
    if k0 >= BEAT_ON and k8 >= BEAT_ON and k4 < BEAT_ON and k12 < BEAT_ON:
        return "rockers", f
    if k0 < BEAT_ON and k4 < BEAT_ON and k12 < BEAT_ON and f["three"] >= BEAT_ON:
        return "one_drop", f
    return "autre", f


def pct(values: list[float], q: float) -> float:
    s = sorted(values)
    return s[int(round(q * (len(s) - 1)))]


def performer_of(p: Piece) -> str:
    return p.pid.split("/")[0] if p.source == "lmd" else p.performer or p.pid


# ── Motifs d'une mesure, par source ─────────────────────────────────────────────────────────────

ELIGIBLE_BARS = 100     # une source pèse dans la part d'un motif si elle compte au moins ce nombre de mesures de la couche
ELIGIBLE_PIECES = 3     # ... et au moins ce nombre de pièces (le seuil « juste » de L2)
MIN_PIECES = 3          # un motif est retenu s'il est vu dans au moins ce nombre de pièces
TOP = 16
DRUM_MIN_SHARE = 0.03   # part minimale d'un motif de batterie dans les mesures de sa source
DRUM_TOP = 8


class Motifs:
    """Motifs d'une mesure de 16 pas, **part par source** : la part d'un motif est la moyenne de ses parts dans chaque source
    éligible (≥ `ELIGIBLE_BARS` mesures et `ELIGIBLE_PIECES` pièces), pour qu'une source de beaucoup de séquences (Dubroom : un collectif, 77 pièces) ne
    pèse pas plus qu'une autre.

    Basse : les pas joués, avec degré, vélocité et durée de chaque pas. Comping : les pas attaqués, avec notes, vélocité, durée, et
    la nature de la voix (guitare ou clavier, pour l'orgue « bubble »). Batterie : par mesure, pas de la grosse caisse (K), de la
    caisse claire (S), du cross-stick (X), de la charleston fermée (H), ouverte (O) et du ride (R).
    """

    def __init__(self) -> None:
        self.bars: dict[str, Counter] = {k: Counter() for k in ("bass", "comp", "drums")}
        self.count: dict[str, dict[str, Counter]] = {k: defaultdict(Counter) for k in ("bass", "comp", "drums")}
        self.who: dict[str, dict[str, set]] = {k: defaultdict(set) for k in ("bass", "comp", "drums")}
        self.pieces: dict[str, dict[str, set]] = {k: defaultdict(set) for k in ("bass", "comp", "drums")}
        self.who_source: dict[str, dict[tuple[str, str], set]] = {k: defaultdict(set) for k in ("bass", "comp", "drums")}
        self.sources: dict[str, dict[str, Counter]] = {k: defaultdict(Counter) for k in ("bass", "comp", "drums")}
        self.bass: dict[str, dict] = defaultdict(lambda: defaultdict(lambda: {"deg": Counter(), "vel": [], "dur": []}))
        self.comp: dict[str, dict] = defaultdict(lambda: defaultdict(lambda: {"notes": [], "vel": [], "dur": []}))
        self.kind: dict[str, Counter] = defaultdict(Counter)

    def _note(self, layer: str, source: str, pid: str, pattern: str) -> None:
        self.bars[layer][source] += 1
        self.count[layer][pattern][source] += 1
        self.who[layer][pattern].add(pid)
        self.pieces[layer][source].add(pid)
        self.who_source[layer][pattern, source].add(pid)

    def add(self, piece: Piece) -> None:
        grid = grid_for(piece)
        if grid.steps != 16:
            return
        src, pid = piece.source, piece.pid
        bass = monophonic_bass(piece.bass)
        if len(bass) >= 8:
            for b, items in bars_by_index(bass, grid).items():
                items.sort(key=lambda it: it[1].on)
                pat = pattern_key([st for st, _, _ in items], 16)
                self._note("bass", src, pid, pat)
                for step, n, _ in items:
                    chord = chord_at_step(piece, grid, b, step)
                    st = self.bass[pat][step]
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
                pat = pattern_key(sorted({st for st, _ in items}), 16)
                self._note("comp", src, pid, pat)
                self.kind[pat][piece.comp_kind] += 1
                for step, g in items:
                    st = self.comp[pat][step]
                    st["notes"].append(len({n.pitch for n in g}))
                    st["dur"].append(sorted(n.dur for n in g)[len(g) // 2] * grid.spb)
                    st["vel"].extend(n.vel for n in g if n.vel is not None)
        hits = [(n, drum_role(n.pitch)) for n in piece.drums]
        hits = [(n, r) for n, r in hits if r]
        if len(hits) >= 16:
            roles: dict[int, dict[str, set[int]]] = defaultdict(lambda: defaultdict(set))
            for n, role in hits:
                if n.on < 0:
                    continue
                b, step, _ = place(n.on, grid)
                roles[b][role].add(step)
            for b, r in roles.items():
                key = "|".join(f"{tag}{pattern_key(sorted(r.get(role, ())), 16)}" for tag, role in
                               (("K", "kick"), ("S", "snare"), ("X", "sidestick"), ("H", "hat_closed"), ("O", "hat_open"), ("R", "ride")))
                self._note("drums", src, pid, key)

    def summary(self) -> dict[str, Any]:
        def mean(xs: list[float]) -> float | None:
            return round(sum(xs) / len(xs), 1) if xs else None

        out: dict[str, Any] = {"bars": {k: dict(v) for k, v in self.bars.items()}}
        for layer in ("bass", "comp", "drums"):
            eligible = [s for s, n in self.bars[layer].items() if n >= ELIGIBLE_BARS and len(self.pieces[layer][s]) >= ELIGIBLE_PIECES]
            rows = []
            for pat, by_source in self.count[layer].items():
                pieces = len(self.who[layer][pat])
                if pieces < MIN_PIECES or not eligible:
                    continue
                shares = {s: by_source[s] / self.bars[layer][s] for s in eligible}
                row: dict[str, Any] = {
                    "pattern": pat, "share": round(sum(shares.values()) / len(shares), 4), "bars": sum(by_source.values()), "pieces": pieces,
                    "share_by_source": {s: round(v, 4) for s, v in sorted(shares.items())},
                }
                if layer == "bass":
                    row["steps"] = {str(st): {"n": len(v["dur"]), "degrees": {k: round(c / max(1, sum(v["deg"].values())), 3) for k, c in v["deg"].most_common(4)},
                                              "vel": mean(v["vel"]), "dur_steps": mean(v["dur"])} for st, v in sorted(self.bass[pat].items())}
                elif layer == "comp":
                    row["steps"] = {str(st): {"n": len(v["dur"]), "notes": mean(v["notes"]), "vel": mean(v["vel"]), "dur_steps": mean(v["dur"])}
                                    for st, v in sorted(self.comp[pat].items())}
                    row["voice"] = dict(self.kind[pat])
                rows.append(row)
            rows.sort(key=lambda r: -r["share"])
            out[layer] = rows[:TOP]
            out[f"{layer}_eligible_sources"] = sorted(eligible)
        # Batterie, source par source (la mesure d'un pattern de profil ne somme pas les sources) : les motifs de chaque source qui joue au moins
        # `DRUM_MIN_SHARE` de ses mesures de batterie, vus dans au moins deux de ses pièces.
        by_source: dict[str, list[dict[str, Any]]] = {}
        for source, n in sorted(self.bars["drums"].items()):
            if n < ELIGIBLE_BARS or len(self.pieces["drums"][source]) < 2:
                continue
            rows = [{"pattern": pat, "share": round(c[source] / n, 4), "pieces": len(self.who_source["drums"][pat, source])}
                    for pat, c in self.count["drums"].items() if source in c and c[source] / n >= DRUM_MIN_SHARE
                    and len(self.who_source["drums"][pat, source]) >= 2]
            rows.sort(key=lambda r: -r["share"])
            by_source[source] = rows[:DRUM_TOP]
        out["drums_by_source"] = by_source
        return out


# ── Mesures ────────────────────────────────────────────────────────────────────────────────────

def measure(pool: list[Piece]) -> tuple[dict[str, dict[str, Any]], dict[str, Any], dict[str, Motifs]]:
    accs: dict[str, dict[str, s1.Acc]] = defaultdict(lambda: defaultdict(s1.Acc))
    motifs: dict[str, Motifs] = defaultdict(Motifs)
    songs: dict[tuple[str, str], set[str]] = defaultdict(set)
    confs: dict[tuple[str, str], list[float]] = defaultdict(list)
    tempos: dict[tuple[str, str], list[float]] = defaultdict(list)
    counts: dict[str, Counter] = defaultdict(Counter)
    kinds: dict[tuple[str, str], list[dict[str, Any]]] = defaultdict(list)
    for p in pool:
        sub, f = classify(p)
        label = sub or "sans_batterie_ou_grille_ternaire"
        counts[p.source][label] += 1
        if sub in SUB_STYLES:
            accs[sub][p.source].add(p)
            motifs[sub].add(p)
            songs[(sub, p.source)].add(performer_of(p))
            if "confidence" in p.notes:
                confs[(sub, p.source)].append(float(p.notes["confidence"]))
            if p.bpm:
                tempos[(sub, p.source)].append(float(p.bpm))
            kinds[(sub, p.source)].append(f)
    out: dict[str, dict[str, Any]] = {}
    for sub in SUB_STYLES:
        sources: dict[str, Any] = {}
        tempo_sources: dict[str, Any] = {}
        for source, acc in sorted(accs[sub].items()):
            s = acc.summary(source)
            if not s:
                continue
            s["source"] = source
            s["proxy"] = None
            s["license"] = s1.meta_of(source)["license"]
            s["archive_sha256"] = s1.meta_of(source)["sha256"]
            bank: dict[str, Any] = {
                "songs": len(songs[(sub, source)]),
                "classification": "règle de vote rules.json (genre) puis grosse caisse (sous-style, `reggae_build.RULE`)" if source in s1.CLASSIFIED
                else "étiquette native de la source (genre) puis grosse caisse (sous-style, `reggae_build.RULE`)",
            }
            cs = sorted(confs[(sub, source)])
            if cs:
                bank["confidence"] = {"min": cs[0], "median": cs[len(cs) // 2], "mean": sum(cs) / len(cs),
                                      "share_ge_0_8": sum(c >= 0.8 for c in cs) / len(cs)}
            s["bank"] = bank
            fs = kinds[(sub, source)]
            s["classification"] = {
                "pieces": len(fs),
                "kick_share_by_beat_median": [round(sorted(f["kick"][i] for f in fs)[len(fs) // 2], 3) for i in range(4)],
                "kick_or_rim_on_three_median": round(sorted(f["three"] for f in fs)[len(fs) // 2], 3),
                "snare_on_two_or_four_median": round(sorted(f["backbeat"] for f in fs)[len(fs) // 2], 3),
                "pieces_with_backbeat_ge_0_5": sum(f["backbeat"] >= 0.5 for f in fs),
            }
            sources[source] = s
            t = tempos[(sub, source)]
            if t:
                tempo_sources[source] = {"n": len(t), "p10": round(pct(t, 0.1), 1), "p50": round(pct(t, 0.5), 1),
                                         "p90": round(pct(t, 0.9), 1), "min": round(min(t), 1), "max": round(max(t), 1)}
        out[sub] = {
            "style": STYLE,
            "sub_style": sub,
            "profile": PROFILE,
            "engine_variants": {"sous_style": sub},
            "tier": "candidat",
            "classification_rule": RULE[sub],
            "sources": sources,
            "tempo_sources": tempo_sources,
            "version": VERSION,
            "reliability_rule": __import__("harmonium_lab.styles.measure", fromlist=["RELIABILITY_RULE"]).RELIABILITY_RULE,
            "limits": limits_for(sub, sources),
        }
    summary = {
        "version": VERSION,
        "rule": RULE,
        "threshold": {"beat_on": BEAT_ON, "min_non_empty_bars": MIN_BARS},
        "non_separes": NOT_SEPARATED,
        "pieces_by_source": {s: dict(sorted(c.items())) for s, c in sorted(counts.items())},
        "note": "sous-style lu dans la grosse caisse de chaque pièce (grille droite de 16 pas) ; `autre` : grosse caisse sur le seul temps 1, sur 2 et 4 ou absente",
    }
    return out, summary, motifs


def limits_for(sub: str, sources: dict[str, Any]) -> list[str]:
    limits = ["sous-style déduit de la grosse caisse de chaque pièce (aucune source ne l'étiquette) : la batterie est par construction la plus proche de sa référence"]
    direct = {k: v for k, v in sources.items()}
    for part, label in (("bass", "basse"), ("comp", "comping"), ("drums", "batterie")):
        if not any(part in v and v[part]["reliability"] == "assez" for v in direct.values()):
            limits.append(f"{label} : aucune source « assez » ; ne pas calibrer un profil sur une seule source")
    return limits


def base_reference(pool: list[Piece]) -> dict[str, Any]:
    """`reggae.json` du style entier (toutes les pièces, sources séparées), mêmes accumulateurs que `styles.build`."""
    accs: dict[str, s1.Acc] = defaultdict(s1.Acc)
    songs: dict[str, set[str]] = defaultdict(set)
    confs: dict[str, list[float]] = defaultdict(list)
    for p in pool:
        accs[p.source].add(p)
        songs[p.source].add(performer_of(p))
        if "confidence" in p.notes:
            confs[p.source].append(float(p.notes["confidence"]))
    sources: dict[str, Any] = {}
    for source, acc in sorted(accs.items()):
        s = acc.summary(source)
        if not s:
            continue
        s["source"] = source
        s["proxy"] = None
        s["license"] = s1.meta_of(source)["license"]
        s["archive_sha256"] = s1.meta_of(source)["sha256"]
        bank: dict[str, Any] = {"songs": len(songs[source]),
                                "classification": "règle de vote rules.json" if source in s1.CLASSIFIED else "étiquette native de la source"}
        cs = sorted(confs[source])
        if cs:
            bank["confidence"] = {"min": cs[0], "median": cs[len(cs) // 2], "mean": sum(cs) / len(cs), "share_ge_0_8": sum(c >= 0.8 for c in cs) / len(cs)}
        s["bank"] = bank
        sources[source] = s
    return {"style": STYLE, "profile": PROFILE, "tier": "E1", "sources": sources, "version": s1.BANK_VERSION, "rules_version": s1.RULES["version"],
            "reliability_rule": __import__("harmonium_lab.styles.measure", fromlist=["RELIABILITY_RULE"]).RELIABILITY_RULE, "limits": []}


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--refresh", action="store_true", help="refaire le cache des pièces")
    ap.add_argument("--base-out", type=Path, default=None, help="écrit aussi reggae.json (style entier) dans ce dossier")
    args = ap.parse_args()
    pool = load_pool(args.refresh)
    refs, summary, motifs = measure(pool)
    for sub, data in refs.items():
        write_json(OUT / f"reggae_{sub}.json", data)
    write_json(OUT / "reggae-sous-styles.json", summary)
    write_json(OUT / "reggae-motifs.json", {
        "version": VERSION,
        "note": "motifs d'une mesure de 16 pas vus dans au moins 2 pièces de la banque ; part = part des mesures du sous-style",
        "groupes": {k: motifs[k].summary() for k in SUB_STYLES},
    })
    if args.base_out is not None:
        write_json(args.base_out / "reggae.json", base_reference(pool))
    print(json.dumps(summary["pieces_by_source"], ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
