from __future__ import annotations

from html import escape
from typing import Any


def render_sec2_weekly_race(weekly_race: dict[str, Any], weekly_rows: list[dict[str, Any]]) -> str:
    active_w = weekly_race["week"]
    pills_html = "".join(
        f'<a class="wk-pill {"active" if r["week"] == active_w else ""}" href="/?week={r["week"]}">W{r["week"]}</a>'
        for r in weekly_rows
    )
    model_chips = "".join(
        f'<div class="day-chip">{escape(st["day"])} / {st["pct"]}% / {st["cum_hours"]}h</div>'
        for st in weekly_race["model_steps"]
    )
    actual_chips = "".join(
        (
            f'<div class="day-chip actual-chip" style="border-color:#93c5fd; background:#eff6ff;" '
            f'title="التراكمي حتى {escape(st["day"])}: {st["cum_hours"]}h ({st["pct"]}%)">'
            f'{escape(st["day"])} / +{st["day_hours"]}h (تراكمي {st["cum_hours"]}h • {st["pct"]}%)'
            f"</div>"
        )
        if st.get("has_log")
        else (
            f'<div class="day-chip actual-chip" style="opacity:0.55; color:#64748b; background:#f8fafc;">'
            f'{escape(st["day"])} / لم يُسجّل'
            f"</div>"
        )
        for st in weekly_race["actual_steps"]
    )

    return f"""
    <section id="sec-2-weekly-race">
      <div class="section-row">
        <h2 class="section-title">الأسبوع الحالي: W{active_w} ({escape(str(weekly_race["season"]))} • مرحلة {weekly_race["phase"]} • مستهدف {weekly_race["target_hours"]}h)</h2>
        <button type="button" class="side-pick-btn" onclick="toggleWeekDrawer()">اختيار أسبوع ▾</button>
      </div>
      <div id="week-drawer" class="week-picker-drawer">
        <div class="week-pills">{pills_html}</div>
      </div>
      <div class="card">
        <div class="track-block">
          <div class="track-label-line">
            <span>النموذج الرياضي (من السبت 0% إلى الخميس 100%)</span>
            <span>{weekly_race["target_hours"]}h</span>
          </div>
          <div class="sat-thu-strip"><div class="sat-thu-fill-model"></div></div>
          <div class="days-six-row">{model_chips}</div>
        </div>
        <div class="track-block">
          <div class="track-label-line">
            <span>تسجيلاتك الفعلية (الأيام المسجّلة فقط بدون تكرار)</span>
            <span>{weekly_race["actual_hours"]}h / {weekly_race["target_hours"]}h</span>
          </div>
          <div class="sat-thu-strip"><div class="sat-thu-fill-actual" style="width:{weekly_race["actual_bar_pct"]}%;"></div></div>
          <div class="days-six-row">{actual_chips}</div>
        </div>
        <div class="prox-box">{escape(weekly_race["proximity_msg"])}</div>
      </div>
    </section>
    """
