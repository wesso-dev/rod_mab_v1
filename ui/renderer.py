from ui.sections.sec1_kpis import render_sec1_kpis
from ui.sections.sec2_weekly_race import render_sec2_weekly_race
from ui.sections.sec3_analytics_pair import render_sec3_analytics_pair
from ui.sections.sec4_github_heatmap import render_sec4_github_heatmap
from ui.sections.sec5_courses_6 import render_sec5_courses_6
from ui.sections.sec6_schedule_table import render_sec6_schedule_table
from ui.sections.sec7_data_entry import render_sec7_data_entry


def render_dashboard(state: dict, active_tab: str = "dashboard", message: str = "") -> str:
    s = state["summary"]
    cwt = state["current_week_track"]
    weekly_rows = state["weekly_rows"]
    courses = state["courses"]

    sec1_html = render_sec1_kpis(s)
    sec2_html = render_sec2_weekly_race(cwt, weekly_rows)
    sec3_html = render_sec3_analytics_pair(weekly_rows, cwt["week"])
    sec4_html, daily_json = render_sec4_github_heatmap(state["daily_activity"])
    sec5_html = render_sec5_courses_6(courses)
    sec6_html = render_sec6_schedule_table(weekly_rows)
    sec7_html = render_sec7_data_entry(cwt["week"], is_visible=(active_tab == "entry"))

    alert_html = f'<div class="alert-box">{message}</div>' if message else ""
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
    .nav-btn.active {{ background: #f1f5f9; color: #0f172a; border-color: #94a3b8; }}
    .header {{ border-bottom: 1px solid #dbeafe; padding-bottom: 18px; margin-bottom: 24px; text-align: center; }}
    .header h1 {{ margin: 0; font-size: 28px; font-weight: 800; }}
    .header p {{ margin: 8px 0 0; font-size: 13px; color: #475569; }}
    .alert-box {{ border: 1px solid #cbd5e1; background: #f8fafc; padding: 10px 14px; margin-bottom: 18px; font-size: 13px; font-weight: 600; }}
    .kpi-grid {{ display: grid; grid-template-columns: repeat(4, 1fr); gap: 14px; margin-bottom: 24px; }}
    .card {{ border: 1px solid #e2e8f0; background: #fff; padding: 16px 18px; box-shadow: 0 1px 2px rgba(15,23,42,0.04); }}
    .kpi-title {{ font-size: 12px; color: #64748b; margin-bottom: 6px; }}
    .kpi-val {{ font-size: 24px; font-weight: 800; }}
    .section-row {{ display: flex; justify-content: space-between; align-items: center; gap: 10px; margin: 26px 0 12px; }}
    .section-title {{ font-size: 15px; font-weight: 700; margin: 0; }}
    .side-pick-btn {{ background: #ffffff; color: #0f172a; border: 1px solid #cbd5e1; padding: 5px 12px; font-size: 12px; font-weight: 600; cursor: pointer; }}
    .side-pick-btn:hover {{ background: #f8fafc; }}
    .week-picker-drawer {{ display: none; border: 1px solid #e2e8f0; background: #ffffff; padding: 10px; margin-bottom: 12px; }}
    .week-picker-drawer.open {{ display: block; }}
    .week-pills {{ display: flex; flex-wrap: wrap; gap: 6px; }}
    .wk-pill {{ text-decoration: none; color: #334155; background: #fff; border: 1px solid #e2e8f0; padding: 3px 9px; font-size: 11px; font-weight: 600; }}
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
    .chart-body-fill {{ flex: 1 1 auto; display: flex; min-height: 360px; }}
    .chart-body-fill svg {{ width: 100%; height: 100%; min-height: 360px; display: block; }}
    .chart-legend {{ display: flex; gap: 16px; font-size: 12px; color: #475569; margin-bottom: 8px; }}
    .lg-actual, .lg-planned {{ display: inline-block; width: 14px; height: 3px; vertical-align: middle; margin-left: 4px; }}
    .lg-actual {{ background: linear-gradient(90deg, #60a5fa, #1d4ed8); }}
    .lg-planned {{ background: #94a3b8; }}
    .wk-compare-box {{ display: flex; flex-direction: column; gap: 10px; }}
    .wk-compare-head {{ display: flex; justify-content: space-between; font-size: 12px; margin-bottom: 3px; }}
    .mini-track {{ width: 100%; height: 6px; background: #f1f5f9; }}
    .mini-actual {{ height: 100%; background: linear-gradient(90deg, #60a5fa 0%, #1d4ed8 100%); }}
    .fixed-hours-note {{ border-top: 1px solid #e2e8f0; padding-top: 8px; font-size: 12px; color: #475569; }}
    .gh8-top-bar {{ display: flex; justify-content: space-between; flex-wrap: wrap; gap: 8px; margin-bottom: 10px; font-size: 12px; color: #475569; }}
    .gh8-scale {{ display: flex; align-items: center; gap: 4px; }}
    .gh8-scale i {{ display: inline-block; width: 11px; height: 11px; }}
    .gh8-scroll-shell {{ overflow-x: auto; padding: 8px 4px 10px; border: 1px solid #e2e8f0; background: #f8fbff; }}
    .gh8-board {{ display: inline-flex; flex-direction: column; gap: 4px; min-width: max-content; }}
    .gh8-header-row, .gh8-row {{ display: flex; align-items: center; gap: 4px; }}
    .gh8-corner, .gh8-day-label {{ width: 46px; flex: 0 0 46px; font-size: 10px; color: #64748b; font-weight: 600; }}
    .gh8-month {{ width: 13px; flex: 0 0 13px; font-size: 10px; color: #475569; font-weight: 700; white-space: nowrap; overflow: visible; }}
    .gh8-box {{ width: 13px; height: 13px; flex: 0 0 13px; border: 1px solid rgba(15,23,42,0.08); padding: 0; cursor: pointer; }}
    .gh8-box.selected {{ outline: 2px solid #0f172a; outline-offset: 1px; }}
    .day-detail-box {{ border-top: 1px solid #e2e8f0; margin-top: 12px; padding-top: 10px; font-size: 13px; }}
    .detail-line {{ margin-bottom: 5px; }}
    .courses-list {{ display: flex; flex-direction: column; gap: 10px; }}
    .course-strip {{ border: 1px solid #e2e8f0; background: linear-gradient(90deg, #f8fbff 0%, #fff 55%); padding: 12px 16px; }}
    .course-top {{ display: flex; justify-content: space-between; flex-wrap: wrap; gap: 8px; margin-bottom: 8px; font-size: 13px; }}
    .course-name {{ font-weight: 700; }}
    .course-meta {{ font-size: 12px; color: #475569; }}
    .course-track {{ width: 100%; height: 9px; background: #f1f5f9; border: 1px solid #e2e8f0; }}
    .course-fill {{ height: 100%; background: linear-gradient(90deg, #60a5fa 0%, #1d4ed8 100%); }}
    .table-wrap {{ overflow-x: auto; border: 1px solid #e2e8f0; background: #fff; }}
    table {{ width: 100%; border-collapse: collapse; font-size: 12px; text-align: right; }}
    th, td {{ border-bottom: 1px solid #e2e8f0; padding: 8px 10px; white-space: nowrap; }}
    th {{ background: #f8fafc; font-weight: 700; }}
    .form-grid {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(165px, 1fr)); gap: 12px; }}
    .span-2 {{ grid-column: span 2; }}
    label {{ display: block; font-size: 12px; margin-bottom: 4px; font-weight: 600; }}
    input, select {{ width: 100%; padding: 8px 10px; border: 1px solid #cbd5e1; font-size: 13px; background: #fff; }}
    .btn-action {{ margin-top: 12px; padding: 9px 16px; background: #f8fafc; border: 1px solid #cbd5e1; font-size: 13px; font-weight: 700; cursor: pointer; }}
    @media (max-width: 768px) {{ .kpi-grid {{ grid-template-columns: repeat(2, 1fr); }} }}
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
      <p>{state["plan_name"]} • الحالة: {state["solver_status"]}</p>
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
    document.querySelectorAll(".gh8-box").forEach((cell) => {{
      cell.addEventListener("click", () => {{
        document.querySelectorAll(".gh8-box").forEach((c) => c.classList.remove("selected"));
        cell.classList.add("selected");
        const item = dailyLogs[Number(cell.getAttribute("data-idx"))];
        const box = document.getElementById("day-detail-box");
        if (!item || !box) return;
        box.innerHTML =
          '<div class="detail-line"><strong>اليوم والتاريخ:</strong> ' + item.day_name + ' — ' + item.date + '</div>' +
          '<div class="detail-line"><strong>الكورس:</strong> ' + item.course + '</div>' +
          '<div class="detail-line"><strong>الموضوع:</strong> ' + item.topic + '</div>' +
          '<div class="detail-line"><strong>ساعات المكتب:</strong> ' + item.hours + ' ساعة</div>' +
          '<div class="detail-line"><strong>المهام المنجزة:</strong> ' + item.solved + '</div>' +
          '<div class="detail-line"><strong>الصلوات:</strong> ' + item.prayers_status + '</div>' +
          '<div class="detail-line"><strong>سورة البقرة:</strong> ' + item.baqarah_status + '</div>' +
          '<div class="detail-line"><strong>النوم قبل 10:</strong> ' + item.sleep_before_10 + '</div>';
      }});
    }});
  </script>
</body>
</html>"""
