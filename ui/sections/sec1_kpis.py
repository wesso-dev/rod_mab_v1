def render_sec1_kpis(summary: dict) -> str:
    total_clock = summary.get("total_clock", 1366.5)
    courses_eff = summary.get("courses_eff", 780.0)
    finish_week = summary.get("finish_week", 23)
    buffer_weeks = summary.get("buffer_weeks", 12)

    return f"""
    <section id="sec-1-kpis" style="display:grid; grid-template-columns:repeat(4,1fr); gap:12px; margin-bottom:20px;">
      <div style="background:linear-gradient(180deg,#f8fbff 0%,#ffffff 100%); border:1px solid #dbeafe; padding:12px 14px; text-align:right;">
        <div style="font-size:11px; color:#475569; margin-bottom:4px; font-weight:600;">إجمالي ساعات المكتب (OR)</div>
        <div style="font-size:16px; color:#0f172a; font-weight:700; line-height:1.3;">{total_clock}h</div>
      </div>
      <div style="background:linear-gradient(180deg,#f8fbff 0%,#ffffff 100%); border:1px solid #dbeafe; padding:12px 14px; text-align:right;">
        <div style="font-size:11px; color:#475569; margin-bottom:4px; font-weight:600;">الكورسات الفعلية (85%)</div>
        <div style="font-size:16px; color:#0f172a; font-weight:700; line-height:1.3;">{courses_eff}h</div>
      </div>
      <div style="background:linear-gradient(180deg,#f8fbff 0%,#ffffff 100%); border:1px solid #dbeafe; padding:12px 14px; text-align:right;">
        <div style="font-size:11px; color:#475569; margin-bottom:4px; font-weight:600;">إنهاء المنهج (W_end)</div>
        <div style="font-size:16px; color:#1e3a8a; font-weight:700; line-height:1.3;">W{finish_week} / 35</div>
      </div>
      <div style="background:linear-gradient(180deg,#f8fbff 0%,#ffffff 100%); border:1px solid #dbeafe; padding:12px 14px; text-align:right;">
        <div style="font-size:11px; color:#475569; margin-bottom:4px; font-weight:600;">هامش الأمان للتطبيق</div>
        <div style="font-size:16px; color:#0f172a; font-weight:700; line-height:1.3;">{buffer_weeks} أسبوع</div>
      </div>
    </section>
    """
