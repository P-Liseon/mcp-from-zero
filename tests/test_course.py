"""在仓库根目录执行 python -m unittest discover -s tests -v。"""
import json
import re
import subprocess
import sys
import unittest
from pathlib import Path
from threading import Thread
from socket import create_connection

from mcp import Client
from jsonschema.exceptions import ValidationError
from agent import run, MATH, READ, replay
from inventory import product_server
from lab import plan
import inventory
from server import build_server
from quickstart import mcp as first
from knowledge import read_text, search_docs

ROOT = Path(__file__).resolve().parents[1]


class CourseTests(unittest.IsolatedAsyncioTestCase):
    async def test_quickstart(self):
        async with Client(first) as c:
            self.assertIn("add", [t.name for t in (await c.list_tools()).tools])
            add = await c.call_tool("add", {"a": 7, "b": 5})
            self.assertEqual(add.structured_content["result"], 12)
            res = await c.read_resource("greeting://小林")
            self.assertEqual(res.contents[0].text, "你好，小林！")
            prompt = await c.get_prompt("greet_user", {"name": "小林", "style": "formal"})
            self.assertIn("正式", prompt.messages[0].content.text)

    def test_stdio(self):
        test = subprocess.run([sys.executable, "-X", "utf8", str(ROOT / "lab.py"), "7"],
                              capture_output=True, encoding="utf-8", timeout=40)
        self.assertEqual(test.returncode, 0, test.stderr)
        self.assertIn('"result": 11', test.stdout)
        self.assertIn('subtract(36, 25)', test.stderr)

    async def test_multiturn(self):
        async with Client(build_server(True)) as c:
            for n, marker in [(9, "32"), (14, "余 3 瓶"), (28, "7 天"), (30, "剩 99 瓶")]:
                q, steps, final = plan(n)
                answer = await run(c, q, MATH | READ, replay(steps, final))
                self.assertIn(marker, answer)
                if n == 30:
                    self.assertIn("stock 查到 MILK 库存 195 瓶", answer)
                    self.assertIn("《发货规则.txt》规定每箱 12 瓶", answer)

    async def test_id_and_context(self):
        turns = []

        def respond(messages, tools):
            turns.append(len(messages))
            if len(turns) == 1:
                calls = [{"id": str(i), "type": "function", "function": {
                    "name": "multiply", "arguments": json.dumps({"a": i, "b": 3})
                }} for i in (2, 4)]
                return {"tool_calls": calls}
            self.assertEqual([m["tool_call_id"] for m in messages[-2:]], ["2", "4"])
            self.assertEqual([json.loads(m["content"])["result"] for m in messages[-2:]], [6, 12])
            return {"content": "完成"}

        async with Client(build_server()) as c:
            await run(c, "两次乘法", MATH, respond)
        self.assertEqual(turns, [2, 5])

    async def test_guardrails(self):
        async with Client(build_server(True)) as c:
            q, steps, final = plan(14)
            with self.assertRaisesRegex(ValueError, "上限"):
                await run(c, q, MATH, replay(steps, final), limit=1)
            with self.assertRaisesRegex(ValueError, "未授权"):
                await run(c, q, MATH, replay([("stock", {"sku": "MILK"})], final))
            with self.assertRaises(ValidationError):
                await run(c, q, MATH, replay([("multiply", {"a": "x", "b": 2})], final))

    async def test_extended(self):
        async with Client(build_server(True)) as c:
            files = await c.call_tool("list_files", {})
            self.assertIn("归档", files.structured_content["result"])
            self.assertNotIn("旧记录.txt", files.structured_content["result"])
            invalid = await c.call_tool("stock", {"sku": "BAD"})
            self.assertTrue(invalid.is_error)
            self.assertIn("195 瓶", read_text("库存记录.txt"))
            with self.assertRaises(ValueError):
                read_text("../README.md")
            self.assertEqual(search_docs("火星天气"), [])

    def test_local_api(self):
        old = inventory.API_PORT
        with product_server(0) as api:
            inventory.API_PORT = api.server_port
            thread = Thread(target=api.serve_forever, daemon=True)
            thread.start()
            try:
                # 第一个连接只连不发，第二个仍应查到价格。
                with create_connection(api.server_address, timeout=2):
                    self.assertEqual(inventory.price_cents(), 350)
            finally:
                api.shutdown()
                thread.join()
                inventory.API_PORT = old

    def test_course_links(self):
        self.assertEqual(len(list((ROOT / "lessons").glob("*.md"))), 30)
        for f in [ROOT / "README.md", *ROOT.glob("lessons/*.md"), *ROOT.glob("guides/*.md")]:
            for target in re.findall(r'\]\(([^)]+)\)', f.read_text(encoding="utf-8")):
                if not target.startswith(("https://", "http://", "#")):
                    self.assertTrue((f.parent / target.split("#")[0]).exists(), target)
