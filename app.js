// ==============================================================================
// 【前端接入位置 A：后端 Agent 接口地址配置】
// 说明：
//   - 默认连接同源的本地 Python 后端接口 `/api/chat`（对应 server.py）
//   - 如果你的 Agent 部署在别的服务（例如独立后端、Dify、Coze、Webhook），
//     可以直接修改下方的 AGENT_API_URL。
//   - 注意：API Key 等敏感密钥请放在后端 server.py 中，不要直接写在前端代码里！
// ==============================================================================
const AGENT_API_URL = "/api/chat";

const chatContainer = document.getElementById("chatContainer");
const welcomeCard = document.getElementById("welcomeCard");
const chatForm = document.getElementById("chatForm");
const messageInput = document.getElementById("messageInput");
const sendBtn = document.getElementById("sendBtn");
const clearBtn = document.getElementById("clearBtn");
const statusBadge = document.getElementById("statusBadge");

// 保存当前页面的对话历史，发送给后端供 Agent 参考上下文
let conversationHistory = [];
let isLoading = false;

/**
 * 在页面中追加一条消息（支持展示 Agent 的工具调用过程）
 */
function appendMessage({ role, text, toolCalls = [], isError = false }) {
  if (welcomeCard && welcomeCard.parentNode) {
    welcomeCard.style.display = "none";
  }

  const wrapper = document.createElement("div");
  wrapper.className = `message ${role}${isError ? " error" : ""}`;

  const roleLabel = document.createElement("div");
  roleLabel.className = "message-role";
  roleLabel.textContent = role === "user" ? "你" : "Agent";
  wrapper.appendChild(roleLabel);

  // 如果后端返回了工具调用记录，渲染可展开的调用步骤卡片
  if (role === "assistant" && Array.isArray(toolCalls) && toolCalls.length > 0) {
    const toolsBox = document.createElement("div");
    toolsBox.className = "tool-calls-box";

    toolCalls.forEach((call, index) => {
      const details = document.createElement("details");
      details.className = "tool-call-item";

      const summary = document.createElement("summary");
      summary.innerHTML = `<span>已调用工具 #${index + 1}</span><span class="tool-tag">${escapeHtml(call.tool || "unknown_tool")}</span>`;

      const body = document.createElement("pre");
      body.className = "tool-call-body";
      body.textContent = JSON.stringify(
        { input: call.input ?? {}, output: call.output ?? {} },
        null,
        2
      );

      details.appendChild(summary);
      details.appendChild(body);
      toolsBox.appendChild(details);
    });

    wrapper.appendChild(toolsBox);
  }

  const bubble = document.createElement("div");
  bubble.className = "bubble";
  bubble.textContent = text;
  wrapper.appendChild(bubble);

  chatContainer.appendChild(wrapper);
  chatContainer.scrollTop = chatContainer.scrollHeight;
  return wrapper;
}

function escapeHtml(str) {
  return String(str)
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;");
}

function setLoading(loading) {
  isLoading = loading;
  sendBtn.disabled = loading;
  messageInput.disabled = loading;
  statusBadge.textContent = loading ? "Agent 正在思考 / 调用工具..." : "就绪 · 本地后端已连接";
}

// ==============================================================================
// 【前端接入位置 B：向后端发送消息 & 解析 Agent 返回结果】
// 说明：
//   - 如果你修改了后端请求参数或返回 JSON 字段名，只需同步修改下面这个函数。
// ==============================================================================
async function sendMessageToAgent(userText) {
  const response = await fetch(AGENT_API_URL, {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
      // 如果以后接入需要鉴权的自定义接口，可在此补充请求头（不建议在公开前端放密钥）
    },
    body: JSON.stringify({
      message: userText,
      history: conversationHistory,
    }),
  });

  const data = await response.json();
  if (!response.ok) {
    throw new Error(data.error || `请求失败（HTTP ${response.status}）`);
  }

  return {
    reply: data.reply ?? "",
    toolCalls: data.tool_calls ?? [],
  };
}

async function handleSend(text) {
  const trimmed = text.trim();
  if (!trimmed || isLoading) return;

  appendMessage({ role: "user", text: trimmed });
  messageInput.value = "";
  messageInput.style.height = "auto";
  setLoading(true);

  const thinkingNode = appendMessage({
    role: "assistant",
    text: "正在处理你的请求...",
  });

  try {
    const { reply, toolCalls } = await sendMessageToAgent(trimmed);
    thinkingNode.remove();

    appendMessage({
      role: "assistant",
      text: reply,
      toolCalls,
    });

    conversationHistory.push(
      { role: "user", content: trimmed },
      { role: "assistant", content: reply }
    );
  } catch (err) {
    thinkingNode.remove();
    appendMessage({
      role: "assistant",
      text: `请求出错：${err.message}\n请确认本地后端 server.py 正在运行。`,
      isError: true,
    });
  } finally {
    setLoading(false);
    messageInput.focus();
  }
}

// 表单提交
chatForm.addEventListener("submit", (e) => {
  e.preventDefault();
  handleSend(messageInput.value);
});

// Enter 发送，Shift + Enter 换行
messageInput.addEventListener("keydown", (e) => {
  if (e.key === "Enter" && !e.shiftKey) {
    e.preventDefault();
    handleSend(messageInput.value);
  }
});

// 输入框自动增高
messageInput.addEventListener("input", () => {
  messageInput.style.height = "auto";
  messageInput.style.height = `${Math.min(messageInput.scrollHeight, 140)}px`;
});

// 快捷示例按钮
document.querySelectorAll(".prompt-chip").forEach((btn) => {
  btn.addEventListener("click", () => {
    const prompt = btn.getAttribute("data-prompt") || "";
    handleSend(prompt);
  });
});

// 清空对话
clearBtn.addEventListener("click", () => {
  conversationHistory = [];
  chatContainer.querySelectorAll(".message").forEach((el) => el.remove());
  if (welcomeCard) {
    welcomeCard.style.display = "block";
  }
});
