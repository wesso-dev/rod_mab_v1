from __future__ import annotations

from typing import Any


def render_sec1_kpis(kpis: dict[str, Any]) -> str:
    actual_total = kpis.get("actual_total_clock", 0.0)
    last_w = kpis.get("last_logged_week", 0)
    actual_sub = f"منفذ فعليًا: {actual_total}h" + (f" (حتى W{last_w})" if last_w else "")
    return f"""
    <section id="sec-1-kpis" class="kpi-grid">
      <div class="card">
        <div class="kpi-title">إجمالي ساعات المكتب (OR)</div>
        <div class="kpi-val">{kpis["total_clock"]}h</div>
        <div class="kpi-sub">{actual_sub}</div>
      </div>
      <div class="card">
        <div class="kpi-title">الكورسات الفعالة (85%)</div>
        <div class="kpi-val">{kpis["courses_eff"]}h</div>
        <div class="kpi-sub">مستهدف الـ 6 كورسات</div>
      </div>
      <div class="card">
        <div class="kpi-title">إنهاء المنهج (W_end)</div>
        <div class="kpi-val">W{kpis["finish_week"]} / 35</div>
        <div class="kpi-sub">نقطة إتمام الكورسات</div>
      </div>
      <div class="card">
        <div class="kpi-title">هامش الأمان للتطبيق</div>
        <div class="kpi-val">{kpis["buffer_weeks"]} أسبوع</div>
        <div class="kpi-sub">مشاريع ومراجعة وتطبيق</div>
      </div>
    </section>
    """
