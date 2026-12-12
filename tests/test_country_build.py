"""021/P4 — groupes transversaux de `country_build` (règle « train beat » par le nom long de l'éditeur) et référence versionnée."""

import json

from harmonium_lab.backing.corpus_cache import ROOT
from harmonium_lab.styles import country_build as cb


def test_overlay_by_long_name_only():
    assert cb.overlays_of({"Long Name": "Vince - Medium Tempo Train Beat"}) == ["train_beat"]
    assert cb.overlays_of({"Long Name": "DIRK Train-Beat Nashville Rock +"}) == ["train_beat"]
    assert cb.overlays_of({"Long Name": "Cr_Train - Crossover Style"}) == []  # « Train » seul n'est pas un train beat
    assert cb.overlays_of({"Long Name": "Chet Atkins Style"}) == []  # boom chick : autre figure


def test_train_beat_reference_is_the_two_classified_train_beat_styles():
    ref = json.loads((ROOT / "references" / "styles" / "country_train_beat_straight.json").read_text(encoding="utf-8"))
    assert ref["biab_styles"] == ["C_VINCE", "C_VINCE2"]  # NR_DIRK+ est classé rock par L2
    assert ref["profile"] == "gmd_country" and ref["engine_variants"] == {"sous_style": "train_beat"}
    boom = json.loads((ROOT / "references" / "styles" / "country_boom_chick_straight.json").read_text(encoding="utf-8"))
    assert "profile" not in boom and "engine_variants" not in boom  # Chet Atkins, Judds, brushes : pas le train beat du profil
