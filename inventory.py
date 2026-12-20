"""第 24、25 课的两个独立数据源。全部是虚构练习数据。"""
import json
import sqlite3
from contextlib import closing
from http.client import HTTPConnection
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from mcp.server.mcpserver.exceptions import ToolError

API_HOST = "127.0.0.1"
API_PORT = 18768


class ProductAPI(BaseHTTPRequestHandler):
    timeout = 10

    def do_GET(self):
        if self.path != "/products/MILK":
            self.send_error(404)
            return
        body = json.dumps({"sku": "MILK", "price_cents": 350}).encode()
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)


def price_cents() -> int:
    """请求本机商品 API，返回一瓶牛奶的价格，单位为分。"""
    with closing(HTTPConnection(API_HOST, API_PORT, timeout=3)) as conn:
        conn.request("GET", "/products/MILK")
        response = conn.getresponse()
        if response.status != 200:
            raise ValueError(f"商品 API 返回 HTTP {response.status}")
        data = json.loads(response.read(4096))
        return data["price_cents"]


def stock(sku: str) -> int:
    """查询库存，牛奶代号为 MILK，茶代号为 TEA。查不到时报告错误。"""
    with closing(sqlite3.connect(":memory:")) as db:
        db.execute("CREATE TABLE stock(sku TEXT PRIMARY KEY, qty INTEGER)")
        db.executemany("INSERT INTO stock VALUES (?, ?)", [("MILK", 195), ("TEA", 48)])
        db.execute("PRAGMA query_only=ON")
        row = db.execute("SELECT qty FROM stock WHERE sku=?", (sku,)).fetchone()
    if row is None:
        raise ToolError("未知商品编号")
    return row[0]


def product_server(port=API_PORT):
    # 浏览器可能预先打开空闲连接，其他请求需要能同时处理。
    return ThreadingHTTPServer((API_HOST, port), ProductAPI)


if __name__ == "__main__":
    with product_server() as api:
        print(f"商品模拟接口 http://{API_HOST}:{API_PORT}/products/MILK")
        api.serve_forever()
