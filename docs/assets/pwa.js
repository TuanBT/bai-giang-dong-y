// Đăng ký service worker (để cài như app và đọc lại khi mất mạng) và hiện nút "Cài về máy" khi trình duyệt cho cài.
if ("serviceWorker" in navigator) {
  const worker = new URL("../sw.js", document.currentScript.src); // sw.js ở gốc docs/, quản cả trang chung lẫn các bộ
  window.addEventListener("load", () => navigator.serviceWorker.register(worker).catch(() => {}));
}

let offer = null;
window.addEventListener("beforeinstallprompt", (event) => {
  event.preventDefault();
  offer = event;
  if (document.getElementById("install")) return;
  const button = document.createElement("button");
  button.type = "button";
  button.id = "install";
  button.className = "install";
  button.textContent = "Cài về máy";
  document.querySelector("footer")?.append(button);
});
document.addEventListener("click", async (event) => {
  if (!event.target.closest("#install") || !offer) return;
  const prompt = offer;
  offer = null;
  prompt.prompt();
  await prompt.userChoice;
  document.getElementById("install")?.remove();
});
window.addEventListener("appinstalled", () => document.getElementById("install")?.remove());
