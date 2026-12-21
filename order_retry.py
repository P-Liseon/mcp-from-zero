"""第 30 课选做。两次 MCP 调用，比较重试同一单与新下单。"""
import argparse
import asyncio
from contextlib import closing
import sqlite3

from mcp import Client
from mcp.server.mcpserver import MCPServer
from mcp.server.mcpserver.exceptions import ToolError

from agent import replay, run


def practice_db():
    db = sqlite3.connect(":memory:")
    db.executescript("""
        CREATE TABLE stock (sku TEXT PRIMARY KEY, bottles INTEGER NOT NULL);
        INSERT INTO stock VALUES ('MILK', 195);
        CREATE TABLE shipments (
            order_id TEXT PRIMARY KEY, sku TEXT NOT NULL,
            quantity INTEGER NOT NULL, remaining INTEGER NOT NULL
        );
    """)
    return db


def build_server(db):
    server = MCPServer("OrderPractice")

    @server.tool()
    async def ship_order(order_id: str, sku: str, quantity: int) -> int:
        """每单只发货一次。数量按瓶计，返回该单首次发出后的库存快照。"""
        if not order_id.strip() or quantity <= 0:
            raise ToolError("订单号不能为空，发货数量必须为正数")
        # 这个小实验在同一个事件循环中操作内存数据库，事务中不暂停。
        with db:
            db.execute("BEGIN IMMEDIATE")
            old = db.execute(
                "SELECT sku, quantity, remaining FROM shipments WHERE order_id = ?",
                (order_id,),
            ).fetchone()
            if old:
                if old[:2] != (sku, quantity):
                    raise ToolError("同一订单的商品或数量发生变化")
                print(f"服务端  {order_id} 已发货，返回原记录，本次扣减 0 瓶")
                return old[2]

            changed = db.execute(
                "UPDATE stock SET bottles = bottles - ? WHERE sku = ? AND bottles >= ?",
                (quantity, sku, quantity),
            )
            if changed.rowcount != 1:
                raise ToolError("商品不存在或库存不足")
            remaining = db.execute("SELECT bottles FROM stock WHERE sku = ?", (sku,)).fetchone()[0]
            db.execute("INSERT INTO shipments VALUES (?, ?, ?, ?)", (order_id, sku, quantity, remaining))
        print(f"服务端  {order_id} 首次发货，本次扣减 {quantity} 瓶")
        return remaining

    return server


async def main(new_order):
    print("教学回放 · 每次启动时有 195 瓶牛奶，进程退出后清空练习数据。")
    steps = [
        ("ship_order", {"order_id": order, "sku": "MILK", "quantity": 60})
        for order in ("ORD001", "ORD002" if new_order else "ORD001")
    ]
    with closing(practice_db()) as db:
        async with Client(build_server(db)) as client:
            await run(client, "比较两次发货请求", {"ship_order"},
                      replay(steps, lambda results: f"两次返回的库存快照为 {results}。"))
        orders = db.execute("SELECT COUNT(*) FROM shipments").fetchone()[0]
        bottles = db.execute("SELECT bottles FROM stock WHERE sku = 'MILK'").fetchone()[0]
        print(f"核对数据库  发货 {orders} 单，当前库存 {bottles} 瓶。")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--new-order", action="store_true", help="把第二次请求的订单号改为 ORD002")
    asyncio.run(main(parser.parse_args().new_order))
