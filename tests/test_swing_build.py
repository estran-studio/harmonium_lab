"""021/G3 : classes de tempo des références `swing_<classe>` (bornes et couverture)."""

from __future__ import annotations

import pytest

from harmonium_lab.styles import swing_build


@pytest.mark.parametrize(
    ("bpm", "name"),
    [(90.0, "slow"), (119.9, "slow"), (120.0, "medium"), (144.9, "medium"), (145.0, "medium_up"), (189.9, "medium_up"), (190.0, "up_tempo"), (299.0, "up_tempo")],
)
def test_class_of_borne_basse_incluse(bpm: float, name: str) -> None:
    assert swing_build.class_of(bpm) == name


def test_sous_la_plage_du_profil_aucune_classe() -> None:
    assert swing_build.class_of(89.9) is None


def test_les_classes_se_suivent_sans_trou_ni_recouvrement() -> None:
    bounds = [(lo, hi) for _, lo, hi in swing_build.CLASSES]
    assert bounds[0][0] == 90.0
    assert all(bounds[i][1] == bounds[i + 1][0] for i in range(len(bounds) - 1))
    assert [n for n, _, _ in swing_build.CLASSES] == ["slow", "medium", "medium_up", "up_tempo"]
