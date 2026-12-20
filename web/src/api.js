// Empty when the page and API share a host; set VITE_API_URL when they are hosted separately.
export const API = (import.meta.env.VITE_API_URL || "").replace(/\/$/, "");

async function request(path, options) {
  const res = await fetch(API + path, { headers: { "Content-Type": "application/json" }, ...options });
  if (!res.ok) throw new Error(`Request failed (${res.status})`);
  return res.json();
}

export const health = () => request("/api/health");
export const ask = (question) => request("/api/ask", { method: "POST", body: JSON.stringify({ question }) });
export const rate = (traceId, rating) =>
  request("/api/feedback", { method: "POST", body: JSON.stringify({ trace_id: traceId, rating }) });
