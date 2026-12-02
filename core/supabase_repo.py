from __future__ import annotations

import json
import os
import urllib.error
import urllib.parse
import urllib.request
from typing import Any


def _get_rest_base() -> str:
    raw = os.environ.get("SUPABASE_URL", "").strip().rstrip("/")
    if not raw:
        raise RuntimeError("متغير SUPABASE_URL غير مضبوط في البيئة.")
    if raw.endswith("/rest/v1"):
        return raw
    return f"{raw}/rest/v1"


def _get_headers(extra: dict[str, str] | None = None) -> dict[str, str]:
    key = os.environ.get("SUPABASE_KEY", "").strip()
    if not key:
        raise RuntimeError("متغير SUPABASE_KEY غير مضبوط في البيئة.")
    headers = {
        "apikey": key,
        "Content-Type": "application/json",
        "Accept": "application/json",
    }
    if key.startswith("eyJ"):
        headers["Authorization"] = f"Bearer {key}"
    if extra:
        headers.update(extra)
    return headers


def _request(
    method: str,
    endpoint: str,
    params: dict[str, str] | None = None,
    payload: Any = None,
    extra_headers: dict[str, str] | None = None,
) -> Any:
    base = _get_rest_base()
    url = f"{base}/{endpoint.lstrip('/')}"
    if params:
        qs = urllib.parse.urlencode(
            params,
            quote_via=urllib.parse.quote,
            safe=".,()",
        )
        url = f"{url}?{qs}"

    data = None
    if payload is not None:
        data = json.dumps(payload, ensure_ascii=False).encode("utf-8")

    req = urllib.request.Request(
        url,
        data=data,
        headers=_get_headers(extra_headers),
        method=method,
    )
    try:
        with urllib.request.urlopen(req, timeout=15) as resp:
            raw = resp.read().decode("utf-8").strip()
            return json.loads(raw) if raw else None
    except urllib.error.HTTPError as exc:
        err_body = exc.read().decode("utf-8", errors="replace")
        raise RuntimeError(f"Supabase HTTP {exc.code}: {err_body}") from exc
    except urllib.error.URLError as exc:
        raise RuntimeError(f"تعذر الاتصال بـ Supabase: {exc.reason}") from exc


def ping() -> bool:
    try:
        _request("GET", "app_meta", params={"select": "id", "limit": "1"})
        return True
    except Exception:
        return False


def load_execution_logs(schema_version: int) -> dict[str, Any]:
    meta_rows = _request("GET", "app_meta", params={"select": "active_week", "id": "eq.1"}) or []
    active_week = int(meta_rows[0]["active_week"]) if meta_rows else 1

    habits_rows = _request(
        "GET",
        "daily_habits",
        params={"select": "week,day_name,prayers_status,baqarah_status,sleep_before_10"},
    ) or []
    sessions_rows = _request(
        "GET",
        "study_sessions",
        params={"select": "week,day_name,course_id,hours,solved,topic"},
    ) or []

    daily_habits = [
        {
            "week": int(r["week"]),
            "day_name": str(r["day_name"]).strip(),
            "prayers_status": str(r.get("prayers_status") or "").strip(),
            "baqarah_status": str(r.get("baqarah_status") or "").strip(),
            "sleep_before_10": str(r.get("sleep_before_10") or "").strip(),
        }
        for r in habits_rows
    ]
    study_sessions = [
        {
            "week": int(r["week"]),
            "day_name": str(r["day_name"]).strip(),
            "course_id": str(r["course_id"]).strip().lower(),
            "hours": round(float(r.get("hours") or 0.0), 2),
            "solved": int(r.get("solved") or 0),
            "topic": str(r.get("topic") or "").strip(),
        }
        for r in sessions_rows
    ]

    return {
        "schema_version": schema_version,
        "active_week": max(1, min(35, active_week)),
        "daily_habits": daily_habits,
        "study_sessions": study_sessions,
    }


def upsert_day_entry(
    w_num: int,
    d_clean: str,
    cid: str,
    hrs: float,
    solved_int: int,
    topic_clean: str,
    prayers_clean: str,
    baqarah_clean: str,
    sleep_clean: str,
    schema_version: int,
) -> dict[str, Any]:
    if hrs > 0.0 or solved_int > 0 or topic_clean:
        _request(
            "POST",
            "study_sessions",
            params={"on_conflict": "week,day_name,course_id"},
            payload={
                "week": w_num,
                "day_name": d_clean,
                "course_id": cid,
                "hours": hrs,
                "solved": solved_int,
                "topic": topic_clean,
            },
            extra_headers={"Prefer": "resolution=merge-duplicates,return=minimal"},
        )

    if prayers_clean or baqarah_clean or sleep_clean:
        existing_rows = _request(
            "GET",
            "daily_habits",
            params={
                "week": f"eq.{w_num}",
                "day_name": f"eq.{d_clean}",
                "select": "prayers_status,baqarah_status,sleep_before_10",
            },
        ) or []
        prev = existing_rows[0] if existing_rows else {}
        merged = {
            "week": w_num,
            "day_name": d_clean,
            "prayers_status": prayers_clean or str(prev.get("prayers_status") or ""),
            "baqarah_status": baqarah_clean or str(prev.get("baqarah_status") or ""),
            "sleep_before_10": sleep_clean or str(prev.get("sleep_before_10") or ""),
        }
        _request(
            "POST",
            "daily_habits",
            params={"on_conflict": "week,day_name"},
            payload=merged,
            extra_headers={"Prefer": "resolution=merge-duplicates,return=minimal"},
        )

    _request(
        "POST",
        "app_meta",
        params={"on_conflict": "id"},
        payload={"id": 1, "active_week": w_num},
        extra_headers={"Prefer": "resolution=merge-duplicates,return=minimal"},
    )
    return load_execution_logs(schema_version)


def delete_study_session(w_num: int, d_clean: str, cid: str) -> bool:
    deleted = _request(
        "DELETE",
        "study_sessions",
        params={
            "week": f"eq.{w_num}",
            "day_name": f"eq.{d_clean}",
            "course_id": f"eq.{cid}",
        },
        extra_headers={"Prefer": "return=representation"},
    )
    return bool(deleted)


def reset_execution_logs() -> None:
    _request("DELETE", "study_sessions", params={"week": "gte.1"})
    _request("DELETE", "daily_habits", params={"week": "gte.1"})
    _request(
        "POST",
        "app_meta",
        params={"on_conflict": "id"},
        payload={"id": 1, "active_week": 1},
        extra_headers={"Prefer": "resolution=merge-duplicates,return=minimal"},
    )
