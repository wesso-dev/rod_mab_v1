from core.storage import COURSE_META

SAT_TO_THU = ["السبت", "الأحد", "الإثنين", "الثلاثاء", "الأربعاء", "الخميس"]


def _clean_zero(val: float) -> float:
    return 0.0 if abs(val) < 1e-6 else round(float(val), 2)


def build_or_dashboard_state(or_plan: dict, exec_logs: dict, selected_week: int | None = None) -> dict:
    cfg = or_plan.get("config", {})
    summary = or_plan.get("summary", {})
    weekly_plan = or_plan.get("weekly_plan", [])
    eff = float(cfg.get("efficiency", 0.85))

    actual_weeks_map = exec_logs.get("actual_weeks", {})
    active_week = selected_week if selected_week else int(exec_logs.get("active_week", 1))
    active_week = max(1, min(35, active_week))

    course_planned_clock = {c["id"]: 0.0 for c in COURSE_META}
    course_actual_clock = {c["id"]: 0.0 for c in COURSE_META}

    weekly_rows = []
    cum_plan_study = 0.0
    cum_act_study = 0.0

    for row in weekly_plan:
        w = int(row["week"])
        c_clock = {k: _clean_zero(v) for k, v in row.get("courses_clock_hours", {}).items()}
        p_extra = _clean_zero(row.get("extra_practice_clock_hours", 0.0))
        plan_study_w = round(sum(c_clock.values()) + p_extra, 2)

        for cid in course_planned_clock:
            course_planned_clock[cid] = round(course_planned_clock[cid] + c_clock.get(cid, 0.0), 2)

        act_rec = actual_weeks_map.get(str(w), {})
        act_c = {cid: _clean_zero(act_rec.get(cid, 0.0)) for cid in course_actual_clock}
        act_p = _clean_zero(act_rec.get("practice", 0.0))
        act_study_w = round(sum(act_c.values()) + act_p, 2)

        for cid in course_actual_clock:
            course_actual_clock[cid] = round(course_actual_clock[cid] + act_c[cid], 2)

        cum_plan_study = round(cum_plan_study + plan_study_w, 2)
        cum_act_study = round(cum_act_study + act_study_w, 2)

        weekly_rows.append({
            "week": w,
            "season": "صيفي" if row.get("season") == "summer" else "شتوي",
            "phase": int(row.get("phase", 0)),
            "courses_clock": c_clock,
            "extra_practice": p_extra,
            "plan_study_clock": plan_study_w,
            "act_study_clock": act_study_w,
            "cum_plan_study": cum_plan_study,
            "cum_act_study": cum_act_study,
            "work_hours": _clean_zero(row.get("work_hours", 10.5)),
            "english_hours": _clean_zero(row.get("english_hours_fixed", 6.0)),
            "security_hours": _clean_zero(row.get("security_hours_extra", 0.0)),
            "capacity": _clean_zero(row.get("capacity_clock_hours", 54.0)),
        })

    current_row = next((r for r in weekly_rows if r["week"] == active_week), weekly_rows[0])
    target_w = current_row["plan_study_clock"] if current_row["plan_study_clock"] > 0 else 1.0
    actual_w = current_row["act_study_clock"]

    model_steps = []
    actual_steps = []
    cum_act_days = 0.0

    for idx, d_name in enumerate(SAT_TO_THU):
        step_num = idx + 1
        model_pct = int(round((step_num / 6.0) * 100))
        model_hrs = round(target_w * (step_num / 6.0), 2)

        day_h = round(actual_w / 6.0, 2) if actual_w > 0 else 0.0
        cum_act_days = round(cum_act_days + day_h, 2)
        act_pct = min(100, int(round((cum_act_days / target_w) * 100))) if target_w > 0 else 0

        model_steps.append({"day": d_name, "pct": model_pct, "cum_hours": model_hrs})
        actual_steps.append({"day": d_name, "pct": act_pct, "cum_hours": cum_act_days})

    final_act_pct = actual_steps[-1]["pct"] if actual_steps else 0
    if actual_w == 0:
        proximity_msg = "لم تُسجّل ساعات فعلية لهذا الأسبوع — ابدأ من السبت لملاحقة النموذج (0% → 100% للخميس)."
    elif abs(final_act_pct - 100) <= 15:
        proximity_msg = f"ماشي قريب من النموذج الرياضي ({final_act_pct}% مقابل 100% المستهدف للخميس)."
    elif final_act_pct > 100:
        proximity_msg = f"متفوق على النموذج الرياضي ({final_act_pct}% من مستهدف الخميس)."
    else:
        proximity_msg = f"أقل من النموذج الرياضي ({final_act_pct}% مقابل 100% للخميس) — يحتاج زيادة الالتزام اليومي."

    courses_cards = []
    for meta in COURSE_META:
        cid = meta["id"]
        target_eff = meta["target_eff"]
        plan_clk = course_planned_clock[cid]
        act_clk = course_actual_clock[cid]
        act_eff = round(act_clk * eff, 2)
        pct = min(100, int(round((act_eff / target_eff) * 100))) if target_eff > 0 else 0
        courses_cards.append({
            "id": cid.upper(),
            "name": meta["name"],
            "phase": meta["phase"],
            "target_eff": target_eff,
            "planned_clock": plan_clk,
            "actual_clock": act_clk,
            "actual_eff": act_eff,
            "progress_pct": pct,
        })

    return {
        "plan_name": or_plan.get("name", "الخطة الواقعية المعتمدة"),
        "solver_status": or_plan.get("status", "OPTIMAL"),
        "active_week": active_week,
        "summary": {
            "total_clock": summary.get("total_study_and_practice_clock_hours", 1366.5),
            "courses_eff": summary.get("courses_effective_hours", 780.0),
            "finish_week": summary.get("curriculum_finish_week", 23),
            "buffer_weeks": summary.get("safety_buffer_weeks", 12),
        },
        "current_week_track": {
            "week": active_week,
            "season": current_row["season"],
            "phase": current_row["phase"],
            "target_hours": current_row["plan_study_clock"],
            "actual_hours": current_row["act_study_clock"],
            "model_steps": model_steps,
            "actual_steps": actual_steps,
            "proximity_msg": proximity_msg,
        },
        "weekly_rows": weekly_rows,
        "courses": courses_cards,
        "daily_activity": exec_logs.get("daily_activity", []),
    }
