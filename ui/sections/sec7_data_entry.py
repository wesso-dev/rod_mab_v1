def render_sec7_data_entry(active_week_num: int, is_visible: bool) -> str:
    display_style = "block" if is_visible else "none"
    return f"""
    <section id="sec-7-data-entry" style="display: {display_style};">
      <h2 class="section-title" style="margin:26px 0 12px;">تسجيل ساعات المكتب الفعلية للأسبوع</h2>
      <div class="card"><form method="POST" action="/submit-week"><div class="form-grid">
        <div><label for="week">الأسبوع (1-35)</label><input id="week" name="week" type="number" min="1" max="35" required value="{active_week_num}"/></div>
        <div><label for="course_id">الكورس</label><select id="course_id" name="course_id"><option value="c1">C1: CMU 15-122 + King + C Lib</option><option value="c2">C2: MIT 6.042J + Rosen</option><option value="c3">C3: Prep: CS50P + HTTP/JS/SQL</option><option value="c4">C4: MIT 6.1210 (6.006) + CLRS</option><option value="c5">C5: CMU 15-251 (FSM/RegLang)</option><option value="c6">C6: CLI Parser Tool + 10 Writeups</option><option value="practice">تطبيق إضافي (p_w)</option></select></div>
        <div><label for="clock_hours">ساعات المكتب</label><input id="clock_hours" name="clock_hours" type="number" step="0.25" min="0" required placeholder="30.45"/></div>
        <div class="span-2"><label for="notes">ملاحظة</label><input id="notes" name="notes" type="text"/></div>
      </div><button class="btn-action" type="submit">حفظ</button></form></div>

      <h2 class="section-title" style="margin:26px 0 12px;">تسجيل نشاط يومي والالتزامات اليومية</h2>
      <div class="card"><form method="POST" action="/submit-day"><div class="form-grid">
        <div><label for="day_date">التاريخ</label><input id="day_date" name="date" type="text" required placeholder="2026-12-01"/></div>
        <div><label for="day_course">الكورس</label><input id="day_course" name="course" type="text" required placeholder="C1: CMU 15-122 + King + C Lib"/></div>
        <div><label for="day_topic">الموضوع</label><input id="day_topic" name="topic" type="text" required placeholder="Pointers"/></div>
        <div><label for="day_hours">الساعات</label><input id="day_hours" name="hours" type="number" step="0.5" min="0" required placeholder="6.0"/></div>
        <div><label for="day_solved">المهام</label><input id="day_solved" name="solved" type="number" min="0" required placeholder="5"/></div>
        <div><label for="prayers_status">مدة إكمال الصلوات</label><select id="prayers_status" name="prayers_status"><option value="في وقتها">في وقتها</option><option value="تأخير بسيط">تأخير بسيط</option><option value="قضاء / متأخر">قضاء / متأخر</option></select></div>
        <div><label for="baqarah_status">سورة البقرة</label><select id="baqarah_status" name="baqarah_status"><option value="مكتملة">مكتملة</option><option value="جزء منها">جزء منها</option><option value="لم تتم">لم تتم</option></select></div>
        <div><label for="sleep_before_10">النوم قبل 10</label><select id="sleep_before_10" name="sleep_before_10"><option value="نعم">نعم</option><option value="لا">لا</option></select></div>
      </div><button class="btn-action" type="submit">إضافة يوم</button></form></div>
    </section>
    """
