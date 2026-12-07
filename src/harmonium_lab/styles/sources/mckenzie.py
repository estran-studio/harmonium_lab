"""Doug McKenzie Jazz Piano (https://bushgrafts.com/midi/) : ~300 MIDI de piano jazz (standards).

Site personnel d'un pianiste ; `robots.txt` autorise le parcours. **Droits des interprétations et des
arrangements réservés à l'auteur** : téléchargement poli (0,3 s entre requêtes) vers le cache gitignoré,
seules des statistiques sortent. Nom du fichier, titre de la page et genre du site (`sl` = jazz) donnent
l'étiquette ; swing, ballade, valse, bossa se séparent par mètre, tempo et feel (`bank.rules`).
Beaucoup de fichiers sont du piano seul (comping et mélodie dans la même piste, comme JTD : voicings
prudents) ; les fichiers « trio » ajoutent une basse et une batterie GM. SHA256 épinglé au premier
téléchargement dans `corpus/mckenzie/manifest.jsonl`, vérifié à chaque lecture.
"""

from __future__ import annotations

import hashlib
import json
import re
import urllib.parse
from pathlib import Path
from typing import Iterator

from ...backing.corpus_cache import DigestError, sha256_file
from ...trad.download import Fetcher
from ..bank.rules import Decision, Physical, Signals, decide, load_rules
from ..core import Piece
from .lmd import extract

PAGE = "https://bushgrafts.com/midi/"
LINK = re.compile(r'<a href="(https://www\.bushgrafts\.com/jazz/[^"]+\.mid)"[^>]*>([^<]*)</a>', re.I)


def listing(html: str) -> list[tuple[str, str]]:
    seen: dict[str, str] = {}
    for url, title in LINK.findall(html):
        seen.setdefault(url, re.sub(r"\s+", " ", title).strip())
    return sorted(seen.items())


def fetch_all(raw: Path, manifest: Path, offline: bool) -> list[dict]:
    """Télécharge (ou vérifie) les MIDI ; renvoie les lignes du manifeste `{file, url, sha256, size}` (pas de titre : lus dans `raw/midi.html`)."""
    if manifest.exists():
        rows = [json.loads(line) for line in manifest.read_text().splitlines() if line.strip()]
        fetcher = Fetcher(offline=offline)
        for r in rows:
            dest = raw / "files" / r["file"]
            fetcher.get(r["url"], dest)
            if sha256_file(dest) != r["sha256"]:
                raise DigestError(f"SHA256 différent pour {dest} (attendu {r['sha256']})")
        return rows
    if offline:
        raise FileNotFoundError(f"{manifest} absent : première récupération impossible hors ligne")
    fetcher = Fetcher()
    page = fetcher.get(PAGE, raw / "midi.html")
    rows = []
    for url, _title in listing(page.read_text(encoding="utf-8", errors="replace")):
        name = urllib.parse.unquote(url.rsplit("/", 1)[-1])
        stem = hashlib.sha1(url.encode()).hexdigest()[:10]
        file = f"{stem}-{re.sub(r'[^A-Za-z0-9._-]+', '_', name)}"
        dest = fetcher.get(url, raw / "files" / file)
        rows.append({"file": file, "url": url, "sha256": sha256_file(dest), "size": dest.stat().st_size})
    return rows


def pieces(raw: Path, rows: list[dict], journal: list[dict] | None = None) -> Iterator[Piece]:
    rules = load_rules()
    titles = dict(listing((raw / "midi.html").read_text(encoding="utf-8", errors="replace")))
    for r in rows:
        sig = Signals(sl={"jazz"}, ti=titles.get(r["url"], ""))

        def decide_fn(phys: Physical, text: str, sig: Signals = sig) -> Decision:
            sig.mx = text
            return decide(sig, phys, rules)

        piece, row = extract((raw / "files" / r["file"]).read_bytes(), r["file"][:10], decide_fn, source="mckenzie")
        if journal is not None:
            journal.append(row)
        if piece is not None:
            yield piece
