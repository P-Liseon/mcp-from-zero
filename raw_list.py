"""第 20 课。用标准库发送一次 HTTP 请求，显示 JSON-RPC 信封。"""
from http.client import HTTPConnection
from contextlib import closing
import json

from server import HOST, PORT

VERSION = "2026-07-28"  # 与本课程固定的 SDK 配套，仅用于该版本的逐请求协议
method = "tools/list"
request = {
    "jsonrpc": "2.0", "id": 21, "method": method,
    "params": {"_meta": {
        "io.modelcontextprotocol/protocolVersion": VERSION,
        "io.modelcontextprotocol/clientCapabilities": {},
        "io.modelcontextprotocol/clientInfo": {"name": "learn", "version": "1.0"},
    }},
}
headers = {
    "Content-Type": "application/json", "Accept": "application/json, text/event-stream",
    "MCP-Protocol-Version": VERSION, "Mcp-Method": method,
}

if __name__ == "__main__":
    print("POST /mcp", json.dumps(request, indent=2))
    with closing(HTTPConnection(HOST, PORT, timeout=10)) as conn:
        conn.request("POST", "/mcp", json.dumps(request), headers)
        response = conn.getresponse()
        body = response.read()
        print("HTTP", response.status, response.reason)
        print("原文", body.decode())
        result = json.loads(body)
        print("解码后", json.dumps(result, indent=2, ensure_ascii=False))
        if response.status != 200 or result.get("id") != request["id"] or "error" in result:
            raise SystemExit("请检查 HTTP 状态、请求编号和 error 字段。")
