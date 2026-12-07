from datetime import datetime, timedelta, timezone
from decimal import Decimal, ROUND_FLOOR, localcontext
import json
import subprocess
import sys
from urllib.error import URLError

import pytest

from scripts import futodds_training_quotes as q

T = datetime(2026, 12, 5, 16, tzinfo=timezone.utc)
WORK, BENCH, COST = "1" * 64, "2" * 64, "3" * 64
KEY = "test012345"


def vast(**updates):
    return {"id": 123, "gpu_name": "RTX 4090", "gpu_ram": 24000, "dph_total": "0.60",
            "num_gpus": 1, "verification": "verified", "rentable": True, "rented": False,
            "is_bid": False, "end_date": int((T + timedelta(minutes=5)).timestamp()), **updates}


def runpod(**updates):
    return {"id": "NVIDIA RTX A4000", "displayName": "RTX A4000", "memoryInGb": 16,
            "lowestPrice": {"stockStatus": "High", "uninterruptablePrice": "0.40",
                            "availableGpuCounts": [1, 2], **updates}}


def catalog():
    a = q.vast_quotes(KEY, min_vram_mb=12000, now=T, send=lambda *_: {"offers": [vast()]})
    b = q.runpod_quotes(KEY, gpu_id="NVIDIA RTX A4000", now=T,
                        send=lambda *_: {"data": {"gpuTypes": [runpod()]}})
    return a + b


def costs():
    return [{"provider": provider, "gpu": gpu, "workload_sha256": WORK, "benchmark_sha256": BENCH,
             "cost_evidence_sha256": COST, "minutes": minutes, "storage_usd": storage,
             "transfer_usd": "0.10", "other_usd": "0"}
            for provider,gpu,minutes,storage in [("vast","RTX 4090",30,"0.10"),("runpod","RTX A4000",60,"0.30")]]


@pytest.mark.fast
@pytest.mark.parametrize("as_list", [True, False])
def test_vast_exact_read_filters_and_expiration(as_list):
    def send(url, headers, body):
        assert url == q.VAST and headers["Authorization"] == "Bearer " + KEY
        assert body["type"] == "ondemand" and body["num_gpus"] == {"eq": 1}
        return {"offers": [vast()] if as_list else vast()}

    item, = q.vast_quotes(KEY, min_vram_mb=16000, now=T, send=send)
    assert item.expires == T + timedelta(minutes=5)
    assert item.hourly_usd == Decimal("0.60")


@pytest.mark.fast
def test_runpod_fixed_secure_catalog_query():
    def send(url, headers, body):
        assert url == q.RUNPOD + "?api_key=" + KEY and "Authorization" not in headers
        assert body["query"].startswith("query { gpuTypes") and "secureCloud: true" in body["query"]
        assert "mutation" not in body["query"]
        return {"data": {"gpuTypes": [runpod()]}}

    item, = q.runpod_quotes(KEY, gpu_id="NVIDIA RTX A4000", now=T, send=send)
    assert item.vram_mb == 16000 and item.hourly_usd == Decimal("0.40")
    assert KEY not in str(item.snapshot())


@pytest.mark.fast
def test_choose_total_not_hourly_and_manual_respects_budget():
    kw = dict(budget=Decimal("0.60"), min_vram_mb=12000, workload=WORK, now=T)
    result = q.plan(catalog(), costs(), **kw)
    assert result["provisioning"] == "DISABLED"
    assert result["suggestion"]["provider"] == "vast"
    assert [Decimal(r["estimated_total_usd"]) for r in result["ranked"]] == [Decimal(".50"), Decimal(".80")]
    assert q.plan(catalog(),costs(),manual=("runpod","NVIDIA RTX A4000"),**kw)["suggestion"] is None
    assert q.plan(catalog(),costs(),manual=("vast","123"),**kw)["suggestion"]["offer_id"] == "123"


@pytest.mark.hard
@pytest.mark.parametrize("update", [{"is_bid":True}, {"rentable":False}, {"rented":True},
                                     {"num_gpus":2}, {"gpu_ram":1000}, {"end_date":1}])
def test_vast_rejects_unsuitable_inventory(update):
    assert q.vast_quotes(KEY,min_vram_mb=12000,now=T,send=lambda *_:{"offers":[vast(**update)]}) == []


@pytest.mark.hard
def test_plan_excludes_stale_wrong_workload_and_missing_extra():
    kw = dict(budget=Decimal("1"), min_vram_mb=12000, workload=WORK, now=T + timedelta(minutes=5))
    c = costs()
    c[1].pop("transfer_usd")
    a = q.plan(catalog(),c,**kw)
    assert a["suggestion"] is None
    assert [r["reason"] for r in a["excluded"]] == ["UNAVAILABLE_OR_STALE","MISSING_APPLICABLE_COST_OR_BENCHMARK"]
    kw["now"] = T
    kw["workload"] = "4" * 64
    assert q.plan(catalog(),costs(),**kw)["ranked"] == []


@pytest.mark.hard
def test_runpod_denial_and_ineligible_stock():
    fn = lambda response: q.runpod_quotes(KEY, gpu_id="NVIDIA RTX A4000", now=T, send=lambda *_: response)
    assert fn({"data":{"gpuTypes":[runpod(stockStatus="None")]}}) == []
    assert fn({"data":{"gpuTypes":[runpod(availableGpuCounts=[True, 2])]}}) == []
    with pytest.raises(q.QuoteError, match="query failed"):
        fn({"errors":[{"message":KEY}]})


@pytest.mark.hard
def test_refuse_mutating_graphql_and_no_secret_in_error(monkeypatch):
    def fail(*_args, **_kw):
        raise AssertionError("no request")
    with pytest.raises(q.QuoteError, match="label"):
        q.runpod_quotes(KEY, gpu_id='x"} mutation', send=fail)

    class Broken:
        def open(self, request, timeout):
            assert q.RUNPOD in request.full_url and timeout == 15
            raise URLError(request.full_url)
    monkeypatch.setattr(q, "build_opener", lambda *_: Broken())
    with pytest.raises(q.QuoteError) as e:
        q.runpod_quotes(KEY, gpu_id="NVIDIA RTX A4000")
    assert KEY not in str(e.value) and e.value.__cause__ is None


@pytest.mark.hard
def test_malformed_price_key_and_duplicates():
    with pytest.raises(q.QuoteError):
        q.number("NaN")
    with pytest.raises(q.QuoteError):
        q.read_json(b'{"x":1,"x":2}')
    quotes = catalog()
    with pytest.raises(q.QuoteError, match="Duplicate quote"):
        q.plan(quotes+quotes, costs(),budget=Decimal(1),min_vram_mb=1,workload=WORK,now=T)


@pytest.mark.fast
def test_cli_without_api_creds_compares_local_snapshots(tmp_path):
    a,b=tmp_path/"a.json",tmp_path/"b.json"
    old_time = T.replace(year=2010)
    old = q.quote("vast","123","RTX 4090","24000","0.60",old_time,old_time+q.TTL,True)
    a.write_text(json.dumps({"quotes":[old.snapshot()]}))
    b.write_text(json.dumps({"costs":costs()}))
    out=subprocess.check_output([sys.executable,"-m","scripts.futodds_training_quotes","--quotes",str(a),"--costs",str(b),
           "--budget","1","--workload-sha256",WORK,"--min-vram-mb","12000"],text=True)
    obj=json.loads(out)
    assert obj["provisioning"]=="DISABLED" and obj["suggestion"] is None
    assert obj["excluded"][0]["reason"]=="UNAVAILABLE_OR_STALE"


@pytest.mark.hard
def test_vram_and_extra_costs_are_context_independent():
    with localcontext() as ctx:
        ctx.prec, ctx.rounding = 1, ROUND_FLOOR
        available = catalog()
        assert available[1].vram_mb == Decimal(16000)
        res = q.plan(available, costs(), budget=Decimal("0.49"), min_vram_mb=12000,
                     workload=WORK, now=T)
        assert [Decimal(r["estimated_total_usd"]) for r in res["ranked"]] == [Decimal(".50"), Decimal(".80")]
        assert res["suggestion"] is None
