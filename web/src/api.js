async function request(path, options) {
  const res = await fetch(path, { headers: { "Content-Type": "application/json" }, ...options });
  if (!res.ok) throw new Error(`Request failed (${res.status})`);
  return res.json();
}

export const health = () => request("/api/health");
export const ask = (question) => request("/api/ask", { method: "POST", body: JSON.stringify({ question }) });
export const rate = (traceId, rating) =>
  request("/api/feedback", { method: "POST", body: JSON.stringify({ trace_id: traceId, rating }) });
