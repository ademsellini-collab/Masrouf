import pytest
import classifier


@pytest.fixture(scope="module")
def model():
    return classifier.train(save=False)  # ne touche pas à model.joblib


@pytest.mark.parametrize("libelle, categorie", [
    ("taxi", "transport"),
    ("sandwich", "nourriture"),
    ("facture steg", "factures"),
    ("cinéma", "loisirs"),
    ("photocopies", "études"),
])
def test_exemples_evidents(model, libelle, categorie):
    cat, _ = classifier.predict(model, libelle)
    assert cat == categorie


def test_confiance_entre_0_et_1(model):
    _, conf = classifier.predict(model, "taxi")
    assert 0 <= conf <= 1


def test_apprentissage_par_correction():
    m = classifier.train([("zarbouta", "loisirs")], save=False)
    cat, _ = classifier.predict(m, "zarbouta")
    assert cat == "loisirs"


# Exemples jamais vus à l'entraînement, pour mesurer la vraie précision (BNF-04)
JEU_TEST = [
    ("boulangerie", "nourriture"), ("glace", "nourriture"),
    ("sandwich thon", "nourriture"), ("repas", "nourriture"),
    ("boisson", "nourriture"),
    ("taxi aéroport", "transport"), ("ticket bus", "transport"),
    ("carburant", "transport"), ("tramway", "transport"),
    ("course bolt", "transport"),
    ("photocopie cours", "études"), ("livre algorithmique", "études"),
    ("papeterie", "études"), ("impression tp", "études"),
    ("cahier de cours", "études"),
    ("cinéma avec amis", "loisirs"), ("billet concert", "loisirs"),
    ("jeu playstation", "loisirs"), ("sortie plage", "loisirs"),
    ("abonnement netflix", "loisirs"),
    ("facture steg", "factures"), ("recharge ooredoo", "factures"),
    ("facture internet", "factures"), ("sonede", "factures"),
    ("forfait tunisie telecom", "factures"),
]


def test_precision_bnf04(model):
    bons = sum(classifier.predict(model, l)[0] == c for l, c in JEU_TEST)
    precision = bons / len(JEU_TEST)
    print(f"\nPrécision : {precision:.0%} ({bons}/{len(JEU_TEST)})")
    assert precision >= 0.70