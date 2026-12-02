from __future__ import annotations

from html import escape
from typing import Any


def render_sec5_courses_6(courses: list[dict[str, Any]]) -> str:
    items_html = ""
    for c in courses:
        items_html += (
            f'<div class="course-strip">'
            f'<div class="course-top">'
            f'<span class="course-name">{escape(c["name"])} [{escape(c["id"])}]</span>'
            f'<span class="course-meta">مرحلة {c["phase"]} • فعلي: <strong>{c["progress_pct"]}%</strong> • {c["actual_eff"]}h / {c["target_eff"]}h (مكتب: {c["actual_clock"]}h)</span>'
            f"</div>"
            f'<div class="course-track"><div class="course-fill" style="width:{c["progress_pct"]}%;"></div></div>'
            f"</div>"
        )
    return f"""
    <section id="sec-5-courses-6">
      <h2 class="section-title" style="margin:26px 0 12px;">متابعة الـ 6 كورسات المعتمدة (كفاءة 85%)</h2>
      <div class="courses-list">{items_html}</div>
    </section>
    """
