const button = document.querySelector("#run-eval");
const result = document.querySelector("#eval-result");

button.addEventListener("click", async () => {
  result.textContent = "正在运行评估...";
  const res = await fetch("/api/evaluation/run", {method: "POST"});
  const data = await res.json();
  result.innerHTML = `
    <strong>通过率：${data.accuracy}%（${data.passed}/${data.total}）</strong>
    ${data.results.map(item => `
      <article class="knowledge-card">
        <strong>${item.passed ? "通过" : "未通过"}：${item.question}</strong>
        <p>${item.answer}</p>
        <span>命中关键词：${item.matched_keywords.join("、") || "无"}</span>
      </article>
    `).join("")}
  `;
});
