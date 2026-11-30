from futodds.engines.prematch import forecast_from_strengths
from futodds.science.catalog import load_and_validate
from futodds.science.ratings import fit_attack_defence


def test_end_to_end_prematch_from_toy_results():
    homes = ["A", "A", "B", "B", "C", "C"]
    aways = ["B", "C", "A", "C", "A", "B"]
    hg = [2, 1, 0, 2, 1, 1]
    ag = [0, 1, 1, 1, 2, 0]
    fit = fit_attack_defence(homes, aways, hg, ag)
    book = forecast_from_strengths(
        fit.attack["A"],
        fit.defence["B"],
        fit.attack["B"],
        fit.defence["A"],
        fit.home_advantage,
        model="dixon_coles",
        rho=0.0,
        max_goals=6,
    )
    assert book["consistency"]["ok"] is True
    assert abs(sum(book["1X2_FT"].values()) - 1.0) < 1e-9
    catalog = load_and_validate()
    # Engine is catalogued / implemented; still not validated
    pb08 = next(s for s in catalog["slots"] if s["slot_id"] == "PB08")
    assert pb08["status"] == "IMPLEMENTED"
    assert pb08["validation_status"] == "NOT_VALIDATED"
