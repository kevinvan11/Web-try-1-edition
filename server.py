#!/usr/bin/env python3
"""
本地 Web 服务器（后端入口）
启动方式：在终端运行 `python3 server.py`
启动后在浏览器访问终端中打印的本地地址（默认 127.0.0.1:8000）
"""

from http.server import HTTPServer, SimpleHTTPRequestHandler
import json
import os
import time
from datetime import datetime

HOST = "127.0.0.1"
PORT = 8000
BASE_DIR = os.path.dirname(os.path.abspath(__file__))


# ==============================================================================
# 【接入位置 1：Agent 需要调用的“其他东西”（外部工具 / API / 数据库 / 本地脚本）】
# 说明：在这里编写或接入你的 Agent 会调用的外部能力，然后注册到下方的 TOOLS 字典中。
# ==============================================================================

def tool_get_current_time(**kwargs):
    """示例工具 1：获取当前系统时间（可替换为查询数据库、读取本地文件等）"""
    return {
        "current_time": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    }


def tool_call_external_service(query="", **kwargs):
    """
    示例工具 2：调用其他外部服务 / 第三方 API
    你可以在这里用 requests / urllib 调用天气接口、搜索接口、公司内部接口等。
    """
    # TODO: 在这里替换为真实的外部接口调用代码，例如：
    # import urllib.request
    # endpoint = os.environ["EXTERNAL_API_URL"]
    # resp = urllib.request.urlopen(f"{endpoint}?q={query}")
    # return json.loads(resp.read().decode("utf-8"))
    return {
        "service": "external_demo_api",
        "query": query,
        "result": f"已收到关于「{query}」的外部服务模拟返回数据"
    }


# 工具注册表：Agent 根据需要从这里选择并调用对应工具
TOOLS = {
    "get_current_time": {
        "description": "获取当前日期和时间",
        "func": tool_get_current_time,
    },
    "call_external_service": {
        "description": "调用外部接口或查询第三方数据",
        "func": tool_call_external_service,
    },
    # TODO: 在这里继续添加 Agent 需要调用的其他工具...
}


# ==============================================================================
# 【接入位置 2：Agent 核心逻辑接入点】
# 说明：这里是前端发来消息后，后端调用 Agent 的总入口。
# 你可以把下面的模拟逻辑替换成真实的 Agent 框架或 API，例如：
#   - OpenAI / Gemini / Claude API（带 Function Calling / Tool Use）
#   - LangChain / LangGraph / CrewAI / AutoGen
#   - Dify / Coze / FastGPT 的接口
# ==============================================================================

def run_agent(user_message: str, history: list) -> dict:
    """
    接收用户消息和历史对话，运行 Agent 并返回结果。

    参数:
        user_message: 用户在网页中输入的内容
        history: 历史对话列表 [{"role": "user"|"assistant", "content": "..."}]

    返回格式（前端 app.js 会按这个格式渲染）:
        {
            "reply": "Agent 最终给用户的文本回复",
            "tool_calls": [
                {
                    "tool": "工具名称",
                    "input": {"参数名": "参数值"},
                    "output": {...工具返回结果...}
                }
            ]
        }
    """
    tool_calls_log = []

    # --------------------------------------------------------------------------
    # >>> 请将下方【模拟 Agent 逻辑】替换为你真实的 Agent 调用代码 <<<
    #
    # 伪代码示例：
    #   1. 将 user_message、history 和 TOOLS 描述发给大模型 / Agent 框架
    #   2. 如果模型决定调用某个工具（例如 tool_name, tool_args）：
    #        result = TOOLS[tool_name]["func"](**tool_args)
    #        tool_calls_log.append({"tool": tool_name, "input": tool_args, "output": result})
    #   3. 将工具结果回传给模型，生成最终 reply
    # --------------------------------------------------------------------------

    # 模拟思考耗时，让界面效果更真实（接入真实 Agent 后可删除）
    time.sleep(0.4)

    # 模拟规则 1：如果用户问时间，触发工具 get_current_time
    if any(k in user_message for k in ["时间", "几点", "日期", "time"]):
        tool_name = "get_current_time"
        tool_input = {}
        tool_output = TOOLS[tool_name]["func"](**tool_input)
        tool_calls_log.append({
            "tool": tool_name,
            "input": tool_input,
            "output": tool_output,
        })
        reply = (
            f"我调用了 `{tool_name}` 工具，当前时间是：{tool_output['current_time']}。\n\n"
            f"（提示：当前为演示模式，你可以在 `server.py` 的【接入位置 2】替换为你的真实 Agent。）"
        )

    # 模拟规则 2：如果用户提到查询/调用/搜索，触发外部服务工具
    elif any(k in user_message for k in ["查", "搜", "调用", "接口", "天气", "api"]):
        tool_name = "call_external_service"
        tool_input = {"query": user_message}
        tool_output = TOOLS[tool_name]["func"](**tool_input)
        tool_calls_log.append({
            "tool": tool_name,
            "input": tool_input,
            "output": tool_output,
        })
        reply = (
            f"我已通过 `{tool_name}` 调用了外部服务，返回结果：\n"
            f"{tool_output['result']}\n\n"
            f"（你可以在 `server.py` 的【接入位置 1】替换为真实外部接口或本地工具。）"
        )

    # 模拟规则 3：普通对话
    else:
        reply = (
            f"收到你的消息：「{user_message}」。\n\n"
            f"网页前后端已经打通！你可以试着问我“现在几点了”或“帮我查询一下数据”来观察工具调用效果，"
            f"或者打开 `server.py` 在注释标注的【接入位置 1】和【接入位置 2】中接入你自己的 Agent。"
        )

    return {
        "reply": reply,
        "tool_calls": tool_calls_log,
    }


# ==============================================================================
# HTTP 请求处理（负责提供前端网页文件 + 暴露 /api/chat 接口）
# ==============================================================================

class AgentWebHandler(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=BASE_DIR, **kwargs)

    def _send_json(self, status_code: int, payload: dict):
        body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(status_code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_POST(self):
        # 【接入位置 3：后端 HTTP 接口路由】
        # 前端 app.js 会向 POST /api/chat 发送用户消息
        if self.path == "/api/chat":
            try:
                content_length = int(self.headers.get("Content-Length", 0))
                raw_body = self.rfile.read(content_length).decode("utf-8")
                data = json.loads(raw_body) if raw_body else {}

                user_message = str(data.get("message", "")).strip()
                history = data.get("history", [])

                if not user_message:
                    self._send_json(400, {"error": "消息内容不能为空"})
                    return

                # 调用上方的 Agent 核心入口
                result = run_agent(user_message, history)
                self._send_json(200, result)

            except Exception as exc:
                self._send_json(500, {"error": f"后端处理出错: {exc}"})
            return

        self._send_json(404, {"error": "接口不存在"})

    def log_message(self, format, *args):
        print(f"[{datetime.now().strftime('%H:%M:%S')}] {self.address_string()} - {format % args}")


def main():
    server = HTTPServer((HOST, PORT), AgentWebHandler)
    scheme = "http"
    print("=" * 56)
    print("网页服务已启动！请点击下方链接在浏览器中打开：")
    print(f"  {scheme}://{HOST}:{PORT}")
    print("按 Ctrl + C 可停止服务")
    print("=" * 56)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\n服务已停止。")
        server.server_close()


if __name__ == "__main__":
    main()
