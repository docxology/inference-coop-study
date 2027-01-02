"""Serving-provider attribution for OpenRouter calls.

OpenRouter exposes which provider served a request in several documented places:

* a generation record (``GET /api/v1/generation?id=...``) carries ``provider_name``,
  ``provider_responses`` (including fallback attempts), ``model``, token counts,
  ``total_cost``, ``cache_discount`` and timing fields;
* a chat completion response carries the generation id in the ``X-Generation-Id``
  header, may carry a top-level ``provider`` field, and can include an opt-in
  ``openrouter_metadata`` object with the selected provider and candidate endpoints;
* the endpoint listing (``GET /api/v1/models/{author}/{slug}/endpoints``) gives each
  endpoint's provider, tag, list price, cache-read price, quantization, service tier
  and status.

This module is offline and reads JSON exported from those sources. It contains no
provider client. Given exported per-call records and an endpoint snapshot it reports
provider shares, fallback attempts, quantization mix, and what each call paid against
its serving endpoint's list price.
"""

from __future__ import annotations

import argparse
import json
import math
import statistics
import sys
from pathlib import Path
from typing import Any, Iterable


def _float(value: Any) -> float | None:
    if value is None or isinstance(value, bool):
        return None
    try:
        number = float(value) if isinstance(value, (int, float)) else float(str(value).strip())
    except (ValueError, OverflowError):
        return None
    return number if math.isfinite(number) else None


def _int(value: Any) -> int | None:
    if value is None or isinstance(value, bool):
        return None
    try:
        return int(value)
    except (TypeError, ValueError):
        return None


def _first(*values: Any) -> Any:
    for value in values:
        if value is not None:
            return value
    return None


def _has_identifier(value: Any) -> bool:
    return value is not None and bool(str(value).strip())


def _first_identifier(*values: Any) -> Any:
    """Skip blank wrapper fields without changing an opaque endpoint ID or tag."""
    return next((value for value in values if _has_identifier(value)), None)


def _endpoint_identity(record: dict[str, Any], generation: dict[str, Any],
                       response: dict[str, Any]) -> tuple[Any, Any, bool]:
    """Reconcile direct endpoint fields before looking at any catalog prices."""
    sources = [record, generation, response]
    # A generation response can wrap its data. Both levels may carry identifiers.
    for key in ("generation", "generation_record"):
        envelope = record.get(key)
        if isinstance(envelope, dict):
            sources.append(envelope)
            if isinstance(envelope.get("data"), dict):
                sources.append(envelope["data"])
    ids = [row["endpoint_id"] for row in sources if _has_identifier(row.get("endpoint_id"))]
    tags = [row[key] for row in sources for key in ("endpoint_tag", "endpoint")
            if _has_identifier(row.get(key))]
    conflict = (any(value != ids[0] for value in ids[1:])
                or len({str(value).casefold() for value in tags}) > 1)
    return (ids[0] if ids else None, tags[0] if tags else None, conflict)


def _model_key(model: str | None) -> str | None:
    if not model:
        return None
    text = str(model).strip()
    if text.startswith("openrouter/"):
        text = text[len("openrouter/"):]
    return text


def _normalize_attempt(entry: Any) -> dict[str, Any]:
    if not isinstance(entry, dict):
        return {"provider_name": None, "status": None}
    return {
        "provider_name": _first(entry.get("provider_name"), entry.get("provider")),
        "status": entry.get("status"),
        "endpoint_id": entry.get("endpoint_id"),
        "model": _first(entry.get("model_permaslug"), entry.get("model")),
        "is_byok": entry.get("is_byok"),
    }


def extract_call(record: dict[str, Any]) -> dict[str, Any]:
    """Normalize one exported per-call record.

    A record may wrap a generation record under ``generation`` or ``generation_record``,
    carry the ``GET /api/v1/generation`` response under ``data`` or ``generation``, or
    hold the fields themselves. Response fields may sit at top level or under
    ``response``.
    """
    if not isinstance(record, dict):
        raise TypeError("a per-call record must be a JSON object")

    raw_generation = _first(record.get("generation"), record.get("generation_record"))
    if isinstance(raw_generation, dict) and isinstance(raw_generation.get("data"), dict):
        raw_generation = raw_generation["data"]
    if not isinstance(raw_generation, dict):
        if isinstance(record.get("data"), dict) and any(
            key in record["data"]
            for key in ("provider_name", "provider_responses", "total_cost", "tokens_prompt")
        ):
            raw_generation = record["data"]
        elif any(key in record for key in ("provider_name", "provider_responses", "total_cost", "tokens_prompt")):
            raw_generation = record
        else:
            raw_generation = {}
    generation: dict[str, Any] = raw_generation

    response: dict[str, Any] = record.get("response") if isinstance(record.get("response"), dict) else record
    metadata: dict[str, Any] = {}
    for candidate in (response.get("openrouter_metadata"), generation.get("openrouter_metadata"), record.get("openrouter_metadata")):
        if isinstance(candidate, dict):
            metadata = candidate
            break

    available: list[dict[str, Any]] = []
    endpoints_meta = metadata.get("endpoints") if isinstance(metadata.get("endpoints"), dict) else {}
    for entry in endpoints_meta.get("available") or []:
        if isinstance(entry, dict):
            available.append({
                "provider": entry.get("provider"),
                "model": entry.get("model"),
                "selected": bool(entry.get("selected")),
            })
    selected_candidates = [item["provider"] for item in available if item.get("provider") and item.get("selected")]

    selected_upstream = None
    harness_turns = record.get("provider_turns") if isinstance(record.get("provider_turns"), list) else []
    for turn in reversed(harness_turns):
        if isinstance(turn, dict) and turn.get("upstream_provider"):
            selected_upstream = turn["upstream_provider"]
            break
    provider = _first(generation.get("provider_name"), record.get("provider_name"), selected_upstream,
                      record.get("upstream_provider"), response.get("provider"), record.get("provider"))
    source = "generation" if generation.get("provider_name") else (
        "harness" if (selected_upstream or record.get("upstream_provider")) else (
            "record" if (record.get("provider_name") or record.get("provider")) else (
                "response" if response.get("provider") else None)))
    if not provider and selected_candidates:
        provider = selected_candidates[0]
        source = "openrouter_metadata"

    usage = response.get("usage") if isinstance(response.get("usage"), dict) else {}
    prompt_details = usage.get("prompt_tokens_details") if isinstance(usage.get("prompt_tokens_details"), dict) else {}
    headers = record.get("headers") if isinstance(record.get("headers"), dict) else {}
    header_generation_id = next((v for k, v in headers.items() if str(k).lower() == "x-generation-id"), None)

    prompt_tokens = _int(_first(
        generation.get("tokens_prompt"), generation.get("native_tokens_prompt"),
        usage.get("prompt_tokens"), record.get("prompt_tokens"), record.get("tokens_in"),
    ))
    completion_tokens = _int(_first(
        generation.get("tokens_completion"), generation.get("native_tokens_completion"),
        usage.get("completion_tokens"), record.get("completion_tokens"), record.get("tokens_out"),
        record.get("output_tokens"),
    ))
    cached_tokens = _int(_first(
        generation.get("native_tokens_cached"), prompt_details.get("cached_tokens"),
        record.get("cached_tokens"), record.get("cache_read_tokens"),
    ))
    if prompt_tokens is None and record.get("input_tokens") is not None:
        cache_read = _int(record.get("cache_read_tokens")) or 0
        cache_write = _int(record.get("cache_write_tokens")) or 0
        prompt_tokens = _int(record.get("input_tokens")) + cache_read + cache_write
    cost_usd = _float(_first(
        generation.get("total_cost"), generation.get("usage"), usage.get("cost"),
        record.get("cost_usd"), record.get("cost"),
    ))

    attempts_source = generation.get("provider_responses")
    if isinstance(attempts_source, list) and attempts_source:
        attempts = [_normalize_attempt(item) for item in attempts_source]
    elif isinstance(metadata.get("attempts"), list) and metadata["attempts"]:
        attempts = [_normalize_attempt(item) for item in metadata["attempts"]]
    else:
        attempts = []
    metadata_attempt = _int(metadata.get("attempt"))
    attempt_count = len(attempts) if attempts else (metadata_attempt if metadata_attempt else (1 if provider else 0))
    fallback = attempt_count > 1 or (metadata_attempt is not None and metadata_attempt > 1)

    model = _first(
        generation.get("model"), response.get("model"), record.get("model"),
        metadata.get("requested"), record.get("route"),
    )
    route = _first(record.get("route"), metadata.get("requested"), record.get("requested_model"))
    generation_id = _first(
        record.get("generation_id"), generation.get("id"), response.get("id"),
        record.get("response_id"), response.get("response_id"),
        header_generation_id, record.get("id"),
    )
    service_tier = _first(generation.get("service_tier"), response.get("service_tier"), record.get("service_tier"))
    endpoint_id, endpoint_tag, endpoint_conflict = _endpoint_identity(record, generation, response)
    if endpoint_id is None and not endpoint_conflict:
        # A failed fallback attempt can identify a different endpoint.
        for attempt in reversed(attempts):
            attempted_provider = attempt.get("provider_name")
            if attempted_provider and str(attempted_provider).strip().casefold() != str(provider).strip().casefold():
                continue
            status = attempt.get("status")
            if status is None or 200 <= (_int(status) or 0) < 300:
                endpoint_id = _first_identifier(attempt.get("endpoint_id"))
                break

    return {
        "call_id": _first(record.get("call_id"), generation_id),
        "route": route,
        "model": model,
        "provider_name": str(provider).strip() if provider else None,
        "provider_source": source,
        "generation_id": str(generation_id) if generation_id else None,
        "served_model": _first(generation.get("model"), response.get("model")),
        "prompt_tokens": prompt_tokens,
        "completion_tokens": completion_tokens,
        "cached_tokens": cached_tokens,
        "cost_usd": cost_usd,
        "cache_discount_usd": _float(_first(generation.get("cache_discount"), record.get("cache_discount"))),
        "service_tier": service_tier,
        "endpoint_tag": endpoint_tag,
        "endpoint_id": endpoint_id,
        "endpoint_conflict": endpoint_conflict,
        "attempts": attempts,
        "attempt_count": attempt_count,
        "fallback": fallback,
        "available_providers": available,
        "selected_candidates": selected_candidates,
    }


def _normalize_endpoint(entry: dict[str, Any], model: str | None = None) -> dict[str, Any] | None:
    if not isinstance(entry, dict):
        return None
    pricing = entry.get("pricing") if isinstance(entry.get("pricing"), dict) else {}
    provider = entry.get("provider_name") or entry.get("provider")
    if not provider:
        return None
    return {
        "provider_name": str(provider).strip(),
        "tag": entry.get("tag"),
        "endpoint_id": entry.get("endpoint_id"),
        "model": _first(entry.get("model_id"), model),
        "quantization": entry.get("quantization") or "unknown",
        "service_tier": entry.get("service_tier"),
        "status": entry.get("status"),
        "prompt": _float(pricing.get("prompt")),
        "completion": _float(pricing.get("completion")),
        "cache_read": _float(pricing.get("input_cache_read")),
    }


_ENDPOINT_MISMATCH = "recorded endpoint does not match the provider listing"


class EndpointCatalog:
    """Endpoint listings exported from OpenRouter's model endpoints API."""

    def __init__(self, models: dict[str, list[dict[str, Any]]] | None = None) -> None:
        self._models: dict[str, list[dict[str, Any]]] = {}
        for key, endpoints in (models or {}).items():
            normalized = _model_key(key)
            if normalized:
                self._models[normalized] = list(endpoints)

    @classmethod
    def from_payload(cls, payload: Any) -> "EndpointCatalog":
        """Read one endpoints response, a list of them, or a ``{model: payload}`` map."""
        catalog = cls()
        catalog._ingest(payload, None)
        return catalog

    def _ingest(self, payload: Any, model_hint: str | None) -> None:
        if isinstance(payload, list):
            if payload and all(isinstance(item, dict) and ("endpoints" in item or "data" in item) for item in payload):
                for item in payload:
                    self._ingest(item, None)
            else:
                for item in payload:
                    endpoint = _normalize_endpoint(item, model_hint)
                    if endpoint and endpoint.get("model"):
                        key = _model_key(endpoint["model"])
                        if key:
                            self._models.setdefault(key, []).append(endpoint)
            return
        if not isinstance(payload, dict):
            return
        if "data" in payload and isinstance(payload["data"], dict) and isinstance(payload["data"].get("endpoints"), list):
            data = payload["data"]
            model = data.get("id") or data.get("model_id") or model_hint
            self._add_endpoints(model, data.get("endpoints") or [])
            return
        if isinstance(payload.get("endpoints"), list):
            model = payload.get("id") or payload.get("model_id") or model_hint
            self._add_endpoints(model, payload.get("endpoints") or [])
            return
        if "provider_name" in payload or "provider" in payload:
            endpoint = _normalize_endpoint(payload, model_hint)
            if endpoint and model_hint:
                self._models.setdefault(_model_key(model_hint) or model_hint, []).append(endpoint)
            return
        # A map from model id to a listing or endpoint list.
        for key, value in payload.items():
            if isinstance(value, (dict, list)):
                self._ingest(value, str(key))

    def _add_endpoints(self, model: str | None, raw_endpoints: Iterable[Any]) -> None:
        key = _model_key(model)
        if not key:
            return
        endpoints = [e for e in (_normalize_endpoint(item, model) for item in raw_endpoints) if e]
        self._models.setdefault(key, []).extend(endpoints)

    def models(self) -> list[str]:
        return sorted(self._models)

    def candidates(self, model: str | None, provider_name: str) -> list[dict[str, Any]]:
        key = _model_key(model)
        if not key:
            return []
        wanted = provider_name.strip().casefold()
        return [e for e in self._models.get(key, []) if e["provider_name"].casefold() == wanted]

    def match(self, model: str | None, provider_name: str, *, service_tier: str | None = None,
              endpoint_tag: str | None = None, endpoint_id: str | None = None) -> dict[str, Any]:
        """Require agreement on recorded IDs and tags whenever the listing provides them."""
        candidates = self.candidates(model, provider_name)
        if not candidates:
            return {"resolved": False, "candidates": [], "pricing": None,
                    "quantization": "unknown", "reason": "provider not in endpoint listing"}

        # A provider-level price is a fallback only when the relevant listing
        # omits the identifier. Anonymous rows cannot override an explicit conflict.
        if _has_identifier(endpoint_id) and any(_has_identifier(e.get("endpoint_id")) for e in candidates):
            candidates = [e for e in candidates if e.get("endpoint_id") == endpoint_id]
        if _has_identifier(endpoint_tag) and any(_has_identifier(e.get("tag")) for e in candidates):
            candidates = [e for e in candidates if _has_identifier(e.get("tag"))
                          and str(e["tag"]).casefold() == str(endpoint_tag).casefold()]
        if not candidates:
            return {"resolved": False, "candidates": [], "pricing": None,
                    "quantization": "unknown", "reason": _ENDPOINT_MISMATCH}
        if service_tier and len(candidates) > 1:
            by_tier = [e for e in candidates if e.get("service_tier") and str(e["service_tier"]).casefold() == str(service_tier).casefold()]
            if by_tier:
                candidates = by_tier
        prices = {(e["prompt"], e["completion"], e["cache_read"]) for e in candidates}
        if len(prices) == 1 and next(iter(prices))[0] is not None and next(iter(prices))[1] is not None:
            prompt, completion, cache_read = next(iter(prices))
            quantizations = sorted({str(e.get("quantization") or "unknown") for e in candidates})
            return {
                "resolved": True,
                "candidates": candidates,
                "pricing": {"prompt": prompt, "completion": completion, "cache_read": cache_read},
                "quantization": quantizations[0] if len(quantizations) == 1 else "mixed",
                "reason": None,
            }
        return {"resolved": False, "candidates": candidates, "pricing": None,
                "quantization": "mixed" if len({e.get("quantization") for e in candidates}) > 1 else
                str(candidates[0].get("quantization") or "unknown"),
                "reason": "provider has multiple endpoints with different prices"}


def list_cost_usd(pricing: dict[str, float | None], prompt_tokens: int | None,
                  completion_tokens: int | None, cached_tokens: int | None = None) -> float | None:
    """A call's cost at its serving endpoint's list prices, using cache-read pricing when known."""
    prompt = pricing.get("prompt")
    completion = pricing.get("completion")
    if prompt is None or completion is None or prompt_tokens is None or completion_tokens is None:
        return None
    cached_rate = pricing.get("cache_read")
    cached = 0
    if cached_tokens and cached_tokens > 0 and cached_rate is not None:
        cached = max(0, min(int(cached_tokens), int(prompt_tokens)))
    uncached = max(0, int(prompt_tokens) - cached)
    return uncached * prompt + cached * float(cached_rate or 0.0) + int(completion_tokens) * completion


def _round(value: float | None, places: int = 6) -> float | None:
    return None if value is None else round(value, places)


def _distribution(values: list[float]) -> dict[str, Any]:
    if not values:
        return {"calls": 0, "median": None, "min": None, "max": None}
    return {
        "calls": len(values),
        "median": _round(statistics.median(values)),
        "min": _round(min(values)),
        "max": _round(max(values)),
    }


def analyze_calls(records: Iterable[dict[str, Any]], catalog: EndpointCatalog | None = None) -> dict[str, Any]:
    """Aggregate serving-provider attribution over exported per-call records."""
    calls = [extract_call(record) for record in records]
    attributed = [call for call in calls if call["provider_name"]]
    providers: dict[str, dict[str, Any]] = {}
    models: dict[str, dict[str, int]] = {}
    all_ratios: list[float] = []
    unresolved_calls = 0
    missing_pricing_calls = 0

    for call in calls:
        provider_name = call["provider_name"]
        if not provider_name:
            continue
        key = provider_name.casefold()
        entry = providers.setdefault(key, {
            "provider_name": provider_name,
            "calls": 0,
            "cost_usd": 0.0,
            "cost_known_calls": 0,
            "prompt_tokens": 0,
            "completion_tokens": 0,
            "cached_tokens": 0,
            "fallback_calls": 0,
            "attempts": 0,
            "quantizations": {},
            "ratios": [],
        })
        entry["calls"] += 1
        if call["cost_usd"] is not None:
            entry["cost_usd"] += call["cost_usd"]
            entry["cost_known_calls"] += 1
        entry["prompt_tokens"] += call["prompt_tokens"] or 0
        entry["completion_tokens"] += call["completion_tokens"] or 0
        entry["cached_tokens"] += call["cached_tokens"] or 0
        entry["attempts"] += call["attempt_count"]
        if call["fallback"]:
            entry["fallback_calls"] += 1
        model_label = call["model"] or call["route"] or "unknown"
        model_bucket = models.setdefault(model_label, {})
        model_bucket[provider_name] = model_bucket.get(provider_name, 0) + 1

        match = None
        if catalog is not None and not call["endpoint_conflict"]:
            fields = {"service_tier": call["service_tier"], "endpoint_tag": call["endpoint_tag"],
                      "endpoint_id": call["endpoint_id"]}
            match = catalog.match(call["model"], provider_name, **fields)
            # Only an absent provider listing permits route fallback. Distinct
            # served-model prices and conflicting identifiers stay unresolved.
            if (not match["candidates"] and match["reason"] != _ENDPOINT_MISMATCH
                    and call["route"] and call["route"] != call["model"]):
                match = catalog.match(call["route"], provider_name, **fields)
        if match and match["resolved"]:
            quantization = match["quantization"] or "unknown"
            entry["quantizations"][quantization] = entry["quantizations"].get(quantization, 0) + 1
            list_cost = list_cost_usd(match["pricing"], call["prompt_tokens"],
                                      call["completion_tokens"], call["cached_tokens"])
            if list_cost and list_cost > 0 and call["cost_usd"] is not None:
                ratio = call["cost_usd"] / list_cost
                entry["ratios"].append(ratio)
                all_ratios.append(ratio)
            else:
                missing_pricing_calls += 1
        else:
            entry["quantizations"]["unknown"] = entry["quantizations"].get("unknown", 0) + 1
            if catalog is not None:
                unresolved_calls += 1

    total_calls = len(calls)
    total_attributed = len(attributed)
    total_cost = sum(entry["cost_usd"] for entry in providers.values())
    if not math.isfinite(total_cost):
        raise ValueError("total provider cost is not finite")
    provider_rows = []
    for entry in sorted(providers.values(), key=lambda item: (-item["calls"], item["provider_name"].casefold())):
        ratios = entry.pop("ratios")
        provider_rows.append({
            **entry,
            "call_share": _round(entry["calls"] / total_attributed) if total_attributed else None,
            "cost_share": _round(entry["cost_usd"] / total_cost) if total_cost else None,
            "cost_usd": _round(entry["cost_usd"]),
            "quantizations": dict(sorted(entry["quantizations"].items())),
            "paid_vs_endpoint_list": _distribution(ratios),
        })

    summary: dict[str, Any] = {
        "calls": total_calls,
        "attributed": total_attributed,
        "unattributed": total_calls - total_attributed,
        "fallback_calls": sum(1 for call in attributed if call["fallback"]),
        "attempts": sum(call["attempt_count"] for call in attributed),
        "providers": provider_rows,
        "paid_vs_endpoint_list": _distribution(all_ratios),
        "models": {model: dict(sorted(counts.items())) for model, counts in sorted(models.items())},
    }
    if catalog is not None:
        summary["unresolved_endpoint_pricing_calls"] = unresolved_calls
        summary["missing_endpoint_pricing_calls"] = missing_pricing_calls
    return summary


def _load_records(path: Path) -> list[dict[str, Any]]:
    text = path.read_text(encoding="utf-8")
    stripped = text.lstrip()
    if not stripped:
        return []
    if stripped.startswith("["):
        payload = json.loads(stripped)
        if not isinstance(payload, list):
            raise ValueError(f"{path}: expected a JSON array of call records")
        return payload
    if stripped.startswith("{"):
        try:
            payload = json.loads(stripped)
        except json.JSONDecodeError:
            payload = None
        if isinstance(payload, dict) and isinstance(payload.get("calls"), list):
            return payload["calls"]
    records: list[dict[str, Any]] = []
    for line_number, line in enumerate(text.splitlines(), start=1):
        if not line.strip():
            continue
        item = json.loads(line)
        if not isinstance(item, dict):
            raise ValueError(f"{path}:{line_number}: expected a JSON object")
        records.append(item)
    return records


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="icoop attribution",
        description="Aggregate OpenRouter serving-provider attribution from exported JSON records (offline).",
    )
    parser.add_argument("--calls", required=True, metavar="PATH",
                        help="JSONL (or JSON array) of exported per-call records, each with a generation record or provider fields")
    parser.add_argument("--endpoints", metavar="PATH",
                        help="JSON endpoint catalog snapshot from the models endpoints API")
    parser.add_argument("--out", metavar="PATH", help="write the summary JSON here instead of stdout")
    args = parser.parse_args(argv)
    try:
        records = _load_records(Path(args.calls))
        catalog = None
        if args.endpoints:
            catalog = EndpointCatalog.from_payload(json.loads(Path(args.endpoints).read_text(encoding="utf-8")))
        summary = analyze_calls(records, catalog)
        text = json.dumps(summary, indent=2, sort_keys=True, allow_nan=False) + "\n"
    except (OSError, ValueError, TypeError) as error:
        print(f"icoop attribution: {error}", file=sys.stderr)
        return 2
    if args.out:
        Path(args.out).write_text(text, encoding="utf-8")
    else:
        print(text, end="")
    return 0
