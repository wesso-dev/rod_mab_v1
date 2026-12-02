from __future__ import annotations

import json
import os
import shutil
from pathlib import Path
from typing import Any

from core import supabase_repo
from core.env_loader import load_env

load_env()

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
PLAN_PATH = DATA_DIR / "plan_realistic_mid.json"
LOG_PATH = DATA_DIR / "weeks_log.json"

SCHEMA_VERSION = 2

SAT_TO_THU: list[str] = [
    "السبت",
    "الأحد",
    "الإثنين",
    "الثلاثاء",
    "الأربعاء",
    "الخميس",
]
DAY_INDEX: dict[str, int] = {name: idx for idx, name in enumerate(SAT_TO_THU)}

COURSE_META: list[dict[str, Any]] = [
    {"id": "c1", "name": "CMU 15-122 + King + C Lib", "phase": 1, "target_eff": 200.0},
    {"id": "c2", "name": "MIT 6.042J + Rosen", "phase": 1, "target_eff": 170.0},
    {"id": "c3", "name": "Prep: CS50P + HTTP/JS/SQL", "phase": 2, "target_eff": 100.0},
    {"id": "c4", "name": "MIT 6.1210 (6.006) + CLRS", "phase": 3, "target_eff": 170.0},
    {"id": "c5", "name": "CMU 15-251 (FSM/RegLang)", "phase": 3, "target_eff": 60.0},
    {"id": "c6", "name": "CLI Parser Tool + 10 Writeups", "phase": 3, "target_eff": 80.0},
]

VALID_COURSE_IDS: set[str] = {c["id"] for c in COURSE_META} | {"practice"}
VALID_PRAYERS: set[str] = {"", "في وقتها", "تأخير بسيط", "متأخرة"}
VALID_BAQARAH: set[str] = {"", "مكتملة", "جزء منها", "لم تتم"}
VALID_SLEEP: set[str] = {"", "نعم", "لا"}


def get_storage_mode() -> str:
    return os.environ.get("STORAGE_MODE", "local").strip().lower()


def _is_supabase() -> bool:
    return get_storage_mode() == "supabase"


def _default_logs() -> dict[str, Any]:
    return {
        "schema_version": SCHEMA_VERSION,
        "active_week": 1,
        "daily_habits": [],
        "study_sessions": [],
    }


def _atomic_write_json(path: Path, payload: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp_path = path.with_suffix(path.suffix + ".tmp")
    raw_text = json.dumps(payload, ensure_ascii=False, indent=2) + "\n"
    with open(tmp_path, "w", encoding="utf-8") as fh:
        fh.write(raw_text)
        fh.flush()
        os.fsync(fh.fileno())
    os.replace(tmp_path, path)


def _validate_week_day(week: int, day_name: str) -> tuple[int, str]:
    try:
        w_num = int(week)
    except (TypeError, ValueError) as exc:
        raise ValueError("رقم الأسبوع يجب أن يكون عددًا صحيحًا بين 1 و 35.") from exc
    if not (1 <= w_num <= 35):
        raise ValueError("رقم الأسبوع خارج النطاق المسموح (1 إلى 35).")

    d_clean = str(day_name or "").strip()
    if d_clean not in DAY_INDEX:
        raise ValueError(f"اسم اليوم غير صالح: {d_clean}. المسموح من السبت إلى الخميس فقط.")
    return w_num, d_clean


def _validate_course(course_id: str) -> str:
    cid = str(course_id or "").strip().lower()
    if cid not in VALID_COURSE_IDS:
        raise ValueError(f"معرّف الكورس غير صالح: {course_id}.")
    return cid


def _sort_logs_in_place(logs: dict[str, Any]) -> None:
    logs["daily_habits"].sort(
        key=lambda r: (int(r.get("week", 0)), DAY_INDEX.get(r.get("day_name", ""), 99))
    )
    logs["study_sessions"].sort(
        key=lambda r: (
            int(r.get("week", 0)),
            DAY_INDEX.get(r.get("day_name", ""), 99),
            str(r.get("course_id", "")),
        )
    )


def load_or_plan() -> dict[str, Any]:
    if not PLAN_PATH.exists():
        raise FileNotFoundError(f"ملف خطة OR المرجعية غير موجود: {PLAN_PATH}")
    return json.loads(PLAN_PATH.read_text(encoding="utf-8"))


def save_execution_logs(logs: dict[str, Any]) -> None:
    normalized = {
        "schema_version": SCHEMA_VERSION,
        "active_week": max(1, min(35, int(logs.get("active_week", 1) or 1))),
        "daily_habits": list(logs.get("daily_habits", [])),
        "study_sessions": list(logs.get("study_sessions", [])),
    }
    _sort_logs_in_place(normalized)
    _atomic_write_json(LOG_PATH, normalized)


def load_execution_logs() -> dict[str, Any]:
    if _is_supabase():
        logs = supabase_repo.load_execution_logs(SCHEMA_VERSION)
        _sort_logs_in_place(logs)
        return logs

    if LOG_PATH.exists():
        try:
            data = json.loads(LOG_PATH.read_text(encoding="utf-8"))
        except json.JSONDecodeError:
            backup = LOG_PATH.with_suffix(".corrupt.bak.json")
            shutil.copy2(LOG_PATH, backup)
            fresh = _default_logs()
            save_execution_logs(fresh)
            return fresh

        if (
            isinstance(data, dict)
            and data.get("schema_version") == SCHEMA_VERSION
            and isinstance(data.get("daily_habits"), list)
            and isinstance(data.get("study_sessions"), list)
        ):
            return data

        backup = LOG_PATH.with_suffix(".v1.bak.json")
        if not backup.exists():
            shutil.copy2(LOG_PATH, backup)

    fresh = _default_logs()
    save_execution_logs(fresh)
    return fresh


def upsert_day_entry(
    week: int,
    day_name: str,
    course_id: str,
    hours: float,
    solved: int,
    topic: str,
    prayers_status: str = "",
    baqarah_status: str = "",
    sleep_before_10: str = "",
) -> dict[str, Any]:
    w_num, d_clean = _validate_week_day(week, day_name)
    cid = _validate_course(course_id)

    try:
        hrs = round(float(hours), 2)
    except (TypeError, ValueError) as exc:
        raise ValueError("قيمة الساعات غير صالحة.") from exc
    if hrs < 0.0 or hrs > 24.0:
        raise ValueError("ساعات الجلسة يجب أن تكون بين 0 و 24 ساعة.")

    try:
        solved_int = int(solved)
    except (TypeError, ValueError) as exc:
        raise ValueError("عدد المهام المنجزة يجب أن يكون عددًا صحيحًا.") from exc
    if solved_int < 0:
        raise ValueError("عدد المهام المنجزة لا يمكن أن يكون سالبًا.")

    topic_clean = str(topic or "").strip()
    prayers_clean = str(prayers_status or "").strip()
    baqarah_clean = str(baqarah_status or "").strip()
    sleep_clean = str(sleep_before_10 or "").strip()

    if prayers_clean not in VALID_PRAYERS:
        raise ValueError(f"قيمة الصلاة غير صالحة: {prayers_clean}")
    if baqarah_clean not in VALID_BAQARAH:
        raise ValueError(f"قيمة القرآن غير صالحة: {baqarah_clean}")
    if sleep_clean not in VALID_SLEEP:
        raise ValueError(f"قيمة النوم قبل 10 غير صالحة: {sleep_clean}")

    if _is_supabase():
        logs = supabase_repo.upsert_day_entry(
            w_num, d_clean, cid, hrs, solved_int, topic_clean,
            prayers_clean, baqarah_clean, sleep_clean, SCHEMA_VERSION,
        )
        _sort_logs_in_place(logs)
        return logs

    logs = load_execution_logs()
    if hrs > 0.0 or solved_int > 0 or topic_clean:
        session_rec = {
            "week": w_num,
            "day_name": d_clean,
            "course_id": cid,
            "hours": hrs,
            "solved": solved_int,
            "topic": topic_clean,
        }
        sessions = logs["study_sessions"]
        replaced = False
        for idx, existing in enumerate(sessions):
            if (
                int(existing.get("week", 0)) == w_num
                and str(existing.get("day_name", "")).strip() == d_clean
                and str(existing.get("course_id", "")).strip().lower() == cid
            ):
                sessions[idx] = session_rec
                replaced = True
                break
        if not replaced:
            sessions.append(session_rec)

    if prayers_clean or baqarah_clean or sleep_clean:
        habits = logs["daily_habits"]
        target = None
        for existing in habits:
            if (
                int(existing.get("week", 0)) == w_num
                and str(existing.get("day_name", "")).strip() == d_clean
            ):
                target = existing
                break
        if target is None:
            habits.append(
                {
                    "week": w_num,
                    "day_name": d_clean,
                    "prayers_status": prayers_clean,
                    "baqarah_status": baqarah_clean,
                    "sleep_before_10": sleep_clean,
                }
            )
        else:
            if prayers_clean:
                target["prayers_status"] = prayers_clean
            if baqarah_clean:
                target["baqarah_status"] = baqarah_clean
            if sleep_clean:
                target["sleep_before_10"] = sleep_clean

    logs["active_week"] = w_num
    save_execution_logs(logs)
    return logs


def delete_study_session(week: int, day_name: str, course_id: str) -> bool:
    w_num, d_clean = _validate_week_day(week, day_name)
    cid = _validate_course(course_id)
    if _is_supabase():
        return supabase_repo.delete_study_session(w_num, d_clean, cid)

    logs = load_execution_logs()
    before = len(logs["study_sessions"])
    logs["study_sessions"] = [
        s
        for s in logs["study_sessions"]
        if not (
            int(s.get("week", 0)) == w_num
            and str(s.get("day_name", "")).strip() == d_clean
            and str(s.get("course_id", "")).strip().lower() == cid
        )
    ]
    if len(logs["study_sessions"]) == before:
        return False
    save_execution_logs(logs)
    return True


def reset_execution_logs() -> None:
    if _is_supabase():
        supabase_repo.reset_execution_logs()
        return
    save_execution_logs(_default_logs())


def ping_database() -> bool:
    if _is_supabase():
        return supabase_repo.ping()
    return PLAN_PATH.exists() and DATA_DIR.exists()
