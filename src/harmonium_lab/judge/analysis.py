"""021/L4 — de la liste de clips d'un manifeste aux mesures d'un style (aucun modèle chargé : tout est lu dans le cache)."""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np

from . import score
from .audio import Clip
from .model import labels_from_cache
from .targets import BY_KEY, L3_LAYER, LAYER_LABELS, LAYERS, PROFILE_FILES, TARGETS, Target

L3_DIR = Path("references/styles-distance")


def load_clip(work: Path, key: str) -> Clip:
    z = np.load(work / "clips" / key[:2] / f"{key}.npz")
    return Clip(key, z["logits"], z["emb"], float(z["gain"]), float(z["seconds"]))


def indices(labels: list[str], names: tuple[str, ...]) -> list[int]:
    return [labels.index(n) for n in names]


def l3_gaps(profile: str, layer: str, k: int = 3) -> list[dict]:
    """Plus grands écarts mesurés par L3 pour la couche (grille par défaut du profil, **sans sous-style** : L3 a mesuré le
    profil, pas ses variantes)."""
    path = L3_DIR / f"{profile}.json"
    if not path.is_file():
        return []
    gaps = json.loads(path.read_text(encoding="utf-8"))["grids"]["default"]["top_gaps"]
    out = []
    for g in gaps:
        if g.get("layer") != L3_LAYER[layer]:
            continue
        out.append({"label": g["label"], "metric": g["metric"], "gap": g["mean_gap"], "generated": g.get("generated") if isinstance(g.get("generated"), (int, float)) else None,
                    "target": g.get("target") if isinstance(g.get("target"), (int, float)) else None,
                    "nearest_source": g.get("nearest_source"),
                    "fields": [f"{f['file']} → {f['field']}" for f in g.get("profile_fields", [])[:4]]})
        if len(out) == k:
            break
    return out


def analyse(work: Path, manifest: dict, all_manifests: dict[str, dict], labels: list[str]) -> dict:
    t = BY_KEY[manifest["target"]]
    tgt, close = indices(labels, t.target), indices(labels, t.target + t.close)
    eng = [load_clip(work, e["key"]) for e in manifest["engine"]]
    nat = [load_clip(work, e["native_key"]) for e in manifest["engine"]]
    refs = [load_clip(work, r["key"]) for r in manifest["refs"]]
    P = lambda clips: np.stack([c.probs() for c in clips])  # noqa: E731
    pe, pn, pr = P(eng), P(nat), (P(refs) if refs else np.zeros((0, len(labels))))
    # références des autres styles, pour l'AUC et la position parmi les négatifs
    neg = []
    for k, m in all_manifests.items():
        if BY_KEY[k].ref_label == t.ref_label:
            continue
        neg.extend(load_clip(work, r["key"]).probs() for r in m["refs"])
    neg_p = score.p_of(np.stack(neg), tgt) if neg else np.zeros(0)
    # niveau « famille » (cibles + proches) contre les références d'autres familles (afro-cubain / brésilien / reggae)
    far = []
    for k, m in all_manifests.items():
        if family_of(BY_KEY[k]) != family_of(t):
            far.extend(load_clip(work, r["key"]).probs() for r in m["refs"])
    far_c = score.p_of(np.stack(far), close) if far else np.zeros(0)

    e_p, r_p = score.p_of(pe, tgt), score.p_of(pr, tgt)
    cal = score.calibrate(e_p, r_p, neg_p) if len(r_p) else {}
    if cal:
        cal["ref_rank_median"] = float(np.median(score.ranks(pr, tgt)))
    ver = score.verdict(cal, len(r_p)) if cal else score.Verdict("non concluant", "aucune référence")
    e_c, r_c = score.p_of(pe, close), score.p_of(pr, close)
    family = {
        "labels": list(t.target + t.close), "engine_mean": float(e_c.mean()),
        "ref_median": float(np.median(r_c)) if len(r_c) else None,
        "ratio": float(e_c.mean() / np.median(r_c)) if len(r_c) and np.median(r_c) > 0 else None,
        "ref_auc_vs_other_families": score.auc(r_c, far_c) if len(r_c) else None,
        "engine_pct_in_other_families": float((far_c < e_c.mean()).mean()) if len(far_c) else None,
        "n_other_families": int(len(far_c)),
    }
    if ver.label == "non concluant" and family["ratio"] is not None:
        ver = score.Verdict(ver.label, ver.why + f" ; au niveau de la famille (cible + proches) : ratio {family['ratio']:.2f}, AUC contre les autres familles {family['ref_auc_vs_other_families']:.2f}")
    res: dict = {
        "key": t.key, "profile": t.profile, "sub_style": t.sub_style, "target": list(t.target), "close": list(t.close),
        "engine": {
            "n_seeds": len(eng), "bpm": sorted({round(e["bpm"]) for e in manifest["engine"] if e.get("bpm")}),
            "seconds_mean": float(np.mean([c.seconds for c in eng])),
            "p_target": score.summary(e_p), "p_target_per_seed": [float(x) for x in e_p],
            "rank_target": score.summary(score.ranks(pe, tgt)),
            "p_close": score.summary(score.p_of(pe, close)), "rank_close": score.summary(score.ranks(pe, close)),
            "heard": score.heard(pe, labels),
        },
        "engine_native": {  # rendu natif du moteur (OxiSynth) : contrôle de la chaîne de rendu, non calibré
            "p_target": score.summary(score.p_of(pn, tgt)), "rank_target": score.summary(score.ranks(pn, tgt)),
            "heard": score.heard(pn, labels),
            "corr_with_fluidsynth_chain": float(np.corrcoef(score.p_of(pn, tgt), e_p)[0, 1]) if len(e_p) > 2 and np.std(e_p) > 0 and np.std(score.p_of(pn, tgt)) > 0 else None,
        },
        "references": {
            "n": len(refs), "sources": _count([r["source"] for r in manifest["refs"]]),
            "bpm": sorted({round(r["bpm"]) for r in manifest["refs"] if r.get("bpm")}),
            "p_target": score.summary(r_p), "p_target_per_ref": [float(x) for x in r_p],
            "rank_target": score.summary(score.ranks(pr, tgt)) if len(refs) else {},
            "p_close": score.summary(score.p_of(pr, close)) if len(refs) else {},
            "heard": score.heard(pr, labels) if len(refs) else [],
            "ids": [{"id": r["id"], "source": r["source"], "detail": r["detail"], "confidence": r["confidence"]} for r in manifest["refs"]],
        },
        "negatives": {"n": int(len(neg_p)), "p_target": score.summary(neg_p)},
        "calibration": cal,
        "family": family,
        "verdict": {"label": ver.label, "why": ver.why},
    }
    res["layers"] = layer_study(work, manifest, eng, tgt, labels, t)
    res["fad"] = score.fad_study([c.emb for c in eng], [c.emb for c in refs])
    res["cause"] = cause(res, ver.label)
    return res


def family_of(t: Target) -> str:
    return "afro" if t.profile == "gmd_afrocuban" else "brazil" if "brazilian" in t.profile else t.profile


def _count(xs: list[str]) -> dict[str, int]:
    out: dict[str, int] = {}
    for x in xs:
        out[x] = out.get(x, 0) + 1
    return out


def _tlogit(clip: Clip, tgt: list[int]) -> float:
    """Logit moyen (sur les fenêtres) de la meilleure étiquette visée : défini et sensible même quand P(cible) est proche de 0."""
    return float(clip.logits.mean(axis=0)[tgt].max())


def layer_study(work: Path, manifest: dict, eng: list[Clip], tgt: list[int], labels: list[str], t: Target) -> dict:
    """Delta par couche, en probabilité (affiché) et en logit (test : une probabilité de 0,0002 ne bouge presque plus)."""
    out: dict = {}
    refs = manifest["refs"]
    for layer in LAYERS:
        cuts = manifest["ablation"].get(layer, [])
        if not cuts:
            continue
        seeds = [c["seed"] for c in cuts]
        cut_clips = [load_clip(work, c["key"]) for c in cuts]
        full_p = np.array([eng[s - 1].probs()[tgt].max() for s in seeds])
        cut_p = np.array([c.probs()[tgt].max() for c in cut_clips])
        full_l = np.array([_tlogit(eng[s - 1], tgt) for s in seeds])
        cut_l = np.array([_tlogit(c, tgt) for c in cut_clips])
        d_p, d_l = score.layer_delta(full_p, cut_p), score.layer_delta(full_l, cut_l)
        ref_p, ref_l = [], []
        for r in refs:
            if layer in r.get("abl", {}):
                full, cut = load_clip(work, r["key"]), load_clip(work, r["abl"][layer])
                ref_p.append(cut.probs()[tgt].max() - full.probs()[tgt].max())
                ref_l.append(_tlogit(cut, tgt) - _tlogit(full, tgt))
        ref_med_l = float(np.median(ref_l)) if ref_l else None
        out[layer] = {
            "label": LAYER_LABELS[layer], "n_notes_seed1": manifest["layers_present"].get(layer),
            "engine_delta": d_p, "engine_delta_logit": d_l,
            "ref_n": len(ref_p), "ref_delta_median": float(np.median(ref_p)) if ref_p else None,
            "ref_delta_logit_median": ref_med_l, "ref_delta_values": [float(x) for x in ref_p],
            "suspect": score.suspect(d_l, ref_med_l),
            "heard_without": score.heard(np.stack([c.probs() for c in cut_clips]), labels, 3),
            "profile_files": PROFILE_FILES[layer], "l3_gaps": l3_gaps(t.profile, layer),
        }
    return out


def cause(res: dict, verdict_label: str) -> dict:
    """Couche en cause : (1) une couche **suspecte** (la coupure augmente le logit de la cible, stablement — IC90 > 0, ≥ 75 % des
    graines — et plus que chez les références rendues pareillement) ; à défaut (2) la couche qui **contribue le moins par
    rapport aux références** (contribution = −delta de logit de coupure ; écart référence − moteur le plus grand, au moins
    0,5 logit). Rien si le verdict est « passe » ou « non concluant »."""
    layers = res.get("layers", {})
    if verdict_label in ("passe", "non concluant") or not layers:
        return {"layer": None, "kind": None}
    sus = [(v["engine_delta_logit"]["mean"], k) for k, v in layers.items() if v["suspect"]]
    if sus:
        return {"layer": max(sus)[1], "kind": "suspecte", "delta_logit": max(sus)[0]}
    gaps = [((-v["ref_delta_logit_median"]) - (-v["engine_delta_logit"]["mean"]), k)
            for k, v in layers.items() if v["ref_delta_logit_median"] is not None]
    if gaps and max(gaps)[0] > 0.5:
        g, k = max(gaps)
        return {"layer": k, "kind": "sous-contributrice", "gap_logit": g}
    return {"layer": None, "kind": "indéterminée"}


def load_all(work: Path) -> tuple[dict[str, dict], list[str]]:
    labels = labels_from_cache()
    manifests = {}
    for t in TARGETS:
        p = work / "manifest" / f"{t.key.replace(':', '__')}.json"
        if p.is_file():
            manifests[t.key] = json.loads(p.read_text(encoding="utf-8"))
    return manifests, labels
