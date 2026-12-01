import json
from datetime import datetime, timedelta


def _compute_completion_level(item: dict | None) -> int:
    if not item:
        return 0
    hours = float(item.get("hours", 0.0) or 0.0)
    solved = int(item.get("solved", 0) or 0)
    prayers = str(item.get("prayers_status", "")).strip()
    baqarah = str(item.get("baqarah_status", "")).strip()
    sleep_10 = str(item.get("sleep_before_10", "")).strip()

    if not (hours > 0 or solved > 0 or prayers or baqarah or sleep_10):
        return 0

    score = min(3.0, hours * 0.5) + min(2.0, solved * 0.25)
    if prayers == "في وقتها":
        score += 1.0
    elif prayers == "تأخير بسيط":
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


def render_sec4_github_heatmap(daily_activity: list[dict]) -> tuple[str, str]:
    by_date = {
        str(item.get("date", "")).strip(): item
        for item in daily_activity
        if str(item.get("date", "")).strip()
    }

    start_dt = datetime(2026, 6, 1)
    num_cols = 35
    num_rows = 7
    total_days = num_cols * num_rows
    day_names_ar = ["الإثنين", "الثلاثاء", "الأربعاء", "الخميس", "الجمعة", "السبت", "الأحد"]

    shade_styles = {
        0: "background:rgba(241,245,249,0.55); border:1px solid #e2e8f0; border-radius:3px;",
        1: "background:#dbeafe; border:1px solid #bfdbfe; border-radius:3px;",
        2: "background:#93c5fd; border:1px solid #60a5fa; border-radius:3px;",
        3: "background:#2563eb; border:1px solid #1d4ed8; border-radius:3px;",
        4: "background:#1e3a8a; border:1px solid #172554; border-radius:3px;",
    }

    flat_days = []
    grid = [[None for _ in range(num_cols)] for _ in range(num_rows)]

    for col in range(num_cols):
        for row in range(num_rows):
            cur_dt = start_dt + timedelta(days=col * num_rows + row)
            iso_date = cur_dt.strftime("%Y-%m-%d")
            day_ar = day_names_ar[cur_dt.weekday()]
            existing = by_date.get(iso_date)
            lvl = _compute_completion_level(existing)

            rec = {
                "idx": len(flat_days),
                "date": iso_date,
                "day_name": day_ar,
                "course": existing.get("course", "—") if (existing and lvl > 0) else "—",
                "topic": existing.get("topic", "—") if (existing and lvl > 0) else "—",
                "hours": existing.get("hours", 0) if (existing and lvl > 0) else 0,
                "solved": existing.get("solved", 0) if (existing and lvl > 0) else 0,
                "prayers_status": existing.get("prayers_status", "—") if (existing and lvl > 0) else "—",
                "baqarah_status": existing.get("baqarah_status", "—") if (existing and lvl > 0) else "—",
                "sleep_before_10": existing.get("sleep_before_10", "—") if (existing and lvl > 0) else "—",
                "level": lvl,
            }
            flat_days.append(rec)
            grid[row][col] = rec

    rows_html = ""
    for row in range(num_rows):
        cells = ""
        for col in range(num_cols):
            r = grid[row][col]
            cells += (
                f'<button type="button" class="gh8-box" data-idx="{r["idx"]}" '
                f'onclick="toggleFloatingDayModal(event, this)" style="{shade_styles[r["level"]]}"></button>'
            )
        rows_html += f'<div class="gh8-row">{cells}</div>'

    html_out = f"""
    <section id="sec-4-github-heatmap">
      <h2 class="section-title" style="margin:26px 0 12px;">سجل النشاط اليومي (8 شهور — {total_days} يومًا)</h2>
      <div class="card" style="padding:12px;">
        <div class="gh8-scroll-shell" style="border:none; background:transparent; padding:2px 0 6px;">
          <div class="gh8-board">{rows_html}</div>
        </div>
      </div>

      <div id="floating-day-backdrop" onclick="closeFloatingDayModal()" style="display:none; position:fixed; inset:0; background:rgba(15,23,42,0.22); z-index:9998;"></div>
      <div id="floating-day-modal" style="display:none; position:fixed; top:50%; left:50%; transform:translate(-50%,-50%); width:min(90vw, 340px); background:#ffffff; border:1px solid #cbd5e1; border-radius:6px; box-shadow:0 12px 30px rgba(15,23,42,0.14); padding:16px 18px; z-index:9999; text-align:right;">
        <div style="display:flex; justify-content:space-between; align-items:center; border-bottom:1px solid #e2e8f0; padding-bottom:8px; margin-bottom:10px;">
          <strong id="fdm-title" style="font-size:13px; color:#0f172a;"></strong>
          <button type="button" onclick="closeFloatingDayModal()" style="background:none; border:none; font-size:16px; color:#64748b; cursor:pointer; padding:0 4px;">×</button>
        </div>
        <div id="fdm-body" style="font-size:12.5px; color:#1e293b; line-height:1.8;"></div>
      </div>

      <script>
        let activeFloatingIdx = null;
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

          document.getElementById("fdm-title").textContent = item.day_name + " — " + item.date;
          document.getElementById("fdm-body").innerHTML =
            "<div><strong>الكورس:</strong> " + item.course + "</div>" +
            "<div><strong>الموضوع:</strong> " + item.topic + "</div>" +
            "<div><strong>الساعات:</strong> " + item.hours + " ساعة</div>" +
            "<div><strong>المهام المنجزة:</strong> " + item.solved + "</div>" +
            "<div><strong>الصلوات:</strong> " + item.prayers_status + "</div>" +
            "<div><strong>سورة البقرة:</strong> " + item.baqarah_status + "</div>" +
            "<div><strong>النوم قبل 10:</strong> " + item.sleep_before_10 + "</div>";

          document.getElementById("floating-day-backdrop").style.display = "block";
          document.getElementById("floating-day-modal").style.display = "block";
        }}
      </script>
    </section>
    """
    return html_out, json.dumps(flat_days, ensure_ascii=False)
