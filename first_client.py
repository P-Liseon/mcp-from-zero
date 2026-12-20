"""打开另一个 Python 进程，亲自走完发现、调用、读取、获取提示词。"""
import asyncio
import sys
from pathlib import Path

from mcp import Client, StdioServerParameters


async def main():
    service = StdioServerParameters(
        command=sys.executable,
        args=["-X", "utf8", str(Path(__file__).with_name("quickstart.py"))],
    )
    async with Client(service, read_timeout_seconds=15) as client:
        names = [t.name for t in (await client.list_tools()).tools]
        print("tools/list    ", names)

        result = await client.call_tool("add", {"a": 7, "b": 5})
        print("tools/call    ", result.structured_content)

        res = await client.read_resource("greeting://小林")
        print("resources/read", res.contents[0].text)

        prompt = await client.get_prompt("greet_user", {"name": "小林", "style": "friendly"})
        print("prompts/get   ", prompt.messages[0].content.text)
        # 第 7 课在此增加一次调用，保持当前缩进。


if __name__ == "__main__":
    asyncio.run(main())
