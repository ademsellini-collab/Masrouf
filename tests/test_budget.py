from datetime import date
import pytest
from budget import budget_stats

JOUR = date(2026, 12, 10)  # décembre : 31 jours, il reste 22 jours (le 10 inclus)


def test_sans_depense():
    s = budget_stats(300, [], today=JOUR)
    assert s["spent"] == 0
    assert s["remaining"] == 300
    assert s["projected"] == 0
    assert not s["will_overrun"]


def test_reste_et_par_jour():
    s = budget_stats(300, [{"amount": 90.0}], today=JOUR)
    assert s["spent"] == 90
    assert s["remaining"] == 210
    assert s["days_left"] == 22
    assert s["per_day"] == pytest.approx(210 / 22)


def test_pas_de_depassement():
    # 90 DT en 10 jours -> 9 DT/jour -> 279 DT prévus < 300
    s = budget_stats(300, [{"amount": 90.0}], today=JOUR)
    assert s["projected"] == pytest.approx(279)
    assert not s["will_overrun"]


def test_depassement():
    # 200 DT en 10 jours -> 20 DT/jour -> 620 DT prévus > 300
    s = budget_stats(300, [{"amount": 200.0}], today=JOUR)
    assert s["projected"] == pytest.approx(620)
    assert s["will_overrun"]