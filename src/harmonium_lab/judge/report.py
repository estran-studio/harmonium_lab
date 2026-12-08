"""021/L4 — `references/judge/<cible>.json` (une par style) et `README.md` (synthèse, un chapitre par style, méthode)."""

from __future__ import annotations

import hashlib
import json
import platform
from pathlib import Path

from . import analysis, score
from .audio import RENDER_GAIN, RENDER_RATE, TARGET_RMS, fluidsynth_version
from .model import MODEL_ID, MODEL_LICENSE, MODEL_PAPER, cache_root
from .targets import BY_KEY, LAYER_LABELS, TARGETS

VERDICT_ORDER = {"passe": 0, "limite": 1, "échoue": 2, "non concluant": 3}
SHORT = lambda s: s.split("---", 1)[-1]  # noqa: E731


def latest_work(root: Path, engine_id: str | None) -> Path:
    if engine_id:
        return root / engine_id
    dirs = sorted((d for d in root.iterdir() if (d / "manifest").is_dir()), key=lambda d: d.stat().st_mtime)
    if not dirs:
        raise SystemExit(f"aucun rendu dans {root} : lance `python -m harmonium_lab.judge run` d'abord")
    return dirs[-1]


def model_manifest(work: Path) -> dict:
    snaps = sorted((cache_root() / "hf" / "hub" / f"models--{MODEL_ID.replace('/', '--')}" / "snapshots").glob("*"))
    weights = next(iter(snaps[-1].glob("model.safetensors")), None) if snaps else None
    import torch
    import transformers

    return {
        "model": MODEL_ID, "task": "genre_discogs400 (400 styles Discogs, multi-étiquette, sigmoïde)", "paper": MODEL_PAPER,
        "license": MODEL_LICENSE, "revision": snaps[-1].name if snaps else None,
        "weights_sha256": hashlib.sha256(weights.resolve().read_bytes()).hexdigest() if weights else None,
        "source": f"https://huggingface.co/{MODEL_ID}", "cache": str(cache_root()),
        "torch": torch.__version__, "transformers": transformers.__version__, "python": platform.python_version(),
        "fluidsynth": fluidsynth_version(),
        "render": {"rate_hz": RENDER_RATE, "fluidsynth_gain": RENDER_GAIN, "target_rms": TARGET_RMS},
        "window_s": 30, "hop_s": 15,
        "thresholds": {"pass_ratio": score.PASS_RATIO, "limit_ratio": score.LIMIT_RATIO, "min_ref_rank": score.MIN_REF_RANK,
                       "min_ref_auc": score.MIN_REF_AUC, "suspect_seed_share": score.SUSPECT_SEED_SHARE},
        "engine": json.loads((work / "engine.json").read_text(encoding="utf-8")),
    }


def pct(x: float) -> str:
    return f"{100 * x:.1f} %" if x >= 0.001 else f"{100 * x:.2f} %"


def unique_names(labels: list[str]) -> list[str]:
    """Nom court de style ; garde le genre (`Rock---Ska`) quand deux styles du lot portent le même nom court."""
    shorts = [SHORT(x) for x in labels]
    return [x.replace("---", " / ") if shorts.count(SHORT(x)) > 1 else SHORT(x) for x in labels]


def heard_str(heard: list[dict], k: int = 3) -> str:
    names = unique_names([h["label"] for h in heard[:k]])
    return ", ".join(f"{n} {h['p']:.2f}" for n, h in zip(names, heard[:k]))


def row(res: dict) -> str:
    t = BY_KEY[res["key"]]
    e, c = res["engine"], res["calibration"]
    cause = res["cause"]
    if cause.get("layer"):
        lay = res["layers"][cause["layer"]]
        fields = sorted({x for g in lay["l3_gaps"] for x in g["fields"]})
        layer = f"{LAYER_LABELS[cause['layer']]} ({cause['kind']})"
        field = ", ".join(f"`{x}`" for x in (fields or lay["profile_files"].split(" (")[0:1])[:3])
    else:
        layer, field = (cause.get("kind") or "—"), "—"
    name = t.sub_style and f"`{t.profile}` / **{t.sub_style}**" or f"`{t.profile}`"
    ratio = f"{c['ratio']:.3f} [{c['ratio_ci90'][0]:.3f} ; {c['ratio_ci90'][1]:.3f}]" if c else "—"
    return (f"| {name} | {pct(e['p_target']['mean'])} ± {pct(e['p_target']['std'])} | {e['rank_target']['median']:.0f} | "
            f"{pct(res['references']['p_target']['median']) if res['references']['n'] else '—'} (n = {res['references']['n']}) | {ratio} | "
            f"{fam_ratio(res)} | **{res['verdict']['label']}** | {heard_str(e['heard'])} | {layer} | {field} |")


def fam_ratio(res: dict) -> str:
    f = res["family"]
    return f"{f['ratio']:.2f}" if f.get("ratio") is not None else "—"


def gap_text(g: dict) -> str:
    vals = f"{g['generated']:.3g} contre {g['target']:.3g} ({g['nearest_source']}), " if g.get("generated") is not None and g.get("target") is not None else ""
    return f"{g['label']} ({vals}écart {g['gap']:.1f})"


def layer_table(res: dict) -> list[str]:
    out = ["| couche | notes (graine 1) | Δ P(cible) moteur | Δ logit moteur [IC90] | graines où couper aide | Δ logit références (médiane, n) | verdict | entendu sans la couche |",
           "|---|---:|---:|---:|---:|---:|---|---|"]
    for k, v in res["layers"].items():
        d, dl = v["engine_delta"], v["engine_delta_logit"]
        ref = v["ref_delta_logit_median"]
        flag = "**suspecte**" if v["suspect"] else "—"
        out.append(f"| {LAYER_LABELS[k]} | {v['n_notes_seed1']} | {d['mean']:+.4f} | {dl['mean']:+.2f} [{dl['ci90'][0]:+.2f} ; {dl['ci90'][1]:+.2f}] | "
                   f"{100 * dl['share_positive']:.0f} % | {('%+.2f' % ref) if ref is not None else '—'} (n = {v['ref_n']}) | {flag} | {heard_str(v['heard_without'], 2)} |")
    return out


def chapter(res: dict) -> str:
    t = BY_KEY[res["key"]]
    e, n, r, c, f = res["engine"], res["engine_native"], res["references"], res["calibration"], res["fad"]
    title = f"`{t.profile}` · sous-style `{t.sub_style}`" if t.sub_style else f"`{t.profile}`"
    L = [f"### {title}", ""]
    L.append(f"Cible : {' / '.join(t.target)} ; proches acceptés : {', '.join(SHORT(x) for x in t.close)}. Verdict : **{res['verdict']['label']}** — {res['verdict']['why']}.")
    L.append("")
    L.append(f"- **Moteur** ({e['n_seeds']} graines × {e['seconds_mean']:.0f} s, tempos {e['bpm']} BPM) : P(cible) {pct(e['p_target']['mean'])} ± {pct(e['p_target']['std'])} "
             f"(min {pct(e['p_target']['min'])}, max {pct(e['p_target']['max'])}) ; rang de la cible médian {e['rank_target']['median']:.0f}/400 "
             f"(meilleur {e['rank_target']['min']:.0f}, pire {e['rank_target']['max']:.0f}) ; avec les proches : P {pct(e['p_close']['mean'])}, rang médian {e['rank_close']['median']:.0f}.")
    L.append(f"- **Le modèle entend** (moyenne des graines) : {heard_str(e['heard'], 5)}. Part des graines où le style est premier : "
             + ", ".join(f"{SHORT(h['label'])} {100 * h['top1_share']:.0f} %" for h in e["heard"][:3]) + ".")
    if r["n"]:
        L.append(f"- **Références rendues à timbre égal** (n = {r['n']} ; sources {r['sources']} ; tempos {r['bpm']} BPM) : P(cible) médiane {pct(r['p_target']['median'])} "
                 f"(quartiles {pct(c['ref_q25'])}–{pct(c['ref_q75'])}) ; rang médian {r['rank_target']['median']:.0f} ; elles sont entendues : {heard_str(r['heard'], 5)}.")
        L.append(f"- **Calibration** : ratio {c['ratio']:.3f} (IC90 {c['ratio_ci90'][0]:.3f}–{c['ratio_ci90'][1]:.3f}) ; le moteur dépasse {100 * c['engine_pct_in_refs']:.0f} % des références ; "
                 f"AUC références du style contre références des autres styles {c['ref_auc_vs_other_styles']:.2f} ; le moteur dépasse {100 * c['engine_pct_in_neg']:.0f} % des références **des autres styles** "
                 f"(P(cible) médiane des négatifs {pct(c['neg_median'])}) ; dispersion naturelle : quartile bas du rapport « une référence / médiane des autres » = {c['ref_leave_one_out_p25_ratio']:.2f}.")
    fm = res["family"]
    if fm.get("ratio") is not None:
        L.append(f"- **Famille** (cible + proches, P = maximum) : moteur {pct(fm['engine_mean'])}, références {pct(fm['ref_median'])} (médiane), ratio {fm['ratio']:.2f} ; "
                 f"AUC des références contre celles des autres familles {fm['ref_auc_vs_other_families']:.2f} ; le moteur dépasse {100 * fm['engine_pct_in_other_families']:.0f} % d'entre elles (n = {fm['n_other_families']}).")
    corr = n.get("corr_with_fluidsynth_chain")
    L.append(f"- **Rendu natif du moteur** (OxiSynth, tel que le studio le joue) : P(cible) {pct(n['p_target']['mean'])}, rang médian {n['rank_target']['median']:.0f}, entendu : {heard_str(n['heard'], 3)}"
             + (f" ; corrélation par graine avec la chaîne fluidsynth {corr:.2f}." if corr is not None else "."))
    if "skipped" not in f:
        L.append(f"- **FAD** (ACP à {f['dims']} axes, {100 * f['explained_variance']:.0f} % de variance ; moteur {f['n_engine']} clips, références {f['n_ref']}) : "
                 f"moteur contre références {f['engine_mean']:.0f} ± {f['engine_std']:.0f} ; plancher référence contre référence {f['floor_mean']:.0f} ± {f['floor_std']:.0f} ; "
                 f"**rapport {f['ratio_to_floor']:.1f}×** le plancher.")
    L += ["", "Diagnostic par couche (coupure d'une voix, mêmes graines ; Δ = coupée − complète) :", ""] + layer_table(res) + [""]
    cz = res["cause"]
    if cz.get("layer"):
        lay = res["layers"][cz["layer"]]
        L.append(f"**Couche en cause : {LAYER_LABELS[cz['layer']]}** ({cz['kind']}). Champs du profil : {lay['profile_files']}.")
        if lay["l3_gaps"]:
            L.append("Écarts de L3 sur cette couche (profil entier, sans sous-style) : " + " ; ".join(
                gap_text(g) for g in lay["l3_gaps"]) + ".")
            fields = sorted({x for g in lay["l3_gaps"] for x in g["fields"]})
            if fields:
                L.append("Champs concernés : " + ", ".join(f"`{x}`" for x in fields[:6]) + ".")
    else:
        label = res["verdict"]["label"]
        if cz.get("kind"):
            L.append(f"Couche en cause : {cz['kind']}.")
        elif label == "passe":
            L.append("Couche en cause : aucune (verdict « passe » : le moteur atteint la barre des références).")
        else:
            L.append(f"Couche en cause : non évaluée (verdict « {label} » : le modèle ne reconnaît pas le style sur les références, "
                     "la coupure d'une couche ne dit rien de plus ; les deltas ci-dessus restent indicatifs).")
    return "\n".join(L) + "\n"


def report(work_root: Path, engine_id: str | None, out: Path) -> None:
    work = latest_work(work_root, engine_id)
    manifests, labels = analysis.load_all(work)
    if not labels:
        raise SystemExit("modèle absent du cache : lance `run` d'abord")
    out.mkdir(parents=True, exist_ok=True)
    results = []
    for t in TARGETS:
        if t.key not in manifests:
            continue
        res = analysis.analyse(work, manifests[t.key], manifests, labels)
        (out / f"{t.key.replace(':', '__')}.json").write_text(json.dumps(res, indent=1, ensure_ascii=False), encoding="utf-8")
        results.append(res)
    manifest = model_manifest(work)
    (out / "manifest.json").write_text(json.dumps(manifest, indent=1, ensure_ascii=False), encoding="utf-8")
    (out / "README.md").write_text(readme(results, manifest, anchors_section(work, results, labels)), encoding="utf-8")
    print(f"{len(results)} styles → {out}")


def anchors_section(work: Path, results: list[dict], labels: list[str]) -> str:
    """Repère absolu : enregistrements libres classés par le même modèle, comparés au moteur et aux références rendues du même style."""
    import numpy as np

    path = work / "anchors.json"
    L = ["## Repère absolu : enregistrements libres de Commons", ""]
    if not path.is_file():
        return "\n".join(L + ["Non calculé (`python -m harmonium_lab.judge anchors`).", ""])
    by_key = {r["key"]: r for r in results}
    rows = json.loads(path.read_text(encoding="utf-8"))
    L += ["Quelques fichiers libres (licences dans `anchors.py`), même niveau RMS, mêmes fenêtres, **sans rendu SoundFont** : ce que le modèle entend quand le style est joué pour de vrai (ou produit en studio). "
          "Aucun jeu complet n'a pu être obtenu (Extended Ballroom : l'audio n'est plus servi à l'adresse du script, 404 ; IEMP : annotations seules). "
          "Quelques fichiers par style ne font pas une statistique ; c'est une borne haute de ce que le modèle sait reconnaître, pas un étalon.", "",
          "| fichier | nature | cible | P(cible) | rang | P(cible) moteur | P(cible) références rendues (médiane) | le modèle entend |", "|---|---|---|---:|---:|---:|---:|---|"]
    from .targets import BY_KEY as TBY

    for a in rows:
        t = TBY[a["target"]]
        probs = np.array(a["probs"])
        tgt = [labels.index(x) for x in t.target]
        p = float(probs[tgt].max())
        rank = int((probs > p).sum() + 1)
        res = by_key.get(a["target"])
        eng = pct(res["engine"]["p_target"]["mean"]) if res else "—"
        ref = pct(res["references"]["p_target"]["median"]) if res and res["references"]["n"] else "—"
        order = list(np.argsort(-probs)[:3])
        top = ", ".join(f"{n} {probs[i]:.2f}" for n, i in zip(unique_names([labels[i] for i in order]), order))
        L.append(f"| {a['file']} ({a['license']}) | {a['nature']} | {t.key} | {pct(p)} | {rank} | {eng} | {ref} | {top} |")
    L.append("")
    return "\n".join(L)


def readme(results: list[dict], manifest: dict, anchors: str) -> str:
    from .readme_text import HEAD, METHOD, TAIL

    eng = manifest["engine"]
    L = [HEAD.format(commit=eng["commit"], tuning=eng["tuning_version"], model=manifest["model"], revision=(manifest["revision"] or "")[:10]), ""]
    L += ["## Synthèse", "",
          "| style | P(cible) moteur | rang médian /400 | P(cible) références (médiane) | ratio calibré [IC90] | ratio famille | verdict | le modèle entend (P moyenne) | couche en cause | champ de profil |",
          "|---|---:|---:|---:|---:|---:|---|---|---|---|"]
    L += [row(r) for r in results]
    counts = {k: sum(1 for r in results if r["verdict"]["label"] == k) for k in VERDICT_ORDER}
    L += ["", "Décompte : " + ", ".join(f"{v} {k}" for k, v in counts.items() if v) + ".", ""]
    L += [METHOD.format(**{"pass": score.PASS_RATIO, "limit": score.LIMIT_RATIO, "minrank": score.MIN_REF_RANK, "minauc": score.MIN_REF_AUC,
                           "share": int(100 * score.SUSPECT_SEED_SHARE)}), ""]
    L += ["## Résultats par style", ""] + [chapter(r) for r in results]
    L += [anchors, TAIL]
    return "\n".join(L)
