const result = document.querySelector("#tool-result");

document.querySelectorAll(".tool-card").forEach(form => {
  form.addEventListener("submit", async event => {
    event.preventDefault();
    const payload = {};
    new FormData(form).forEach((value, key) => payload[key] = value);
    payload.discipline = form.querySelector("[name='discipline']")?.checked || false;
    const res = await fetch("/api/tools/run", {
      method: "POST",
      headers: {"Content-Type": "application/json"},
      body: JSON.stringify({tool: form.dataset.tool, payload})
    });
    const data = await res.json();
    result.innerHTML = `<strong>${data.title}</strong><p>${data.result}</p><p>${data.detail || ""}</p>`;
  });
});
