"""Reproduce the first nominated cross-function gate; nonzero exit means not closed."""
from fractions import Fraction
import json
from math import nextafter

from futodds.science.timing import period_goal_ratio_model, period_lambdas

def main():
    normal = period_goal_ratio_model([2], [0], prior_ht_share=0.5)
    split = period_lambdas(1.7, 0.9, ht_share=normal["ht_share"])
    ordinary = (abs(split["lambda_ht_home"]+split["lambda_2h_home"]-1.7)<1e-14
                and abs(split["lambda_ht_away"]+split["lambda_2h_away"]-0.9)<1e-14)
    prior = nextafter(1.0, 0.0)
    boundary = period_goal_ratio_model([2], [0], prior_ht_share=prior)
    independent = (Fraction(2)+4*Fraction(prior))/6
    try:
        period_lambdas(1.7, 0.9, ht_share=boundary["ht_share"])
    except ValueError as exc:
        ok=False
        bounded_error_message=str(exc)
    else:
        ok=True
        bounded_error_message=None
    print(json.dumps({"id":"34","ordinary_integration":ordinary,"boundary_integration":ok,
                      "prior":prior,"exact_rational_id34_ht_share":str(independent),
                      "exact_rational_second_half_share":str(1-independent),
                      "native_ht_share":boundary["ht_share"],
                      "native_second_half_share":boundary["second_half_share"],
                      "entrypoint":"period_goal_ratio_model -> period_lambdas",
                      "error":bounded_error_message,"certified":False},sort_keys=True))
    return int(not (ordinary and ok))

if __name__=="__main__":
    raise SystemExit(main())
