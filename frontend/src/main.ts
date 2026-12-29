import "./style.css";
import { ChatResponse, type ToolCall } from "./schemas";

/*
 * Backend: FastAPI. An LLM agent reads each message and decides which tools to call.
 *   POST /chat   { message, history: [{role, content}] }
 *                -> { reply, tool_calls: [{name, args, output}] }
 *   GET  /health -> { status: "ok", mcp_tools: [...] }
 */

function $<T extends HTMLElement>(id: string): T {
  const e = document.getElementById(id);
  if (!e) throw new Error(`#${id} missing`);
  return e as T;
}
const chat = $("chat");
const form = $<HTMLFormElement>("form");
const input = $<HTMLInputElement>("input");
const apiUrl = $<HTMLInputElement>("apiUrl");
const health = $("health");
const sendBtn = form.querySelector("button") as HTMLButtonElement;

apiUrl.value = import.meta.env.VITE_API_URL ?? "http://localhost:8000";

type Turn = { role: "user" | "assistant"; content: string };
const history: Turn[] = [];

function el<K extends keyof HTMLElementTagNameMap>(tag: K, cls = "", text?: string): HTMLElementTagNameMap[K] {
  const e = document.createElement(tag);
  if (cls) e.className = cls;
  if (text !== undefined) e.textContent = text;
  return e;
}
const scrollDown = () => { chat.scrollTop = chat.scrollHeight; };
const base = () => apiUrl.value.replace(/\/+$/, "");

// ---------- Backend ----------
async function ask(message: string): Promise<ChatResponse> {
  const res = await fetch(`${base()}/chat`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    // The API accepts at most 40 earlier messages.
    body: JSON.stringify({ message, history: history.slice(-40) }),
  });
  if (!res.ok) throw new Error(`Backend returned ${res.status}`);
  return ChatResponse.parse(await res.json());
}

async function checkHealth(): Promise<void> {
  try {
    const r = await fetch(`${base()}/health`);
    const ok = r.ok && ((await r.json()) as { status?: string }).status === "ok";
    health.className = ok ? "dot ok" : "dot bad";
    health.title = ok ? "Backend online" : "Backend unhealthy";
  } catch {
    health.className = "dot bad";
    health.title = "Backend unreachable";
  }
}

// ---------- Rendering ----------
/** Show which tool the model picked, with its arguments and raw result. */
function renderTool(t: ToolCall): HTMLElement {
  const box = el("div", "tool");
  const args = Object.entries(t.args).map(([k, v]) => `${k}=${JSON.stringify(v)}`).join(", ");
  box.append(el("div", "tool-name", `🔧 ${t.name}(${args})`), el("pre", "", pretty(t.output)));
  return box;
}

function pretty(output: string): string {
  try { return JSON.stringify(JSON.parse(output), null, 2); } catch { return output; }
}

function renderAnswer(answer: ChatResponse): HTMLElement {
  const box = el("div", "answer");
  answer.tool_calls.forEach((t) => box.append(renderTool(t)));
  box.append(el("div", "answer-text", answer.reply));
  return box;
}

// ---------- Events ----------
async function send(text: string): Promise<void> {
  text = text.trim();
  if (!text || sendBtn.disabled) return;
  chat.append(el("div", "msg user", text));
  input.value = "";
  const typing = el("div", "msg bot typing", "Thinking…");
  chat.append(typing);
  scrollDown();
  sendBtn.disabled = true;
  try {
    const answer = await ask(text);
    chat.append(renderAnswer(answer));
    history.push({ role: "user", content: text }, { role: "assistant", content: answer.reply.slice(0, 4000) });
  } catch (e) {
    const msg = e instanceof Error ? e.message : String(e);
    chat.append(el("div", "msg bot err", `${msg} (is the backend running at ${base()}?)`));
  } finally {
    typing.remove();
    sendBtn.disabled = false;
    input.focus();
    scrollDown();
  }
}

form.addEventListener("submit", (e) => { e.preventDefault(); void send(input.value); });
apiUrl.addEventListener("change", () => void checkHealth());

chat.append(el("div", "msg bot", "Hi! Ask me about restaurants, their dishes or table availability. For example: \"Which Indian places serve biryani?\""));
void checkHealth();
