const list = document.querySelector("#knowledge-list");
const keyword = document.querySelector("#keyword");
const category = document.querySelector("#category");
const btn = document.querySelector("#search-btn");

async function load() {
  const params = new URLSearchParams({q: keyword.value.trim(), category: category.value, limit: "50"});
  const res = await fetch(`/api/knowledge/search?${params.toString()}`);
  const data = await res.json();
  list.innerHTML = data.items.map(item => `
    <article class="knowledge-card">
      <strong>${item.category}：${item.question}</strong>
      <p>${item.answer}</p>
      <span>${item.source}${item.score ? ` · 匹配分 ${item.score}` : ""}</span>
    </article>
  `).join("") || "<p class='empty'>没有找到相关规则。</p>";
}

btn.addEventListener("click", load);
keyword.addEventListener("keydown", event => { if (event.key === "Enter") load(); });
category.addEventListener("change", load);
load();
