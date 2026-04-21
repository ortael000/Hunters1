import json
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import urlparse

from .db import create_session, get_session, init_db, update_session
from .combat_engine import combat_status, create_combat_state, process_player_turn


def json_response(handler: BaseHTTPRequestHandler, status: int, payload):
    body = json.dumps(payload).encode("utf-8")
    handler.send_response(status)
    handler.send_header("Content-Type", "application/json")
    handler.send_header("Content-Length", str(len(body)))
    handler.end_headers()
    handler.wfile.write(body)


class CombatHandler(BaseHTTPRequestHandler):
    def do_POST(self):
        parsed = urlparse(self.path)
        parts = [p for p in parsed.path.split("/") if p]

        length = int(self.headers.get("Content-Length", 0))
        raw = self.rfile.read(length) if length > 0 else b"{}"
        data = json.loads(raw.decode("utf-8"))

        if parts == ["combat", "start"]:
            state = create_combat_state(data)
            session_id = create_session(state, "active")
            return json_response(self, 201, {"id": session_id, "status": "active", "state": state})

        if len(parts) == 3 and parts[0] == "combat" and parts[2] == "action":
            session_id = int(parts[1])
            session = get_session(session_id)
            if not session:
                return json_response(self, 404, {"error": "Combat session not found"})

            state = session["state"]
            logs = process_player_turn(state, data)
            status = combat_status(state)
            update_session(session_id, state, status)
            return json_response(
                self,
                200,
                {
                    "id": session_id,
                    "status": status,
                    "round": state["round"],
                    "new_log_entries": logs,
                    "state": state,
                },
            )

        return json_response(self, 404, {"error": "Not found"})

    def do_GET(self):
        parsed = urlparse(self.path)
        parts = [p for p in parsed.path.split("/") if p]

        if len(parts) == 2 and parts[0] == "combat":
            session_id = int(parts[1])
            session = get_session(session_id)
            if not session:
                return json_response(self, 404, {"error": "Combat session not found"})
            return json_response(
                self,
                200,
                {
                    "id": session["id"],
                    "status": session["status"],
                    "state": session["state"],
                    "created_at": session["created_at"],
                    "updated_at": session["updated_at"],
                },
            )

        return json_response(self, 404, {"error": "Not found"})


def run(port: int = 8080):
    init_db()
    httpd = HTTPServer(("0.0.0.0", port), CombatHandler)
    print(f"Combat server listening on :{port}")
    httpd.serve_forever()


if __name__ == "__main__":
    run()
