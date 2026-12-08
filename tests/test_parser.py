import pytest
from parser import parse_expense


@pytest.mark.parametrize("texte, attendu", [
    ("taxi 6 dinars", (6.0, "taxi")),
    ("sandwich 4,5", (4.5, "sandwich")),
    ("cinéma 12 dt", (12.0, "cinéma")),
    ("facture steg 45", (45.0, "facture steg")),
    ("café 2.5", (2.5, "café")),
    ("6", (6.0, "divers")),
])
def test_parse_valide(texte, attendu):
    assert parse_expense(texte) == attendu


@pytest.mark.parametrize("texte", ["taxi", "", "   ", "café 0", None])
def test_parse_invalide(texte):
    assert parse_expense(texte) is None