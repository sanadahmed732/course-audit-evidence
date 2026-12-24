"""A small orders API for the course. Made up data, seed 2027. Practice only."""
import json
from http.server import BaseHTTPRequestHandler, HTTPServer

SEED = 2027
PRODUCTS = ["Rice 5 kg", "Sugar 1 kg", "Tea 250 g", "Oil 1 L", "Salt 500 g", "Flour 1 kg"]
ORDERS = {}
for i in range(12):
    oid = 1001 + i
    ORDERS[oid] = {
        "order_id": oid,
        "product": PRODUCTS[i % len(PRODUCTS)],
        "quantity": (i % 5) + 1,
        "paid": i % 3 != 1,
    }
# Two orders the lecture points at by name.
ORDERS[1003] = {"order_id": 1003, "product": "Rice 5 kg", "quantity": 4, "paid": True}
ORDERS[1007] = {"order_id": 1007, "product": "Sugar 1 kg", "quantity": 5, "paid": False}

NEXT_ID = [1013]
BUSY_COUNT = [0]
SLOW_SECONDS = 30


class Handler(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"
    server_version = "OrdersAPI/1.0"

    def version_string(self):
        return "OrdersAPI/1.0"

    def log_message(self, fmt, *args):
        pass

    def send_json(self, code, payload, html=False):
        body = (payload + "\n").encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "text/html" if html else "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)
        print("%s %s -> %d" % (self.command, self.path, code), flush=True)

    def handle_one_request(self):
        try:
            super().handle_one_request()
        except (ConnectionResetError, BrokenPipeError):
            self.close_connection = True

    def do_GET(self):
        path = self.path.split("?")[0]
        if path == "/orders":
            return self.send_json(200, json.dumps(list(ORDERS.values())))
        if path.startswith("/orders/"):
            key = path.rsplit("/", 1)[-1]
            if not key.isdigit() or int(key) not in ORDERS:
                return self.send_json(404, json.dumps({"error": "not found"}))
            return self.send_json(200, json.dumps(ORDERS[int(key)]))
        if path == "/report":
            return self.send_json(500, json.dumps({"error": "report failed"}))
        if path == "/old":
            return self.send_json(200, "<html>Please sign in</html>", html=True)
        if path == "/busy":
            BUSY_COUNT[0] += 1
            if BUSY_COUNT[0] <= 2:
                return self.send_json(503, json.dumps({"error": "busy"}))
            return self.send_json(200, json.dumps({"message": "ready now"}))
        if path == "/slow":
            import time
            time.sleep(SLOW_SECONDS)
            return self.send_json(200, json.dumps({"message": "done at last"}))
        return self.send_json(404, json.dumps({"error": "not found"}))

    def do_POST(self):
        path = self.path.split("?")[0]
        if path != "/orders":
            return self.send_json(404, json.dumps({"error": "not found"}))
        length = int(self.headers.get("Content-Length") or 0)
        raw = self.rfile.read(length).decode("utf-8") if length else "{}"
        try:
            asked = json.loads(raw)
        except ValueError:
            return self.send_json(400, json.dumps({"error": "bad json"}))
        oid = NEXT_ID[0]
        NEXT_ID[0] += 1
        order = {"order_id": oid, "product": asked.get("product", ""),
                 "quantity": asked.get("quantity", 0), "paid": False}
        ORDERS[oid] = order
        return self.send_json(201, json.dumps(order))


def main():
    port = 8000
    print("Orders API ready : http://localhost:%d" % port, flush=True)
    print("Practice data    : made up, seed %d" % SEED, flush=True)
    print("To stop          : Ctrl+C", flush=True)
    HTTPServer(("127.0.0.1", port), Handler).serve_forever()


if __name__ == "__main__":
    main()
