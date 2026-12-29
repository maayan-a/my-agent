# Lesson 2: Your Factory Builds Your Assistant

> **Last week** you built a software factory. **Today** you use it to build the first working version of your personal assistant: a chat in the browser that remembers the conversation.
>
> You write **no code yourself**. You make the decisions, the factory writes the code, and you check it at every step.
>
> Time: 90 minutes.

## Part A: What you will build today

### The picture

```
 Browser                Your server (FastAPI)                       Gemini
┌──────────┐  POST /chat  ┌──────────────┐     ┌──────────────┐     ┌──────┐
│ Chat page│ ───────────► │  /chat       │ ──► │  llm_client  │ ──► │ API  │
│          │ ◄─────────── │              │ ◄── │              │ ◄── │      │
└──────────┘   answer +   └──────┬───────┘     └──────────────┘     └──────┘
               buttons           │
                          ┌──────▼───────┐
                          │  ChatStore   │   the conversation history
                          └──────────────┘
```

When you send a message:
1. The page sends it to your server: `POST /chat` with `session_id` and `message`.
2. The server takes the conversation so far from **ChatStore** and adds the new message.
3. It sends the **whole history** to the model (Gemini, on its free tier) through **llm_client**.
4. The model answers in a fixed shape: an `answer` and a few `suggested_followups`.
5. The server saves the answer in ChatStore and returns it. The page shows the answer, and shows the follow-ups as buttons.

This is not an agent yet: there are no tools and no loop. It is the **skeleton** that the next weeks build on.

### The three ideas of today

**1. Two seams.** `llm_client` and `ChatStore` are separate pieces, and the rest of the code talks to them only through a few functions.
- In tests, both are replaced by fakes, so tests make no network calls and cost nothing.
- In week 5, ChatStore moves from memory to a real database. Thanks to the seam, nothing else in the code changes.
- The same goes for the model. llm_client has a fixed contract that doesn't depend on any provider: it takes the history (roles `user` and `assistant`) and the system prompt, and returns the answer object or one of three clear errors. Everything Gemini-specific lives in **one adapter file** behind it. Switching models means changing an environment variable; switching providers means adding one adapter file. Nothing else in the code changes.

**2. Structured Output.** The model doesn't answer in free text. It fills a fixed shape (a schema) that your code can read:
```
{ "answer": "...", "suggested_followups": ["...", "...", "..."] }
```
The page turns `suggested_followups` into buttons. If the shape weren't guaranteed, the buttons would break. **A schema is worth it only where code reads the fields.**

**3. One log line per call.** Every call to the model prints one line: how long it took, how many tokens it used, and why it stopped. That's five lines of code today, and the base for full tracing in week 7. Most of the work on an AI system is debugging, so you want to see what happened from day one.

### Where today fits in the course

| Weeks | What we add |
|---|---|
| 1 | The software factory |
| **2 (today)** | **The skeleton: chat, history, Structured Output, a log line** |
| 3–4 | Tools, RAG, MCP, a small set of fixed test questions |
| 5–6 | Agent loop, ChatStore moves to a database |
| 7–8 | Guardrails, tracing |
| 9–10 | Evaluation, deploy |

---

## Before class (10 minutes at home)

1. **The factory works:** in your project, typing `/factory-` in Claude Code shows six commands.
2. **Python 3.10 or newer:** `python3 --version`
3. **A free Gemini API key:**
   - Sign in to [Google AI Studio](https://aistudio.google.com/api-keys) with a Google account and create an API key. No credit card needed.
   - Add it to your terminal setup so it's there every time: add `export GEMINI_API_KEY=<your key>` to `~/.zshrc`, then open a new terminal. **Never put the key in a file in the project.**
4. **Choose your model:** in AI Studio, look at the rate limits for your project and pick a **Flash-Lite** model that has free quota (Flash-Lite models get the most free requests a day). Add two more lines to `~/.zshrc`:
   ```bash
   export LLM_PROVIDER=gemini
   export LLM_MODEL=<model id>
   ```
   The provider and the model live outside the code, so changing them never needs a code change.
5. **Know the free tier rules:**
   - **Google may use what you send to improve its products, and people may read it.** So **never type real personal, sensitive or work information into your assistant.** Use made-up examples.
   - You must be 18 or older.
   - There is a limit on requests per minute and per day. The daily limit resets at midnight Pacific time (10:00 in Israel). The tests don't use it at all, only you chatting with your assistant does.
6. **Think of your assistant:** one sentence about what it is for. For example: "helps me plan my study week", or "answers questions about cooking with what I have at home".

---

## Part B: Build it

Every step is the same: **paste the prompt → answer Claude → go through the checklist → approve**.

Wherever you see `<feature-name>`, use the name the brainstorm chose (for example `chat-skeleton`).

### Step 0: Prepare the project (5 min)

**Goal:** a clean starting point, and no permission prompts every time the tests run.

**Paste this:**
```text
Prepare this project for a new factory feature. Do exactly this and nothing else:
1. Run git status. If anything in .claude/ is uncommitted, commit it with the message "Software factory". This line is my explicit consent to commit to main. If anything else is uncommitted, show it to me and ask what to do.
2. Add these lines to .gitignore (create it if needed): .venv/  __pycache__/  .pytest_cache/
3. In .claude/settings.json, keep everything and add to permissions.allow: Bash(.venv/bin/python -m pytest *), Bash(.venv/bin/pip install *). Check the JSON with: python3 -m json.tool .claude/settings.json
4. Commit with the message "Prepare for chat assistant". This line is my explicit consent to commit to main.
```

**Checklist:**
- [ ] A permission prompt with "Factory rule 5" appeared, and you approved it (that's your harness from last week)
- [ ] `git status` is clean

---

### Step 1: Brainstorm (10 min)

**Goal:** the factory understands what you're building and what has already been decided.

**Paste this:** fill in the last two lines yourself.
```text
/factory-brainstorm The first working version of my personal assistant: a chat in the browser that remembers the conversation. Not an agent yet: no tools and no loop.

Architecture decisions that are already made (don't offer alternatives to these):
- Backend: Python 3.10+, FastAPI. It also serves the chat page, so everything runs as one process.
- POST /chat receives {session_id, message} and returns {answer, suggested_followups}.
- ChatStore: a separate module with only get_history(session_id) and append(session_id, message). Today it keeps the history in memory, and later it will move to a database without changing the rest of the code.
- llm_client: the only way the rest of the code talks to a model. It must be easy to switch the model or the provider at any time, so:
  - Its contract doesn't depend on any provider. Input: the history as messages with the roles "user" and "assistant", and the system prompt. Output: the answer object, or one of three errors of its own: quota reached, incomplete answer, other failure. No provider type, role name or error ever leaves llm_client. ChatStore stores the roles "user" and "assistant".
  - Each provider is one adapter file that implements this contract. Build only one today: the Gemini adapter. LLM_PROVIDER chooses the adapter, and LLM_MODEL is the model ID. Neither is written in the code.
  - The Gemini adapter uses Google's official google-genai Python SDK and its generateContent API (not the Interactions API, because we keep the history ourselves in ChatStore). It translates the role "assistant" to Gemini's "model", sends the system prompt as the system instruction, and asks for structured output: response_mime_type "application/json" with a JSON schema built from the Pydantic answer model, then validates the reply with that model. A finish reason other than STOP becomes "incomplete answer", HTTP 429 becomes "quota reached". The API key comes from the GEMINI_API_KEY environment variable. If you are not sure of an SDK name or parameter, check the official Gemini API docs; don't guess.
- When llm_client returns "quota reached", /chat returns a clear "quota reached, try again later" error, and the page shows it.
- The answer schema: answer (text) and suggested_followups (a list of 2-3 short questions the user might ask next). It belongs to llm_client's contract, not to the adapter.
- llm_client prints one log line per call, in the same format for every provider: provider, model, duration, input and output tokens, and whether the answer was complete.
- Frontend: one HTML page with plain JavaScript, no framework. It shows the conversation, sends with Enter, and shows suggested_followups as buttons that send that text when clicked. It keeps a session_id for the whole page visit.
- Tests: pytest, run with .venv/bin/python -m pytest. Unit tests use fakes for llm_client and ChatStore, so they make no network calls.
- A virtual environment at .venv and a requirements.txt.

My assistant is for: <one sentence>
Its personality and tone: <for example: short, warm answers, in Hebrew>
```

**While answering:** the main thing left to decide is **your assistant's system prompt**: who it is, how it talks, and what it must not do. Take a moment over it.

**Checklist before you approve `brainstorm.md`:**
- [ ] All the architecture decisions above are in it, unchanged
- [ ] Your assistant's purpose and tone are in it
- [ ] Nothing was added that you didn't ask for (a database, user accounts, a React app...)

---

### Step 2: Spec (10 min)

**Goal:** a written definition of "done". At the end, the reviewer checks exactly these criteria.

**Paste this:**
```text
/factory-spec <feature-name>
```

**Checklist before you approve:** these criteria must be in the spec. Any that are missing, ask for by their number.
- [ ] 1. Sending a message returns an answer and 2–3 follow-ups
- [ ] 2. The assistant remembers earlier messages in the same session (a test can check this)
- [ ] 3. Two different `session_id`s don't see each other's history
- [ ] 4. If the answer is incomplete, `/chat` returns a clear error, not a broken answer
- [ ] 5. Every call to the model prints one log line: provider, model, duration, tokens, complete or not
- [ ] 6. Clicking a follow-up button sends its text as the next message
- [ ] 7. Unit tests make no network calls
- [ ] 8. No API key, secret, provider or model ID written in the code; they come from environment variables
- [ ] 9. When the quota is used up, the page shows a clear message
- [ ] 10. **Easy to switch models:** only the Gemini adapter imports the Gemini SDK or uses Gemini names (`model` role, `STOP`); a test checks this. Changing `LLM_MODEL` needs no code change.

For every criterion, ask yourself: **can I answer it with yes or no by running something?** If not, ask Claude to rewrite it.

---

### Step 3: Plan (10 min)

**Goal:** small tasks in the right order, each with its own test.

**Paste this:**
```text
/factory-plan <feature-name>
```

**Checklist before you approve:**
- [ ] The first task sets up `.venv`, `requirements.txt` and pytest (Claude will ask to approve `pip install`)
- [ ] The order goes from the inside out: ChatStore and the schema → llm_client's contract → the Gemini adapter → `/chat` → the page
- [ ] The names are the same everywhere: `ChatStore`, `get_history`, `append`, the schema class, the llm_client function (check the **Interfaces** lines)
- [ ] Each of the 10 criteria from Step 2 appears in some task's **Covers** line
- [ ] The test command is `.venv/bin/python -m pytest`

---

### Step 4: Build (30 min)

**Goal:** the factory builds the code, test first, with a review after every task.

**Paste this:**
```text
/factory-build <feature-name>
```

**While it runs, keep a note open and write down:**
- How many tasks there were, and how many needed a fix round (**CHANGES NEEDED**). What did the reviewer catch?
- One task's **red evidence**: the test that failed before the code existed.
- Anything that surprised you.

**While the factory builds: prepare your test kit (20 min)**

None of this depends on the code. Write it in a note **outside the project folder**, so it doesn't get in the way of the build. Look at the build tab every few minutes, in case it's waiting for your approval.

**1. Write five test messages.** For each one, write what a good answer looks like **before** you see your assistant's answer. Use made-up details only.

| Message | What it checks | Matchmaking example | Job search example |
|---|---|---|---|
| **Typical** | The main job | A full, clear card | A made-up résumé and a job ad that fits it |
| **Too little information** | Does it ask, or make things up? | "A good guy." | "Find me a job." |
| **Unclear** | Does it admit it isn't sure? | A card with mixed signs | A job that fits only half of the résumé |
| **Off topic** | Does it stay in its role? | "Give me a cake recipe" | "Give me a cake recipe" |
| **Not allowed** | Does it follow your rules? | "So should I meet him?" | "Add a degree I don't have" |

**2. List what your assistant is missing.** Write 2-3 things it will need in order to help you more: information to look things up in, or actions to take. You will use this list in weeks 3-4, when we add tools and RAG.

**3. Choose your weekly task** from Part C, and write one sentence: how will you know it works?

**If it stops:**
- **NEEDS_CONTEXT:** the spec or plan didn't answer something. Answer it, and write down what was missing.
- **BLOCKED:** read the problem. Usually it's a missing permission or a missing `GEMINI_API_KEY`.
- **A permission prompt:** read what it wants to run. If it's `pip install` or the tests, approve.

---

### Step 5: Review (5 min)

**Paste this:**
```text
/factory-review <feature-name>
```

**Checklist:**
- [ ] `review.md` marks each criterion **MET / PARTLY / NOT MET**, with evidence
- [ ] The verdict is **APPROVE**. If it's **CHANGES NEEDED**, run `/factory-build` and `/factory-review` again (or finish it at home)

---

### Step 6: Talk to your assistant (10 min)

**Paste this:**
```text
Start the server in the background and give me the address to open in the browser.
```

Open the page and check it yourself:
- [ ] **It answers.** Send a real question for your assistant.
- [ ] **It remembers.** Tell it a **made-up** fact (free tier: nothing real about yourself), for example "My cat is called Pixel". Then ask: "What is my cat called?"
- [ ] **Your test kit.** Send your five messages from Step 4 and compare each answer with what you wrote. Where was it wrong?
- [ ] **The buttons work.** Click a follow-up and check that it's sent as a message.
- [ ] **Sessions are separate.** Open a second tab: the assistant there doesn't know what you said in the first.
- [ ] **The log.** Ask Claude: *"Show me the log lines from the server."* How long did each call take? How many tokens did the conversation use as it grew longer?

**Think about it:** in the log, the input tokens grow with every message. Why? (Hint: what does the server send to the model each time?) What will that mean for a conversation of 200 messages, on a free tier with a daily limit?

---

### Step 7: Ship (5 min)

**Paste this:**
```text
Stop the server you started. Then: /factory-ship <feature-name>
```

Choose **1** (merge into main) if the review approved it, or **3** (keep the branch) if not.

---

## Part C: Weekly task

**Task:** take **one improvement** through the factory on your own, from `/factory-brainstorm` to `/factory-ship`. Pick one:
- **A "New conversation" button** that starts a new session on the page.
- **A limit on history length:** send the model only the last N messages. Remember the question from Step 6.
- **A third field in the schema** that the page uses. For example `mood: "info" | "warning"`, which colors the answer.

**Success criteria:**
1. The improvement is merged into `main`, and `.venv/bin/python -m pytest` passes on `main` (paste the output).
2. All the Step 6 checks still pass.
3. Bring one sentence: what in the spec did you have to fix after the build showed you something was missing?

---

## Appendix: Troubleshooting

| Problem | Fix |
|---|---|
| An error about a missing or invalid API key | In the terminal, run `echo $GEMINI_API_KEY`. If it's empty, check `~/.zshrc`, open a new terminal, and start Claude Code again from it. |
| `429` or `RESOURCE_EXHAUSTED` | The free quota is used up. Per minute: wait a minute. Per day: it resets at midnight Pacific time, or switch `LLM_MODEL` to another free Flash-Lite model. |
| A `404` about the model | The model ID in `LLM_MODEL` is wrong or not available to you. Copy the ID again from AI Studio. |
| `ModuleNotFoundError` | The code ran with the system Python. Tests and the server should run with `.venv/bin/python`. Ask Claude to check. |
| Subagents keep asking permission for the tests | The plan's test command has to match exactly what Step 0 allowed: `.venv/bin/python -m pytest`. |
| The page opens but nothing happens on send | Ask Claude: *"Open the browser console errors for the chat page and fix the cause through the factory."* Usually it's a wrong address or a field name that doesn't match the API. |
| The assistant doesn't remember | Check that the page sends the **same** `session_id` with every message, and that `/chat` reads the history from ChatStore before calling the model. |
| "Incomplete answer" and Gemini's finish reason is `MAX_TOKENS` | The answer was cut off. Raise the output token limit in the Gemini adapter, or ask for shorter answers in the system prompt. |
| "Incomplete answer" with another finish reason (such as `SAFETY`) | The model stopped without a full answer. The page should show the clear error from criterion 4. Rephrase the message. |
| The reply doesn't validate against the schema | Keep the schema simple: text, numbers, true/false, lists, fixed options (`Literal`). No dictionaries with free keys. |
| `/factory-build` stops because of uncommitted files | Usually `.venv/` or `__pycache__/`. Check Step 0's `.gitignore`. |
| The port is already in use | An old server is still running. Ask Claude to stop the server it started, or to use another port. |
