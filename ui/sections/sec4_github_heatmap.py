from __future__ import annotations

import json
from typing import Any

SAT_TO_THU = ["السبت", "الأحد", "الإثنين", "الثلاثاء", "الأربعاء", "الخميس"]


def render_sec4_github_heatmap(heatmap_matrix: list[dict[str, Any]]) -> tuple[str, str]:
    num_cols = 35
    num_rows = len(SAT_TO_THU)

    shade_styles = {
        0: "background:rgba(241,245,249,0.65); border:1px solid #e2e8f0; border-radius:3px;",
        1: "background:#dbeafe; border:1px solid #bfdbfe; border-radius:3px;",
        2: "background:#93c5fd; border:1px solid #60a5fa; border-radius:3px;",
        3: "background:#2563eb; border:1px solid #1d4ed8; border-radius:3px;",
        4: "background:#1e3a8a; border:1px solid #172554; border-radius:3px;",
    }

    grid = [[None for _ in range(num_cols)] for _ in range(num_rows)]
    for item in heatmap_matrix:
        col = int(item["week"]) - 1
        d_name = item["day_name"]
        if 0 <= col < num_cols and d_name in SAT_TO_THU:
            row = SAT_TO_THU.index(d_name)
            grid[row][col] = item

    header_cells = '<span class="gh8-corner">أسبوع</span>'
    for col in range(num_cols):
        w_num = col + 1
        lbl = f"W{w_num}" if w_num in (1, 5, 10, 15, 20, 25, 30, 35) else ""
        header_cells += f'<span class="gh8-month">{lbl}</span>'
    header_row = f'<div class="gh8-header-row">{header_cells}</div>'

    rows_html = ""
    for row, d_name in enumerate(SAT_TO_THU):
        cells = f'<span class="gh8-day-label">{d_name}</span>'
        for col in range(num_cols):
            cell = grid[row][col]
            if not cell:
                cells += f'<span class="gh8-box" style="{shade_styles[0]}"></span>'
                continue
            lvl = int(cell.get("level", 0))
            cells += (
                f'<button type="button" class="gh8-box" data-idx="{cell["idx"]}" '
                f'title="W{cell["week"]} — {cell["day_name"]} ({cell["total_hours"]}h)" '
                f'onclick="toggleFloatingDayModal(event, this)" style="{shade_styles.get(lvl, shade_styles[0])}"></button>'
            )
        rows_html += f'<div class="gh8-row">{cells}</div>'

    safe_json = json.dumps(heatmap_matrix, ensure_ascii=False).replace("</", "<\\/")

    html_out = f"""
    <section id="sec-4-github-heatmap">
      <h2 class="section-title" style="margin:26px 0 12px;">سجل الالتزام والنشاط (35 أسبوعًا × السبت–الخميس — 210 أيام)</h2>
      <div class="card" style="padding:12px;">
        <div class="gh8-top-bar">
          <span>ينوّر المربع تلقائيًا بالصلاة والقرآن والنوم البدري ومجموع جلسات اليوم</span>
          <span class="gh8-scale">
            <span>أقل</span>
            <i style="{shade_styles[0]}"></i>
            <i style="{shade_styles[1]}"></i>
            <i style="{shade_styles[2]}"></i>
            <i style="{shade_styles[3]}"></i>
            <i style="{shade_styles[4]}"></i>
            <span>أعلى</span>
          </span>
        </div>
        <div class="gh8-scroll-shell" style="border:none; background:transparent; padding:2px 0 6px;">
          <div class="gh8-board">{header_row}{rows_html}</div>
        </div>
      </div>

      <div id="floating-day-backdrop" onclick="closeFloatingDayModal()" style="display:none; position:fixed; inset:0; background:rgba(15,23,42,0.22); z-index:9998;"></div>
      <div id="floating-day-modal" style="display:none; position:fixed; top:50%; left:50%; transform:translate(-50%,-50%); width:min(92vw, 370px); background:#ffffff; border:1px solid #cbd5e1; border-radius:6px; box-shadow:0 12px 30px rgba(15,23,42,0.14); padding:16px 18px; z-index:9999; text-align:right;">
        <div style="display:flex; justify-content:space-between; align-items:center; border-bottom:1px solid #e2e8f0; padding-bottom:8px; margin-bottom:10px;">
          <strong id="fdm-title" style="font-size:13px; color:#0f172a;"></strong>
          <button type="button" onclick="closeFloatingDayModal()" style="background:none; border:none; font-size:16px; color:#64748b; cursor:pointer; padding:0 4px;">×</button>
        </div>
        <div id="fdm-body" style="font-size:12.5px; color:#1e293b; line-height:1.8;"></div>
      </div>

      <script>
        let activeFloatingIdx = null;
        function escapeHtml(str) {{
          return String(str ?? "")
            .replace(/&/g, "&amp;")
            .replace(/</g, "&lt;")
            .replace(/>/g, "&gt;")
            .replace(/"/g, "&quot;")
            .replace(/'/g, "&#39;");
        }}
        function closeFloatingDayModal() {{
          document.querySelectorAll(".gh8-box").forEach((c) => c.classList.remove("selected"));
          document.getElementById("floating-day-modal").style.display = "none";
          document.getElementById("floating-day-backdrop").style.display = "none";
          activeFloatingIdx = null;
        }}
        function toggleFloatingDayModal(e, btn) {{
          e.stopPropagation();
          const idx = Number(btn.getAttribute("data-idx"));
          if (activeFloatingIdx === idx) {{
            closeFloatingDayModal();
            return;
          }}
          document.querySelectorAll(".gh8-box").forEach((c) => c.classList.remove("selected"));
          btn.classList.add("selected");
          activeFloatingIdx = idx;

          const item = dailyLogs[idx];
          if (!item) return;

          document.getElementById("fdm-title").textContent = "الأسبوع W" + item.week + " — " + item.day_name;
          let sessionsHtml = "";
          if (item.sessions && item.sessions.length > 0) {{
            sessionsHtml = '<div style="margin-top:8px; border-top:1px solid #e2e8f0; padding-top:8px;"><strong>جلسات اليوم:</strong>';
            item.sessions.forEach((s) => {{
              sessionsHtml +=
                '<div style="background:#f8fbff; border:1px solid #e2e8f0; border-radius:4px; padding:6px 8px; margin-top:6px;">' +
                '<div><strong>' + escapeHtml(s.course_short) + '</strong> — ' + escapeHtml(s.hours) + 'h (' + escapeHtml(s.solved) + ' مهام)</div>' +
                '<div><strong>الموضوع:</strong> ' + escapeHtml(s.topic || "—") + '</div>' +
                '</div>';
            }});
            sessionsHtml += '</div>';
          }} else {{
            sessionsHtml = '<div style="margin-top:8px; color:#64748b;">لا توجد جلسات مذاكرة مسجلة لهذا اليوم.</div>';
          }}

          document.getElementById("fdm-body").innerHTML =
            "<div><strong>إجمالي الساعات:</strong> " + escapeHtml(item.total_hours) + "h • <strong>المهام:</strong> " + escapeHtml(item.total_solved) + "</div>" +
            "<div><strong>الصلاة:</strong> " + escapeHtml(item.prayers_status) + "</div>" +
            "<div><strong>القرآن / البقرة:</strong> " + escapeHtml(item.baqarah_status) + "</div>" +
            "<div><strong>النوم قبل 10:</strong> " + escapeHtml(item.sleep_before_10) + "</div>" +
            sessionsHtml;

          document.getElementById("floating-day-backdrop").style.display = "block";
          document.getElementById("floating-day-modal").style.display = "block";
        }}
      </script>
    </section>
    """
    return html_out, safe_json
