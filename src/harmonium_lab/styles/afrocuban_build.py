"""021, L1 : régénère `references/styles/afrocuban_<sous_style>.json` et les manifestes des sources ajoutées.

Usage : `python -m harmonium_lab.styles.afrocuban_build` (cache vérifié avant lecture) ; `--fetch` télécharge les
sources absentes ; `--offline` refuse tout accès réseau. `make afrocuban-measures` lance la même commande.

Entrée : les archives de `corpus/<source>/raw/` (cache gitignoré, souvent un lien vers `~/orca/harmonium-cache/`).
Sortie versionnée : un JSON par sous-style au schéma de `references/styles/afrocuban.json` (basse, comping, batterie,
mise en place, tempo) plus `clave`, `latin_percussion`, `tumbao` et `tempo_sources` ; la liste des verdicts de
classement (identifiants, règle, tempo : ni titre ni note) ; les manifestes (`manifest.jsonl` + `VERSION`) des sources
nouvelles. Aucun MIDI, audio ni annotation ne sort de `corpus/*/raw/` (principe VII).
"""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any, Callable

from ..backing.corpus_cache import ROOT, fetch, open_verified, write_json, write_jsonl, write_version
from ..trad.download import Fetcher
from . import build as s1
from .afrocuban import (
    SUB_STYLES,
    LatinPercAcc,
    TumbaoAcc,
    decide,
    detect_clave,
    pooled_tempo,
    source_reliability,
)
from .core import Piece, attacks, detect_feel
from .harmony import infer_chords
from .measure import RELIABILITY_RULE, drum_role, pcts, share
from .bank import labels as bank_labels
from .sources import iemp, latin_pool, lmd, tempo_only

VERSION = "L1-021-1"
PROFILE = "gmd_afrocuban"
OUT = ROOT / "references" / "styles"

G2G_ARCHIVE = "groove2groove-data-v1.0.0.tar.gz"
G2G_URL = "https://zenodo.org/records/3958000/files/groove2groove-data-v1.0.0.tar.gz"
G2G_SHA256 = "b4ef60b8d0cf5c510868c1b10d560432a5412f809d47f51a092582158cb41c09"
"""Groove2Groove (Cífka, Şimşekli, Richard 2020 ; Zenodo 3958000, CC BY-NC 4.0) : cache et manifeste sont ceux de L2
(`corpus/groove2groove/`) ; L1 ne lit que l'archive, après vérification de l'empreinte."""

NEW_SOURCES: dict[str, dict[str, str]] = {
    "lmd-clean": {
        "url": "http://hog.ee.columbia.edu/craffel/lmd/clean_midi.tar.gz",
        "archive": "clean_midi.tar.gz",
        "license": "CC-BY-4.0 (compilation ; droits des œuvres non garantis)",
        "license_url": "https://colinraffel.com/projects/lmd/#license",
        "sha256": "de1bb64cbc0cf35545a05b5c3e786aa6890cfa144edffc4b827ff41bf8c33dc5",
    },
    "msd-metadata": {
        "url": "http://labrosa.ee.columbia.edu/millionsong/sites/default/files/AdditionalFiles/track_metadata.db",
        "archive": "track_metadata.db",
        "license": "licence non publiée (Million Song Dataset, métadonnées)",
        "license_url": "http://millionsongdataset.com/pages/getting-dataset/",
        "sha256": "a29aff0bca1ccac8a9ba699ba6f4d41509a64ced6d6dcfd5573567244db375b4",
    },
    "extballroom": {
        "url": tempo_only.EXTENDED_BALLROOM["url"],
        "archive": tempo_only.EXTENDED_BALLROOM["archive"],
        "license": tempo_only.EXTENDED_BALLROOM["license"],
        "license_url": tempo_only.EXTENDED_BALLROOM["license_url"],
        "sha256": "fb3e3ce841831a4ee3ac0774083318bd0e52a24856bb96ce03d9bff24cd92773",
    },
    "salsa-beats": {
        "url": tempo_only.SALSA["url"],
        "archive": tempo_only.SALSA["archive"],
        "license": tempo_only.SALSA["license"],
        "license_url": tempo_only.SALSA["license_url"],
        "md5": tempo_only.SALSA["md5"],
        "sha256": "ecad34d1866454905d1a470a624f8fddfef94d07aa31d8f8a84a8f51a050967c",
    },
}
"""Sources à fichier unique ajoutées par L1 ; les empreintes sont celles du premier téléchargement (2026-12-06), vérifiées
contre le MD5 publié quand il existe."""

MIDI_ARCHIVES = {
    "midiman_melody_kit_1.0_2015-06": "https://archive.org/details/midiman_melody_kit_1.0_2015-06",
    "midi-collection_202407": "https://archive.org/details/midi-collection_202407",
}
SELECTION_KEYWORDS = (
    r"cha[ _.-]?cha|chacha|mambo|bolero|guajira|guaracha|songo|mozambique|timba\b|montuno|rumba|guaguanc|salsa|"
    r"habanera|danzon|cuban|havana|latin"
)
"""Mots du nom de fichier qui font extraire un membre des gros ZIP distants (large : le classement tranche ensuite)."""

PROXY_SOURCES = {"salsa": "son"}
"""Proxy → sous-style dont il alimente le fichier (étiqueté `proxy`, jamais mêlé au sous-style)."""

# --- Sources ----------------------------------------------------------------------------------


def raw(source: str) -> Path:
    return ROOT / "corpus" / source / "raw"


def ensure_single(source: str, offline: bool) -> Path:
    meta = NEW_SOURCES[source]
    dest = raw(source) / meta["archive"]
    if offline:
        return open_verified(dest, meta["sha256"])
    return fetch(meta["url"], dest, meta["sha256"], fetcher=Fetcher())


def fetch_iemp(dest: Path) -> None:
    """Annotations IEMP depuis l'API publique d'OSF (nœud `sfxa2`) : onsets sélectionnés, métrique et documents."""
    import urllib.request

    def get(url: str) -> Any:
        with urllib.request.urlopen(url, timeout=60) as response:
            return json.load(response)

    def walk(url: str | None, prefix: str) -> None:
        while url:
            page = get(url)
            for item in page["data"]:
                attrs = item["attributes"]
                if attrs["kind"] == "folder":
                    if attrs["name"] in ("Media", "Sample"):
                        continue
                    walk(item["relationships"]["files"]["links"]["related"]["href"], prefix + attrs["name"] + "/")
                    continue
                name = attrs["name"]
                if "OptFlow" in name or name.endswith((".wav", ".mp4")):
                    continue
                target = dest / (prefix + name)
                if target.exists():
                    continue
                target.parent.mkdir(parents=True, exist_ok=True)
                urllib.request.urlretrieve(item["links"]["download"], target)
            url = page["links"].get("next")

    walk("https://api.osf.io/v2/nodes/sfxa2/files/osfstorage/", "")


def fetch_midi_archives(dest: Path) -> None:
    """Membres des ZIP d'Internet Archive dont le nom contient un mot de `SELECTION_KEYWORDS` (lecture partielle par
    requêtes d'intervalle : les ZIP complets ne sont pas téléchargés) ; `members.json` garde l'empreinte de chaque membre."""
    import re
    import urllib.parse
    import urllib.request

    from remotezip import RemoteZip

    keyword = re.compile(SELECTION_KEYWORDS, re.I)
    rows: list[dict[str, Any]] = []
    tmp = dest.with_name(dest.name + ".partial")
    tmp.mkdir(parents=True, exist_ok=True)
    for item in MIDI_ARCHIVES:
        meta = json.load(urllib.request.urlopen(f"https://archive.org/metadata/{item}", timeout=60))
        for f in meta["files"]:
            name = f["name"]
            if not name.endswith(".zip") or any(s in name for s in ("Classical", "Metal_Rock", "TV_Themes", "Ragtime")):
                continue
            url = f"https://archive.org/download/{item}/{urllib.parse.quote(name)}"
            with RemoteZip(url) as z:
                chosen = [
                    i.filename
                    for i in z.infolist()
                    if not i.is_dir()
                    and i.filename.lower().endswith((".mid", ".midi", ".kar"))
                    and (keyword.search(i.filename.rsplit("/", 1)[-1]) or "MidiStudio/Latin/" in i.filename)
                ]
                for member in chosen:
                    data = z.read(member)
                    out = tmp / name.replace(".zip", "") / member
                    out.parent.mkdir(parents=True, exist_ok=True)
                    out.write_bytes(data)
                    rows.append(
                        {
                            "item": item,
                            "zip": name,
                            "zip_md5": f.get("md5"),
                            "zip_size": int(f.get("size", 0)),
                            "member": member,
                            "sha256": hashlib.sha256(data).hexdigest(),
                            "size": len(data),
                        }
                    )
    (tmp / "members.json").write_text(json.dumps(rows, ensure_ascii=False, indent=1), encoding="utf-8")
    tmp.rename(dest)


def ensure_all(fetch_missing: bool) -> None:
    offline = not fetch_missing
    s1.ensure("lmd", offline)
    s1.ensure("msd-genres", offline)
    s1.ensure("gmd", offline)
    s1.ensure_extras("lmd", offline)
    s1.ensure_extras("msd-genres", offline)
    for source in NEW_SOURCES:
        ensure_single(source, offline)
    g2g = raw("groove2groove") / G2G_ARCHIVE
    if offline:
        open_verified(g2g, G2G_SHA256)
    else:
        fetch(G2G_URL, g2g, G2G_SHA256, fetcher=Fetcher())
    if not (raw("iemp-css") / "Annotations").is_dir():
        if offline:
            raise FileNotFoundError("iemp-css absent (relancer avec --fetch)")
        fetch_iemp(raw("iemp-css"))
    if not (raw("midi-archives") / "members.json").is_file():
        if offline:
            raise FileNotFoundError("midi-archives absent (relancer avec --fetch)")
        fetch_midi_archives(raw("midi-archives"))
    for name, sha in iemp.DOC_FILES.items():
        open_verified(raw("iemp-css") / name, sha)


def write_manifests(counts: dict[str, Any]) -> None:
    """Manifestes des sources ajoutées par L1 (URL, licence, SHA256 ; ni titre ni chemin de pièce)."""
    for source, meta in NEW_SOURCES.items():
        path = raw(source) / meta["archive"]
        text = write_jsonl(
            ROOT / "corpus" / source / "manifest.jsonl",
            [
                {
                    "archive": meta["archive"],
                    "url": meta["url"],
                    "sha256": meta["sha256"],
                    "md5_published": meta.get("md5"),
                    "license": meta["license"],
                    "license_url": meta["license_url"],
                    "size_bytes": path.stat().st_size,
                }
            ],
        )
        write_version(
            ROOT / "corpus" / source / "VERSION",
            {
                "source": source,
                "url": meta["url"],
                "sha256": meta["sha256"],
                "license": meta["license"],
                "subset": json.dumps(counts.get(source, {}), sort_keys=True, ensure_ascii=False),
            },
            text,
        )
    # IEMP : un manifeste par fichier lu (SHA256 publiés par OSF, vérifiés avant lecture).
    rows = []
    for number, files in sorted(iemp.FILES.items()):
        for kind in ("onsets", "metre"):
            rows.append(
                {
                    "archive": files[kind],
                    "url": iemp.OSF_NODE,
                    "sha256": files[f"{kind}_sha256"],
                    "license": iemp.LICENSE,
                    "license_url": iemp.LICENSE_URL,
                    "size_bytes": (raw("iemp-css") / files[kind]).stat().st_size,
                }
            )
    for name, sha in sorted(iemp.DOC_FILES.items()):
        rows.append(
            {
                "archive": name,
                "url": iemp.OSF_NODE,
                "sha256": sha,
                "license": iemp.LICENSE,
                "license_url": iemp.LICENSE_URL,
                "size_bytes": (raw("iemp-css") / name).stat().st_size,
            }
        )
    text = write_jsonl(ROOT / "corpus" / "iemp-css" / "manifest.jsonl", rows)
    write_version(
        ROOT / "corpus" / "iemp-css" / "VERSION",
        {
            "source": "iemp-css",
            "url": iemp.OSF_NODE,
            "sha256": hashlib.sha256(json.dumps([r_["sha256"] for r_ in rows]).encode()).hexdigest(),
            "license": iemp.LICENSE,
            "subset": json.dumps(counts.get("iemp-css", {}), sort_keys=True),
        },
        text,
    )
    # Archives MIDI : une ligne par ZIP source ; l'empreinte du lot est celle des empreintes triées de ses membres.
    members = json.loads((raw("midi-archives") / "members.json").read_text(encoding="utf-8"))
    by_zip: dict[tuple[str, str], list[dict[str, Any]]] = defaultdict(list)
    for row in members:
        by_zip[(row["item"], row["zip"])].append(row)
    rows = []
    for (item, name), group in sorted(by_zip.items()):
        rows.append(
            {
                "archive": name,
                "url": f"https://archive.org/download/{item}/{name}",
                "item": item,
                "zip_md5_published": group[0].get("zip_md5"),
                "zip_size_bytes": group[0].get("zip_size"),
                "members_extracted": len(group),
                "members_digest_sha256": hashlib.sha256("".join(sorted(g["sha256"] for g in group)).encode()).hexdigest(),
                "license": "inconnue (MIDI de provenance variée, droits des œuvres non garantis ; statistiques seules)",
                "license_url": MIDI_ARCHIVES[item],
            }
        )
    text = write_jsonl(ROOT / "corpus" / "midi-archives" / "manifest.jsonl", rows)
    write_version(
        ROOT / "corpus" / "midi-archives" / "VERSION",
        {
            "source": "midi-archives",
            "url": " ; ".join(MIDI_ARCHIVES.values()),
            "sha256": hashlib.sha256("".join(sorted(m["sha256"] for m in members)).encode()).hexdigest(),
            "license": "inconnue (statistiques seules)",
            "subset": json.dumps(counts.get("midi-archives", {}), sort_keys=True),
        },
        text,
    )


# --- Classement et mesures ------------------------------------------------------------------------


class Bucket:
    """Accumulateurs d'un couple (sous-style, source, proxy)."""

    def __init__(self) -> None:
        self.acc = s1.Acc()
        self.perc = LatinPercAcc()
        self.tumbao = TumbaoAcc()
        self.clave: Counter[str] = Counter()
        self.tiers: Counter[str] = Counter()
        self.hints: Counter[str] = Counter()
        self.pieces = 0
        self.tempos: list[float] = []
        self.clave_f1: list[float] = []
        self.vendor_styles: dict[str, dict[str, Any]] = {}

    def add(self, piece: Piece, tier: str | None, hints: tuple[str, ...]) -> None:
        self.pieces += 1
        if piece.bpm:
            self.tempos.append(piece.bpm * piece.tempo_scale)
        style = piece.notes.get("biab_style")
        if style:
            row = self.vendor_styles.setdefault(style, {"files": 0, "tempo": piece.bpm * piece.tempo_scale if piece.bpm else None})
            if piece.tempo_scale != 1.0 and "tempo_editor" not in row:
                row["tempo_editor"] = piece.bpm
            row["files"] += 1
        if tier:
            self.tiers[tier] += 1
        for h in hints:
            self.hints[h] += 1
        self.acc.add(piece)
        self.perc.add(piece)
        self.tumbao.add(piece)
        clave = detect_clave(piece.drums, piece.beats_per_bar)
        if clave is not None:
            self.clave[clave.key] += 1
            self.clave_f1.append(clave.f1)
        else:
            self.clave["aucune"] += 1


def prepare(piece: Piece, infer: bool) -> None:
    """Accords inférés (comme S1 pour LMD) et feel détecté avant toute mesure."""
    if infer and piece.chords is None and piece.comp and piece.bass:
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


def bucket_entry(bucket: Bucket, source: str, proxy: str | None) -> dict[str, Any]:
    # Les MIDI d'amateurs (LMD, LMD clean, archives) passent par la branche `lmd` de `Acc.summary` : fiabilité plafonnée à « juste ».
    entry: dict[str, Any] = bucket.acc.summary("gmd" if source == "gmd" else "lmd")
    meta = s1.SOURCES
    if source == "lmd":
        entry["license"], entry["archive_sha256"] = meta["lmd"]["license"], meta["lmd"]["sha256"]
    elif source == "gmd":
        entry["license"], entry["archive_sha256"] = meta["gmd"]["license"], meta["gmd"]["sha256"]
    elif source == "groove2groove":
        entry["license"] = "CC-BY-NC-4.0 (README de l'archive ; Zenodo 3958000)"
        entry["archive_sha256"] = G2G_SHA256
    else:
        n = NEW_SOURCES.get("lmd-clean" if source == "lmd_clean" else "")
        entry["license"] = n["license"] if n else "inconnue (MIDI de provenance variée ; statistiques seules)"
        entry["archive_sha256"] = n["sha256"] if n else "voir corpus/midi-archives/manifest.jsonl"
    entry["source"] = source
    entry["proxy"] = proxy
    entry["selection"] = {
        "pieces_accepted": bucket.pieces,
        "evidence_tiers": dict(sorted(bucket.tiers.items())),
        "hints": dict(sorted(bucket.hints.items())),
    }
    perc = bucket.perc.summary()
    if perc["roles"]:
        entry["latin_percussion"] = perc
    if bucket.tumbao.pieces:
        entry["tumbao"] = bucket.tumbao.summary()
    entry["clave"] = {
        "detected": dict(sorted(bucket.clave.items())),
        "median_f1": pcts(bucket.clave_f1) if bucket.clave_f1 else None,
        "direction_note": "sens relatif à la première mesure du fichier (convention de fichier, pas vérité musicale) ; "
        "claves GM 75, à défaut wood-blocks 76-77 puis cross-stick 37 ; F1 exact sur le cycle de deux mesures",
    }
    entry["tempo_bpm_pieces"] = pooled_tempo(bucket.tempos)
    if bucket.vendor_styles:
        entry["vendor_styles"] = {
            "styles": {k: v for k, v in sorted(bucket.vendor_styles.items())},
            "tempo_bpm_by_style": pooled_tempo([v["tempo"] for v in bucket.vendor_styles.values()]),
            "note": "styles Band-in-a-Box (éditeur PG Music) : le tempo est celui du style ; une série par style, pas par fichier "
            "(les splits val/test/itest de Groove2Groove donnent 60 fichiers à quelques styles)",
        }
    return entry


def load_best(path: Path) -> dict[str, tuple[str, float]]:
    """Meilleur MIDI apparié par `TR…` (score ≥ `lmd.MIN_MATCH_SCORE`) : le classement afro-cubain (L1) n'en prend qu'un."""
    best = {}
    for tid, cands in json.loads(path.read_text()).items():
        md5, score = max(cands.items(), key=lambda kv: kv[1])
        if score >= lmd.MIN_MATCH_SCORE:
            best[tid] = (md5, score)
    return best


def lmd_labels() -> tuple[dict, dict, dict]:
    best = load_best(raw("lmd") / "match_scores.json")
    tags = bank_labels.load_lastfm(raw("msd-genres") / "lastfm_tags.db", set(best))
    titles = latin_pool.title_meta(raw("msd-metadata") / "track_metadata.db", set(best))
    return best, tags, titles


def classify_pool(
    observer: Callable[[tuple[str, str, str | None], Piece], None] | None = None,
) -> tuple[dict[tuple[str, str, str | None], Bucket], list[dict[str, Any]], dict[str, Counter]]:
    """Classe tout le pool (règle L1). `observer((sous-style, source, proxy), pièce)` voit chaque pièce acceptée (accords prêts)."""
    buckets: dict[tuple[str, str, str | None], Bucket] = defaultdict(Bucket)
    rows: list[dict[str, Any]] = []
    stats: dict[str, Counter] = defaultdict(Counter)
    seen: set[str] = set()
    best, tags, titles = lmd_labels()
    g2g_archive = open_verified(raw("groove2groove") / G2G_ARCHIVE, G2G_SHA256)
    streams = (
        ("lmd", latin_pool.lmd_matched(raw("lmd") / "lmd_matched.tar.gz", best, titles, tags)),
        ("lmd_clean", latin_pool.lmd_clean(raw("lmd-clean") / "clean_midi.tar.gz")),
        ("midi_archives", latin_pool.midi_archives(raw("midi-archives"))),
        ("groove2groove", latin_pool.groove2groove(g2g_archive, latin_pool.g2g_styles(g2g_archive))),
    )
    for source, stream in streams:
        for cand in stream:
            stats[source]["candidats_designes"] += 1
            if cand.sha256 in seen:
                stats[source]["doublon_exact"] += 1
                continue
            seen.add(cand.sha256)
            piece = cand.piece
            if piece is None:
                stats[source]["extraction_refusee"] += 1
                rows.append({"source": source, "id": cand.public_id, "sha256": cand.sha256, "verdict": "extraction_refusee"})
                continue
            decision = decide(
                cand.titles, cand.tags, piece.beats_per_bar, piece.compound, piece.bpm, check_tempo=source != "groove2groove"
            )
            stats[source][decision.rule] += 1
            clave = detect_clave(piece.drums, piece.beats_per_bar)
            if clave is not None and source == "groove2groove":
                # Styles Band-in-a-Box dont la clave tient en une mesure : l'éditeur compte au double du tempo (L1 § 3) ; les
                # MIDI d'amateurs n'ont pas cette convention (un « 1 mesure » y est un artefact du détecteur : 366 BPM).
                piece.tempo_scale = 2.0 / clave.bars_per_cycle
            rows.append(
                {
                    "source": source,
                    "id": cand.public_id,
                    "sha256": cand.sha256,
                    "verdict": decision.rule,
                    "sub_style": decision.sub_style,
                    "proxy": decision.proxy,
                    "tier": decision.tier,
                    "evidence": list(decision.evidence),
                    "bpm": round(piece.bpm, 1) if piece.bpm else None,
                    "beats_per_bar": piece.beats_per_bar,
                    "bars": piece.n_bars,
                    "roles": [r_ for r_, present in (("bass", piece.bass), ("comp", piece.comp), ("drums", piece.drums)) if present],
                    "clave": clave.key if clave else None,
                    "hints": list(cand.hints),
                    **({"tempo_scale": piece.tempo_scale} if piece.tempo_scale != 1.0 else {}),
                }
            )
            if decision.sub_style is None and decision.proxy is None:
                continue
            if decision.proxy is not None and source == "groove2groove":
                # « (Salsa) » est une famille d'éditeur (conga, cumbia, merengue, bomba, plena…), pas un son : pas un proxy du son.
                stats[source]["proxy_non_retenu"] += 1
                continue
            prepare(piece, infer=True)
            sub = decision.sub_style or PROXY_SOURCES[decision.proxy]  # type: ignore[index]
            proxy = decision.proxy
            buckets[(sub, source, proxy)].add(piece, decision.tier, cand.hints)
            if observer is not None:
                observer((sub, source, proxy), piece)
    for sub, proxy, piece in latin_pool.gmd_pieces(raw("gmd") / s1.SOURCES["gmd"]["archive"]):
        prepare(piece, infer=False)
        buckets[(sub, "gmd", proxy)].add(piece, None, ())
        stats["gmd"][f"{sub}"] += 1
    return buckets, rows, stats


def tempo_only_sources() -> dict[str, dict[str, dict[str, Any]]]:
    """Tempo par sous-style depuis les sources audio sans notes."""
    eb = tempo_only.ballroom_tempos(raw("extballroom") / NEW_SOURCES["extballroom"]["archive"])
    salsa = tempo_only.salsa_tempos(raw("salsa-beats") / NEW_SOURCES["salsa-beats"]["archive"])
    return {
        "cha_cha": {
            "extended_ballroom_chacha": tempo_only.tempo_summary(
                eb["Chacha"], "pistes de cha-cha-chá de danse de salon (Extended Ballroom v1.1, bpm scrapé puis corrigé, doublons exclus)"
            )
        },
        "bolero": {
            "extended_ballroom_rumba": {
                **tempo_only.tempo_summary(
                    eb["Rumba"],
                    "PROXY : rumba de danse de salon (américaine, internationale et divers confondus) ; la rumba internationale "
                    "danse un tempo proche du bolero, mais ce n'est pas un enregistrement de bolero",
                ),
                "proxy": "rumba_de_salon",
            }
        },
        "son": {
            "extended_ballroom_salsa": {
                **tempo_only.tempo_summary(eb["Salsa"], "PROXY : salsa de danse de salon (47 pistes)"),
                "proxy": "salsa",
            },
            "salsa_beat_dataset": {
                **tempo_only.tempo_summary(
                    salsa,
                    "PROXY : salsa, pulsation annotée par les auteurs (médiane des intervalles) ; comptage de la pulsation de danse",
                ),
                "proxy": "salsa",
            },
        },
    }


def iemp_by_substyle() -> dict[str, dict[str, Any]]:
    songs = [iemp.load_song(raw("iemp-css"), n) for n in sorted(iemp.FILES)]
    groups: dict[str, list[iemp.Song]] = {"son": [], "rumba": []}
    for song in songs:
        groups["rumba" if song.form == "rumba" else "son"].append(song)
    out = {}
    for sub, group in groups.items():
        if not group:
            continue
        data = iemp.measure(group)
        cycles = sum(len(s.cycles) for s in group)
        data["reliability"] = source_reliability(len(group), 1, cycles * 2, cap="juste")
        data["reliability_note"] = (
            "7 musiciens d'un seul groupe, une séance, 5 morceaux de studio ; volume en mesures = 2 × cycles annotés"
        )
        data.update(
            {
                "source": "iemp-css",
                "proxy": None if sub == "son" else "rumba_et_salsa",
                "license": iemp.LICENSE,
                "archive_sha256": "voir corpus/iemp-css/manifest.jsonl",
                "bars_non_empty": cycles * 2,
            }
        )
        out[sub] = data
    return out


def write_outputs(
    buckets: dict[tuple[str, str, str | None], Bucket],
    rows: list[dict[str, Any]],
    stats: dict[str, Counter],
) -> list[str]:
    tempos = tempo_only_sources()
    iemps = iemp_by_substyle()
    written = []
    for sub in SUB_STYLES:
        sources: dict[str, Any] = {}
        for (bsub, source, proxy), bucket in sorted(buckets.items(), key=lambda kv: (kv[0][0], kv[0][1], kv[0][2] or "")):
            if bsub != sub:
                continue
            key = source if proxy is None else f"{source}:{proxy}"
            sources[key] = bucket_entry(bucket, source, proxy)
        if sub in iemps:
            sources["iemp-css" if iemps[sub]["proxy"] is None else "iemp-css:rumba_et_salsa"] = iemps[sub]
        tempo_sources = tempos.get(sub, {})
        if not sources and not tempo_sources:
            continue
        data: dict[str, Any] = {
            "style": "afrocuban",
            "sub_style": sub,
            "profile": PROFILE,
            "sources": sources,
            "tempo_sources": tempo_sources,
            "version": VERSION,
            "reliability_rule": RELIABILITY_RULE,
            "limits": limits_for(sub, sources, tempo_sources),
        }
        write_json(OUT / f"afrocuban_{sub}.json", data)
        written.append(sub)
    rows.sort(key=lambda r_: (r_["source"], r_["id"]))
    write_jsonl(OUT / "afrocuban-l1-classification.jsonl", rows)
    summary = {
        "version": VERSION,
        "rule": "voir src/harmonium_lab/styles/afrocuban.py : decide()",
        "tempo_window": {k: list(v) for k, v in __import__("harmonium_lab.styles.afrocuban", fromlist=["x"]).TEMPO_WINDOW.items()},
        "verdicts_by_source": {k: dict(sorted(v.items())) for k, v in sorted(stats.items())},
        "sub_styles_written": written,
    }
    write_json(OUT / "afrocuban-l1-selection.json", summary)
    return written


def limits_for(sub: str, sources: dict[str, Any], tempo_sources: dict[str, Any]) -> list[str]:
    limits: list[str] = []
    direct = {k: v for k, v in sources.items() if v.get("proxy") is None}
    for part, label in (("bass", "basse"), ("comp", "comping"), ("drums", "batterie")):
        good = [k for k, v in direct.items() if part in v and v[part]["reliability"] == "assez"]
        if not good:
            limits.append(f"{label} : aucune source directe « assez » ; ne pas calibrer un profil sur un proxy")
    if not any(k.startswith("iemp") for k in sources) and not any("latin_percussion" in v for v in sources.values()):
        limits.append("percussion latine : aucune source mesurée pour ce sous-style")
    if not sources:
        limits.append("aucune pièce symbolique ; tempo seul (sources audio)")
    return limits


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--fetch", action="store_true", help="télécharger les sources absentes")
    args = parser.parse_args()
    ensure_all(args.fetch)
    buckets, rows, stats = classify_pool()
    counts: dict[str, Any] = {
        "lmd-clean": dict(stats["lmd_clean"]),
        "midi-archives": dict(stats["midi_archives"]),
        "iemp-css": {"songs": len(iemp.FILES)},
    }
    write_manifests(counts)
    written = write_outputs(buckets, rows, stats)
    print("L1:", ", ".join(written), file=sys.stderr)


if __name__ == "__main__":
    main()
