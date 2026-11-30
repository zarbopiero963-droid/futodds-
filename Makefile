# FUTODDS test tiers. FAST is the default local and CI suite.
# Existing unmarked tests are included in FAST (they are not hard/real_data/full).
PYTEST ?= pytest
PYTEST_FAST_EXPR = not hard and not real_data and not full

.PHONY: test test-fast test-hard test-real-data test-full

test: test-fast

test-fast:
	$(PYTEST) -m "$(PYTEST_FAST_EXPR)"

test-hard:
	$(PYTEST) -m "hard"

test-real-data:
	$(PYTEST) -m "real_data"

# FULL = every collected test that is available in this environment.
# real_data tests are skipped unless datasets/credentials are present.
test-full:
	$(PYTEST)
