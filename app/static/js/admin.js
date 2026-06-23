const message = document.querySelector("#admin-message");

document.querySelector("#rebuild").addEventListener("click", async () => {
  const res = await fetch("/admin/rebuild", {method: "POST"});
  const data = await res.json();
  message.textContent = data.message;
});

document.querySelector("#upload-form").addEventListener("submit", async event => {
  event.preventDefault();
  const res = await fetch("/admin/upload", {method: "POST", body: new FormData(event.target)});
  const data = await res.json();
  message.textContent = data.message;
});

document.querySelectorAll(".missed-knowledge-form").forEach(form => {
  form.addEventListener("submit", async event => {
    event.preventDefault();
    const data = new FormData(form);
    const res = await fetch("/admin/knowledge", {
      method: "POST",
      headers: {"Content-Type": "application/json"},
      body: JSON.stringify({
        category: data.get("category"),
        question: data.get("question"),
        answer: data.get("answer"),
        source: data.get("source") || "后台补充知识",
        keywords: data.get("keywords") || ""
      })
    });
    const payload = await res.json();
    message.textContent = payload.message || "已处理。";
    if (payload.ok) {
      form.closest("article").classList.add("is-converted");
    }
  });
});
