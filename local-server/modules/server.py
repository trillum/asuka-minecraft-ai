from modules.memory import event_log
from modules.settings import get_config
from http.server import BaseHTTPRequestHandler, HTTPServer
import json
import threading
from rich import print, print_json

process_ai_reaction_callback = None

def set_ai_event_callback(callback):
    global process_ai_reaction_callback
    process_ai_reaction_callback = callback

class Handler(BaseHTTPRequestHandler):
    def do_POST(self):
        if self.path != "/event":
            self.send_error(404)
            return

        content_length = int(self.headers.get("Content-Length", 0))
        body = self.rfile.read(content_length)

        try:
            data = json.loads(body)

        except json.JSONDecodeError:
            self.send_response(400)
            self.send_header("Content-Type", "application/json")
            self.end_headers()

            response = {
                "error": "No JSON data received"
            }

            self.wfile.write(json.dumps(response).encode())
            return

        print("[EVENT]: " + str(data))

        event_log.append(data)

        threading.Thread(
            target=process_ai_reaction_callback,
            args=(data,),
            daemon=True
        ).start()

        response = {
            "status": "received"
        }

        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.end_headers()

        self.wfile.write(json.dumps(response).encode())


def run_http_server():
    print(f"[orange1][HTTP] Starting AI HTTP server on port {get_config().port}...[/orange1]")

    server = HTTPServer(("127.0.0.1", get_config().port), Handler)

    server.serve_forever()