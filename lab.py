"""从第 5 课开始的实验入口。python lab.py 14 --trace"""
import argparse
import asyncio
import json
import os
from pathlib import Path
import sys

from mcp import Client, StdioServerParameters
from agent import MATH, READ, RULES, local_chat, replay, run
from server import URL
from semantic import DEFAULT_MODEL

QUESTION = "把 195 瓶牛奶平均分给 8 组，每组最多几瓶，还剩几瓶？"
PROJECT = "查出 MILK 库存和整箱发货规则。如果发出 8 箱，还剩几瓶？注明依据。"
OUT_OF_SCOPE = "请计算 192 除以 8"
POLICY = "只能使用提供的工具直接计算。没有合适工具就说明限制，不要自行计算。"


def plan(n):
    """练习数据可重放。步骤是写好的，MCP 返回值由本机运行产生。"""
    sub = ("subtract", {"a": 100, "b": 68})
    verify = ("multiply", {"a": 8, "b": 24})
    if n in (8, 9, 21):
        return "手里有 100 元，花 68 元之后还剩多少？", [sub], lambda r: f"还剩 {r[0]} 元。"
    if n == 10:
        return OUT_OF_SCOPE, [], lambda r: "按本次约定，缺少直接除法工具。"
    if n == 11:
        return OUT_OF_SCOPE, [verify], lambda r: f"用 8 乘 24 验算，积为 {r[0]}。"
    if n == 28:
        return "下午买的商品几天内能退货？", [("search_docs", {"query": "退货"})], cite
    if n == 30:
        return PROJECT, [
            ("stock", {"sku": "MILK"}),
            ("search_docs", {"query": "整箱发货"}),
            # 回放已选好 12，验证数据仍符合练习题的前提。
            lambda r: ("multiply", {"a": 8, "b": bottles(r[1])}),
            lambda r: ("subtract", {"a": r[0], "b": r[2]}),
        ], lambda r: (
            f"stock 查到 MILK 库存 {r[0]} 瓶。《{r[1][0]['source']}》规定每箱 {bottles(r[1])} 瓶。"
            f"若发出 8 箱，共 {r[2]} 瓶，剩 {r[3]} 瓶。"
        )
    return QUESTION, [
        verify, lambda r: ("subtract", {"a": 195, "b": r[0]}),
    ], lambda r: f"每组 24 瓶，共分出 {r[0]} 瓶，余 {r[1]} 瓶。"


def cite(results):
    if not results[0]:
        return "没有检索到依据。"
    doc = results[0][0]
    return f"《{doc['source']}》记载：{doc['quote']}"


def bottles(docs):
    if not docs or "每箱 12 瓶" not in docs[0]["quote"]:
        raise ValueError("发货规则与样例不符，请核对原文")
    return 12


async def exercise(client, args):
    n = args.lesson
    names = [t.name for t in (await client.list_tools()).tools]
    print("tools/list", names)
    if n in (5, 6, 18):
        for t in (await client.list_tools()).tools:
            print(t.name, t.description, t.input_schema)
        return
    direct = {
        7: ("subtract", {"a": 36, "b": 25}),
        19: ("multiply", {"a": 25, "b": 36}),
        20: ("multiply", {"a": 25, "b": 36}),
        22: ("list_files", {}),
        23: ("read_text", {"name": args.name}),
        24: ("price_cents", {}),
        25: ("stock", {"sku": args.sku}),
        26: ("search_docs", {"query": args.query}),
        27: ("search_docs", {"query": args.query}),
    }
    if n in direct:
        name, params = direct[n]
        print("tools/call", name, params)
        res = await client.call_tool(name, params)
        if res.is_error:
            raise ValueError(res.content[0].text if res.content else "没有收到结果")
        print(json.dumps(res.structured_content, indent=2, ensure_ascii=False))
        return
    if n == 17:
        print("新建两份独立的对话记录。")
        old = [{"role": "user", "content": "这次实验的代号是紫色雨伞。"}]
        new = [{"role": "user", "content": "实验的代号是什么？"}]
        print("A", old, "B", new)
        print("B 加入检索结果后", old + new)
        return
    question, steps, final = plan(n)
    if args.ask and not args.live:
        raise ValueError("自定义问题需要 --live，回放只适用于课内样例。")
    if n == 29 and not args.live:
        steps = [("delete_file", {"name": "库存记录.txt"})]
    limit = args.limit if args.limit is not None else (1 if n in (12, 13) else 6)
    responder = local_chat if args.live else replay(steps, final)
    allowed = MATH | READ if n >= 28 else MATH
    print("真实模型" if args.live else "教学回放（预写决策，实际执行 MCP 调用）", args.ask or question)
    try:
        await run(client, args.ask or question, allowed, responder, limit=limit,
                  trace=args.trace or n in (13, 15, 16), rules=POLICY if n == 10 else RULES)
    except ValueError as e:
        expected = (n in (12, 13) and "次数上限" in str(e)) or (n == 29 and "未授权" in str(e))
        if not expected:
            raise
        print("观察到预期的拦截", e)


async def main(args):
    if args.lesson <= 4:
        from first_client import main as first
        await first()
        return
    if args.http:
        service = URL
    else:
        cmd = ["-X", "utf8", str(Path(__file__).with_name("server.py"))]
        if args.lesson >= 22:
            cmd.append("--extended")
        if args.semantic:
            print("向量检索 · 本机嵌入模型", args.semantic)
            cmd.extend(["--embedding-model", args.semantic])
        service = StdioServerParameters(command=sys.executable, args=cmd)
    print("客户端 PID", os.getpid(), "连接", URL if args.http else "stdio")
    async with Client(service, read_timeout_seconds=75 if args.semantic else 15) as client:
        await exercise(client, args)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("lesson", type=int, choices=range(1, 31))
    parser.add_argument("--live", action="store_true", help="使用本机工具调用模型")
    parser.add_argument("--http", action="store_true", help="改连已启动的 HTTP 服务")
    parser.add_argument("--trace", action="store_true", help="打印完整教学消息，限虚构数据")
    parser.add_argument("--ask")
    parser.add_argument("--limit", type=int)
    parser.add_argument("--name", default="库存记录.txt")
    parser.add_argument("--sku", default="MILK")
    parser.add_argument("--query", default="几天内能退货")
    parser.add_argument("--semantic", nargs="?", const=DEFAULT_MODEL, metavar="MODEL_ID",
                        help="第 27 课使用 127.0.0.1:1234 的嵌入模型为三份资料排序")
    options = parser.parse_args()
    if options.semantic and (options.http or options.lesson != 27):
        parser.error("--semantic 仅用于第 27 课的 stdio 实验")
    if options.live and options.lesson not in {8,9,10,11,12,13,14,15,16,21,28,30}:
        parser.error("本课是直接实验。使用 9、14、28 或 30 体验 --live。")
    try:
        asyncio.run(main(options))
    except (ExceptionGroup, ValueError, OSError) as error:
        while isinstance(error, ExceptionGroup):
            error = error.exceptions[0]
        sys.exit(f"实验停止（{type(error).__name__}）{error}")
