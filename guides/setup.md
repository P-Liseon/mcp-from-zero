[课程目录](../README.md)

# 第 0 课　从终端运行一个小程序

目标是看懂两个整数如何从一段文字变成函数参数，又如何变回一段文字。全程只需要编辑器、终端和 Python。

## 拿到课程

有仓库读取权限时，可以在 GitHub 的 Code 菜单下载 ZIP，解压后进入包含 README.md 的目录。也可以在已登录 GitHub 的终端执行以下命令。

```shell
git clone https://github.com/P-Liseon/mcp-from-zero.git
cd mcp-from-zero
```

终端是输入命令的窗口。Windows 可以在课程目录的地址栏输入 powershell 并按回车。macOS 或 Linux 打开终端，输入 `cd `，拖入文件夹路径，再按回车。输入 `pwd` 查看当前目录，输入 `ls` 确认能看到 basics.py。

## 准备 Python

从 [Python 官网](https://www.python.org/downloads/) 或操作系统包管理器获取 Python。课程在 3.11 上验证。已有合适的 Python 3 时也可把下列启动命令替换为自己的解释器，例如 `python` 或 `python3`。版本过旧时先升级。虚拟环境把这个项目使用的依赖放在自己的 .venv 目录。

**Windows PowerShell**

```powershell
py -3.11 --version
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
```

若环境禁止执行激活脚本，不必修改系统策略。直接用 `.\.venv\Scripts\python.exe` 替换课程命令开头的 `python`。使用 cmd 时激活命令为 `.venv\Scripts\activate.bat`。

**macOS 或 Linux**

```bash
python3.11 --version
python3.11 -m venv .venv
source .venv/bin/activate
```

在一个新终端里，需要再次激活或使用虚拟环境里的完整解释器路径。创建环境只需一次。

## 三分钟读懂第一段程序

在编辑器中打开 [basics.py](../basics.py)。先运行，再改数字。

```shell
python basics.py
```

1. `def multiply(a: int, b: int) -> int` 定义函数。小括号是输入，箭头标记预期返回类型，缩进的 return 才执行运算。类型标注本身不会让普通 Python 自动校验参数。
2. `{"a":8,"b":24}` 是 JSON 对象。解析后得到 Python 字典，通过键 a 和 b 取出值。数组用方括号表示，字符串用双引号。
3. `json.loads` 把文字读成数据，`json.dumps` 把数据编码为文字。屏幕上应有 `{"result": 192}`。
4. 把请求里的 8 改为 9。先写下预测，再保存、重跑。看到 216 就说明程序读到了改动。

## 加入 MCP

```shell
python -m pip install -r requirements.txt
python -m pip check
python first_client.py
```

前面两行安装和检查依赖。最后一行运行一个客户端，自动启动课程服务。初见 `async with` 时只需理解缩进范围内连接处于打开状态，离开时清理连接。`await` 表示在此处等一次异步操作完成。

[下一步 · 第 1 课](../lessons/01.md)
