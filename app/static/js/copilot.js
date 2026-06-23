const form = document.querySelector("#copilot-form");
const result = document.querySelector("#copilot-result");
const riskText = document.querySelector("#risk-text");
const riskCheck = document.querySelector("#risk-check");
const riskResult = document.querySelector("#risk-result");

function riskMarkup(risk) {
  return `
    <div class="risk-panel risk-${risk.level || "normal"}">
      <span>风险识别</span>
      <strong>${risk.label}</strong>
      <p>${risk.advice}</p>
    </div>
  `;
}

function renderPlan(data) {
  result.innerHTML = `
    <article class="panel exhibit-card">
      <span class="exhibit-no">Plan</span>
      <h2>${data.scenario}</h2>
      <ol class="copilot-steps">${data.steps.map(step => `<li>${step}</li>`).join("")}</ol>
    </article>
    <article class="panel exhibit-card">
      <span class="exhibit-no">Materials</span>
      <h2>材料清单</h2>
      <ul class="material-list">${data.materials.map(item => `<li>${item}</li>`).join("")}</ul>
    </article>
    <article class="panel exhibit-card">
      <span class="exhibit-no">Template</span>
      <h2>${data.template.title}</h2>
      <pre class="template-output">${data.template.content}</pre>
    </article>
    <article class="panel exhibit-card">
      <span class="exhibit-no">Contact</span>
      <h2>建议联系人</h2>
      <div class="contact-list">${data.contacts.map(item => `<article><strong>${item.name}</strong><p>${item.scene}</p><span>${item.phone} · ${item.location}</span></article>`).join("") || "<p class='empty'>暂无联系人。</p>"}</div>
    </article>
    <article class="panel exhibit-card">
      <span class="exhibit-no">Governance</span>
      <h2>风险与依据</h2>
      ${riskMarkup(data.risk)}
      <div class="source-stack">${data.knowledge.map(item => `<article class="source-card"><strong>${item.category}：${item.question}</strong><p>${item.answer}</p><span>${item.source}</span></article>`).join("")}</div>
    </article>
    <article class="panel exhibit-card">
      <span class="exhibit-no">Task</span>
      <h2>待办状态</h2>
      <p>${data.task ? `已加入待办：${data.task.title}` : "未创建待办。"}</p>
      <a class="service-link-inline" href="/student">查看我的校园工作台</a>
    </article>
  `;
  window.prepareMotion?.();
}

form.addEventListener("submit", async event => {
  event.preventDefault();
  const data = new FormData(form);
  result.innerHTML = "<section class='result-panel'>Copilot 正在编排方案...</section>";
  const res = await fetch("/api/copilot/plan", {
    method: "POST",
    headers: {"Content-Type": "application/json"},
    body: JSON.stringify({
      intent: data.get("intent"),
      detail: data.get("detail") || "",
      create_task: data.get("create_task") === "on"
    })
  });
  renderPlan(await res.json());
});

riskCheck.addEventListener("click", async () => {
  const res = await fetch("/api/risk/check", {
    method: "POST",
    headers: {"Content-Type": "application/json"},
    body: JSON.stringify({text: riskText.value})
  });
  const risk = await res.json();
  riskResult.className = `risk-panel risk-${risk.level}`;
  riskResult.innerHTML = `<span>风险识别</span><strong>${risk.label}</strong><p>${risk.advice}</p>`;
});
