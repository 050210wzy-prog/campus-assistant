setInterval(async () => {
  const res = await fetch("/api/dashboard");
  if (!res.ok) return;
  const data = await res.json();
  document.querySelectorAll(".metric-tile strong")[0].textContent = data.chat_total;
  document.querySelectorAll(".metric-tile strong")[2].textContent = `${data.hit_rate}%`;
  document.querySelectorAll(".metric-tile strong")[3].textContent = `${data.satisfaction}%`;
}, 15000);
