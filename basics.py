"""第 0 课。只使用 Python 标准库。"""
import json
from pathlib import Path


def multiply(a: int, b: int) -> int:
    return a * b


if __name__ == "__main__":
    request = '{"name":"multiply","arguments":{"a":8,"b":24}}'
    message = json.loads(request)
    args = message["arguments"]
    print("脚本所在目录", Path(__file__).resolve().parent)
    print("请求中的参数", args)
    result = multiply(args["a"], args["b"])
    print(json.dumps({"result": result}))
