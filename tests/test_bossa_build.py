"""021/G2 : règle de classement des sous-styles de `bossa` (`harmonium_lab.styles.bossa_build`)."""

from harmonium_lab.styles import bossa_build as bb
from harmonium_lab.styles.core import Piece


def piece(pid: str, style: str) -> Piece:
    return Piece(source="groove2groove", pid=pid, styles=["bossa"], bpm=120.0, notes={"biab_style": style})


def test_sous_style_par_le_tempo() -> None:
    assert bb.sub_of_tempo(85.0) == "slow_bossa"
    assert bb.sub_of_tempo(112.0) == "slow_bossa"
    assert bb.sub_of_tempo(112.5) == "bossa"
    assert bb.sub_of_tempo(150.0) == "bossa"
    assert bb.sub_of_tempo(None) == "bossa"


def test_style_d_editeur_lent_par_le_nom_ou_par_le_tempo_nominal() -> None:
    assert bb.vendor_sub({"Long Name": "SlowLatn - Slow Brazilian Bossa w/ Pushes", "Tempo": "105"}) == "slow_bossa"
    # « Med-Slow » à 120 : le nom l'emporte sur le tempo
    assert bb.vendor_sub({"Long Name": "Latina1 - Med-Slow Bossa", "Tempo": "120"}) == "slow_bossa"
    assert bb.vendor_sub({"Long Name": "Bossa New Style", "Tempo": "110"}) == "slow_bossa"
    assert bb.vendor_sub({"Long Name": "Bossa Nova Style", "Tempo": "140"}) == "bossa"


def test_un_style_d_editeur_est_borne_a_seize_fichiers_a_pas_regulier() -> None:
    many = [piece(f"test/Big_a/maj{i:03d}", "Big") for i in range(60)]
    few = [piece(f"train/Small_a/maj{i}", "Small") for i in range(4)]
    kept, dropped = bb.cap_per_style(many + few)
    assert dropped == {"Big": 44}
    assert len([p for p in kept if p.notes["biab_style"] == "Big"]) == 16
    assert len([p for p in kept if p.notes["biab_style"] == "Small"]) == 4
    ids = [p.pid for p in kept if p.notes["biab_style"] == "Big"]
    assert ids == sorted(ids) and ids[0].endswith("maj000")
