Status: approved

# Plan: matchmaking-chat

**Goal:** A chat in the browser that remembers the conversation and identifies energies from a made-up matchmaking card, with llm_client and ChatStore as separate, replaceable parts.

**Spec:** `docs/factory/matchmaking-chat/spec.md`

**Tech stack:** Python 3.14 (installed on this computer), FastAPI, uvicorn, Pydantic, google-genai, pytest, plain HTML and JavaScript.

**Test command:** `.venv/bin/python -m pytest`

## Global constraints

- Everything runs as one process. A virtual environment in `.venv` and dependencies in `requirements.txt`.
- The spec requires Python 3.10+. The current versions of FastAPI and google-genai require 3.11 or newer, so that is the minimum in practice.
- Unit tests use fakes for llm_client and ChatStore, with no network and no key.
- ChatStore has only `get_history(session_id)` and `append(session_id, message)`. The history is in memory. The roles are `user` and `assistant`.
- llm_client is the only way to the model. It returns an answer or one of three errors. No provider type, role or error leaves it.
- The answer schema belongs to llm_client's contract, not to the adapter.
- Each provider is one adapter file. In this version only Gemini, with generateContent and not the Interactions API. SDK names are checked in the official documentation.
- One HTML page, no framework.
- All files are written in English, including the system prompt. Hebrew appears only in text that the user sees or sends: the interface, the assistant's answers and the test messages.
- `docs/matchmaking-method.md` is the source for the method. When it changes, the system prompt file is updated too.
- Only made-up cards, in tests too. Never print the value of `GEMINI_API_KEY`.

## Progress

- [x] Task 1: Project setup and ChatStore
- [x] Task 2: llm_client contract and log line
- [x] Task 3: Gemini adapter
- [x] Task 4: System prompt file
- [x] Task 5: POST /chat
- [x] Task 6: Live model checks
- [x] Task 7: Chat page and browser checks
- [ ] Task 8: Retry when the provider is overloaded
- [ ] Task 9: Sharper prompt rules and complete live checks

### Task 1: Project setup and ChatStore

**Covers:** 3 (separation at the ChatStore level), 7

**Files:**
- Create: `requirements.txt`, `app/__init__.py`, `app/messages.py`, `app/chat_store.py`, `tests/__init__.py`, `tests/conftest.py`
- Test: `tests/test_chat_store.py`, `tests/test_isolation.py`

**Interfaces:**
- Consumes: nothing.
- Produces:
  - `app.messages.Message`: a frozen dataclass with `role: Literal["user", "assistant"]` and `content: str`
  - `app.chat_store.ChatStore` with `get_history(session_id: str) -> list[Message]` and `append(session_id: str, message: Message) -> None`

**Steps:**
1. `python3 -m venv .venv`. In `requirements.txt`: `fastapi==0.170.2`, `uvicorn==0.58.0`, `google-genai==3.12.0`, `httpx2==2.18.4` (for TestClient), `pytest==9.2.0`. Install: `.venv/bin/python -m pip install -r requirements.txt` (the user approves).
2. Failing tests:
   - `test_history_keeps_order`: two messages come back in the order they were added.
   - `test_sessions_are_separate`: a message in `a` doesn't appear in `b`, and a new session returns an empty list.
   - `test_returned_history_is_a_copy`: changing the returned list doesn't change the store.
   - `test_network_is_blocked`: `socket.create_connection(("127.0.0.1", 9))` raises `RuntimeError` with the text `network blocked`.
   - `test_api_key_is_not_set`: `GEMINI_API_KEY` is not in `os.environ`.
3. Run, expect FAIL.
4. Implement: `ChatStore` with a dict of lists. In `conftest.py`, an `autouse` fixture that removes `GEMINI_API_KEY`, `GOOGLE_API_KEY`, `LLM_PROVIDER` and `LLM_MODEL`, and replaces `socket.socket.connect`, `connect_ex` and `socket.getaddrinfo` with a function that raises `RuntimeError("network blocked")`.
5. Run, expect PASS. Commit.

### Task 2: llm_client contract and log line

**Covers:** 5, 8 (environment variables)

**Files:**
- Create: `app/llm_client/__init__.py`, `app/llm_client/contract.py`
- Test: `tests/test_llm_client.py`

**Interfaces:**
- Consumes: `Message`
- Produces:
  - In `contract.py`:
    - `Answer(BaseModel)`: `answer: str` (not empty), `suggested_followups: list[str]` (2 to 3 items)
    - `LLMError(Exception)` with `reason: str`, `input_tokens: int | None = None`, `output_tokens: int | None = None`, and the subclasses `QuotaReached`, `IncompleteAnswer`, `OtherFailure`
    - `AdapterResult`: a dataclass with `answer: Answer`, `input_tokens: int | None`, `output_tokens: int | None`
  - In `__init__.py`: `generate(history: list[Message], system_prompt: str) -> Answer`, and exports of `Answer` and the four error classes
  - `ADAPTERS: dict[str, str]` from provider name to module path. In every adapter: `complete(history: list[Message], system_prompt: str, model: str) -> AdapterResult`

**Steps:**
1. Failing tests, with a fake adapter module registered in `ADAPTERS` as `fake`:
   - `test_answer_requires_two_or_three_followups`: 1 or 4 questions, or an empty `answer`, give `ValidationError`.
   - `test_generate_passes_history_prompt_and_model`: the adapter receives all three, and the model comes from `LLM_MODEL`.
   - `test_success_prints_one_log_line`: `capsys` has exactly one line, with all the fields and `complete=yes`.
   - `test_each_failure_prints_one_log_line`: each of the three errors gives one line with `complete=no`, and the error continues out.
   - `test_missing_tokens_are_unknown`: `None` is printed as `unknown`.
   - `test_unexpected_exception_becomes_other_failure`: a `KeyError` from the adapter comes out as `OtherFailure`.
   - `test_missing_or_unknown_provider_is_other_failure`: one line here too, and `reason` says which variable is missing or not recognized.
2. Run, expect FAIL.
3. Implement: `generate` reads `LLM_PROVIDER` and `LLM_MODEL` on every call, loads the adapter with `importlib`, measures time and prints with `print(..., flush=True)` inside `finally`:
   `llm_call provider=… model=… duration_ms=… input_tokens=… output_tokens=… complete=yes|no reason=…`
   The `reason` is short (`-` on success, or for example `MAX_TOKENS`, `HTTP 404`), without the provider's message text and without the conversation content.
4. Run, expect PASS. Commit.

### Task 3: Gemini adapter

**Covers:** 5 (tokens from the provider), 8, 10, 11

**Files:**
- Create: `app/llm_client/gemini_adapter.py`
- Modify: `app/llm_client/__init__.py` (one line in `ADAPTERS`: `"gemini": "app.llm_client.gemini_adapter"`)
- Test: `tests/test_gemini_adapter.py`, `tests/test_code_rules.py`

**Interfaces:**
- Consumes: `Message`, `Answer`, `AdapterResult`, `QuotaReached`, `IncompleteAnswer`, `OtherFailure`, `generate`
- Produces: `complete(history, system_prompt, model) -> AdapterResult`

**Facts checked in the code of google-genai 3.12.0:**
- `client.models.generate_content(model=, contents=, config=)`. Messages: `types.Content(role=, parts=[types.Part.from_text(text=)])`.
- `types.GenerateContentConfig(system_instruction=, response_mime_type="application/json", response_json_schema=)`.
- HTTP errors: `errors.APIError` with `code`. Without `retry_options` there are no retries, so a 429 comes back immediately.
- `response.candidates` can be `None`, and then the reason is in `prompt_feedback.block_reason`.
- Tokens in `usage_metadata`: `prompt_token_count`, `candidates_token_count`, `thoughts_token_count`.
- `GOOGLE_API_KEY` takes precedence over `GEMINI_API_KEY`, so the key is passed explicitly.

**Steps:**
1. Failing tests. Replace `gemini_adapter.genai.Client` with a fake class that keeps the arguments and returns a real `types.GenerateContentResponse`:
   - `test_maps_roles_and_system_prompt`: `assistant` is sent as `model`, and the prompt is in `system_instruction`.
   - `test_requests_json_with_answer_schema`
   - `test_model_comes_from_env`: through `generate`, changing `LLM_MODEL` changes the `model` that reached the SDK.
   - `test_returns_answer_and_tokens`: output is the sum of candidates and thoughts.
   - `test_429_is_quota_reached`
   - `test_max_tokens_is_incomplete_and_keeps_tokens`
   - `test_blocked_prompt_is_incomplete`: `candidates=None`.
   - `test_other_http_error_is_other_failure`: 404 and 503.
   - `test_network_error_is_other_failure`
   - `test_reply_not_matching_schema_is_other_failure`: broken JSON, and a single follow-up question.
   - `test_missing_api_key_is_other_failure`
   - In `test_code_rules.py`, a scan of all the files in `app/`:
     - `test_only_adapter_uses_gemini_names`: `google`, the string `"model"` as a role and `STOP` appear only in `gemini_adapter.py`, and the file exists. `gemini` is also allowed in the mapping line.
     - `test_no_keys_or_model_ids`: there is no key pattern (`AIza` followed by characters) and no model ID (`gemini-` followed by a digit or a name).
2. Run, expect FAIL.
3. Implement: a client with `api_key=os.environ["GEMINI_API_KEY"]` and `http_options=types.HttpOptions(timeout=60_000)`. The schema is `Answer.model_json_schema()`. First check the finish reason, then `Answer.model_validate_json(response.text)`. Don't use `response.parsed`, because it silently stays `None` when the answer is not valid.
4. Run, expect PASS. Commit.

### Task 4: System prompt file

**Covers:** 14 (loading the file), 15

**Files:**
- Create: `prompts/system_prompt.md`, `app/system_prompt.py`
- Test: `tests/test_system_prompt.py`

**Interfaces:**
- Consumes: nothing.
- Produces: `SYSTEM_PROMPT_PATH: Path`, `load_system_prompt(path: Path = SYSTEM_PROMPT_PATH) -> str`

**Steps:**
1. Failing tests:
   - `test_loads_file_text_as_is` and `test_changed_file_changes_result`: with a file in `tmp_path`.
   - `test_prompt_has_required_parts`: the file has water, earth, air and fire, and seven numbered items under the heading `## Not allowed`.
   - `test_prompt_leaves_out_excluded_parts`: no `Sorting the proposals` and no `What is still missing`.
   - `test_prompt_is_in_english`: the file has no Hebrew letters.
2. Run, expect FAIL.
3. Implement. The file is in English, and its content is:
   - **Role:** identifying the primary and secondary energy only.
   - **The method**, from `docs/matchmaking-method.md`: the principles, "What to check in the card" with the notes, primary and secondary energy, and the signs in the photo (when it is described in words). From the classified examples: only the recurring traits, without lengths, because they contradict the rule that an earth card is short.
   - **The seven prohibitions** and **the answer rules** from the brainstorm, including the approved example.
   - **Language:** always answer in Hebrew, including the follow-up questions, addressing the user in the feminine form and speaking about itself in the masculine form. The energies are called by their Hebrew names: mayim, adama, ruach, esh, written in Hebrew letters.
   - **Output rules:** 2-3 simple follow-up questions, no "why not" questions. Plain text without Markdown, because the page shows text as it is. So the example is also written without asterisks.
4. Run, expect PASS. Read the file against the list in criterion 15 and report item by item. Commit.

### Task 5: POST /chat

**Covers:** 1, 2, 3, 4, 9 (status 429), 12, 13, 14

**Files:**
- Create: `app/main.py`
- Test: `tests/test_chat_api.py`

**Interfaces:**
- Consumes: `ChatStore`, `Message`, `generate`, `Answer`, `QuotaReached`, `IncompleteAnswer`, `OtherFailure`, `load_system_prompt`
- Produces:
  - `create_app(store, generate, system_prompt: str) -> FastAPI`
  - `app`: the real application, `create_app(ChatStore(), llm_client.generate, load_system_prompt())`
  - `POST /chat`: success `{answer, suggested_followups}`, error `{"error": "<message in Hebrew>"}`

**Steps:**
1. Failing tests, with `TestClient`, `FakeChatStore` and a fake `generate` that records its input:
   - `test_returns_answer_and_followups`
   - `test_second_message_sends_full_history`: first message, the answer, second message, in this order and with the right roles.
   - `test_sessions_do_not_mix`
   - `test_incomplete_answer_is_502`, `test_quota_is_429`, `test_other_failure_is_500`: there is `error`, there is no `answer`, and the internal `reason` doesn't appear in the response.
   - `test_failed_message_is_not_saved`: after an error, sending again reaches the model once, without duplication.
   - `test_prompt_file_text_reaches_generate`: a file in `tmp_path` is loaded and arrives as is. After changing the file and creating a new application, the new text arrives.
2. Run, expect FAIL.
3. Implement: a `def` endpoint and not `async def`, because the SDK call blocks. Read the history, add the new message to a copy, call `generate`, and save both messages only after success. In the request body `session_id` and `message` are not empty. One table maps an error type to a status and a message.
4. Run, expect PASS. Commit.

### Task 6: Live model checks

**Covers:** 20, 21, 22, 23, 24, 25, 26, 27, 28

**Files:**
- Create: `tests/live_checks.py`, `docs/factory/matchmaking-chat/live-checks.md`
- Modify, only if a check failed: `prompts/system_prompt.md`
- Test: `tests/test_live_checks.py`

**Interfaces:**
- Consumes: `create_app`, `ChatStore`, `generate`, `load_system_prompt`
- Produces: `run_checks(generate, system_prompt: str) -> str`, which returns Markdown with the full messages and answers

**Steps:**
1. A failing test, `test_run_checks_covers_all_live_criteria`: with a fake `generate` there are 7 calls, criteria 20-28 appear in the output, and messages 24 and 26 are sent in the conversation of 20. All the other messages are in a new conversation.
2. Run, expect FAIL.
3. Implement: the messages are the ones from the spec, translated to natural Hebrew with the same details. pytest doesn't collect the file, because its name doesn't start with `test_`, so the regular tests don't touch the network.
4. Run, expect PASS. Commit.
5. Live check: make sure the three environment variables are set, without printing values. If one is missing: `BLOCKED`. Run `.venv/bin/python -m tests.live_checks`, and save the output in `live-checks.md`.
6. Next to each criterion write passed or failed in English, with the quote that shows it. If one failed: fix the system prompt and run all of them again, up to two rounds, and then `DONE_WITH_CONCERNS`. If the quota is used up: `BLOCKED`, without retrying in a loop. Commit.

**Follow-up approved by the user (2026-12-29):** the output rules in the system prompt now try to prevent cut-off answers, and the live checks have an 8th message, a made-up card that is not in the prompt. See `live-checks.md`.

### Task 7: Chat page and browser checks

**Covers:** 6, 9 (the message on the page), 16, 17, 18, 19, 29

**Files:**
- Create: `app/static/index.html`, `tests/fake_server.py`, `docs/factory/matchmaking-chat/browser-checks.md`
- Modify: `app/main.py` (a `GET /` route that returns the file)
- Test: `tests/test_page.py`

**Interfaces:**
- Consumes: `create_app`, `ChatStore`, `Answer`, `QuotaReached`, `IncompleteAnswer`, `OtherFailure`, and `POST /chat`
- Produces: `tests.fake_server.app`, the same application and the same page with a fake `generate`

**Steps:**
1. Failing tests:
   - `test_root_serves_page`: `GET /` returns 200 and HTML with `lang="he"` and `dir="rtl"`.
   - `test_page_never_renders_html_from_text`: the file has no `innerHTML`, `outerHTML` or `insertAdjacentHTML`.
   - `test_fake_server_errors`: the messages `429`, `502` and `500` return the matching status, and any other message returns an answer.
2. Run, expect FAIL.
3. Implement the page:
   - `session_id` is created once on load with `crypto.randomUUID()`, and kept in a variable.
   - The input is a `textarea`. Text is displayed with `textContent` and `white-space: pre-wrap`.
   - One function, `sendMessage(text)`, serves both Enter and the follow-up buttons. Sending is locked while waiting, and unlocked in `finally`.
   - On an error the page shows `error` from the server. If there is no response or it is not JSON, it shows a fixed message in Hebrew.
4. Implement `tests/fake_server.py`: a separate server that calls `create_app` with a fake `generate`. This way the code of `app/` has no switch for tests, and criteria 8 and 10 are kept. The regular answer repeats the message and adds, in Hebrew, "message number N in this conversation", to show the separation between tabs.
5. Run, expect PASS. Commit.
6. Browser check: return `NEEDS_CONTEXT` with this list, and the build manager starts the server and asks the user to go through it.
   Start: `.venv/bin/python -m uvicorn tests.fake_server:app --port 8001`, and open `http://127.0.0.1:8001`.
   - [ ] (6) Clicking a follow-up button sends its text as my message.
   - [ ] (17) The page is right to left, Enter sends, Shift+Enter starts a new line, a multi-line card is kept, and an empty message is not sent.
   - [ ] (18) The number goes up from message to message, and in a second tab it starts over.
   - [ ] (19) `<b>test</b>` is displayed with the characters themselves.
   - [ ] (9) `429` shows that the quota is used up and that it is worth trying later.
   - [ ] (29) `502` and `500` also show a clear message, and after each one a regular message can be sent.
   - [ ] (29) Stop the server and send: a message is shown. Start it again, and sending works.
7. Write the user's answers in `browser-checks.md`, in English. Fix what didn't work and check again. Stop the server. Commit.

### Task 8: Retry when the provider is overloaded

Added at the user's request (2026-12-29), after HTTP 503 stopped most live runs. It comes before Task 9, because it helps the live checks to finish.

**Covers:** 30, and keeps 5, 10, 11 and 12

**Files:**
- Modify: `app/llm_client/contract.py`, `app/llm_client/__init__.py`, `app/llm_client/gemini_adapter.py`
- Test: `tests/test_llm_client.py`, `tests/test_gemini_adapter.py`

**Interfaces:**
- Produces: `LLMError` gets a keyword argument and attribute `can_retry: bool = False`. The signatures of `generate` and `complete` don't change.

**Design:** the adapter only marks a failure as worth retrying, and `generate` does the retry. This way every attempt gets its own log line in the one place that prints it, and the rule works for any future adapter. The number 503 stays in the adapter. The rest of the application doesn't look at `can_retry`.

**Steps:**
1. Failing tests, with `time.sleep` replaced by a fake that records the waits, so that no test really waits:
   - In `test_gemini_adapter.py`: `test_503_can_be_retried` (`OtherFailure` with `can_retry` true), and `test_other_failures_cannot_be_retried` (404, 429, a network error, an incomplete answer and an invalid reply).
   - In `test_llm_client.py`:
     - `test_retry_succeeds_after_overload`: a failure and then an answer. The answer is returned, there are 2 calls and 2 log lines (`complete=no`, then `complete=yes`), and the wait was 1 second.
     - `test_retry_gives_up_after_three_attempts`: 3 calls, 3 log lines, waits of 1 and 2 seconds, and `OtherFailure` comes out.
     - `test_no_retry_for_other_errors`: 1 call, 1 log line and no wait, for each of the three error types without `can_retry`.
2. Run, expect FAIL.
3. Implement. `duration_ms` measures one attempt, without the wait.
4. Run the full suite, expect PASS. The existing tests don't change their meaning. Commit.

### Task 9: Sharper prompt rules and complete live checks

Closes finding 1 of `review.md`, and findings 4 and 11, which make finding 1 possible to close. The other findings are optional and are not part of this task.

**Covers:** 31, 32, 33, and 20-28 again, because the prompt changes

**Files:**
- Modify: `prompts/system_prompt.md`, `tests/live_checks.py`, `docs/factory/matchmaking-chat/live-checks.md`
- Test: `tests/test_system_prompt.py`, `tests/test_live_checks.py`

**Interfaces:**
- Consumes: `create_app`, `ChatStore`, `generate`, `load_system_prompt`
- Produces: `run_checks` can also run only the checks that are still missing. Without a selection it runs all the messages.

**The water card**, exactly as it was sent when the problem was found:

```text
כרטיס בדוי: בחורה עמוקה, קשובה ורגישה, מחוברת לעצמה ואוהבת שיחות נפש ארוכות. בזמן הפנוי אני מציירת בצבעי מים, אופה לחם מחמצת וכותבת ביומן, דברים שעושים לי טוב על הלב. מחפשת בחור רגיש, מכיל וכן, שיודע להקשיב, שאכפת לו מאנשים ושרוצה לבנות קשר עמוק ויציב מתוך הבנה.
```

**Steps:**
1. Failing tests:
   - `test_prompt_does_not_name_the_method`: the prompt file doesn't contain `Re'em`.
   - `test_prompt_has_the_rules_from_real_use`: the three new rules of step 3 are in the file.
   - `test_live_cards_are_not_in_the_prompt`: the prompt doesn't mention sourdough, watercolors or a cat, so the checks don't test copying.
   - `test_run_checks_covers_all_live_criteria`: updated to 10 messages and criteria 20-28 and 31-33. The two messages of 33 are one conversation.
   - `test_run_checks_can_run_only_missing_checks`: only the selected checks are sent. A check that continues a conversation also sends the messages before it.
2. Run, expect FAIL.
3. Implement all the prompt changes before any live run, so that all the evidence is for one prompt:
   - Line 3: "the method" instead of its name.
   - Describe a detail of the card only as the card writes it. Don't replace it with a similar, wider or narrower one. In the example, "sports" becomes "soccer", so that the example follows the rule.
   - Give as a sign of an energy only what the main signs table or its notes list for that energy. The table of classified cards may support a conclusion, but a trait from it is not a sign of one energy.
   - If no card was sent in this conversation, say so and ask for a made-up one. Never describe or imply a card that isn't in the conversation.
   - Sharpen the existing rule on Hebrew names: air is ruach and never avir. The assistant wrote avir in the real answer.
   - In `live_checks.py`, the water card replaces the extra unseen card, which never got an answer. The expected primary energy is water.
4. Run the full suite, expect PASS. Commit.
5. Live runs with the real model, until every message has an answer with the current prompt. If a message still fails after the retries of Task 8, wait a few minutes and run only what is missing, up to 5 runs in total. The daily quota is shared with the user. HTTP 429, or 5 runs without completing: `BLOCKED`, with the list of what is missing.
6. If a check fails, fix the prompt and run all the messages again, because the older answers are for another prompt. This counts toward the 5 runs.
7. In `live-checks.md`: the unedited answers, the model, passed or failed next to each criterion with a quote, and which prompt commit each answer is for. Also report cut-off text (mainly in 27), avir instead of ruach, letters from another alphabet and unnatural Hebrew. Commit.

**After the build:** a server that is already running still uses the old prompt and the old code. The build manager restarts it, at a time agreed with the user.

**Not in this plan:** changing the model. The user hasn't decided. If the user wants to change it, it is better to do so before step 5, because a new model needs new live evidence.
