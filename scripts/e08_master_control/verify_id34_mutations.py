"""Compile mathematical fault variants in a disposable process; require actual assertion failures."""
from hashlib import sha256
import importlib.util
import io
import json
from pathlib import Path
import sys
import unittest

from futodds.science import timing

TESTS=Path(sys.argv[1]).resolve()
source=Path(timing.__file__).read_text()
mutants = {
    "DROP_EXPLICIT_SECOND_HALF_SHARE": (
        'float(second_half_share * lambda_home)', 'float((1.0 - ht_share) * lambda_home)',
        'test_explicit_pair_keeps_rare_rate_when_first_share_rounds_to_one'),
    "DISABLE_SUBNORMAL_FALLBACK": (
        'if min(first_share, late_share) <= float_info.min:', 'if False:',
        'test_exact_fallback_keeps_smallest_representable_share_both_directions'),
    "TREAT_MISSING_AS_ZERO_OR_KEEP_UNPAIRED": (
        'ok = np.isfinite(ht) & np.isfinite(sh)', 'ok = np.isfinite(ht) | np.isfinite(sh)',
        'test_pairwise_missing_not_zero_and_invalid_counts_rejected'),
}
spec=importlib.util.spec_from_file_location("e08_id34_tests",TESTS)
tests=importlib.util.module_from_spec(spec)
spec.loader.exec_module(tests)
records={}
for label,(old,new,name) in mutants.items():
    if source.count(old)!=1:raise RuntimeError("mutation target drift")
    exec(compile(source,str(timing.__file__),"exec"), timing.__dict__)
    base=unittest.TextTestRunner(stream=io.StringIO()).run(tests.PairedPeriodIntegrationTests(name))
    if not base.wasSuccessful() or base.testsRun!=1:raise RuntimeError("baseline did not pass")
    mutant=source.replace(old,new,1)
    exec(compile(mutant,str(timing.__file__),"exec"), timing.__dict__)
    r=unittest.TextTestRunner(stream=io.StringIO()).run(tests.PairedPeriodIntegrationTests(name))
    # Missing handling can fail closed with an error on an admissible input.
    exception_type=(r.errors[0][1].splitlines()[-1].split(":")[0] if r.errors else None)
    if r.testsRun!=1 or not (len(r.failures)==1 and not r.errors
            or label.startswith("TREAT_MISSING") and not r.failures and len(r.errors)==1
            and exception_type=="futodds.science.batch2_common.ScienceBatch2Error"):
        raise RuntimeError(f"mutation not detected as expected: {label}")
    records[label]={"case":name,"result":"REJECTED","observed_type":exception_type or "AssertionError",
                    "variant_sha256":sha256(mutant.encode()).hexdigest()}
print(json.dumps({"checks":records,"test_source_sha256":sha256(TESTS.read_bytes()).hexdigest()},sort_keys=True,indent=2))
