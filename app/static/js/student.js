const profileForm = document.querySelector("#profile-form");
const profileMessage = document.querySelector("#profile-message");
const taskForm = document.querySelector("#task-form");
const taskList = document.querySelector("#task-list");

function formToObject(form) {
  const data = new FormData(form);
  return {
    name: data.get("name") || "",
    grade: data.get("grade") || "",
    college: data.get("college") || "",
    major: data.get("major") || "",
    dorm: data.get("dorm") || "",
    gpa: data.get("gpa") || "",
    failed_courses: Number(data.get("failed_courses") || 0),
    difficulty_certified: data.get("difficulty_certified") === "on",
    interests: data.get("interests") || "",
  };
}

function renderTasks(tasks) {
  taskList.innerHTML = tasks.map(item => `
    <article class="task-card" data-task-id="${item.id}">
      <div>
        <span>${item.category || "校园事务"}${item.due ? ` · ${item.due}` : ""}</span>
        <strong>${item.title}</strong>
        ${item.steps?.length ? `<ol>${item.steps.map(step => `<li>${step}</li>`).join("")}</ol>` : ""}
      </div>
      <select data-status>
        <option value="todo" ${item.status === "todo" ? "selected" : ""}>待处理</option>
        <option value="doing" ${item.status === "doing" ? "selected" : ""}>进行中</option>
        <option value="done" ${item.status === "done" ? "selected" : ""}>已完成</option>
      </select>
      <button data-delete type="button" class="ghost-button">删除</button>
    </article>
  `).join("") || "<p class='empty'>暂无待办，可以从上方流程模板生成。</p>";
  bindTaskActions();
}

async function refreshTasks() {
  const res = await fetch("/api/tasks");
  const data = await res.json();
  renderTasks(data.tasks);
}

function bindTaskActions() {
  taskList.querySelectorAll("[data-status]").forEach(select => {
    select.addEventListener("change", async () => {
      const id = select.closest("[data-task-id]").dataset.taskId;
      await fetch(`/api/tasks/${id}`, {
        method: "PATCH",
        headers: {"Content-Type": "application/json"},
        body: JSON.stringify({status: select.value})
      });
      refreshTasks();
    });
  });
  taskList.querySelectorAll("[data-delete]").forEach(button => {
    button.addEventListener("click", async () => {
      const id = button.closest("[data-task-id]").dataset.taskId;
      await fetch(`/api/tasks/${id}`, {method: "DELETE"});
      refreshTasks();
    });
  });
}

profileForm.addEventListener("submit", async event => {
  event.preventDefault();
  const res = await fetch("/api/profile", {
    method: "POST",
    headers: {"Content-Type": "application/json"},
    body: JSON.stringify(formToObject(profileForm))
  });
  const data = await res.json();
  profileMessage.textContent = data.ok ? "画像已保存，后续问答会自动参考。" : "保存失败，请稍后再试。";
});

taskForm.addEventListener("submit", async event => {
  event.preventDefault();
  const data = new FormData(taskForm);
  await fetch("/api/tasks", {
    method: "POST",
    headers: {"Content-Type": "application/json"},
    body: JSON.stringify({
      title: data.get("title"),
      category: data.get("category") || "校园事务",
      due: data.get("due") || "",
      steps: []
    })
  });
  taskForm.reset();
  refreshTasks();
});

document.querySelectorAll("[data-flow]").forEach(button => {
  button.addEventListener("click", async () => {
    await fetch(`/api/tasks/from-flow/${button.dataset.flow}`, {method: "POST"});
    refreshTasks();
  });
});

bindTaskActions();
