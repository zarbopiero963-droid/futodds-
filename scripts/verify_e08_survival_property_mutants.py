"""Run four qualified fault injections in isolated module objects, no source changes."""
from pathlib import Path
import runpy
import sys
import types

from futodds.science import survival

TESTS = Path(__file__).resolve().parents[1] / "tests/scientific/test_e08_survival_properties_stress.py"
MUTANTS = (
    ("74", "cum = rate * t", "cum = rate * t * t",
     "test_slot_74_exponential_memoryless_and_time_unit_change"),
    ("75", "(shape - 1.0) * log_ratio", "shape * log_ratio",
     "test_slot_75_weibull_hazard_power_and_time_unit_change"),
    ("76", "mean = _exp_or_inf(log_scale + math.lgamma(1.0 + inverse))",
     "mean = scale * math.gamma(1.0 + inverse)",
     "test_slot_76_weibull_factorial_mean_when_gamma_overflows"),
    ("77", "shares = scaled / total_scaled", "shares = scaled",
     "test_slot_77_causes_permutation_and_split_merge"),
)


def main():
    source=Path(survival.__file__).read_text(encoding="utf-8")
    tests=runpy.run_path(str(TESTS))
    for component,needle,wrong,test in MUTANTS:
        if source.count(needle)!=1:
            raise SystemExit(f"{component}: expected one mutation anchor")
        baseline=tests[test]
        baseline()
        bad=types.ModuleType(f"ft_survival_mutant_{component}")
        exec(compile(source.replace(needle,wrong,1),str(survival.__file__),"exec"),bad.__dict__)
        # Replace only the named test function's global namespace.
        mutant=types.FunctionType(baseline.__code__,baseline.__globals__|{"survival":bad})
        try:
            mutant()
        except AssertionError:
            print(f"E08_PROPERTY_MUTANT_KILLED_{component}")
        else:
            raise SystemExit(f"{component}: property unexpectedly accepted its mutant")
    return 0


if __name__=="__main__":
    sys.exit(main())
