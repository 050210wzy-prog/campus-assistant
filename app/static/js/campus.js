const contactKeyword = document.querySelector("#contact-keyword");
const contactList = document.querySelector("#contact-list");
const lfSubmit = document.querySelector("#lf-submit");
const lfList = document.querySelector("#lost-found-list");
const tplSubmit = document.querySelector("#tpl-submit");
const tplOutput = document.querySelector("#template-output");

async function loadContacts() {
  const keyword = contactKeyword.value.trim();
  const res = await fetch(`/api/campus/contacts?keyword=${encodeURIComponent(keyword)}`);
  const data = await res.json();
  contactList.innerHTML = data.items.map(item => `
    <article>
      <strong>${item.name}</strong>
      <p>${item.scene}</p>
      <span>${item.phone} · ${item.location}</span>
    </article>
  `).join("") || "<p class='empty'>没有找到相关电话。</p>";
}

async function loadLostFound() {
  const res = await fetch("/api/campus/lost-found");
  const data = await res.json();
  lfList.innerHTML = data.items.map(item => `
    <article>
      <span>${item.type === "found" ? "招领" : "寻物"} · ${item.date}</span>
      <strong>${item.title}</strong>
      <p>${item.location} · ${item.description || ""}</p>
      <span>${item.contact}</span>
    </article>
  `).join("");
}

contactKeyword?.addEventListener("input", loadContacts);

lfSubmit?.addEventListener("click", async () => {
  const payload = {
    type: document.querySelector("#lf-type").value,
    title: document.querySelector("#lf-title").value,
    location: document.querySelector("#lf-location").value,
    contact: document.querySelector("#lf-contact").value,
    description: "来自校园服务中心发布"
  };
  await fetch("/api/campus/lost-found", {
    method: "POST",
    headers: {"Content-Type": "application/json"},
    body: JSON.stringify(payload)
  });
  await loadLostFound();
});

tplSubmit?.addEventListener("click", async () => {
  const kind = document.querySelector("#tpl-kind").value;
  const payload = {
    name: document.querySelector("#tpl-name").value,
    student_id: document.querySelector("#tpl-student-id").value,
    reason: document.querySelector("#tpl-reason").value,
    days: document.querySelector("#tpl-days").value,
  };
  const res = await fetch(`/api/campus/template/${kind}`, {
    method: "POST",
    headers: {"Content-Type": "application/json"},
    body: JSON.stringify(payload)
  });
  const data = await res.json();
  tplOutput.textContent = `${data.title}\n\n${data.content}`;
});
