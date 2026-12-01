from http.server import HTTPServer, BaseHTTPRequestHandler
from urllib.parse import parse_qs, urlparse

from core.env_loader import load_env_file
load_env_file()
from core.storage import load_or_plan, load_execution_logs, record_week_progress, add_daily_activity
from core.or_model import build_or_dashboard_state
from ui.renderer import render_dashboard


class OREngineHandler(BaseHTTPRequestHandler):
    def _send_html(self, html_str: str, status_code: int = 200) -> None:
        raw = html_str.encode("utf-8")
        self.send_response(status_code)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(raw))); self.send_header("Cache-Control", "no-store, no-cache, must-revalidate")
        self.end_headers()
        self.wfile.write(raw)

    def do_GET(self) -> None:
        parsed = urlparse(self.path)
        if parsed.path in ("/", "/index.html"):
            qs = parse_qs(parsed.query)
            wk_param = qs.get("week", [None])[0]
            selected_wk = int(wk_param) if wk_param and wk_param.isdigit() else None
            state = build_or_dashboard_state(load_or_plan(), load_execution_logs(), selected_week=selected_wk)
            self._send_html(render_dashboard(state, active_tab="dashboard"))
        else:
            self.send_response(404)
            self.end_headers()

    def do_POST(self) -> None:
        length = int(self.headers.get("Content-Length", 0))
        form = parse_qs(self.rfile.read(length).decode("utf-8"))
        if self.path == "/submit-week":
            w_num = int(form.get("week", ["1"])[0])
            cid = form.get("course_id", ["c1"])[0]
            hrs = float(form.get("clock_hours", ["0"])[0])
            notes = form.get("notes", [""])[0]
            record_week_progress(w_num, cid, hrs, notes)
            state = build_or_dashboard_state(load_or_plan(), load_execution_logs(), selected_week=w_num)
            self._send_html(render_dashboard(state, active_tab="dashboard", message=f"تم تسجيل {hrs} ساعة لـ {cid.upper()} في W{w_num}."))
        elif self.path == "/submit-day":
            entry = {
                "date": form.get("date", [""])[0],
                "course": form.get("course", [""])[0],
                "topic": form.get("topic", [""])[0],
                "hours": form.get("hours", ["0"])[0],
                "solved": form.get("solved", ["0"])[0],
                "prayers_status": form.get("prayers_status", ["في وقتها"])[0],
                "baqarah_status": form.get("baqarah_status", ["جزء منها"])[0],
                "sleep_before_10": form.get("sleep_before_10", ["نعم"])[0],
            }
            add_daily_activity(entry)
            state = build_or_dashboard_state(load_or_plan(), load_execution_logs())
            self._send_html(render_dashboard(state, active_tab="dashboard", message=f"تم تسجيل يوم {entry['date']}."))
        else:
            self.send_response(404)
            self.end_headers()

    def log_message(self, format, *args) -> None:
        return


if __name__ == "__main__":
    HTTPServer(("0.0.0.0", 8080), OREngineHandler).serve_forever()
