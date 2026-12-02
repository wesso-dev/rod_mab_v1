from __future__ import annotations

from html import escape
from typing import Any


def render_sec6_schedule_table(
    weekly_rows: list[dict[str, Any]],
    week_reports: dict[int, list[dict[str, Any]]],
    active_week: int = 1,
) -> str:
    rows_html = ""
    for r in weekly_rows:
        w_num = int(r["week"])
        c = r.get("courses_clock", {})
        row_cls = ' class="active-week-row"' if w_num == active_week else ""
        rows_html += (
            f"<tr{row_cls}>"
            f'<td><button type="button" class="wk-link-btn" onclick="openWeekDaysReport({w_num})">W{w_num} ↗</button></td>'
            f'<td>{escape(str(r["season"]))}</td>'
            f'<td>PH-{r["phase"]}</td>'
            f'<td>{c.get("c1", 0.0)}</td><td>{c.get("c2", 0.0)}</td><td>{c.get("c3", 0.0)}</td>'
            f'<td>{c.get("c4", 0.0)}</td><td>{c.get("c5", 0.0)}</td><td>{c.get("c6", 0.0)}</td>'
            f'<td>{r.get("extra_practice", 0.0)}h</td>'
            f'<td>{r.get("plan_study_clock", 0.0)}h/{r.get("capacity", 54.0)}h</td>'
            f'<td><strong>{r.get("act_study_clock", 0.0)}h</strong></td>'
            f"</tr>"
        )

    panels_html = ""
    for r in weekly_rows:
        w_num = int(r["week"])
        days_list = week_reports.get(w_num) or week_reports.get(str(w_num), [])
        day_cards = ""
        for d in days_list:
            d_name = str(d.get("day_name", ""))
            habits = d.get("habits", {})
            sessions = d.get("sessions", [])

            if sessions:
                sess_html = ""
                for s in sessions:
                    cid = str(s.get("course_id", ""))
                    sess_html += (
                        f'<div class="wk-sess-item">'
                        f'<div class="wk-sess-top">'
                        f'<span><strong>{escape(str(s.get("course_short", cid.upper())))}</strong> • {s.get("hours", 0)}h</span>'
                        f'<form method="POST" action="/delete-session" style="margin:0;" onsubmit="return confirm(\'حذف جلسة {escape(cid.upper())} من {escape(d_name)}؟\');">'
                        f'<input type="hidden" name="week" value="{w_num}"/>'
                        f'<input type="hidden" name="day_name" value="{escape(d_name)}"/>'
                        f'<input type="hidden" name="course_id" value="{escape(cid)}"/>'
                        f'<button type="submit" class="sess-del-btn" title="حذف الجلسة">×</button>'
                        f"</form>"
                        f"</div>"
                        f'<div class="wk-day-topic"><strong>الموضوع:</strong> {escape(str(s.get("topic") or "—"))}</div>'
                        f'<div class="wk-day-meta">مهام منجزة: {s.get("solved", 0)}</div>'
                        f"</div>"
                    )
            else:
                sess_html = '<div class="wk-day-empty">لا يوجد تسجيل بعد</div>'

            habits_txt = (
                f'صلاة: {escape(str(habits.get("prayers_status", "—")))} | '
                f'قرآن: {escape(str(habits.get("baqarah_status", "—")))} | '
                f'نوم: {escape(str(habits.get("sleep_before_10", "—")))}'
            )

            day_cards += (
                f'<div class="wk-day-box">'
                f'<div class="wk-day-head"><strong>{escape(d_name)}</strong><span>{d.get("total_hours", 0.0)}h</span></div>'
                f"{sess_html}"
                f'<div class="wk-day-habits">{habits_txt}</div>'
                f"</div>"
            )

        panel_disp = "block" if w_num == active_week else "none"
        panels_html += (
            f'<div id="week-report-W{w_num}" class="week-days-panel" style="display:{panel_disp};">'
            f'<div class="week-days-title">'
            f'تقرير الأسبوع W{w_num} (السبت – الخميس) • منفذ: {r.get("act_study_clock", 0.0)}h / مخطط OR: {r.get("plan_study_clock", 0.0)}h'
            f"</div>"
            f'<div class="week-days-grid">{day_cards}</div>'
            f"</div>"
        )

    return f"""
    <section id="sec-6-schedule-table">
      <h2 class="section-title" style="margin:26px 0 12px;">الجدول التفصيلي للخطة المثلى (35 أسبوعًا — اضغط على رقم الأسبوع لعرض أيام السبت–الخميس)</h2>
      <div class="table-wrap">
        <table>
          <thead>
            <tr><th>أسبوع</th><th>موسم</th><th>مرحلة</th><th>c1</th><th>c2</th><th>c3</th><th>c4</th><th>c5</th><th>c6</th><th>تطبيق</th><th>مخطط/سقف</th><th>منفذ</th></tr>
          </thead>
          <tbody>{rows_html}</tbody>
        </table>
      </div>
      <div id="week-days-report-container" style="margin-top:14px;">{panels_html}</div>
      <script>
        function openWeekDaysReport(wNum) {{
          document.querySelectorAll(".week-days-panel").forEach((el) => {{ el.style.display = "none"; }});
          const target = document.getElementById("week-report-W" + wNum);
          if (target) {{
            target.style.display = "block";
            target.scrollIntoView({{ behavior: "smooth", block: "nearest" }});
          }}
        }}
      </script>
    </section>
    """
