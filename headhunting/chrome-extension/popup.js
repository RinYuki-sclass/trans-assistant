const btn = document.getElementById("clipBtn");
const statusEl = document.getElementById("status");

btn.addEventListener("click", async () => {
  btn.disabled = true;
  statusEl.textContent = "Đang đọc nội dung trang và gửi sang Gemini...";

  try {
    const [tab] = await chrome.tabs.query({ active: true, currentWindow: true });
    if (!tab?.id) throw new Error("Không tìm thấy tab đang mở.");

    const [{ result }] = await chrome.scripting.executeScript({
      target: { tabId: tab.id },
      func: () => ({
        url: window.location.href,
        title: document.title,
        text: document.body.innerText || "",
      }),
    });

    const res = await fetch("http://localhost:3000/api/clip", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(result),
    });

    const data = await res.json();
    if (!res.ok) throw new Error(data.error || "Gửi thất bại");

    if (data.status === "duplicate") {
      statusEl.textContent = `Job này đã có sẵn (#${data.job_id}) — Fit: ${data.fit_score}/100.`;
    } else {
      statusEl.textContent = `Đã lưu! Fit: ${data.fit_score}/100 | BE: ${data.be_risk} — ${data.title}`;
    }
  } catch (err) {
    statusEl.textContent =
      "Lỗi: " +
      (err?.message || "Hãy chắc chắn bạn đang chạy npm run dev ở localhost:3000");
  } finally {
    btn.disabled = false;
  }
});
