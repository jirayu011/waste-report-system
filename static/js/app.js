function tick() {
  const el = document.getElementById("clock");
  if (el) el.textContent = new Date().toLocaleTimeString("th-TH", { hour12: false });
}
setInterval(tick, 1000);
tick();

document.querySelectorAll("[data-refresh]").forEach((button) => {
  button.addEventListener("click", async () => {
    button.disabled = true;
    button.textContent = "กำลังรีเฟรช...";
    await fetch("/api/refresh", { method: "POST" });
    window.location.reload();
  });
});

document.querySelectorAll("[data-export]").forEach((button) => {
  button.addEventListener("click", () => {
    const rows = [...document.querySelectorAll("table tr")].map((tr) =>
      [...tr.children].map((cell) => `"${cell.textContent.trim().replaceAll('"', '""')}"`).join(",")
    );
    const blob = new Blob(["\ufeff" + rows.join("\n")], { type: "text/csv;charset=utf-8" });
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download = "waste-report.csv";
    a.click();
    URL.revokeObjectURL(url);
  });
});
