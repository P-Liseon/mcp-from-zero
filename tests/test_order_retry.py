"""用独立的内存库存检验重试、新订单和冲突。"""
import unittest

from mcp import Client
from order_retry import build_server, practice_db


class OrderRetryTests(unittest.IsolatedAsyncioTestCase):
    def setUp(self):
        self.db = practice_db()
        self.addCleanup(self.db.close)

    async def ship(self, order_id, quantity=60, sku="MILK"):
        return await self.client.call_tool(
            "ship_order", {"order_id": order_id, "sku": sku, "quantity": quantity}
        )

    def check_stock(self, bottles, count):
        self.assertEqual(self.db.execute("SELECT bottles FROM stock").fetchone()[0], bottles)
        self.assertEqual(self.db.execute("SELECT COUNT(*) FROM shipments").fetchone()[0], count)

    async def test_retry_returns_original_receipt(self):
        async with Client(build_server(self.db)) as self.client:
            first = await self.ship("ORD001")
            self.assertEqual(first.structured_content["result"], 135)
            self.assertEqual((await self.ship("ORD001")).structured_content, first.structured_content)
            self.check_stock(135, 1)
            self.assertEqual((await self.ship("ORD002")).structured_content["result"], 75)
            self.assertEqual((await self.ship("ORD001")).structured_content, first.structured_content)
            self.check_stock(75, 2)

    async def test_failed_shipments_do_not_change_stock(self):
        async with Client(build_server(self.db)) as self.client:
            await self.ship("ORD001")
            self.assertTrue((await self.ship("ORD001", 48)).is_error)
            self.assertTrue((await self.ship("ORD001", sku="TEA")).is_error)
            self.assertTrue((await self.ship("ORD002", 150)).is_error)
            self.assertTrue((await self.ship("ORD003", -1)).is_error)
            self.check_stock(135, 1)
