"""TC-02: compare short-lived GPU catalogue quotes; never provision resources."""
from __future__ import annotations

import argparse
from dataclasses import asdict, dataclass
from datetime import datetime, timedelta, timezone
from decimal import Context, Decimal, localcontext
import json
from pathlib import Path
import re
from urllib.error import URLError
from urllib.parse import urlencode
from urllib.request import HTTPRedirectHandler, ProxyHandler, Request, build_opener

from scripts.futodds_training_center import Offer, compare_offers

VAST = "https://console.vast.ai/api/v0/bundles/"
RUNPOD = "https://api.runpod.io/graphql"
MAX_BYTES = 2 * 1024 * 1024
TTL = timedelta(minutes=10)
SKU = re.compile(r"[A-Za-z0-9][A-Za-z0-9 _+./()\-]{0,95}")
SHA256 = re.compile("[a-f0-9]{64}")
TOKENS = re.compile(r"[A-Za-z0-9_.\-]{8,256}")
MAX_ROWS = 100


def _decimal_operation(calculate):
    # Inputs from number() have at most 12 integer plus 12 fractional digits.
    # Three additions or the fixed VRAM scale fit without rounding here.
    with localcontext(Context(prec=40)):
        return calculate()


class QuoteError(ValueError):
    """Fixed diagnostics never echo provider payloads or credentials."""


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        return None


def read_json(raw):
    if len(raw) > MAX_BYTES:
        raise QuoteError("Quote input exceeds size limit")

    def unique(pairs):
        obj = {}
        for k, v in pairs:
            if k in obj:
                raise QuoteError("Duplicate JSON key")
            obj[k] = v
        return obj

    try:
        return json.loads(raw, parse_float=Decimal, object_pairs_hook=unique)
    except (ValueError, RecursionError, UnicodeError):
        raise QuoteError("Invalid quote JSON") from None


def _send(url, headers, body):
    # No inherited proxies and no redirects. Both endpoints intentionally use POST
    # for bounded read-only operations; there is no general request interface.
    try:
        with build_opener(ProxyHandler({}), NoRedirect()).open(
            Request(url, data=json.dumps(body).encode(), headers=headers, method="POST"), timeout=15
        ) as response:
            if response.status != 200:
                raise QuoteError("Quote provider did not return HTTP 200")
            return read_json(response.read(MAX_BYTES + 1))
    except (URLError, OSError):
        raise QuoteError("Quote provider unavailable or authorization denied") from None


def number(value):
    if not isinstance(value, (str, int, Decimal)) or isinstance(value, bool):
        raise QuoteError("Invalid decimal")
    raw = str(value)
    if not re.fullmatch(r"[0-9]{1,12}(?:\.[0-9]{1,12})?", raw):
        raise QuoteError("Invalid nonnegative decimal")
    return Decimal(raw)


def label(value):
    if not isinstance(value, str) or not SKU.fullmatch(value):
        raise QuoteError("Invalid GPU label")
    return value


def utc(value):
    if isinstance(value, str):
        try:
            value = datetime.fromisoformat(value)
        except ValueError:
            raise QuoteError("Invalid observation time") from None
    if not isinstance(value, datetime) or value.utcoffset() is None:
        raise QuoteError("Timezone-aware observation time is required")
    return value.astimezone(timezone.utc)


@dataclass(frozen=True)
class Quote:
    provider: str
    offer_id: str
    gpu: str
    vram_mb: Decimal
    hourly_usd: Decimal
    observed: datetime
    expires: datetime
    available: bool

    def snapshot(self):
        value = asdict(self)
        for key in ("observed", "expires"):
            value[key] = value[key].isoformat()
        for key in ("vram_mb", "hourly_usd"):
            value[key] = str(value[key])
        return value


def quote(provider, offer_id, gpu, vram_mb, hourly_usd, observed, expires, available):
    if provider not in ("vast", "runpod") or type(available) is not bool:
        raise QuoteError("Unsupported quote profile")
    seen, end = utc(observed), utc(expires)
    if not timedelta(0) < end - seen <= TTL:
        raise QuoteError("Invalid quote validity")
    memory, rate = number(vram_mb), number(hourly_usd)
    if not memory or not rate:
        raise QuoteError("Positive paid GPU capacity and price required")
    return Quote(provider, label(offer_id), label(gpu), memory, rate, seen, end, available)


def _rows(data, key):
    rows = data.get(key) if isinstance(data, dict) else None
    if not isinstance(rows, list) or len(rows) > MAX_ROWS or any(not isinstance(row, dict) for row in rows):
        raise QuoteError("Unsupported quote provider response")
    return rows


def vast_quotes(api_key, *, min_vram_mb, now=None, send=None):
    if not isinstance(api_key, str) or not TOKENS.fullmatch(api_key):
        raise QuoteError("Explicit read credential required")
    if type(min_vram_mb) is not int or not 1 <= min_vram_mb <= 1_000_000:
        raise QuoteError("Invalid minimum VRAM")
    # Use the OpenAPI ondemand enum (the documentation's cURL spells this
    # differently). The server-side filter is checked again after parsing.
    data = (send or _send)(VAST, {"Content-Type": "application/json", "Authorization": "Bearer " + api_key},
                           {"limit": 50, "type": "ondemand", "verified": {"eq": True},
                            "rentable": {"eq": True}, "rented": {"eq": False},
                            "num_gpus": {"eq": 1}, "gpu_ram": {"gte": min_vram_mb}})
    seen = utc(now if now is not None else datetime.now(timezone.utc))
    quotes = []
    if isinstance(data, dict) and isinstance(data.get("offers"), dict):
        data = {"offers": [data["offers"]]}  # Documented singleton response.
    for row in _rows(data, "offers"):
        if (type(row.get("id")) is not int or row["id"] <= 0 or type(row.get("num_gpus")) is not int
                or row["num_gpus"] != 1 or row.get("verification") != "verified"
                or row.get("is_bid") is not False
                or row.get("rentable") is not True or row.get("rented") is not False):
            continue
        mb = number(row.get("gpu_ram"))
        if mb < min_vram_mb:
            continue
        end = seen + TTL
        t = row.get("end_date")
        if t is not None:
            try:
                end = min(end, datetime.fromtimestamp(float(number(t)), timezone.utc))
            except (OverflowError, OSError):
                raise QuoteError("Invalid provider expiry") from None
        if end > seen:
            quotes.append(quote("vast", str(row["id"]), row.get("gpu_name"), mb, row.get("dph_total"),
                                seen, end, True))
    return quotes


def runpod_quotes(api_key, *, gpu_id, now=None, send=None):
    if not isinstance(api_key, str) or not TOKENS.fullmatch(api_key):
        raise QuoteError("Explicit read credential required")
    # This operation is fixed/query-only. JSON quoting plus the identifier
    # allowlist isolate the catalog id from the GraphQL document.
    gpu_id = label(gpu_id)
    query_text = ("query { gpuTypes(input: {id: " + json.dumps(gpu_id) +
                  "}) { id displayName memoryInGb lowestPrice(input: {gpuCount: 1, secureCloud: true})"
                  " { stockStatus uninterruptablePrice availableGpuCounts } } }")
    data = (send or _send)(RUNPOD + "?" + urlencode({"api_key": api_key}),
                           {"Content-Type": "application/json"}, {"query": query_text})
    seen = utc(now if now is not None else datetime.now(timezone.utc))
    if not isinstance(data, dict) or data.get("errors"):
        raise QuoteError("RunPod catalog query failed")
    out = []
    for row in _rows(data.get("data"), "gpuTypes"):
        price = row.get("lowestPrice")
        if row.get("id") != gpu_id or not isinstance(price, dict) or price.get("stockStatus") not in {"High", "Medium", "Low"}:
            continue
        counts = price.get("availableGpuCounts")
        if not isinstance(counts, list) or not any(type(x) is int and x == 1 for x in counts):
            continue
        out.append(quote("runpod", gpu_id, row.get("displayName"), _decimal_operation(lambda: number(row.get("memoryInGb")) * 1000),
                         price.get("uninterruptablePrice"), seen, seen + TTL, True))
    return out


def is_sha(value):
    return isinstance(value, str) and SHA256.fullmatch(value) is not None


def plan(quotes, costs, *, budget, min_vram_mb, workload, now, manual=None):
    if not is_sha(workload):
        raise QuoteError("Expected workload SHA-256")
    if type(min_vram_mb) is not int or not 1 <= min_vram_mb <= 1_000_000:
        raise QuoteError("Invalid minimum VRAM")
    references = {}
    for q in quotes:
        ident = (q.provider, q.offer_id)
        if ident in references:
            raise QuoteError("Duplicate quote identity")
        references[ident] = q
    profiles = {}
    for b in costs:
        if not isinstance(b, dict) or not all(isinstance(b.get(x), str) for x in ("provider", "gpu", "workload_sha256")):
            raise QuoteError("Invalid workload benchmark row")
        key = (b["provider"], b["gpu"], b["workload_sha256"])
        if key in profiles:
            raise QuoteError("Duplicate workload benchmark")
        profiles[key] = b
    offers, excluded = [], []
    now = utc(now)
    for ident, q in references.items():
        b = profiles.get((q.provider, q.gpu, workload), {})
        reason = None
        if not q.available or not q.observed <= now < q.expires:
            reason = "UNAVAILABLE_OR_STALE"
        elif q.vram_mb < min_vram_mb:
            reason = "INSUFFICIENT_VRAM"
        elif (type(b.get("minutes")) is not int or not 1 <= b["minutes"] <= 60 * 24 * 7
              or not is_sha(b.get("benchmark_sha256"))
              or not is_sha(b.get("cost_evidence_sha256"))
              or not {"storage_usd", "transfer_usd", "other_usd"} <= b.keys()):
            reason = "MISSING_APPLICABLE_COST_OR_BENCHMARK"
        if reason:
            excluded.append({"provider": q.provider, "offer_id": q.offer_id, "reason": reason})
        else:
            extras = _decimal_operation(lambda: sum(
                (number(b[k]) for k in ("storage_usd", "transfer_usd", "other_usd")), Decimal(0)))
            offers.append(Offer(q.provider, q.offer_id, q.gpu, q.hourly_usd, extras, b["minutes"]))
    ranked = [{**references[(o.provider,o.offer_id)].snapshot(), "estimated_total_usd": str(cost),
               "currency": "USD", "cost_rounding": "UP_TO_1E-12_USD", "estimated_minutes": o.estimated_minutes, "within_budget": ok,
               "benchmark_sha256": profiles[(o.provider, o.device, workload)]["benchmark_sha256"],
               "cost_evidence_sha256": profiles[(o.provider, o.device, workload)]["cost_evidence_sha256"]}
              for o,cost,ok in compare_offers(offers, budget)]
    suggestion = next((r for r in ranked if r["within_budget"] and
                       (manual is None or manual == (r["provider"], r["offer_id"]))), None)
    return {"mode": "MANUAL" if manual is not None else "AUTO", "status": "ESTIMATES_ONLY",
            "provisioning": "DISABLED", "workload_sha256": workload, "budget_usd": str(budget),
            "suggestion": suggestion, "ranked": ranked, "excluded": excluded}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--quotes", type=Path, required=True, help="Local provider quote snapshot")
    parser.add_argument("--costs", type=Path, required=True, help="Local workload benchmarks and cost evidence")
    parser.add_argument("--budget", required=True)
    parser.add_argument("--workload-sha256", required=True)
    parser.add_argument("--min-vram-mb", required=True, type=int)
    parser.add_argument("--manual", nargs=2, metavar=("PROVIDER", "OFFER_ID"))
    opt = parser.parse_args()
    if not 1 <= opt.min_vram_mb <= 1_000_000:
        parser.error("Invalid minimum VRAM")
    def load_rows(path, key):
        with path.open("rb") as stream:
            return _rows(read_json(stream.read(MAX_BYTES + 1)), key)

    rows = load_rows(opt.quotes, "quotes")
    quotes = [quote(**row) for row in rows]
    print(json.dumps(plan(quotes, load_rows(opt.costs, "costs"), budget=number(opt.budget),
                          min_vram_mb=opt.min_vram_mb, workload=opt.workload_sha256,
                          now=datetime.now(timezone.utc), manual=tuple(opt.manual) if opt.manual else None),
                     allow_nan=False, sort_keys=True))


if __name__ == "__main__":
    main()
