def render_sec6_schedule_table(weekly_rows: list[dict]) -> str:
    rows_html = ""
    for r in weekly_rows:
        c = r.get("courses_clock", {})
        rows_html += (
            f'<tr><td><strong>W{r["week"]}</strong></td><td>{r["season"]}</td><td>PH-{r["phase"]}</td>'
            f'<td>{c.get("c1", 0.0)}</td><td>{c.get("c2", 0.0)}</td><td>{c.get("c3", 0.0)}</td>'
            f'<td>{c.get("c4", 0.0)}</td><td>{c.get("c5", 0.0)}</td><td>{c.get("c6", 0.0)}</td>'
            f'<td>{r.get("extra_practice", 0.0)}h</td>'
            f'<td>{r.get("plan_study_clock", 0.0)}h/{r.get("capacity", 54.0)}h</td>'
            f'<td><strong>{r.get("act_study_clock", 0.0)}h</strong></td></tr>'
        )
    return f'<section id="sec-6-schedule-table"><h2 class="section-title" style="margin:26px 0 12px;">الجدول التفصيلي للخطة المثلى (35 أسبوعًا — Clock Hours)</h2><div class="table-wrap"><table><thead><tr><th>أسبوع</th><th>موسم</th><th>مرحلة</th><th>c1</th><th>c2</th><th>c3</th><th>c4</th><th>c5</th><th>c6</th><th>تطبيق</th><th>مخطط/سقف</th><th>منفذ</th></tr></thead><tbody>{rows_html}</tbody></table></div></section>'
