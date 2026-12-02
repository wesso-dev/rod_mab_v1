from __future__ import annotations

from typing import Any

from core.storage import COURSE_META, SAT_TO_THU, VALID_COURSE_IDS

COURSE_LABEL_MAP: dict[str, str] = {
    c["id"]: f'{c["id"].upper()}: {c["name"]}' for c in COURSE_META
}
COURSE_LABEL_MAP["practice"] = "تطبيق إضافي (practice)"

COURSE_SHORT_MAP: dict[str, str] = {
    "c1": "C1 (CMU 15-122)",
    "c2": "C2 (MIT 6.042J)",
    "c3": "C3 (CS50P + Web)",
    "c4": "C4 (MIT 6.006)",
    "c5": "C5 (CMU 15-251)",
    "c6": "C6 (CLI + Writeups)",
    "practice": "تطبيق إضافي (p_w)",
}


def _clean_zero(val: Any) -> float:
    num = float(val or 0.0)
    return 0.0 if abs(num) < 1e-6 else round(num, 2)


def _compute_day_level(
    total_hours: float,
    total_solved: int,
    habits: dict[str, str],
    has_topic: bool,
) -> int:
    prayers = str(habits.get("prayers_status", "") or "").strip()
    baqarah = str(habits.get("baqarah_status", "") or "").strip()
    sleep_10 = str(habits.get("sleep_before_10", "") or "").strip()

    if not (total_hours > 0 or total_solved > 0 or has_topic or prayers or baqarah or sleep_10):
        return 0

    score = min(3.0, total_hours * 0.5) + min(2.0, total_solved * 0.25)
    if prayers == "في وقتها":
        score += 1.0
    elif prayers in ("تأخير بسيط", "متأخرة"):
        score += 0.5
    if baqarah == "مكتملة":
        score += 1.0
    elif baqarah == "جزء منها":
        score += 0.5
    if sleep_10 == "نعم":
        score += 1.0

    if score >= 6.5:
        return 4
    if score >= 4.2:
        return 3
    if score >= 2.0:
        return 2
    return 1


def aggregate_execution_data(exec_logs: dict[str, Any]) -> dict[str, Any]:
    week_course_hours: dict[int, dict[str, float]] = {
        w: {cid: 0.0 for cid in VALID_COURSE_IDS} for w in range(1, 36)
    }
    course_total_hours: dict[str, float] = {cid: 0.0 for cid in VALID_COURSE_IDS}
    day_bundle: dict[tuple[int, str], dict[str, Any]] = {}
    last_logged_week = 0

    def _ensure_slot(w_num: int, d_name: str) -> dict[str, Any]:
        key = (w_num, d_name)
        if key not in day_bundle:
            day_bundle[key] = {
                "week": w_num,
                "day_name": d_name,
                "habits": {
                    "prayers_status": "",
                    "baqarah_status": "",
                    "sleep_before_10": "",
                },
                "sessions": [],
                "total_hours": 0.0,
                "total_solved": 0,
            }
        return day_bundle[key]

    for h in exec_logs.get("daily_habits", []):
        try:
            w_num = int(h.get("week", 0))
        except (TypeError, ValueError):
            continue
        d_name = str(h.get("day_name", "") or "").strip()
        if not (1 <= w_num <= 35 and d_name in SAT_TO_THU):
            continue
        slot = _ensure_slot(w_num, d_name)
        slot["habits"] = {
            "prayers_status": str(h.get("prayers_status", "") or "").strip(),
            "baqarah_status": str(h.get("baqarah_status", "") or "").strip(),
            "sleep_before_10": str(h.get("sleep_before_10", "") or "").strip(),
        }

    for s in exec_logs.get("study_sessions", []):
        try:
            w_num = int(s.get("week", 0))
        except (TypeError, ValueError):
            continue
        d_name = str(s.get("day_name", "") or "").strip()
        cid = str(s.get("course_id", "") or "").strip().lower()
        if not (1 <= w_num <= 35 and d_name in SAT_TO_THU and cid in VALID_COURSE_IDS):
            continue

        hrs = _clean_zero(s.get("hours", 0.0))
        solved = max(0, int(s.get("solved", 0) or 0))
        topic = str(s.get("topic", "") or "").strip()

        slot = _ensure_slot(w_num, d_name)
        slot["sessions"].append(
            {
                "course_id": cid,
                "course_label": COURSE_LABEL_MAP.get(cid, cid.upper()),
                "course_short": COURSE_SHORT_MAP.get(cid, cid.upper()),
                "hours": hrs,
                "solved": solved,
                "topic": topic,
            }
        )
        slot["total_hours"] = round(slot["total_hours"] + hrs, 2)
        slot["total_solved"] += solved

        week_course_hours[w_num][cid] = round(week_course_hours[w_num][cid] + hrs, 2)
        course_total_hours[cid] = round(course_total_hours[cid] + hrs, 2)
        if hrs > 0.0 or solved > 0 or topic:
            if w_num > last_logged_week:
                last_logged_week = w_num

    total_actual_clock = round(sum(course_total_hours.values()), 2)

    return {
        "week_course_hours": week_course_hours,
        "course_total_hours": course_total_hours,
        "day_bundle": day_bundle,
        "last_logged_week": last_logged_week,
        "total_actual_clock": total_actual_clock,
    }


def build_sec1_kpis(or_summary: dict[str, Any], agg: dict[str, Any]) -> dict[str, Any]:
    return {
        "total_clock": _clean_zero(or_summary.get("total_study_and_practice_clock_hours", 1366.5)),
        "courses_eff": _clean_zero(or_summary.get("courses_effective_hours", 780.0)),
        "finish_week": int(or_summary.get("curriculum_finish_week", 23)),
        "buffer_weeks": int(or_summary.get("safety_buffer_weeks", 12)),
        "actual_total_clock": agg["total_actual_clock"],
        "last_logged_week": agg["last_logged_week"],
    }


def build_sec2_weekly_race(
    current_row: dict[str, Any],
    day_bundle: dict[tuple[int, str], dict[str, Any]],
    active_week: int,
) -> dict[str, Any]:
    target_w = current_row["plan_study_clock"] if current_row["plan_study_clock"] > 0 else 1.0
    actual_w = current_row["act_study_clock"]

    model_steps: list[dict[str, Any]] = []
    actual_steps: list[dict[str, Any]] = []
    cum_act_days = 0.0
    last_logged_idx = -1

    for idx, d_name in enumerate(SAT_TO_THU):
        step_num = idx + 1
        model_pct = int(round((step_num / 6.0) * 100))
        model_hrs = round(target_w * (step_num / 6.0), 2)

        slot = day_bundle.get((active_week, d_name))
        day_h = slot["total_hours"] if slot else 0.0
        has_log = day_h > 0.0
        if has_log:
            cum_act_days = round(cum_act_days + day_h, 2)
            last_logged_idx = idx

        raw_pct = int(round((cum_act_days / target_w) * 100)) if (has_log and target_w > 0) else 0

        model_steps.append(
            {"day": d_name, "pct": model_pct, "cum_hours": model_hrs}
        )
        actual_steps.append(
            {
                "day": d_name,
                "has_log": has_log,
                "day_hours": day_h,
                "pct": raw_pct,
                "bar_pct": min(100, raw_pct),
                "cum_hours": cum_act_days if has_log else 0.0,
            }
        )

    final_act_pct = int(round((actual_w / target_w) * 100)) if target_w > 0 else 0
    if actual_w <= 0.0 or last_logged_idx == -1:
        proximity_msg = "لم تُسجّل ساعات فعلية لهذا الأسبوع — ابدأ من السبت لملاحقة النموذج (0% ← 100% للخميس)."
    else:
        chk_day = model_steps[last_logged_idx]["day"]
        chk_pct = model_steps[last_logged_idx]["pct"]
        if final_act_pct > chk_pct + 5:
            proximity_msg = f"متفوق على وتيرة النموذج حتى {chk_day} ({final_act_pct}% مقابل {chk_pct}% المستهدف حتى هذا اليوم)."
        elif abs(final_act_pct - chk_pct) <= 10:
            proximity_msg = f"ماشي قريب من وتيرة النموذج حتى {chk_day} ({final_act_pct}% مقابل {chk_pct}% المستهدف حتى هذا اليوم)."
        else:
            proximity_msg = f"أقل من وتيرة النموذج حتى {chk_day} ({final_act_pct}% مقابل {chk_pct}% المستهدف) — يحتاج زيادة الالتزام."

    return {
        "week": active_week,
        "season": current_row["season"],
        "phase": current_row["phase"],
        "target_hours": current_row["plan_study_clock"],
        "actual_hours": actual_w,
        "actual_bar_pct": min(100, final_act_pct),
        "model_steps": model_steps,
        "actual_steps": actual_steps,
        "proximity_msg": proximity_msg,
    }


def build_sec3_analytics(
    weekly_rows: list[dict[str, Any]],
    active_week: int,
    last_logged_week: int,
) -> dict[str, Any]:
    planned_series = [
        {"week": r["week"], "cum_plan": r["cum_plan_study"]} for r in weekly_rows
    ]
    actual_series = [
        {"week": r["week"], "cum_actual": r["cum_act_study"]}
        for r in weekly_rows
        if last_logged_week > 0 and r["week"] <= last_logged_week
    ]

    max_y = max(
        [r["cum_plan_study"] for r in weekly_rows]
        + [r["cum_act_study"] for r in weekly_rows]
        + [100.0]
    )

    cur_row = next((r for r in weekly_rows if r["week"] == active_week), weekly_rows[0])
    gap_hours = round(cur_row["cum_act_study"] - cur_row["cum_plan_study"], 2)

    plan_c = cur_row["courses_clock"]
    act_c = cur_row["actual_courses_clock"]
    plan_total = cur_row["plan_study_clock"] or 1.0
    act_total = cur_row["act_study_clock"] or 0.0

    slot_ids = ["c1", "c2", "c3", "c4", "c5", "c6", "practice"]
    week_slots: list[dict[str, Any]] = []
    for cid in slot_ids:
        p_val = cur_row["extra_practice"] if cid == "practice" else plan_c.get(cid, 0.0)
        a_val = cur_row["actual_practice"] if cid == "practice" else act_c.get(cid, 0.0)
        week_slots.append(
            {
                "id": cid,
                "label": COURSE_SHORT_MAP[cid],
                "planned": p_val,
                "actual": a_val,
                "planned_share_pct": int(round((p_val / plan_total) * 100)) if p_val > 0 else 0,
                "actual_share_pct": int(round((a_val / act_total) * 100)) if (act_total > 0 and a_val > 0) else 0,
            }
        )

    return {
        "planned_series": planned_series,
        "actual_series": actual_series,
        "max_y": round(max_y, 2),
        "last_logged_week": last_logged_week,
        "active_week": active_week,
        "active_cum_plan": cur_row["cum_plan_study"],
        "active_cum_actual": cur_row["cum_act_study"],
        "gap_hours": gap_hours,
        "week_slots": week_slots,
        "work_hours": cur_row["work_hours"],
        "english_hours": cur_row["english_hours"],
        "security_hours": cur_row["security_hours"],
    }


def build_sec4_heatmap(
    day_bundle: dict[tuple[int, str], dict[str, Any]],
) -> list[dict[str, Any]]:
    matrix: list[dict[str, Any]] = []
    idx = 0
    for w_num in range(1, 36):
        for d_name in SAT_TO_THU:
            slot = day_bundle.get((w_num, d_name))
            if slot:
                habits = slot["habits"]
                sessions = slot["sessions"]
                total_hrs = slot["total_hours"]
                total_solved = slot["total_solved"]
                has_topic = any(bool(s.get("topic")) for s in sessions)
                lvl = _compute_day_level(total_hrs, total_solved, habits, has_topic)
            else:
                habits = {"prayers_status": "", "baqarah_status": "", "sleep_before_10": ""}
                sessions = []
                total_hrs = 0.0
                total_solved = 0
                lvl = 0

            matrix.append(
                {
                    "idx": idx,
                    "week": w_num,
                    "day_name": d_name,
                    "level": lvl,
                    "total_hours": total_hrs,
                    "total_solved": total_solved,
                    "prayers_status": habits["prayers_status"] or "—",
                    "baqarah_status": habits["baqarah_status"] or "—",
                    "sleep_before_10": habits["sleep_before_10"] or "—",
                    "sessions": sessions,
                }
            )
            idx += 1
    return matrix


def build_sec5_courses(
    course_planned: dict[str, float],
    course_actual: dict[str, float],
    efficiency: float,
) -> list[dict[str, Any]]:
    cards: list[dict[str, Any]] = []
    for meta in COURSE_META:
        cid = meta["id"]
        target_eff = float(meta["target_eff"])
        plan_clk = _clean_zero(course_planned.get(cid, 0.0))
        act_clk = _clean_zero(course_actual.get(cid, 0.0))
        act_eff = round(act_clk * efficiency, 2)
        pct = min(100, int(round((act_eff / target_eff) * 100))) if target_eff > 0 else 0
        cards.append(
            {
                "id": cid.upper(),
                "course_id": cid,
                "name": meta["name"],
                "phase": meta["phase"],
                "target_eff": target_eff,
                "planned_clock": plan_clk,
                "actual_clock": act_clk,
                "actual_eff": act_eff,
                "progress_pct": pct,
            }
        )
    return cards


def build_sec6_schedule_and_reports(
    weekly_rows: list[dict[str, Any]],
    day_bundle: dict[tuple[int, str], dict[str, Any]],
) -> tuple[list[dict[str, Any]], dict[int, list[dict[str, Any]]]]:
    week_reports: dict[int, list[dict[str, Any]]] = {}
    for row in weekly_rows:
        w_num = int(row["week"])
        days_list: list[dict[str, Any]] = []
        for d_name in SAT_TO_THU:
            slot = day_bundle.get((w_num, d_name))
            if slot:
                days_list.append(
                    {
                        "day_name": d_name,
                        "total_hours": slot["total_hours"],
                        "total_solved": slot["total_solved"],
                        "habits": {
                            "prayers_status": slot["habits"]["prayers_status"] or "—",
                            "baqarah_status": slot["habits"]["baqarah_status"] or "—",
                            "sleep_before_10": slot["habits"]["sleep_before_10"] or "—",
                        },
                        "sessions": list(slot["sessions"]),
                    }
                )
            else:
                days_list.append(
                    {
                        "day_name": d_name,
                        "total_hours": 0.0,
                        "total_solved": 0,
                        "habits": {
                            "prayers_status": "—",
                            "baqarah_status": "—",
                            "sleep_before_10": "—",
                        },
                        "sessions": [],
                    }
                )
        week_reports[w_num] = days_list
    return weekly_rows, week_reports


def _build_active_week_plan_hint(current_row: dict[str, Any]) -> dict[str, Any]:
    plan_total = current_row["plan_study_clock"] or 1.0
    targets: list[dict[str, Any]] = []
    for c in COURSE_META:
        cid = c["id"]
        hrs = current_row["courses_clock"].get(cid, 0.0)
        if hrs > 0.0:
            targets.append(
                {
                    "course_id": cid,
                    "label": COURSE_SHORT_MAP[cid],
                    "planned_hours": hrs,
                    "share_pct": int(round((hrs / plan_total) * 100)),
                }
            )
    if current_row["extra_practice"] > 0.0:
        targets.append(
            {
                "course_id": "practice",
                "label": COURSE_SHORT_MAP["practice"],
                "planned_hours": current_row["extra_practice"],
                "share_pct": int(round((current_row["extra_practice"] / plan_total) * 100)),
            }
        )
    targets.sort(key=lambda item: item["planned_hours"], reverse=True)
    return {
        "week": current_row["week"],
        "plan_study_clock": current_row["plan_study_clock"],
        "act_study_clock": current_row["act_study_clock"],
        "targets": targets,
    }


def build_or_dashboard_state(
    or_plan: dict[str, Any],
    exec_logs: dict[str, Any],
    selected_week: int | None = None,
) -> dict[str, Any]:
    cfg = or_plan.get("config", {})
    or_summary = or_plan.get("summary", {})
    weekly_plan = or_plan.get("weekly_plan", [])
    if not weekly_plan:
        raise ValueError("ملف خطة OR لا يحتوي على بيانات weekly_plan.")

    eff = float(cfg.get("efficiency", 0.85))
    agg = aggregate_execution_data(exec_logs)

    raw_week = selected_week if selected_week is not None else int(exec_logs.get("active_week", 1) or 1)
    active_week = max(1, min(35, int(raw_week)))

    course_planned_clock: dict[str, float] = {c["id"]: 0.0 for c in COURSE_META}
    weekly_rows: list[dict[str, Any]] = []
    cum_plan_study = 0.0
    cum_act_study = 0.0

    for row in weekly_plan:
        w = int(row["week"])
        c_clock = {c["id"]: _clean_zero(row.get("courses_clock_hours", {}).get(c["id"], 0.0)) for c in COURSE_META}
        p_extra = _clean_zero(row.get("extra_practice_clock_hours", 0.0))
        plan_study_w = round(sum(c_clock.values()) + p_extra, 2)

        for cid in course_planned_clock:
            course_planned_clock[cid] = round(course_planned_clock[cid] + c_clock[cid], 2)

        w_act_map = agg["week_course_hours"][w]
        act_c = {c["id"]: _clean_zero(w_act_map.get(c["id"], 0.0)) for c in COURSE_META}
        act_p = _clean_zero(w_act_map.get("practice", 0.0))
        act_study_w = round(sum(act_c.values()) + act_p, 2)

        cum_plan_study = round(cum_plan_study + plan_study_w, 2)
        cum_act_study = round(cum_act_study + act_study_w, 2)

        weekly_rows.append(
            {
                "week": w,
                "season": "صيفي" if row.get("season") == "summer" else "شتوي",
                "phase": int(row.get("phase", 0)),
                "courses_clock": c_clock,
                "extra_practice": p_extra,
                "actual_courses_clock": act_c,
                "actual_practice": act_p,
                "plan_study_clock": plan_study_w,
                "act_study_clock": act_study_w,
                "cum_plan_study": cum_plan_study,
                "cum_act_study": cum_act_study,
                "work_hours": _clean_zero(row.get("work_hours", 10.5)),
                "english_hours": _clean_zero(row.get("english_hours_fixed", 6.0)),
                "security_hours": _clean_zero(row.get("security_hours_extra", 0.0)),
                "capacity": _clean_zero(row.get("capacity_clock_hours", 54.0)),
            }
        )

    current_row = next((r for r in weekly_rows if r["week"] == active_week), weekly_rows[0])

    summary_state = build_sec1_kpis(or_summary, agg)
    weekly_race_state = build_sec2_weekly_race(current_row, agg["day_bundle"], active_week)
    analytics_state = build_sec3_analytics(weekly_rows, active_week, agg["last_logged_week"])
    heatmap_matrix = build_sec4_heatmap(agg["day_bundle"])
    courses_state = build_sec5_courses(course_planned_clock, agg["course_total_hours"], eff)
    schedule_rows, week_reports = build_sec6_schedule_and_reports(weekly_rows, agg["day_bundle"])
    active_week_plan = _build_active_week_plan_hint(current_row)

    return {
        "plan_name": or_plan.get("name", "الخطة الواقعية المعتمدة"),
        "solver_status": or_plan.get("status", "OPTIMAL"),
        "active_week": active_week,
        "active_week_plan": active_week_plan,
        "summary": summary_state,
        "current_week_track": weekly_race_state,
        "analytics": analytics_state,
        "heatmap_matrix": heatmap_matrix,
        "courses": courses_state,
        "weekly_rows": schedule_rows,
        "week_reports": week_reports,
    }
