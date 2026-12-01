def _smooth_path(points: list[tuple[float, float]]) -> str:
    if not points: return ""
    if len(points) == 1: return f"M {points[0][0]} {points[0][1]}"
    cmds = [f"M {points[0][0]} {points[0][1]}"]
    for i in range(len(points) - 1):
        p0 = points[i - 1] if i > 0 else points[i]
        p1, p2 = points[i], points[i + 1]
        p3 = points[i + 2] if i + 2 < len(points) else p2
        cp1_x = round(p1[0] + (p2[0] - p0[0]) / 6.0, 2)
        cp1_y = round(p1[1] + (p2[1] - p0[1]) / 6.0, 2)
        cp2_x = round(p2[0] - (p3[0] - p1[0]) / 6.0, 2)
        cp2_y = round(p2[1] - (p3[1] - p1[1]) / 6.0, 2)
        cmds.append(f"C {cp1_x} {cp1_y}, {cp2_x} {cp2_y}, {p2[0]} {p2[1]}")
    return " ".join(cmds)


def render_sec3_analytics_pair(weekly_rows: list[dict], active_week_num: int) -> str:
    w, h, pad = 680, 390, 42
    n = len(weekly_rows)
    max_y = max([r["cum_plan_study"] for r in weekly_rows] + [100.0])

    def pt(idx: int, val: float) -> tuple[float, float]:
        return round(pad + (idx * (w - 2 * pad) / max(n - 1, 1)), 1), round(h - pad - ((val / max_y) * (h - 2 * pad)), 1)

    planned_path = _smooth_path([pt(i, r["cum_plan_study"]) for i, r in enumerate(weekly_rows)])
    actual_path = _smooth_path([pt(i, r["cum_act_study"]) for i, r in enumerate(weekly_rows)])
    x_labels = "".join(
        f'<text x="{pt(i, r["cum_plan_study"])[0]}" y="{h - 14}" text-anchor="middle" fill="#64748b" font-size="11">W{r["week"]}</text>'
        for i, r in enumerate(weekly_rows) if r["week"] in (1, 5, 10, 15, 20, 23, 28, 35)
    )

    cur_row = next((r for r in weekly_rows if r["week"] == active_week_num), weekly_rows[0] if weekly_rows else {})
    aw_c = cur_row.get("courses_clock", {})
    slot_items = [
        ("C1 (CMU 15-122)", aw_c.get("c1", 0.0)), ("C2 (MIT 6.042J)", aw_c.get("c2", 0.0)),
        ("C3 (CS50P + Web)", aw_c.get("c3", 0.0)), ("C4 (MIT 6.006)", aw_c.get("c4", 0.0)),
        ("C5 (CMU 15-251)", aw_c.get("c5", 0.0)), ("C6 (CLI + Writeups)", aw_c.get("c6", 0.0)),
        ("تطبيق إضافي (p_w)", cur_row.get("extra_practice", 0.0)),
        ("الشغل الأسبوعي", cur_row.get("work_hours", 10.5)),
    ]
    max_slot = max([v for _, v in slot_items] + [1.0])
    aw_slots_html = "".join(
        f'<div class="wk-compare-item"><div class="wk-compare-head"><strong>{lbl}</strong><span><strong>{val}h</strong></span></div><div class="mini-track"><div class="mini-actual" style="width:{min(100, int((val/max_slot)*100))}%;"></div></div></div>'
        for lbl, val in slot_items
    )

    return f"""
    <section id="sec-3-analytics-pair" class="analytics-split">
      <div class="split-col">
        <h2 class="section-title" style="margin:26px 0 12px;">المنحنى التراكمي لـ 35 أسبوعًا</h2>
        <div class="card equal-card">
          <div class="chart-legend"><span><i class="lg-planned"></i> مخطط OR</span><span><i class="lg-actual"></i> منفذ</span></div>
          <div class="chart-body-fill">
            <svg viewBox="0 0 {w} {h}" preserveAspectRatio="none">
              <defs><linearGradient id="actualStrokeGrad" x1="0%" y1="0%" x2="100%" y2="0%"><stop offset="0%" stop-color="#60a5fa"/><stop offset="100%" stop-color="#1d4ed8"/></linearGradient></defs>
              <line x1="{pad}" y1="{h-pad}" x2="{w-pad}" y2="{h-pad}" stroke="#cbd5e1" stroke-width="1"/>
              <line x1="{pad}" y1="{pad}" x2="{pad}" y2="{h-pad}" stroke="#cbd5e1" stroke-width="1"/>
              <path fill="none" stroke="#94a3b8" stroke-width="2" stroke-dasharray="5,4" d="{planned_path}"/>
              <path fill="none" stroke="url(#actualStrokeGrad)" stroke-width="3" d="{actual_path}"/>
              {x_labels}
            </svg>
          </div>
        </div>
      </div>
      <div class="split-col">
        <h2 class="section-title" style="margin:26px 0 12px;">توزيع ساعات الأسبوع المحدد (W{active_week_num})</h2>
        <div class="card equal-card wk-compare-box">
          {aw_slots_html}
          <div class="fixed-hours-note">إنجليزي ثابت: <strong>{cur_row.get("english_hours", 6.0)}h</strong> • أمن سيبراني: <strong>{cur_row.get("security_hours", 0.0)}h</strong></div>
        </div>
      </div>
    </section>
    """
