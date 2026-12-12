// Cho phép cài trang như app và đọc lại các trang đã mở khi không có mạng.
// Đặt ở gốc docs/ để quản được cả trang chung lẫn mọi bộ giảng.
// Muốn buộc mọi máy bỏ bản đã lưu: đổi số ở CACHE.
const CACHE = "bai-giang-v1";
const SHELL = [
  "./", "index.html", "offline.html", "manifest.webmanifest",
  "assets/style.css", "assets/theme.js", "assets/pwa.js", "assets/icons/icon-192.png",
];
const WAIT = 4000; // quá bấy nhiêu ms mà mạng chưa trả lời thì dùng bản đã lưu

self.addEventListener("install", (event) => {
  event.waitUntil(caches.open(CACHE).then((cache) => cache.addAll(SHELL)).then(() => self.skipWaiting()));
});

self.addEventListener("activate", (event) => {
  event.waitUntil(
    caches.keys()
      .then((names) => Promise.all(names.filter((n) => n !== CACHE).map((n) => caches.delete(n))))
      .then(() => self.clients.claim())
  );
});

// Mạng trước, để nội dung mới hiện ngay; mạng hỏng hoặc chậm thì dùng bản đã lưu.
async function fromNetwork(request) {
  const cache = await caches.open(CACHE);
  const network = fetch(request).then((response) => {
    if (response.ok && response.type === "basic") cache.put(request, response.clone());
    return response;
  });
  network.catch(() => {}); // lỗi muộn sau khi đã trả bản lưu thì bỏ qua, khỏi báo "unhandled"
  const slow = new Promise((resolve) => setTimeout(() => resolve(null), WAIT));
  try {
    const response = await Promise.race([network, slow]);
    if (response) return response;
  } catch {} // mạng hỏng hẳn: xuống phần dùng bản đã lưu
  const stored = await cache.match(request, { ignoreSearch: request.mode === "navigate" });
  if (stored) return stored;
  try {
    return await network; // chưa có bản lưu thì chờ mạng tới cùng
  } catch {
    return request.mode === "navigate" ? offlinePage(cache) : Response.error();
  }
}

// Trang báo chưa có mạng được trả ở địa chỉ của trang đang mở (có thể nằm sâu trong bai/...),
// nên chèn <base> để đường dẫn tương đối trong nó vẫn tính từ gốc docs/.
async function offlinePage(cache) {
  const stored = await cache.match("offline.html");
  if (!stored) return Response.error();
  const html = (await stored.text()).replace("<head>", `<head>\n<base href="${new URL("./", self.location)}">`);
  return new Response(html, { headers: { "Content-Type": "text/html; charset=utf-8" } });
}

self.addEventListener("fetch", (event) => {
  const { request } = event;
  if (request.method !== "GET" || new URL(request.url).origin !== location.origin) return; // video, phông: để trình duyệt tự lo
  if (request.headers.has("range")) return;
  event.respondWith(fromNetwork(request));
});
