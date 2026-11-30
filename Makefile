# FUTODDS test tiers. FAST is the default local and CI suite.
# Existing unmarked tests are included in FAST (they are not hard/real_data/full).
PYTEST ?= pytest
PYTEST_FAST_EXPR = not hard and not real_data and not full

.PHONY: test test-fast test-hard test-real-data test-real test-full

test: test-fast

test-fast:
	$(PYTEST) -m "$(PYTEST_FAST_EXPR)"

test-hard:
	$(PYTEST) -m "hard"

# Certification: fail closed if mandatory real datasets are missing.
test-real-data test-real:
	FUTODDS_STRICT_DATA=1 $(PYTEST) -m "real_data"

# FULL certification = every collected test. FUTODDS_STRICT_DATA=1 makes
# real_data tests pytest.fail (not skip) when mandatory datasets are absent,
# so a certification run cannot exit 0 with those tests skipped.
test-full:
	FUTODDS_STRICT_DATA=1 $(PYTEST)

# Central PRE-MATCH orchestrator (t432u / PL-14). See docs/MAKEFILE_PATCH.md.
-include Makefile.orchestrator.inc

-include Makefile.autonomy.inc
