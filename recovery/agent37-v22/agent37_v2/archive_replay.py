"""Research-only halftime replay using observed score, never post-cutoff rows."""
from decimal import Decimal as D, localcontext


def replay_halftime(home, away, *, goal_cap=160):
    """Independent stationary Poisson rates with Jeffreys pseudo-count 1/2.

    Equal nominal 45-minute halves make the Gamma–Poisson predictive NB
    probability parameter 1/2. Returns raw mass and the explicit omitted
    tail, not empirically calibrated forecasts or an operational predictor.
    """
    if any(type(x) is not int or not 0 <= x <= 25 for x in (home,away)):
        raise ValueError("two integer halftime scores from 0 to 25 are required")
    if type(goal_cap) is not int or not 1 <= goal_cap <= 256:
        raise ValueError("bounded remaining-goal grid required")
    with localcontext() as ctx:
        ctx.prec=80

        def weights(g):
            p=[D(1)/D(2)**g/D(2).sqrt()]
            for k in range(goal_cap):
                p.append(p[-1]*(D(g)+D(".5")+k)/(2*(k+1)))
            return p

        result={"home":D(0),"draw":D(0),"away":D(0)}
        btts=D(0)
        topscore, mass=None, D(-1)
        for i, x in enumerate(weights(home)):
            for j, y in enumerate(weights(away)):
                h,a=home+i,away+j
                p=x*y
                result["home" if h>a else "away" if h<a else "draw"]+=p
                if h>0 and a>0:
                    btts+=p
                if p>mass:
                    topscore,mass=(h,a),p
        return {"scope":"HISTORICAL_HALFTIME_RESEARCH_NOT_CALIBRATED",
                "one_x_two":{k:str(v) for k,v in result.items()},
                "tail_mass":str(D(1)-sum(result.values())),
                "btts":str(btts),"mode_score":topscore,"mode_probability":str(mass)}
