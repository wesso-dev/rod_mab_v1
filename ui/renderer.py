from __future__ import annotations

from html import escape
from typing import Any

from ui.sections.sec1_kpis import render_sec1_kpis
from ui.sections.sec2_weekly_race import render_sec2_weekly_race
from ui.sections.sec3_analytics_pair import render_sec3_analytics_pair
from ui.sections.sec4_github_heatmap import render_sec4_github_heatmap
from ui.sections.sec5_courses_6 import render_sec5_courses_6
from ui.sections.sec6_schedule_table import render_sec6_schedule_table
from ui.sections.sec7_data_entry import render_sec7_data_entry


def render_dashboard(
    state: dict[str, Any],
    active_tab: str = "dashboard",
    message: str = "",
) -> str:
    active_w = int(state["active_week"])
    weekly_rows = state["weekly_rows"]

    sec1_html = render_sec1_kpis(state["summary"])
    sec2_html = render_sec2_weekly_race(state["current_week_track"], weekly_rows)
    sec3_html = render_sec3_analytics_pair(state["analytics"], active_w)
    sec4_html, daily_json = render_sec4_github_heatmap(state["heatmap_matrix"])
    sec5_html = render_sec5_courses_6(state["courses"])
    sec6_html = render_sec6_schedule_table(weekly_rows, state["week_reports"], active_week=active_w)
    sec7_html = render_sec7_data_entry(
        active_w,
        is_visible=(active_tab == "entry"),
        active_week_plan=state.get("active_week_plan"),
    )

    alert_html = f'<div class="alert-box">{escape(message)}</div>' if message else ""
    dash_display = "block" if active_tab == "dashboard" else "none"

    return f"""<!DOCTYPE html>
<html lang="ar" dir="rtl">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>لوحة متابعة الالتزام — OR</title>
  <style>
    * {{ box-sizing: border-box; }}
    body {{ margin: 0; font-family: system-ui, sans-serif; background: linear-gradient(180deg, #eff6ff 0%, #ffffff 240px); color: #0f172a; line-height: 1.6; padding: 22px 16px 50px; }}
    .wrap {{ max-width: 1180px; margin: 0 auto; }}
    .top-switcher {{ display: flex; justify-content: center; margin-bottom: 18px; }}
    .nav-btn {{ background: #fff; color: #334155; border: 1px solid #cbd5e1; padding: 8px 22px; font-size: 13px; font-weight: 600; cursor: pointer; }}
    .nav-btn + .nav-btn {{ border-right: none; }}
    .nav-btn.active {{ background: #0f172a; color: #fff; border-color: #0f172a; }}
    .header {{ border-bottom: 1px solid #dbeafe; padding-bottom: 18px; margin-bottom: 24px; text-align: center; }}
    .header h1 {{ margin: 0; font-size: 26px; font-weight: 800; }}
    .header p {{ margin: 8px 0 0; font-size: 13px; color: #475569; }}
    .alert-box {{ border: 1px solid #93c5fd; background: #eff6ff; color: #1e3a8a; padding: 10px 14px; margin-bottom: 18px; font-size: 13px; font-weight: 600; border-radius: 4px; }}
    .kpi-grid {{ display: grid; grid-template-columns: repeat(4, 1fr); gap: 14px; margin-bottom: 24px; }}
    .card {{ border: 1px solid #e2e8f0; background: #fff; padding: 16px 18px; box-shadow: 0 1px 2px rgba(15,23,42,0.04); border-radius: 4px; }}
    .kpi-title {{ font-size: 12px; color: #64748b; margin-bottom: 6px; }}
    .kpi-val {{ font-size: 24px; font-weight: 800; }}
    .kpi-sub {{ font-size: 11px; color: #475569; margin-top: 4px; }}
    .section-row {{ display: flex; justify-content: space-between; align-items: center; gap: 10px; margin: 26px 0 12px; }}
    .section-title {{ font-size: 15px; font-weight: 700; margin: 0; display: flex; align-items: center; flex-wrap: wrap; gap: 8px; }}
    .side-pick-btn {{ background: #ffffff; color: #0f172a; border: 1px solid #cbd5e1; padding: 5px 12px; font-size: 12px; font-weight: 600; cursor: pointer; border-radius: 4px; }}
    .side-pick-btn:hover {{ background: #f8fafc; }}
    .week-picker-drawer {{ display: none; border: 1px solid #e2e8f0; background: #ffffff; padding: 10px; margin-bottom: 12px; border-radius: 4px; }}
    .week-picker-drawer.open {{ display: block; }}
    .week-pills {{ display: flex; flex-wrap: wrap; gap: 6px; }}
    .wk-pill {{ text-decoration: none; color: #334155; background: #fff; border: 1px solid #e2e8f0; padding: 3px 9px; font-size: 11px; font-weight: 600; border-radius: 3px; }}
    .wk-pill.active {{ background: #0f172a; color: #fff; border-color: #0f172a; }}
    .track-block {{ margin-bottom: 14px; }}
    .track-label-line {{ display: flex; justify-content: space-between; font-size: 12px; font-weight: 700; margin-bottom: 6px; color: #1e293b; }}
    .sat-thu-strip {{ width: 100%; height: 10px; background: #f1f5f9; border: 1px solid #e2e8f0; margin-bottom: 8px; }}
    .sat-thu-fill-model {{ width: 100%; height: 100%; background: linear-gradient(90deg, #93c5fd 0%, #2563eb 100%); }}
    .sat-thu-fill-actual {{ height: 100%; background: linear-gradient(90deg, #60a5fa 0%, #1e3a8a 100%); }}
    .days-six-row {{ display: flex; flex-wrap: wrap; gap: 6px; }}
    .day-chip {{ border: 1px solid #e2e8f0; background: #f8fbff; padding: 4px 8px; font-size: 11px; font-weight: 600; color: #0f172a; white-space: nowrap; }}
    .day-chip.actual-chip {{ background: #ffffff; }}
    .prox-box {{ border-top: 1px solid #e2e8f0; padding-top: 10px; margin-top: 8px; font-size: 12px; font-weight: 700; color: #1e3a8a; }}
    .analytics-split {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(340px, 1fr)); gap: 18px; align-items: stretch; }}
    .split-col {{ display: flex; flex-direction: column; }}
    .equal-card {{ flex: 1 1 auto; display: flex; flex-direction: column; justify-content: space-between; min-height: 440px; }}
    .chart-body-fill {{ flex: 1 1 auto; display: flex; min-height: 340px; }}
    .chart-body-fill svg {{ width: 100%; height: 100%; min-height: 340px; display: block; }}
    .chart-legend {{ display: flex; flex-wrap: wrap; gap: 16px; font-size: 12px; color: #475569; margin-bottom: 8px; }}
    .lg-actual, .lg-planned {{ display: inline-block; width: 14px; height: 3px; vertical-align: middle; margin-left: 4px; }}
    .lg-actual {{ background: linear-gradient(90deg, #60a5fa, #1d4ed8); }}
    .lg-planned {{ background: #94a3b8; }}
    .gap-pill {{ font-size: 11px; padding: 2px 8px; border-radius: 99px; font-weight: 700; }}
    .gap-pos {{ background: #dcfce7; color: #166534; }}
    .gap-neg {{ background: #fee2e2; color: #991b1b; }}
    .wk-compare-box {{ display: flex; flex-direction: column; gap: 10px; }}
    .wk-compare-head {{ display: flex; justify-content: space-between; align-items: center; gap: 6px; font-size: 12px; margin-bottom: 4px; }}
    .share-badge {{ font-size: 10px; font-weight: 600; color: #1d4ed8; background: #eff6ff; border: 1px solid #dbeafe; padding: 1px 5px; border-radius: 3px; }}
    .mini-track {{ position: relative; width: 100%; height: 8px; background: #f1f5f9; border-radius: 2px; overflow: hidden; }}
    .mini-plan-ghost {{ position: absolute; top: 0; right: 0; height: 100%; background: #cbd5e1; opacity: 0.7; }}
    .mini-actual {{ position: absolute; top: 0; right: 0; height: 100%; background: linear-gradient(90deg, #60a5fa 0%, #1d4ed8 100%); }}
    .fixed-hours-note {{ border-top: 1px solid #e2e8f0; padding-top: 8px; margin-top: 8px; font-size: 12px; color: #475569; }}
    .gh8-top-bar {{ display: flex; justify-content: space-between; flex-wrap: wrap; gap: 8px; margin-bottom: 10px; font-size: 12px; color: #475569; }}
    .gh8-scale {{ display: flex; align-items: center; gap: 4px; }}
    .gh8-scale i {{ display: inline-block; width: 11px; height: 11px; }}
    .gh8-scroll-shell {{ overflow-x: auto; padding: 8px 4px 10px; }}
    .gh8-board {{ display: inline-flex; flex-direction: column; gap: 4px; min-width: max-content; }}
    .gh8-header-row, .gh8-row {{ display: flex; align-items: center; gap: 4px; }}
    .gh8-corner, .gh8-day-label {{ width: 46px; flex: 0 0 46px; font-size: 10px; color: #64748b; font-weight: 600; }}
    .gh8-month {{ width: 13px; flex: 0 0 13px; font-size: 9px; color: #475569; font-weight: 700; white-space: nowrap; overflow: visible; }}
    .gh8-box {{ width: 13px; height: 13px; flex: 0 0 13px; border: 1px solid rgba(15,23,42,0.08); padding: 0; cursor: pointer; }}
    .gh8-box.selected {{ outline: 2px solid #0f172a; outline-offset: 1px; }}
    .courses-list {{ display: flex; flex-direction: column; gap: 10px; }}
    .course-strip {{ border: 1px solid #e2e8f0; background: linear-gradient(90deg, #f8fbff 0%, #fff 55%); padding: 12px 16px; border-radius: 4px; }}
    .course-top {{ display: flex; justify-content: space-between; flex-wrap: wrap; gap: 8px; margin-bottom: 8px; font-size: 13px; }}
    .course-name {{ font-weight: 700; }}
    .course-meta {{ font-size: 12px; color: #475569; }}
    .course-track {{ width: 100%; height: 9px; background: #f1f5f9; border: 1px solid #e2e8f0; }}
    .course-fill {{ height: 100%; background: linear-gradient(90deg, #60a5fa 0%, #1d4ed8 100%); }}
    .table-wrap {{ overflow-x: auto; border: 1px solid #e2e8f0; background: #fff; border-radius: 4px; }}
    table {{ width: 100%; border-collapse: collapse; font-size: 12px; text-align: right; }}
    th, td {{ border-bottom: 1px solid #e2e8f0; padding: 8px 10px; white-space: nowrap; }}
    th {{ background: #f8fafc; font-weight: 700; }}
    tr.active-week-row {{ background: #f8fbff; }}
    .wk-link-btn {{ background: #eff6ff; color: #1d4ed8; border: 1px solid #bfdbfe; padding: 3px 8px; border-radius: 4px; font-size: 11px; font-weight: 700; cursor: pointer; }}
    .wk-link-btn:hover {{ background: #dbeafe; }}
    .week-days-panel {{ border: 1px solid #cbd5e1; background: #ffffff; padding: 14px; border-radius: 6px; }}
    .week-days-title {{ font-size: 13px; font-weight: 800; margin-bottom: 10px; color: #0f172a; }}
    .week-days-grid {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(180px, 1fr)); gap: 10px; }}
    .wk-day-box {{ border: 1px solid #e2e8f0; background: #f8fbff; padding: 10px; border-radius: 5px; font-size: 12px; display: flex; flex-direction: column; justify-content: space-between; }}
    .wk-day-head {{ display: flex; justify-content: space-between; margin-bottom: 6px; border-bottom: 1px solid #e2e8f0; padding-bottom: 4px; }}
    .wk-sess-item {{ background: #ffffff; border: 1px solid #e2e8f0; border-radius: 4px; padding: 6px 8px; margin-bottom: 6px; }}
    .wk-sess-top {{ display: flex; justify-content: space-between; align-items: center; gap: 6px; margin-bottom: 3px; }}
    .sess-del-btn {{ background: none; border: none; color: #94a3b8; font-size: 14px; font-weight: 700; cursor: pointer; padding: 0 3px; line-height: 1; }}
    .sess-del-btn:hover {{ color: #dc2626; }}
    .wk-day-topic {{ color: #0f172a; font-size: 11.5px; word-break: break-word; }}
    .wk-day-meta {{ font-size: 10.5px; color: #64748b; margin-top: 2px; }}
    .wk-day-empty {{ color: #94a3b8; font-size: 11px; padding: 8px 0; }}
    .wk-day-habits {{ border-top: 1px dashed #cbd5e1; margin-top: 6px; padding-top: 5px; font-size: 10.5px; color: #475569; }}
    .or-hint-box {{ border: 1px solid #bfdbfe; background: #eff6ff; color: #1e3a8a; padding: 10px 14px; border-radius: 4px; margin-bottom: 12px; font-size: 12.5px; }}
    .form-group-title {{ font-size: 12.5px; font-weight: 800; color: #1e3a8a; margin-bottom: 10px; border-bottom: 1px solid #e2e8f0; padding-bottom: 4px; }}
    .form-grid {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(175px, 1fr)); gap: 12px; }}
    .span-2 {{ grid-column: span 2; }}
    label {{ display: block; font-size: 12px; margin-bottom: 4px; font-weight: 600; }}
    input, select {{ width: 100%; padding: 8px 10px; border: 1px solid #cbd5e1; font-size: 13px; background: #fff; border-radius: 4px; }}
    .entry-note {{ font-size: 11.5px; color: #64748b; margin-top: 12px; }}
    .btn-action {{ margin-top: 12px; padding: 10px 18px; background: #1d4ed8; color: #fff; border: 1px solid #1e40af; font-size: 13px; font-weight: 700; cursor: pointer; border-radius: 4px; }}
    .btn-action:hover {{ background: #1e40af; }}
    @media (max-width: 768px) {{ .kpi-grid {{ grid-template-columns: repeat(2, 1fr); }} .span-2 {{ grid-column: span 1; }} }}
  </style>
</head>
<body>
  <div class="wrap">
    <div class="top-switcher">
      <button type="button" id="btn-dashboard" class="nav-btn {'active' if active_tab == 'dashboard' else ''}" onclick="switchView('dashboard')">الداش بورد</button>
      <button type="button" id="btn-entry" class="nav-btn {'active' if active_tab == 'entry' else ''}" onclick="switchView('entry')">تسجيل البيانات</button>
    </div>
    <div class="header">
      <h1>لوحة متابعة وتقييم الالتزام — نموذج OR المعتمد</h1>
      <p>{escape(str(state["plan_name"]))} • الحالة: {escape(str(state["solver_status"]))}</p>
    </div>
    {alert_html}
    <div id="view-dashboard" style="display: {dash_display};">
      {sec1_html}
      {sec2_html}
      {sec3_html}
      {sec4_html}
      {sec5_html}
      {sec6_html}
    </div>
    {sec7_html}
  </div>
  <script>
    const dailyLogs = {daily_json};
    function switchView(tab) {{
      document.getElementById("view-dashboard").style.display = tab === "entry" ? "none" : "block";
      document.getElementById("sec-7-data-entry").style.display = tab === "entry" ? "block" : "none";
      document.getElementById("btn-dashboard").classList.toggle("active", tab !== "entry");
      document.getElementById("btn-entry").classList.toggle("active", tab === "entry");
    }}
    function toggleWeekDrawer() {{
      document.getElementById("week-drawer").classList.toggle("open");
    }}
  </script>
</body>
</html>"""
