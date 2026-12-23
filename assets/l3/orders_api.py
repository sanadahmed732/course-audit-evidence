# A small practice orders system. All data is made up (seed 2027).
# It answers on this computer only. Screen output is ASCII only.
import json
import random
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

HOST = "127.0.0.1"
PORT = 8000
PRODUCTS = ["Rice 5 kg", "Tea 250 g", "Sugar 1 kg", "Oil 1 L", "Pasta 400 g"]


def make_orders():
    """Build the same 12 orders every time the program starts."""
    numbers = random.Random(2027)
    orders = {}
    for order_id in range(1001, 1013):
        orders[order_id] = {
            "order_id": order_id,
            "product": PRODUCTS[int(numbers.random() * len(PRODUCTS))],
            "quantity": 1 + int(numbers.random() * 20),
            "paid": numbers.random() < 0.7,
        }
    return orders


ORDERS = make_orders()


class OrdersAPI(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"


    def version_string(self):
        return "OrdersAPI/1.0"

    def log_message(self, *args):
        """Keep the window clean: answer() prints one short line instead."""

    def answer(self, status, data):
        body = (json.dumps(data) + "\n").encode("ascii")
        print(f"{self.command} {self.path} -> {status}", flush=True)
        try:
            self.send_response(status)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
        except ConnectionError:
            print("The client left before the answer", flush=True)

    def do_GET(self):
        if self.path == "/orders":
            self.answer(200, list(ORDERS.values()))
        elif self.path == "/report":
            self.answer(500, {"error": "report failed"})
        elif self.path == "/slow":
            time.sleep(20)
            self.answer(200, {"message": "sorry for the wait"})
        else:
            order_id = self.path.removeprefix("/orders/")
            if order_id.isdigit() and int(order_id) in ORDERS:
                self.answer(200, ORDERS[int(order_id)])
            else:
                self.answer(404, {"error": "not found"})


    def do_POST(self):
        size = int(self.headers.get("Content-Length", 0))
        text = self.rfile.read(size)
        if self.path != "/orders":
            self.answer(404, {"error": "not found"})
            return
        try:
            sent = json.loads(text)
            order = {
                "order_id": max(ORDERS) + 1,
                "product": str(sent["product"]),
                "quantity": int(sent["quantity"]),
                "paid": False,
            }
        except (ValueError, KeyError, TypeError):
            self.answer(400, {"error": "send product and quantity as JSON"})
            return
        ORDERS[order["order_id"]] = order
        self.answer(201, order)


server = ThreadingHTTPServer((HOST, PORT), OrdersAPI)
print(f"Orders API ready : http://localhost:{PORT}", flush=True)
print("Practice data    : made up, seed 2027", flush=True)
print("To stop          : Ctrl+C", flush=True)
try:
    server.serve_forever()
except KeyboardInterrupt:
    print("Stopped", flush=True)
