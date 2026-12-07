"""021/L4 — mesures : probabilité et rang du style visé, calibration contre les références rendues à timbre égal, verdict,
delta par couche, FAD. Fonctions pures sur des tableaux numpy (testées sans modèle).

Convention : `probs` = (clips, 400) probabilités par style (sigmoïde moyennée sur les fenêtres de 30 s) ; `idx_*` = indices
des étiquettes dans la liste des 400.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
from scipy import linalg

# ── Seuils du verdict (écrits ici, justifiés dans le rapport) ─────────────────────────────────────
PASS_RATIO = 0.75  # P(cible) du moteur ≥ 75 % de la médiane des références rendues à timbre égal
LIMIT_RATIO = 0.35  # entre 35 % et 75 % : limite ; en dessous : échoue
MIN_REF_RANK = 50  # rang médian de la cible sur les références > 50/400 (hors du premier huitième) : le modèle ne reconnaît pas ses propres références
MIN_REF_AUC = 0.65  # AUC références du style vs références des autres styles : sous ce seuil, la mesure ne discrimine pas la cible
SUSPECT_SEED_SHARE = 0.75  # couche suspecte : la coupure augmente P(cible) sur ≥ 75 % des graines (appariées)


def ranks(probs: np.ndarray, idx: list[int]) -> np.ndarray:
    """Meilleur rang (1 = premier de 400) parmi les étiquettes `idx`, pour chaque clip."""
    order = (-probs).argsort(axis=1).argsort(axis=1) + 1
    return order[:, idx].min(axis=1)


def p_of(probs: np.ndarray, idx: list[int]) -> np.ndarray:
    """P(cible) : maximum des probabilités des étiquettes `idx` (étiquettes alternatives d'un même style visé)."""
    return probs[:, idx].max(axis=1)


def summary(x: np.ndarray) -> dict[str, float]:
    x = np.asarray(x, dtype=float)
    if len(x) == 0:
        return {"n": 0}
    return {"n": int(len(x)), "mean": float(x.mean()), "std": float(x.std(ddof=1)) if len(x) > 1 else 0.0,
            "median": float(np.median(x)), "min": float(x.min()), "max": float(x.max()),
            "q25": float(np.quantile(x, 0.25)), "q75": float(np.quantile(x, 0.75))}


def heard(probs: np.ndarray, labels: list[str], k: int = 5) -> list[dict]:
    """Ce que le modèle entend : les `k` styles de probabilité moyenne la plus haute, avec la part des clips où il est premier."""
    mean = probs.mean(axis=0)
    top1 = np.bincount(probs.argmax(axis=1), minlength=probs.shape[1]) / len(probs)
    return [{"label": labels[i], "p": float(mean[i]), "top1_share": float(top1[i])} for i in np.argsort(-mean)[:k]]


def auc(pos: np.ndarray, neg: np.ndarray) -> float:
    """P(positif > négatif), égalités comptées pour moitié."""
    if len(pos) == 0 or len(neg) == 0:
        return float("nan")
    d = pos[:, None] - neg[None, :]
    return float(((d > 0).sum() + 0.5 * (d == 0).sum()) / d.size)


def calibrate(engine_p: np.ndarray, ref_p: np.ndarray, neg_p: np.ndarray, *, draws: int = 4000, seed: int = 0) -> dict:
    """Score principal = P(cible) moyenne du moteur / P(cible) médiane des références rendues à timbre égal.

    Intervalle à 90 % par bootstrap des deux échantillons (graines du moteur ; pièces de référence). `neg_p` : P(cible) des
    références des *autres* styles (mêmes rendu et modèle) : mesure si la chaîne distingue la cible, et où tombe le moteur
    parmi les négatifs (`engine_pct_in_neg` : part des négatifs que le moteur dépasse).
    """
    rng = np.random.default_rng(seed)
    ref_med = float(np.median(ref_p))
    ratio = float(engine_p.mean() / ref_med) if ref_med > 0 else float("inf")
    boots = []
    for _ in range(draws):
        e = rng.choice(engine_p, len(engine_p))
        r = np.median(rng.choice(ref_p, len(ref_p)))
        boots.append(e.mean() / r if r > 0 else np.inf)
    lo, hi = np.quantile(boots, [0.05, 0.95])
    # position du moteur parmi les références du style (rang centile) : part des références au-dessous de la moyenne moteur
    return {
        "engine_mean": float(engine_p.mean()),
        "ref_median": ref_med,
        "ref_q25": float(np.quantile(ref_p, 0.25)),
        "ref_q75": float(np.quantile(ref_p, 0.75)),
        "ratio": ratio,
        "ratio_ci90": [float(lo), float(hi)],
        "ref_leave_one_out_p25_ratio": loo_p25(ref_p),
        "engine_pct_in_refs": float((ref_p < engine_p.mean()).mean()),
        "ref_auc_vs_other_styles": auc(ref_p, neg_p),
        "engine_pct_in_neg": float((neg_p < engine_p.mean()).mean()) if len(neg_p) else float("nan"),
        "neg_median": float(np.median(neg_p)) if len(neg_p) else float("nan"),
    }


def loo_p25(ref_p: np.ndarray) -> float:
    """Quartile bas du rapport « une référence / médiane des autres » : la dispersion naturelle du rapport pour une référence réelle."""
    if len(ref_p) < 3:
        return float("nan")
    ratios = []
    for i in range(len(ref_p)):
        rest = np.delete(ref_p, i)
        m = np.median(rest)
        if m > 0:
            ratios.append(ref_p[i] / m)
    return float(np.quantile(ratios, 0.25)) if ratios else float("nan")


@dataclass(frozen=True)
class Verdict:
    label: str  # passe | limite | échoue | non concluant
    why: str


def verdict(cal: dict, n_refs: int) -> Verdict:
    if n_refs < 4:
        return Verdict("non concluant", f"seulement {n_refs} références (< 4) : la médiane de référence n'est pas fiable")
    if cal["ref_rank_median"] > MIN_REF_RANK:
        return Verdict("non concluant", f"le rang médian de la cible sur les références rendues est {cal['ref_rank_median']:.0f}/400 (> {MIN_REF_RANK}) : le modèle ne reconnaît pas ce style sous ce timbre")
    auc_ref = cal["ref_auc_vs_other_styles"]
    if auc_ref == auc_ref and auc_ref < MIN_REF_AUC:
        return Verdict("non concluant", f"la cible ne sépare pas les références du style de celles des autres styles (AUC {auc_ref:.2f} < {MIN_REF_AUC})")
    r = cal["ratio"]
    if r >= PASS_RATIO:
        return Verdict("passe", f"ratio {r:.2f} ≥ {PASS_RATIO}")
    if r >= LIMIT_RATIO:
        return Verdict("limite", f"ratio {r:.2f} dans [{LIMIT_RATIO} ; {PASS_RATIO}[")
    return Verdict("échoue", f"ratio {r:.2f} < {LIMIT_RATIO}")


# ── Couches ───────────────────────────────────────────────────────────────────────────────────────

def layer_delta(full_p: np.ndarray, cut_p: np.ndarray, *, draws: int = 4000, seed: int = 0) -> dict:
    """Delta de P(cible) quand la couche est coupée, graine par graine (appariées) : `cut − full`. Positif = couper aide."""
    d = np.asarray(cut_p) - np.asarray(full_p)
    rng = np.random.default_rng(seed)
    boots = [rng.choice(d, len(d)).mean() for _ in range(draws)]
    lo, hi = np.quantile(boots, [0.05, 0.95])
    return {"n": int(len(d)), "mean": float(d.mean()), "ci90": [float(lo), float(hi)],
            "share_positive": float((d > 0).mean()), "full_mean": float(np.mean(full_p)),
            "rel": float(d.mean() / np.mean(full_p)) if np.mean(full_p) > 0 else float("nan")}


def suspect(engine: dict, ref_median_delta: float | None) -> bool:
    """Couche suspecte : la coupure augmente P(cible) de façon stable (IC90 > 0, ≥ 75 % des graines) **et** plus que sur les
    références rendues pareillement (si le modèle aime aussi les références sans cette couche, ce n'est pas la couche)."""
    if engine["ci90"][0] <= 0 or engine["share_positive"] < SUSPECT_SEED_SHARE:
        return False
    return ref_median_delta is None or engine["mean"] > ref_median_delta


# ── FAD ───────────────────────────────────────────────────────────────────────────────────────────

def frechet(a: np.ndarray, b: np.ndarray, eps: float = 1e-6) -> float:
    """Distance de Fréchet entre deux gaussiennes ajustées sur les lignes de `a` et `b`."""
    mu_a, mu_b = a.mean(axis=0), b.mean(axis=0)
    cov_a = np.cov(a, rowvar=False) + eps * np.eye(a.shape[1])
    cov_b = np.cov(b, rowvar=False) + eps * np.eye(b.shape[1])
    root = linalg.sqrtm(cov_a @ cov_b)
    if np.iscomplexobj(root):
        root = root.real
    return float(((mu_a - mu_b) ** 2).sum() + np.trace(cov_a + cov_b - 2.0 * root))


def pca(x: np.ndarray, d: int) -> tuple[np.ndarray, np.ndarray]:
    """(moyenne, base (768, d)) de l'ACP de `x`."""
    mu = x.mean(axis=0)
    _, _, vt = np.linalg.svd(x - mu, full_matrices=False)
    return mu, vt[:d].T


def fad_study(engine: list[np.ndarray], refs: list[np.ndarray], *, dims: int = 6, draws: int = 200, seed: int = 0) -> dict:
    """FAD moteur contre références, avec plancher référence-contre-référence.

    `engine`, `refs` : une matrice (fenêtres, 768) par clip. Un clip fait 1 à 4 fenêtres de 30 s ; la FAD classique (768
    dimensions, des milliers d'échantillons) est hors de portée de 10–20 pièces : les plongements sont projetés sur les `dims`
    premiers axes d'une ACP ajustée sur tout (moteur + références) du style, et la covariance est estimée sur ces `dims`
    axes. Les tirages se font **par clip** (jamais par fenêtre : les fenêtres d'un clip sont corrélées).

    - plancher : deux moitiés aléatoires des références (n/2 chacune) ;
    - moteur : n/2 clips du moteur contre une moitié aléatoire des références (même effectif de part et d'autre, donc même biais
      d'échantillonnage que le plancher). Rapport = moteur / plancher ; 1 = le moteur est aussi près des références que
      les références le sont entre elles.
    """
    rng = np.random.default_rng(seed)
    if len(refs) < 4 or len(engine) < 2:
        return {"n_ref": len(refs), "n_engine": len(engine), "skipped": "trop peu de clips"}
    everything = np.concatenate(refs + engine)
    mu, base = pca(everything, dims)

    def proj(clips: list[np.ndarray]) -> list[np.ndarray]:
        return [(c - mu) @ base for c in clips]

    pr, pe = proj(refs), proj(engine)
    k = len(pr) // 2
    floor, eng = [], []
    for _ in range(draws):
        perm = rng.permutation(len(pr))
        a = np.concatenate([pr[i] for i in perm[:k]])
        b = np.concatenate([pr[i] for i in perm[k : 2 * k]])
        floor.append(frechet(a, b))
        e = np.concatenate([pe[i] for i in rng.choice(len(pe), min(k, len(pe)), replace=False)])
        eng.append(frechet(e, b))
    floor_m, eng_m = float(np.mean(floor)), float(np.mean(eng))
    return {"n_ref": len(refs), "n_engine": len(engine), "dims": dims, "half": k,
            "floor_mean": floor_m, "floor_std": float(np.std(floor)),
            "engine_mean": eng_m, "engine_std": float(np.std(eng)),
            "ratio_to_floor": eng_m / floor_m if floor_m > 0 else float("inf"),
            "explained_variance": float(np.var((everything - mu) @ base, axis=0).sum() / np.var(everything - mu, axis=0).sum())}
