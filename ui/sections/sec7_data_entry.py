from __future__ import annotations

from html import escape
from typing import Any

SAT_TO_THU = ["السبت", "الأحد", "الإثنين", "الثلاثاء", "الأربعاء", "الخميس"]

COURSE_OPTIONS = [
    ("c1", "C1: CMU 15-122 + King + C Lib"),
    ("c2", "C2: MIT 6.042J + Rosen"),
    ("c3", "C3: Prep: CS50P + HTTP/JS/SQL"),
    ("c4", "C4: MIT 6.1210 (6.006) + CLRS"),
    ("c5", "C5: CMU 15-251 (FSM/RegLang)"),
    ("c6", "C6: CLI Parser Tool + 10 Writeups"),
    ("practice", "تطبيق إضافي (practice)"),
]


def render_sec7_data_entry(
    active_week: int,
    is_visible: bool,
    active_week_plan: dict[str, Any] | None = None,
) -> str:
    display_style = "block" if is_visible else "none"
    plan_hint = active_week_plan or {}
    targets = plan_hint.get("targets", [])
    default_cid = targets[0]["course_id"] if targets else "c1"

    if targets:
        target_chips = " + ".join(
            f'<strong>{escape(t["label"])}</strong> ({t["share_pct"]}% • {t["planned_hours"]}h)'
            for t in targets
        )
        hint_html = (
            f'<div class="or-hint-box">'
            f'إرشاد OR للأسبوع <strong>W{active_week}</strong> '
            f'(مستهدف {plan_hint.get("plan_study_clock", 0.0)}h • منفذ حتى الآن {plan_hint.get("act_study_clock", 0.0)}h): '
            f"{target_chips}"
            f"</div>"
        )
    else:
        hint_html = ""

    course_opts = "".join(
        f'<option value="{cid}"{" selected" if cid == default_cid else ""}>{escape(lbl)}</option>'
        for cid, lbl in COURSE_OPTIONS
    )
    day_opts = "".join(f'<option value="{d}">{d}</option>' for d in SAT_TO_THU)

    return f"""
    <section id="sec-7-data-entry" style="display: {display_style};">
      <h2 class="section-title" style="margin:26px 0 12px;">تسجيل أسبوعي / يومي موحد (يدعم تعدد الكورسات 70/30 في نفس اليوم)</h2>
      {hint_html}
      <div class="card">
        <form method="POST" action="/submit-entry">
          <div class="form-group-title">1. الهوية الزمنية والدراسية (بدون تواريخ)</div>
          <div class="form-grid">
            <div>
              <label for="entry_course">الكورس</label>
              <select id="entry_course" name="course_id">{course_opts}</select>
            </div>
            <div>
              <label for="entry_week">الأسبوع (1 – 35)</label>
              <input id="entry_week" name="week" type="number" min="1" max="35" required value="{active_week}" />
            </div>
            <div>
              <label for="entry_day">اليوم في الأسبوع</label>
              <select id="entry_day" name="day_name">{day_opts}</select>
            </div>
          </div>

          <div class="form-group-title" style="margin-top:18px;">2. الإنجاز والالتزامات اليومية</div>
          <div class="form-grid">
            <div>
              <label for="entry_hours">ساعات المكتب (Clock Hours)</label>
              <input id="entry_hours" name="hours" type="number" step="0.25" min="0" max="24" required placeholder="5.0" />
            </div>
            <div>
              <label for="entry_solved">المهام / المسائل المنجزة</label>
              <input id="entry_solved" name="solved" type="number" min="0" value="0" placeholder="4" />
            </div>
            <div>
              <label for="entry_prayers">الصلاة</label>
              <select id="entry_prayers" name="prayers_status">
                <option value="">— (إبقاء المحفوظ)</option>
                <option value="في وقتها">في وقتها</option>
                <option value="تأخير بسيط">تأخير بسيط</option>
                <option value="متأخرة">متأخرة</option>
              </select>
            </div>
            <div>
              <label for="entry_baqarah">القرآن / البقرة</label>
              <select id="entry_baqarah" name="baqarah_status">
                <option value="">— (إبقاء المحفوظ)</option>
                <option value="مكتملة">مكتملة</option>
                <option value="جزء منها">جزء منها</option>
                <option value="لم تتم">لم تتم</option>
              </select>
            </div>
            <div>
              <label for="entry_sleep">نوم بدري (قبل 10)</label>
              <select id="entry_sleep" name="sleep_before_10">
                <option value="">— (إبقاء المحفوظ)</option>
                <option value="نعم">نعم</option>
                <option value="لا">لا</option>
              </select>
            </div>
          </div>

          <div class="form-group-title" style="margin-top:18px;">3. توثيق الجلسة (مربوط بتقرير الأسبوع والـ Heatmap)</div>
          <div class="form-grid">
            <div class="span-2">
              <label for="entry_topic">موضوع اليوم</label>
              <input id="entry_topic" name="topic" type="text" placeholder="مثال: Pointers & Dynamic Memory Allocation" />
            </div>
          </div>

          <div class="entry-note">عند تسجيل كورس ثانٍ في نفس اليوم، تُضاف جلسته تلقائيًا بجانب الكورس الأول وتُحفظ عادات اليوم دون مسح.</div>
          <button class="btn-action" type="submit">حفظ وتسجيل في الأسبوع</button>
        </form>
      </div>
    </section>
    """
