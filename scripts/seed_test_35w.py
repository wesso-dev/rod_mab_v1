from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from core import storage
from core.or_model import build_or_dashboard_state

DAY_PAIRS = [
    ("السبت", "الثلاثاء"),
    ("السبت", "الأربعاء"),
    ("الأحد", "الخميس"),
    ("الإثنين", "الخميس"),
]
PRAYER_OPTS = ["في وقتها", "في وقتها", "تأخير بسيط", "متأخرة"]
BAQARAH_OPTS = ["مكتملة", "مكتملة", "جزء منها", "لم تتم"]
SLEEP_OPTS = ["نعم", "نعم", "لا", "نعم"]


def main() -> None:
    storage.reset_execution_logs()
    plan = storage.load_or_plan()

    for row in plan["weekly_plan"]:
        w = int(row["week"])
        planned_courses = [
            (cid, float(hrs))
            for cid, hrs in row.get("courses_clock_hours", {}).items()
            if float(hrs) > 0
        ]
        if float(row.get("extra_practice_clock_hours", 0.0)) > 0:
            planned_courses.append(("practice", float(row["extra_practice_clock_hours"])))
        planned_courses.sort(key=lambda x: x[1], reverse=True)
        if not planned_courses:
            planned_courses = [("practice", 12.0)]

        d1, d2 = DAY_PAIRS[(w - 1) % len(DAY_PAIRS)]
        main_cid = planned_courses[0][0]
        sec_cid = planned_courses[1][0] if len(planned_courses) > 1 else None

        # اليوم الأول: الكورس الأساسي + جلسة الكورس الثاني (إن وجد) لاختبار 70/30
        h1_main = round(5.5 + (w % 4) * 1.0, 2)
        storage.upsert_day_entry(
            week=w,
            day_name=d1,
            course_id=main_cid,
            hours=h1_main,
            solved=3 + (w % 5),
            topic=f"W{w} — جلسة أساسية ({main_cid.upper()})",
            prayers_status=PRAYER_OPTS[w % len(PRAYER_OPTS)],
            baqarah_status=BAQARAH_OPTS[w % len(BAQARAH_OPTS)],
            sleep_before_10=SLEEP_OPTS[w % len(SLEEP_OPTS)],
        )
        if sec_cid:
            storage.upsert_day_entry(
                week=w,
                day_name=d1,
                course_id=sec_cid,
                hours=2.5,
                solved=2,
                topic=f"W{w} — جلسة مسار ثانوي ({sec_cid.upper()})",
            )

        # اليوم الثاني في الأسبوع
        h2 = round(4.0 + ((w + 1) % 5) * 1.25, 2)
        d2_cid = sec_cid if (sec_cid and w % 2 == 0) else main_cid
        storage.upsert_day_entry(
            week=w,
            day_name=d2,
            course_id=d2_cid,
            hours=h2,
            solved=2 + (w % 4),
            topic=f"W{w} — تطبيق ومراجعة ({d2_cid.upper()})",
            prayers_status=PRAYER_OPTS[(w + 1) % len(PRAYER_OPTS)],
            baqarah_status=BAQARAH_OPTS[(w + 2) % len(BAQARAH_OPTS)],
            sleep_before_10=SLEEP_OPTS[(w + 1) % len(SLEEP_OPTS)],
        )

    logs = storage.load_execution_logs()
    state = build_or_dashboard_state(plan, logs, selected_week=1)
    print(
        f"SEED_35W_OK | sessions={len(logs['study_sessions'])} | "
        f"habits_days={len(logs['daily_habits'])} | "
        f"total_hours={state['summary']['actual_total_clock']}h"
    )


if __name__ == "__main__":
    main()
