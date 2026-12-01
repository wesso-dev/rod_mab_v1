def render_sec2_weekly_race(cwt: dict, weekly_rows: list[dict]) -> str:
    week_num = cwt.get("week", 1)
    week_links_html = "".join(
        f'<a class="wk-pill {"active" if r["week"] == week_num else ""}" href="/?week={r["week"]}">W{r["week"]}</a>'
        for r in weekly_rows
    )
    model_day_cells = "".join(
        f'<div class="day-chip">{st["day"]} / {st["pct"]}% / {st["cum_hours"]}h</div>'
        for st in cwt.get("model_steps", [])
    )
    actual_day_cells = "".join(
        f'<div class="day-chip actual-chip">{st["day"]} / {st["pct"]}% / {st["cum_hours"]}h</div>'
        for st in cwt.get("actual_steps", [])
    )
    last_actual_pct = min(100, cwt["actual_steps"][-1]["pct"]) if cwt.get("actual_steps") else 0

    return f"""
    <section id="sec-2-weekly-race">
      <div class="section-row">
        <h2 class="section-title">الأسبوع الحالي: W{week_num} ({cwt.get("season", "صيفي")} • مرحلة {cwt.get("phase", 0)} • مستهدف {cwt.get("target_hours", 0.0)}h)</h2>
        <button type="button" class="side-pick-btn" onclick="toggleWeekDrawer()">اختيار أسبوع ▾</button>
      </div>
      <div id="week-drawer" class="week-picker-drawer"><div class="week-pills">{week_links_html}</div></div>
      <div class="card">
        <div class="track-block">
          <div class="track-label-line"><span>النموذج الرياضي (من السبت 0% إلى الخميس 100%)</span><span>{cwt.get("target_hours", 0.0)}h</span></div>
          <div class="sat-thu-strip"><div class="sat-thu-fill-model"></div></div>
          <div class="days-six-row">{model_day_cells}</div>
        </div>
        <div class="track-block">
          <div class="track-label-line"><span>تسجيلاتك الفعلية (من السبت إلى الخميس)</span><span>{cwt.get("actual_hours", 0.0)}h / {cwt.get("target_hours", 0.0)}h</span></div>
          <div class="sat-thu-strip"><div class="sat-thu-fill-actual" style="width:{last_actual_pct}%;"></div></div>
          <div class="days-six-row">{actual_day_cells}</div>
        </div>
        <div class="prox-box">{cwt.get("proximity_msg", "")}</div>
      </div>
    </section>
    """
