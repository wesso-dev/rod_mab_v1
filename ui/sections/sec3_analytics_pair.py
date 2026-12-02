from __future__ import annotations

from html import escape
from typing import Any


def _smooth_path(points: list[tuple[float, float]]) -> str:
    if not points:
        return ""
    if len(points) == 1:
        return f"M {points[0][0]} {points[0][1]}"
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


def render_sec3_analytics_pair(analytics: dict[str, Any], active_week: int) -> str:
    w, h, pad = 680, 390, 42
    planned_series = analytics.get("planned_series", [])
    actual_series = analytics.get("actual_series", [])
    n = max(len(planned_series), 1)
    max_y = max(float(analytics.get("max_y", 100.0)), 1.0)

    def pt(week_num: int, val: float) -> tuple[float, float]:
        idx = max(0, week_num - 1)
        x = round(pad + (idx * (w - 2 * pad) / max(n - 1, 1)), 1)
        y = round(h - pad - ((val / max_y) * (h - 2 * pad)), 1)
        return x, y

    planned_pts = [pt(int(item["week"]), float(item["cum_plan"])) for item in planned_series]
    actual_pts = [pt(int(item["week"]), float(item["cum_actual"])) for item in actual_series]

    planned_path = _smooth_path(planned_pts)
    actual_path = _smooth_path(actual_pts)

    actual_dots = ""
    for idx_a, (ax, ay) in enumerate(actual_pts):
        is_last = idx_a == len(actual_pts) - 1
        r_val = "4.8" if is_last else "2.8"
        actual_dots += f'<circle cx="{ax}" cy="{ay}" r="{r_val}" fill="#1d4ed8" stroke="#ffffff" stroke-width="1.2"/>'

    x_labels = "".join(
        f'<text x="{pt(int(item["week"]), 0.0)[0]}" y="{h - 14}" text-anchor="middle" fill="#64748b" font-size="11">W{item["week"]}</text>'
        for item in planned_series
        if int(item["week"]) in (1, 5, 10, 15, 20, 23, 28, 35)
    )

    gap_hrs = float(analytics.get("gap_hours", 0.0))
    gap_txt = f"+{gap_hrs}h" if gap_hrs > 0 else f"{gap_hrs}h"
    gap_cls = "gap-pos" if gap_hrs >= 0 else "gap-neg"

    week_slots = analytics.get("week_slots", [])
    max_slot = max(
        [max(float(s["planned"]), float(s["actual"])) for s in week_slots]
        + [float(analytics.get("work_hours", 10.5)), 1.0]
    )

    slots_html = ""
    for s in week_slots:
        p_val = float(s["planned"])
        a_val = float(s["actual"])
        p_w = min(100, int(round((p_val / max_slot) * 100)))
        a_w = min(100, int(round((a_val / max_slot) * 100)))
        share_tag = ""
        if s["planned_share_pct"] > 0 or s["actual_share_pct"] > 0:
            share_tag = f' <span class="share-badge">OR {s["planned_share_pct"]}% | فعلي {s["actual_share_pct"]}%</span>'
        slots_html += (
            f'<div class="wk-compare-item">'
            f'<div class="wk-compare-head">'
            f'<strong>{escape(s["label"])}{share_tag}</strong>'
            f'<span><strong>{a_val}h</strong> / {p_val}h</span>'
            f"</div>"
            f'<div class="mini-track">'
            f'<div class="mini-plan-ghost" style="width:{p_w}%;"></div>'
            f'<div class="mini-actual" style="width:{a_w}%;"></div>'
            f"</div>"
            f"</div>"
        )

    work_h = float(analytics.get("work_hours", 10.5))
    work_w = min(100, int(round((work_h / max_slot) * 100)))
    slots_html += (
        f'<div class="wk-compare-item">'
        f'<div class="wk-compare-head"><strong>الشغل الأسبوعي (ثابت)</strong><span><strong>{work_h}h</strong></span></div>'
        f'<div class="mini-track"><div class="mini-plan-ghost" style="width:{work_w}%;"></div></div>'
        f"</div>"
    )

    return f"""
    <section id="sec-3-analytics-pair" class="analytics-split">
      <div class="split-col">
        <h2 class="section-title" style="margin:26px 0 12px;">
          النمو التراكمي لـ 35 أسبوعًا
          <span class="gap-pill {gap_cls}">انحراف W{active_week}: {gap_txt}</span>
        </h2>
        <div class="card equal-card">
          <div class="chart-legend">
            <span><i class="lg-planned"></i> مرجع OR الرياضي (رمادي رفيع)</span>
            <span><i class="lg-actual"></i> النمو التراكمي الفعلي (حتى W{analytics.get("last_logged_week", 0)})</span>
          </div>
          <div class="chart-body-fill">
            <svg viewBox="0 0 {w} {h}" preserveAspectRatio="none">
              <defs>
                <linearGradient id="actualStrokeGrad" x1="0%" y1="0%" x2="100%" y2="0%">
                  <stop offset="0%" stop-color="#60a5fa"/>
                  <stop offset="100%" stop-color="#1d4ed8"/>
                </linearGradient>
              </defs>
              <line x1="{pad}" y1="{h - pad}" x2="{w - pad}" y2="{h - pad}" stroke="#cbd5e1" stroke-width="1"/>
              <line x1="{pad}" y1="{pad}" x2="{pad}" y2="{h - pad}" stroke="#cbd5e1" stroke-width="1"/>
              <path fill="none" stroke="#94a3b8" stroke-width="1.6" stroke-dasharray="4,3" d="{planned_path}"/>
              {f'<path fill="none" stroke="url(#actualStrokeGrad)" stroke-width="3" d="{actual_path}"/>' if len(actual_pts) >= 2 else ''}
              {actual_dots}
              {x_labels}
            </svg>
          </div>
          <div class="fixed-hours-note">
            تراكمي W{active_week}: فعلي <strong>{analytics.get("active_cum_actual", 0.0)}h</strong> مقابل مخطط OR <strong>{analytics.get("active_cum_plan", 0.0)}h</strong>
          </div>
        </div>
      </div>
      <div class="split-col">
        <h2 class="section-title" style="margin:26px 0 12px;">توزيع ساعات الأسبوع المحدد (W{active_week}) — فعلي مقابل OR</h2>
        <div class="card equal-card wk-compare-box">
          {slots_html}
          <div class="fixed-hours-note">
            إنجليزي ثابت: <strong>{analytics.get("english_hours", 6.0)}h</strong> • أمن سيبراني: <strong>{analytics.get("security_hours", 0.0)}h</strong>
          </div>
        </div>
      </div>
    </section>
    """
