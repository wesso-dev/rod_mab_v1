from __future__ import annotations

import json
import os
from http.server import BaseHTTPRequestHandler, HTTPServer
from typing import Any
from urllib.parse import parse_qs, urlencode, urlparse

try:
    from core.env_loader import load_env
    load_env()
except Exception:
    pass

from core.or_model import build_or_dashboard_state
from core.storage import (
    delete_study_session,
    load_execution_logs,
    load_or_plan,
    ping_database,
    upsert_day_entry,
)
from ui.renderer import render_dashboard

MAX_POST_BYTES = 65536


class ReusableHTTPServer(HTTPServer):
    allow_reuse_address = True


class OREngineHandler(BaseHTTPRequestHandler):
    def _send_html(self, html_str: str, status: int = 200) -> None:
        raw = html_str.encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(raw)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(raw)

    def _send_json(self, payload: dict[str, Any], status: int = 200) -> None:
        raw = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(raw)))
        self.end_headers()
        self.wfile.write(raw)

    def _redirect(self, params: dict[str, Any]) -> None:
        clean = {k: v for k, v in params.items() if v is not None and str(v) != ""}
        location = "/?" + urlencode(clean) if clean else "/"
        self.send_response(303)
        self.send_header("Location", location)
        self.send_header("Content-Length", "0")
        self.end_headers()

    def _read_post_form(self) -> dict[str, list[str]]:
        try:
            length = int(self.headers.get("Content-Length", "0"))
        except ValueError:
            length = 0
        if length < 0 or length > MAX_POST_BYTES:
            raise ValueError("حجم الطلب غير مسموح.")
        body = self.rfile.read(length).decode("utf-8", errors="replace")
        return parse_qs(body, keep_blank_values=True)

    @staticmethod
    def _parse_week_param(raw_val: str | None) -> int | None:
        if not raw_val:
            return None
        try:
            return max(1, min(35, int(raw_val)))
        except (TypeError, ValueError):
            return None

    def do_GET(self) -> None:
        parsed = urlparse(self.path)

        if parsed.path == "/favicon.ico":
            self.send_response(204)
            self.end_headers()
            return

        if parsed.path == "/health":
            self._send_json({"status": "ok", "storage_ok": ping_database()})
            return

        if parsed.path != "/":
            self.send_response(404)
            self.end_headers()
            return

        qs = parse_qs(parsed.query)
        selected_week = self._parse_week_param(qs.get("week", [None])[0])
        raw_tab = qs.get("tab", ["dashboard"])[0]
        active_tab = "entry" if raw_tab == "entry" else "dashboard"
        msg = qs.get("msg", [""])[0]

        state = build_or_dashboard_state(
            load_or_plan(),
            load_execution_logs(),
            selected_week=selected_week,
        )
        self._send_html(render_dashboard(state, active_tab=active_tab, message=msg))

    def do_POST(self) -> None:
        parsed = urlparse(self.path)
        if parsed.path not in ("/submit-entry", "/delete-session"):
            self.send_response(404)
            self.end_headers()
            return

        try:
            form = self._read_post_form()
        except ValueError as exc:
            self._redirect({"tab": "entry", "msg": f"تعذر قراءة الطلب: {exc}"})
            return

        raw_week = form.get("week", ["1"])[0]
        fallback_week = self._parse_week_param(raw_week) or 1

        if parsed.path == "/submit-entry":
            try:
                w_num = int(raw_week)
                d_name = form.get("day_name", [""])[0].strip()
                cid = form.get("course_id", [""])[0].strip().lower()
                hrs = float(form.get("hours", ["0"])[0] or 0)
                solved = int(form.get("solved", ["0"])[0] or 0)
                topic = form.get("topic", [""])[0].strip()
                prayers = form.get("prayers_status", [""])[0].strip()
                baqarah = form.get("baqarah_status", [""])[0].strip()
                sleep10 = form.get("sleep_before_10", [""])[0].strip()

                upsert_day_entry(
                    week=w_num,
                    day_name=d_name,
                    course_id=cid,
                    hours=hrs,
                    solved=solved,
                    topic=topic,
                    prayers_status=prayers,
                    baqarah_status=baqarah,
                    sleep_before_10=sleep10,
                )
                msg = f"تم حفظ {cid.upper()} ({hrs}h) — {d_name} في W{w_num}."
                self._redirect({"week": w_num, "msg": msg})
            except ValueError as exc:
                self._redirect({"week": fallback_week, "tab": "entry", "msg": f"خطأ في الإدخال: {exc}"})
            return

        if parsed.path == "/delete-session":
            try:
                w_num = int(raw_week)
                d_name = form.get("day_name", [""])[0].strip()
                cid = form.get("course_id", [""])[0].strip().lower()
                deleted = delete_study_session(w_num, d_name, cid)
                msg = (
                    f"تم حذف جلسة {cid.upper()} من {d_name} في W{w_num}."
                    if deleted
                    else "الجلسة المطلوبة غير موجودة."
                )
                self._redirect({"week": w_num, "msg": msg})
            except ValueError as exc:
                self._redirect({"week": fallback_week, "msg": f"تعذر الحذف: {exc}"})
            return

    def log_message(self, format: str, *args: Any) -> None:
        return


def run_server(host: str = "0.0.0.0", port: int | None = None) -> None:
    bind_port = port if port is not None else int(os.environ.get("PORT", "8080"))
    server = ReusableHTTPServer((host, bind_port), OREngineHandler)
    print(f"OR Engine Dashboard running at http://127.0.0.1:{bind_port}")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()


if __name__ == "__main__":
    run_server()
