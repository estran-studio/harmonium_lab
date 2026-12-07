"""`python -m harmonium_lab.judge run|report` (voir `Makefile`, cible `judge`)."""

from __future__ import annotations

import argparse
from pathlib import Path


def main() -> None:
    ap = argparse.ArgumentParser(prog="harmonium_lab.judge", description=__doc__)
    sub = ap.add_subparsers(dest="cmd", required=True)
    r = sub.add_parser("run", help="rend et classe les clips (moteur, couches, références) ; reprenable")
    r.add_argument("--engine-dir", default="../harmonium")
    r.add_argument("--engine-bin", default=None, help="harmonium-cli compilé (défaut : <moteur>/target/release/harmonium-cli)")
    r.add_argument("--soundfont", default=None, help="défaut : <moteur>/assets/GeneralUser-GS.sf2")
    r.add_argument("--work", default="target/judge", help="dossier de travail (clips, manifestes) ; gitignoré")
    r.add_argument("--seeds", type=int, default=16)
    r.add_argument("--bars", type=int, default=32)
    r.add_argument("--ablation-seeds", type=int, default=8)
    r.add_argument("--ablation-refs", type=int, default=8)
    r.add_argument("--only", action="append", help="clé (`gmd_afrocuban:son`) ou profil ; répétable")
    r.add_argument("--force", action="store_true", help="refait les manifestes (les clips restent en cache)")
    a = sub.add_parser("anchors", help="classe les enregistrements libres de Commons (repère absolu) ; télécharge au besoin")
    a.add_argument("--work", default="target/judge")
    a.add_argument("--engine-id", default=None)
    p = sub.add_parser("report", help="calcule les mesures, écrit references/judge/*.json et README.md")
    p.add_argument("--work", default="target/judge")
    p.add_argument("--engine-id", default=None, help="sous-dossier de travail (défaut : le plus récent)")
    p.add_argument("--out", default="references/judge")
    args = ap.parse_args()
    if args.cmd == "run":
        from .run import run

        run(args)
    elif args.cmd == "anchors":
        from . import anchors
        from .model import Maest
        from .report import latest_work

        anchors.classify_all(Maest(), latest_work(Path(args.work), args.engine_id) / "anchors.json")
    else:
        from .report import report

        report(Path(args.work), args.engine_id, Path(args.out))


if __name__ == "__main__":
    main()
