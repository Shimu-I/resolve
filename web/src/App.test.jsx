import { render, screen, waitFor, act } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import App from "./App.jsx";

const ANSWER = { id: "t1", answer: "Refunds take 5 to 7 days.", status: "answered", citations: ["refunds-1"],
  sources: [{ id: "refunds-1", doc: "Refund Policy", section: "Refund timing" }] };
const json = (body, ok = true) => Promise.resolve({ ok, status: ok ? 200 : 500, json: () => Promise.resolve(body) });

function mockApi(overrides = {}) {
  const calls = [];
  globalThis.fetch = vi.fn((url, opts) => {
    calls.push([url, opts?.body ? JSON.parse(opts.body) : null]);
    if (overrides[url]) return overrides[url](calls);
    if (url === "/api/health") return json({ status: "ok" });
    if (url === "/api/ask") return json(ANSWER);
    if (url === "/api/feedback") return json({ ok: true });
  });
  return calls;
}
afterEach(() => { vi.useRealTimers(); vi.restoreAllMocks(); });

test("asks a question and shows the answer with its sources", async () => {
  mockApi();
  render(<App />);
  await screen.findByText("Online");
  await userEvent.type(screen.getByLabelText("Ask a question"), "How long do refunds take?{Enter}");
  expect(await screen.findByText("Refunds take 5 to 7 days.")).toBeInTheDocument();
  expect(screen.getByText("Refund Policy: Refund timing")).toBeInTheDocument();
});

test("suggestion chip sends its question and feedback is posted once", async () => {
  const calls = mockApi();
  render(<App />);
  await userEvent.click(screen.getByRole("button", { name: "How do I reset my password?" }));
  await screen.findByText("Refunds take 5 to 7 days.");
  await userEvent.click(screen.getByRole("button", { name: "Helpful" }));
  expect(await screen.findByText("Thanks for your feedback.")).toBeInTheDocument();
  expect(calls.filter(([u]) => u === "/api/feedback")).toEqual([["/api/feedback", { trace_id: "t1", rating: 1 }]]);
});

test("shows an error with a working retry", async () => {
  let fail = true;
  mockApi({ "/api/ask": () => (fail ? json({}, false) : json(ANSWER)) });
  render(<App />);
  await userEvent.type(screen.getByLabelText("Ask a question"), "refunds?{Enter}");
  expect(await screen.findByText("Sorry, I couldn't reach the assistant.")).toBeInTheDocument();
  fail = false;
  await userEvent.click(screen.getByRole("button", { name: "Try again" }));
  expect(await screen.findByText("Refunds take 5 to 7 days.")).toBeInTheDocument();
});

test("send is disabled until there is text", async () => {
  mockApi();
  render(<App />);
  const send = screen.getByRole("button", { name: "Send" });
  expect(send).toBeDisabled();
  await userEvent.type(screen.getByLabelText("Ask a question"), "hi");
  expect(send).toBeEnabled();
});

test("explains a slow start while the backend wakes up", async () => {
  vi.useFakeTimers();
  mockApi({ "/api/health": () => new Promise(() => {}) });
  render(<App />);
  await act(async () => { await vi.advanceTimersByTimeAsync(1600); });
  expect(screen.getByText(/Waking up the assistant/)).toBeInTheDocument();
});
