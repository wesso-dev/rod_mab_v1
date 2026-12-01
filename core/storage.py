import json
import os
from pathlib import Path
from urllib import request, error

BASE_DIR = Path(__file__).resolve().parent.parent
OR_PLAN_PATH = BASE_DIR / "data" / "plan_realistic_mid.json"
LOG_PATH = BASE_DIR / "data" / "weeks_log.json"

COURSE_META = [
    {"id": "c1", "name": "CMU 15-122 + King + C Lib", "phase": 1, "target_eff": 200.0},
    {"id": "c2", "name": "MIT 6.042J + Rosen", "phase": 1, "target_eff": 170.0},
    {"id": "c3", "name": "Prep: CS50P + HTTP/JS/SQL", "phase": 2, "target_eff": 100.0},
    {"id": "c4", "name": "MIT 6.1210 (6.006) + CLRS", "phase": 3, "target_eff": 170.0},
    {"id": "c5", "name": "CMU 15-251 (FSM/RegLang)", "phase": 3, "target_eff": 60.0},
    {"id": "c6", "name": "CLI Parser Tool + 10 Writeups", "phase": 3, "target_eff": 80.0},
]


def _supabase_enabled() -> bool:
    return bool(os.getenv("SUPABASE_URL") and os.getenv("SUPABASE_KEY"))


def _supabase_insert_daily(row: dict) -> None:
    if not _supabase_enabled():
        return
    url = os.environ["SUPABASE_URL"].rstrip("/") + "/rest/v1/daily_activity"
    key = os.environ["SUPABASE_KEY"]
    payload = json.dumps(row, ensure_ascii=False).encode("utf-8")
    req = request.Request(
        url,
        data=payload,
        method="POST",
        headers={
            "apikey": key,
            "Authorization": f"Bearer {key}",
            "Content-Type": "application/json",
            "Prefer": "return=minimal",
        },
    )
    try:
        with request.urlopen(req, timeout=5):
            pass
    except error.URLError:
        pass


def _default_or_plan() -> dict:
    weekly_plan = []
    for w in range(1, 36):
        season = "summer" if w <= 22 else "winter"
        cap = 54.0 if season == "summer" else 42.0
        c = {"c1": 0.0, "c2": 0.0, "c3": 0.0, "c4": 0.0, "c5": 0.0, "c6": 0.0}
        p_extra, sec_extra, phase = 0.0, 0.0, 0
        if 1 <= w <= 9:
            phase = 1
            c["c1"], c["c2"] = (30.45, 13.05) if w % 2 == 1 else (13.05, 30.45)
        elif w == 10:
            phase, (c["c1"], c["c2"]) = 1, (30.84, 12.66)
        elif w == 11:
            phase, c["c2"], p_extra = 1, 0.29, 43.21
        elif w in (12, 13):
            phase, c["c3"] = 2, 43.5
        elif w == 14:
            phase, c["c3"], p_extra = 2, 30.65, 12.85
        elif 15 <= w <= 23:
            phase, sec_extra = 3, 2.0
            if w in (15, 17): c["c4"], c["c5"] = 30.45, 13.05
            elif w == 16: c["c4"], c["c5"] = 13.05, 30.45
            elif w == 18: c["c4"], c["c5"], c["c6"] = 13.05, 14.04, 16.41
            elif w in (19, 21): c["c4"], c["c6"] = 30.45, 13.05
            elif w == 20: c["c4"], c["c6"] = 13.05, 30.45
            elif w == 22: c["c4"], c["c6"] = 39.05, 4.45
            elif w == 23: c["c6"], p_extra = 16.71, 14.79
        else:
            p_extra = 31.5
        weekly_plan.append({
            "week": w, "season": season, "phase": phase,
            "courses_clock_hours": c,
            "courses_effective_hours": {k: round(v * 0.85, 2) for k, v in c.items()},
            "extra_practice_clock_hours": p_extra, "work_hours": 10.5,
            "english_hours_fixed": 6.0, "security_hours_extra": sec_extra,
            "capacity_clock_hours": cap,
        })
    return {
        "name": "الخطة الواقعية المعتمدة (متوسط شغل 10.5 س/أ | كفاءة 85% | صعوبة 1.0x)",
        "status": "OPTIMAL",
        "config": {"work_hours_per_week": 10.5, "efficiency": 0.85, "difficulty_mult": 1.0, "start_week": 1, "total_weeks": 35},
        "summary": {
            "total_study_and_practice_clock_hours": 1366.5, "courses_clock_hours": 917.65,
            "courses_effective_hours": 780.0, "extra_practice_clock_hours": 448.85,
            "extra_practice_effective_hours": 381.52, "curriculum_finish_week": 23,
            "safety_buffer_weeks": 12, "min_cash_egp": 11000.0, "all_constraints_passed": True,
        },
        "weekly_plan": weekly_plan,
    }


def load_or_plan() -> dict:
    if OR_PLAN_PATH.exists():
        return json.loads(OR_PLAN_PATH.read_text(encoding="utf-8"))
    plan = _default_or_plan()
    OR_PLAN_PATH.write_text(json.dumps(plan, ensure_ascii=False, indent=2), encoding="utf-8")
    return plan


def load_execution_logs() -> dict:
    if LOG_PATH.exists():
        data = json.loads(LOG_PATH.read_text(encoding="utf-8"))
        if "actual_weeks" in data:
            return data
    default_logs = {
        "active_week": 1,
        "actual_weeks": {"1": {"c1": 0.0, "c2": 0.0, "c3": 0.0, "c4": 0.0, "c5": 0.0, "c6": 0.0, "practice": 0.0, "notes": ""}},
        "daily_activity": [],
    }
    LOG_PATH.write_text(json.dumps(default_logs, ensure_ascii=False, indent=2), encoding="utf-8")
    return default_logs


def save_execution_logs(logs: dict) -> None:
    LOG_PATH.write_text(json.dumps(logs, ensure_ascii=False, indent=2), encoding="utf-8")


def record_week_progress(week_num: int, course_id: str, clock_hours: float, notes: str = "") -> None:
    logs = load_execution_logs()
    entry = logs["actual_weeks"].setdefault(
        str(week_num),
        {"c1": 0.0, "c2": 0.0, "c3": 0.0, "c4": 0.0, "c5": 0.0, "c6": 0.0, "practice": 0.0, "notes": ""},
    )
    if course_id in entry:
        entry[course_id] = round(float(clock_hours), 2)
    if notes.strip():
        entry["notes"] = notes.strip()
    logs["active_week"] = week_num
    save_execution_logs(logs)


def add_daily_activity(entry: dict) -> None:
    logs = load_execution_logs()
    hrs = float(entry.get("hours", 0))
    lvl = 1 if hrs < 2.0 else (2 if hrs < 3.5 else (3 if hrs < 5.0 else 4))
    record = {
        "date": entry.get("date", "").strip(),
        "course": entry.get("course", "").strip(),
        "topic": entry.get("topic", "").strip(),
        "hours": hrs,
        "solved": int(entry.get("solved", 0)),
        "prayers_status": entry.get("prayers_status", "في وقتها").strip(),
        "baqarah_status": entry.get("baqarah_status", "جزء منها").strip(),
        "sleep_before_10": entry.get("sleep_before_10", "نعم").strip(),
        "level": lvl,
    }
    logs["daily_activity"].append(record)
    save_execution_logs(logs)
    _supabase_insert_daily(record)
