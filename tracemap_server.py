from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
import json
from datetime import datetime

class TraceMapHandler(SimpleHTTPRequestHandler):

    def add_cors_headers(self):
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")

    def do_OPTIONS(self):
        self.send_response(204)
        self.add_cors_headers()
        self.end_headers()

    def do_POST(self):
        if self.path != "/location":
            self.send_error(404)
            return

        length = int(self.headers["Content-Length"])
        data = json.loads(self.rfile.read(length))

        data["received_at"] = datetime.now().isoformat()

        with open("locations.jsonl", "a") as file:
            file.write(json.dumps(data) + "\n")

        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.add_cors_headers()
        self.end_headers()
        self.wfile.write(b'{"status":"received"}')

server = ThreadingHTTPServer(("0.0.0.0", 8000), TraceMapHandler)

print("TraceMap GPS receiver ready on port 8000")

server.serve_forever()
