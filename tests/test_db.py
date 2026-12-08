import pytest
import db


@pytest.fixture
def chemin(tmp_path):
    p = str(tmp_path / "test.db")
    db.init_db(p)
    return p


def test_ajout_et_liste(chemin):
    db.add_expense("taxi", 6.0, "transport", day="2026-12-08", path=chemin)
    lignes = db.list_expenses(month="2026-12", path=chemin)
    assert len(lignes) == 1
    assert lignes[0]["label"] == "taxi"
    assert lignes[0]["amount"] == 6.0


def test_filtre_par_mois(chemin):
    db.add_expense("taxi", 6.0, "transport", day="2026-11-30", path=chemin)
    db.add_expense("café", 2.0, "nourriture", day="2026-12-01", path=chemin)
    assert len(db.list_expenses(month="2026-12", path=chemin)) == 1


def test_montant_negatif_refuse(chemin):
    with pytest.raises(Exception):
        db.add_expense("erreur", -5, "divers", day="2026-12-08", path=chemin)


def test_changer_categorie(chemin):
    i = db.add_expense("kaftaji", 5, "loisirs", day="2026-12-08", path=chemin)
    db.update_category(i, "nourriture", path=chemin)
    assert db.list_expenses("2026-12", path=chemin)[0]["category"] == "nourriture"


def test_suppression(chemin):
    i = db.add_expense("taxi", 6, "transport", day="2026-12-08", path=chemin)
    db.delete_expense(i, path=chemin)
    assert db.list_expenses("2026-12", path=chemin) == []


def test_corrections(chemin):
    db.add_correction("zarbouta", "loisirs", path=chemin)
    assert db.get_corrections(path=chemin) == [("zarbouta", "loisirs")]


def test_budget(chemin):
    assert db.get_budget(path=chemin) == 300.0  # valeur par défaut
    db.set_budget(450, path=chemin)
    assert db.get_budget(path=chemin) == 450.0
    db.set_budget(500, path=chemin)
    assert db.get_budget(path=chemin) == 500.0