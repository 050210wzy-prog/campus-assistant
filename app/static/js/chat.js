const sessionId = `session-${Date.now()}`;
const messages = document.querySelector("#messages");
const form = document.querySelector("#chat-form");
const input = document.querySelector("#question");
const sources = document.querySelector("#sources");
const confidence = document.querySelector("#confidence");
const answerSource = document.querySelector("#answer-source");
const modelName = document.querySelector("#model-name");
const workflow = document.querySelector("#workflow");
const recommendations = document.querySelector("#recommendations");
const riskPanel = document.querySelector("#risk-panel");
let lastQuestion = "";
let lastAnswer = "";

const workflowMap = [
  {
    match: ["请假", "病假", "事假", "公假"],
    steps: ["提交申请", "辅导员审批", "补交证明", "返校销假"],
    recommends: ["请假需要准备哪些材料", "病假超过三天怎么办", "返校后怎么销假"],
  },
  {
    match: ["奖学金", "助学金", "困难认定"],
    steps: ["确认条件", "准备材料", "班级评议", "学院公示"],
    recommends: ["奖学金要求平均绩点多少", "有挂科能评奖学金吗", "助学金申请条件是什么"],
  },
  {
    match: ["宿舍", "报修", "寝室"],
    steps: ["描述故障", "提交报修", "宿管确认", "后勤维修"],
    recommends: ["宿舍报修模板怎么写", "宿舍可以用大功率电器吗", "宿舍晚归怎么处理"],
  },
  {
    match: ["一卡通", "校园卡"],
    steps: ["立即挂失", "核验身份", "服务中心补办", "确认余额"],
    recommends: ["一卡通余额怎么查询", "一卡通补办需要多久", "一卡通丢了怎么办"],
  },
  {
    match: ["选课", "退课", "课程"],
    steps: ["查看通知", "登录教务系统", "调整课程", "确认课表"],
    recommends: ["选错课还能退吗", "课程冲突怎么办", "选课时间在哪里看"],
  },
];

function addMessage(role, text) {
  const row = document.createElement("div");
  row.className = `message-row ${role}-row`;
  const node = document.createElement("div");
  node.className = `message ${role}`;
  node.textContent = text;
  const avatar = document.createElement("div");
  avatar.className = "avatar";
  avatar.textContent = role === "user" ? "我" : "CM";
  if (role === "user") {
    row.appendChild(node);
    row.appendChild(avatar);
  } else {
    row.appendChild(avatar);
    row.appendChild(node);
  }
  messages.appendChild(row);
  messages.scrollTop = messages.scrollHeight;
  return node;
}

function addFeedbackControls(question, answer) {
  const row = document.createElement("div");
  row.className = "feedback-row";
  row.innerHTML = `
    <span>这个回答有帮助吗？</span>
    <button data-rating="helpful">有帮助</button>
    <button data-rating="unhelpful">没帮助</button>
  `;
  messages.appendChild(row);
  row.querySelectorAll("button").forEach(button => {
    button.addEventListener("click", async () => {
      const reason = button.dataset.rating === "unhelpful" ? window.prompt("哪里需要改进？可留空。") || "" : "";
      const res = await fetch("/api/feedback", {
        method: "POST",
        headers: {"Content-Type": "application/json"},
        body: JSON.stringify({
          session_id: sessionId,
          question,
          answer,
          rating: button.dataset.rating,
          reason
        })
      });
      const data = await res.json();
      row.innerHTML = `<span>${data.message || "感谢反馈，已记录。"}</span>`;
    });
  });
  messages.scrollTop = messages.scrollHeight;
}

function renderSources(items) {
  if (!items || items.length === 0) {
    sources.className = "sources empty";
    sources.textContent = "未命中明确资料。";
    return;
  }
  sources.className = "sources";
  sources.innerHTML = items.map(item => `
    <article class="source-card">
      <strong>${item.category}：${item.question}</strong>
      <p>${item.answer}</p>
      <span>${item.source} · 匹配分 ${item.score ?? "-"}</span>
    </article>
  `).join("");
}

function resolveWorkflow(question) {
  const item = workflowMap.find(flow => flow.match.some(key => question.toLowerCase().includes(key.toLowerCase())));
  return item || {
    steps: ["理解问题", "选择能力", "生成回答", "给出建议"],
    recommends: ["最近有什么校园通知", "教务处电话是多少", "生成请假申请模板"],
  };
}

function renderWorkflow(question) {
  if (!workflow || !recommendations) return;
  const current = resolveWorkflow(question);
  workflow.innerHTML = current.steps.map((step, index) => `
    <div class="flow-step ${index === 0 ? "active" : ""}">
      <span>${index + 1}</span>
      <p>${step}</p>
    </div>
  `).join("");
  recommendations.innerHTML = current.recommends.map(item => `<button data-question="${item}">${item}</button>`).join("");
  bindQuestionButtons(recommendations);
}

function renderRisk(risk) {
  if (!riskPanel || !risk) return;
  riskPanel.className = `risk-panel risk-${risk.level || "normal"}`;
  riskPanel.innerHTML = `
    <span>风险识别</span>
    <strong>${risk.label || "普通咨询"}</strong>
    <p>${risk.advice || "未识别到明显风险。"}</p>
  `;
}

async function ask(question) {
  document.body.classList.add("genie-has-chat");
  lastQuestion = question;
  addMessage("user", question);
  input.value = "";
  const loading = addMessage("assistant", "正在检索校园规则...");
  renderWorkflow(question);
  const res = await fetch("/api/chat", {
    method: "POST",
    headers: {"Content-Type": "application/json"},
    body: JSON.stringify({question, session_id: sessionId})
  });
  const data = await res.json();
  loading.textContent = data.answer;
  lastAnswer = data.answer;
  confidence.textContent = `${data.confidence}%`;
  answerSource.textContent = {
    rag_llm: "校园知识库 + 大模型",
    rag_local: "校园知识库",
    general_llm: "星火大模型",
    local_fallback: "本地降级",
    tool: "校园工具",
    model_info: "系统配置"
  }[data.answer_source] || "-";
  modelName.textContent = data.model || "-";
  renderSources(data.sources);
  renderRisk(data.risk);
  addFeedbackControls(lastQuestion, lastAnswer);
}

form.addEventListener("submit", event => {
  event.preventDefault();
  const question = input.value.trim();
  if (question) ask(question);
});

function bindQuestionButtons(root = document) {
  root.querySelectorAll("[data-question]").forEach(button => {
    if (button.dataset.bound === "true") return;
    button.dataset.bound = "true";
    button.addEventListener("click", () => ask(button.dataset.question));
  });
}

bindQuestionButtons();

function resetChat() {
  messages.innerHTML = "";
  addMessage("assistant", "对话已清空。你可以继续咨询校园事务或通用问题。");
  sources.className = "sources empty";
  sources.textContent = "等待提问后展示命中资料。";
  confidence.textContent = "-";
  answerSource.textContent = "-";
  modelName.textContent = "-";
  renderWorkflow("");
}

document.querySelector("#clear-chat")?.addEventListener("click", resetChat);
document.querySelector("#new-chat")?.addEventListener("click", resetChat);

document.querySelector("#save-task")?.addEventListener("click", async () => {
  if (!lastQuestion) {
    window.alert("请先提出一个问题，再加入待办。");
    return;
  }
  const current = resolveWorkflow(lastQuestion);
  await fetch("/api/tasks", {
    method: "POST",
    headers: {"Content-Type": "application/json"},
    body: JSON.stringify({
      title: lastQuestion,
      category: "问答生成",
      source_question: lastQuestion,
      steps: current.steps || []
    })
  });
  window.alert("已加入“我的校园工作台”的待办清单。");
});
