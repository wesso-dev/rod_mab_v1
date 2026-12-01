def render_sec5_courses_6(courses: list[dict]) -> str:
    cards_html = "".join(
        f'<div class="course-strip"><div class="course-top"><span class="course-name">[{c["id"]}] {c["name"]}</span><span class="course-meta">مرحلة {c["phase"]} • فعلي: {c["actual_eff"]}h / {c["target_eff"]}h • <strong>{c["progress_pct"]}%</strong></span></div><div class="course-track"><div class="course-fill" style="width:{c["progress_pct"]}%;"></div></div></div>'
        for c in courses
    )
    return f'<section id="sec-5-courses-6"><h2 class="section-title" style="margin:26px 0 12px;">متابعة الـ 6 كورسات المعتمدة</h2><div class="courses-list">{cards_html}</div></section>'
