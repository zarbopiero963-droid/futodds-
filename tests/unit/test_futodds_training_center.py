from concurrent.futures import ThreadPoolExecutor
from decimal import Decimal, ROUND_FLOOR, localcontext
import sqlite3

import pytest

from scripts.futodds_training_center import Offer, checkpoint, compare_offers, select_backend


@pytest.mark.fast
@pytest.mark.parametrize(("backend", "colab", "expected"), [
    ("auto", False, "local-cpu"), ("auto", True, "colab"),
    ("local-cpu", True, "local-cpu"), ("colab", True, "colab"),
])
def test_local_backends(backend, colab, expected):
    assert select_backend(backend, in_colab=colab, accelerator="cpu") == expected


@pytest.mark.hard
@pytest.mark.parametrize("provider", ["vast", "runpod"])
def test_paid_provisioning_never_enabled(provider):
    with pytest.raises(PermissionError, match="no provider call"):
        select_backend(provider, in_colab=True, accelerator="gpu")


@pytest.mark.hard
def test_colab_requires_runtime_and_current_engine_cannot_claim_gpu():
    with pytest.raises(ValueError, match="requires"):
        select_backend("colab", in_colab=False, accelerator="cpu")
    with pytest.raises(ValueError, match="CPU only"):
        select_backend("colab", in_colab=True, accelerator="gpu")


@pytest.mark.fast
def test_compare_total_cost_and_budget():
    a = Offer("vast", "a", "A", Decimal("0.50"), Decimal("0.75"), 30)
    b = Offer("runpod", "b", "B", Decimal("1.40"), Decimal("0"), 30)
    c = Offer("colab", "c", "CPU", Decimal("0"), Decimal("0"), 60)
    assert [(o.offer_id, cost, ok) for o, cost, ok in compare_offers([a, b, c], Decimal("0.70"))] == [
        ("c", Decimal("0"), True), ("b", Decimal("0.70"), True), ("a", Decimal("1"), False),
    ]


@pytest.mark.hard
@pytest.mark.parametrize("x", ["NaN", "Infinity", "-1"])
def test_invalid_price_cannot_be_ranked(x):
    with pytest.raises(ValueError, match="pricing"):
        compare_offers([Offer("vast", "a", "A", Decimal(x), Decimal(0), 30)], Decimal(1))


@pytest.mark.hard
def test_concurrency_and_fingerprint(tmp_path):
    with ThreadPoolExecutor(max_workers=2) as pool:
        results = list(pool.map(lambda n: checkpoint(tmp_path, {"sha": "a"}, lambda: n), [1, 2]))
    assert results[0][0] == results[1][0]
    assert sorted(x[1] for x in results) == [False, True]
    assert checkpoint(tmp_path, {"sha": "b"}, lambda: 3) == (3, False)


@pytest.mark.hard
def test_retry_after_interruption_then_refuse_corruption(tmp_path):
    def crash():
        raise RuntimeError("interrupted")

    with pytest.raises(RuntimeError, match="interrupted"):
        checkpoint(tmp_path, {"sha": "a"}, crash)
    assert checkpoint(tmp_path, {"sha": "a"}, lambda: {"result": 2}) == ({"result": 2}, False)
    with sqlite3.connect(next(tmp_path.glob("*.sqlite3"))) as db:
        db.execute("UPDATE result SET body=?", (b"{}",))
    with pytest.raises(ValueError, match="corrupted"):
        checkpoint(tmp_path, {"sha": "a"}, lambda: None)


@pytest.mark.hard
def test_exact_budget_guard_even_when_global_context_rounds_down():
    offer = Offer("vast", "a", "A", Decimal("1"), Decimal(0), 1)
    # 1/60 USD exceeds the first bound, but not the next trillionth.
    with localcontext() as ctx:
        ctx.prec, ctx.rounding = 1, ROUND_FLOOR
        assert compare_offers([offer], Decimal("0.016666666666")) == [
            (offer, Decimal("0.016666666667"), False)]
        assert compare_offers([offer], Decimal("0.016666666667")) == [
            (offer, Decimal("0.016666666667"), True)]


@pytest.mark.hard
def test_exact_ranking_when_display_rounding_hides_difference():
    high = Offer("vast", "a", "A", Decimal("0.000000000002"), Decimal(0), 1)
    low = Offer("runpod", "z", "B", Decimal("0.000000000001"), Decimal(0), 1)
    rows = compare_offers([high, low], Decimal("0.000000000001"))
    assert [offer for offer, _, _ in rows] == [low, high]
    assert all(estimate == Decimal("0.000000000001") and ok for _, estimate, ok in rows)
