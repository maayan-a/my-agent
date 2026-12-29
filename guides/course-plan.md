# Course plan: building a personal AI assistant (12 weeks)

Each lesson: a short concept, then hands-on work. Everything is built through the software factory (`/factory-brainstorm` → … → `/factory-ship`).

| Weeks | What we add | Where it goes in the architecture | Guide |
|---|---|---|---|
| **1** | The software factory | The project's `.claude/` folder | `guides/lesson-1-software-factory-guide.md` |
| **2** | Walking skeleton: chat UI, `POST /chat`, history, Structured Output, one log line per LLM call | `UI → API → ChatStore (in memory) → llm_client` | `guides/lesson-2-chat-assistant-guide.md` |
| **3–4** | Tools / function calling, RAG, MCP (one more source of tools), a 5-question golden set run after every change | `tools/` and `retriever/` that the LLM can call | |
| **5–6** | Agent loop and persistent state | The single call becomes a loop; `ChatStore` switches from memory to SQLite without changing the rest of the code | |
| **7–8** | Guardrails and full tracing | Middleware around `POST /chat` (input and output checks); the week 2 log line grows into tracing (e.g. Langfuse) | |
| **9–10** | Evaluation and deploy | `evals/`: the golden set grows to 15–20 cases with LLM-as-a-Judge; Docker | |
| **11–12** | Improvement from peer testing, Demo Day | | |

## Principles behind the order

- **Two seams from day one:** `llm_client` and `ChatStore`. Tests replace both with fakes (no network, no cost), and later weeks swap what is behind them without rewriting the rest.
- **Debugging tools early:** a log line in week 2 and a golden set in weeks 3–4, because most of the work on an AI system is debugging and quality checks. Tracing and evaluation in weeks 7–10 grow from those, not from zero.
- **Structured Output only where code reads it:** in week 2 the UI uses `suggested_followups` as buttons.
- **The model:** Gemini on its free tier (google-genai SDK, generateContent API) in one adapter behind `llm_client`, whose contract is provider-neutral; `LLM_PROVIDER` and `LLM_MODEL` choose the provider and model, so switching never touches the rest of the code. Free-tier rules: participants must be 18+, Google may use and review what is sent (no real personal data), and there are daily request limits.
