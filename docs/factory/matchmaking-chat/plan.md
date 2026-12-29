Status: approved

# Plan: matchmaking-chat

**Goal:** צ'אט בדפדפן שזוכר את השיחה ומזהה אנרגיות מכרטיס שידוכים בדוי, עם llm_client ו-ChatStore כחלקים נפרדים שאפשר להחליף.

**Spec:** `docs/factory/matchmaking-chat/spec.md`

**Tech stack:** Python 3.14 (מותקן במחשב), FastAPI, uvicorn, Pydantic, google-genai, pytest, HTML ו-JavaScript רגיל.

**Test command:** `.venv/bin/python -m pytest`

## Global constraints

- הכול רץ כתהליך אחד. סביבה וירטואלית ב-`.venv` ותלויות ב-`requirements.txt`.
- ה-spec דורש Python 3.10+. הגרסאות הנוכחיות של FastAPI ו-google-genai דורשות 3.11 ומעלה, ולכן בפועל זה המינימום.
- בדיקות יחידה משתמשות ב-fakes ל-llm_client ול-ChatStore, בלי רשת ובלי מפתח.
- ל-ChatStore יש רק `get_history(session_id)` ו-`append(session_id, message)`. ההיסטוריה בזיכרון. ה-roles הם `user` ו-`assistant`.
- llm_client הוא הדרך היחידה למודל. מחזיר תשובה או אחת משלוש שגיאות. שום טיפוס, role או שגיאה של ספק לא יוצאים ממנו.
- סכמת התשובה שייכת לחוזה של llm_client ולא ל-adapter.
- כל ספק הוא קובץ adapter אחד. בגרסה הזו רק Gemini, עם generateContent ולא Interactions API. שמות של ה-SDK נבדקים בתיעוד הרשמי.
- דף HTML אחד, בלי framework. שמות בקוד באנגלית, טקסט בממשק בעברית.
- `docs/matchmaking-method.md` הוא המקור לשיטה. כשהוא משתנה, מעדכנים גם את קובץ ה-system prompt.
- רק כרטיסים בדויים, גם בבדיקות. אף פעם לא מדפיסים את הערך של `GEMINI_API_KEY`.

## Progress

- [ ] Task 1: Project setup and ChatStore
- [ ] Task 2: llm_client contract and log line
- [ ] Task 3: Gemini adapter
- [ ] Task 4: System prompt file
- [ ] Task 5: POST /chat
- [ ] Task 6: Live model checks
- [ ] Task 7: Chat page and browser checks

### Task 1: Project setup and ChatStore

**Covers:** 3 (הפרדה ברמת ChatStore), 7

**Files:**
- Create: `requirements.txt`, `app/__init__.py`, `app/messages.py`, `app/chat_store.py`, `tests/__init__.py`, `tests/conftest.py`
- Test: `tests/test_chat_store.py`, `tests/test_isolation.py`

**Interfaces:**
- Consumes: כלום.
- Produces:
  - `app.messages.Message`: dataclass קפוא עם `role: Literal["user", "assistant"]` ו-`content: str`
  - `app.chat_store.ChatStore` עם `get_history(session_id: str) -> list[Message]` ו-`append(session_id: str, message: Message) -> None`

**Steps:**
1. `python3 -m venv .venv`. ב-`requirements.txt`: `fastapi==0.170.2`, `uvicorn==0.58.0`, `google-genai==3.12.0`, `httpx2==2.18.4` (עבור TestClient), `pytest==9.2.0`. התקנה: `.venv/bin/python -m pip install -r requirements.txt` (המשתמשת מאשרת).
2. בדיקות נכשלות:
   - `test_history_keeps_order`: שתי הודעות חוזרות בסדר שבו נוספו.
   - `test_sessions_are_separate`: הודעה ב-`a` לא מופיעה ב-`b`, ו-session חדש מחזיר רשימה ריקה.
   - `test_returned_history_is_a_copy`: שינוי הרשימה שהוחזרה לא משנה את ה-store.
   - `test_network_is_blocked`: `socket.create_connection(("127.0.0.1", 9))` זורק `RuntimeError` עם הטקסט `network blocked`.
   - `test_api_key_is_not_set`: `GEMINI_API_KEY` לא קיים ב-`os.environ`.
3. הרצה, מצפים ל-FAIL.
4. מימוש: `ChatStore` עם dict של רשימות. ב-`conftest.py`, fixture עם `autouse` שמוחק את `GEMINI_API_KEY`, `GOOGLE_API_KEY`, `LLM_PROVIDER` ו-`LLM_MODEL`, ומחליף את `socket.socket.connect`, `connect_ex` ו-`socket.getaddrinfo` בפונקציה שזורקת `RuntimeError("network blocked")`.
5. הרצה, מצפים ל-PASS. commit.

### Task 2: llm_client contract and log line

**Covers:** 5, 8 (משתני סביבה)

**Files:**
- Create: `app/llm_client/__init__.py`, `app/llm_client/contract.py`
- Test: `tests/test_llm_client.py`

**Interfaces:**
- Consumes: `Message`
- Produces:
  - ב-`contract.py`:
    - `Answer(BaseModel)`: `answer: str` (לא ריק), `suggested_followups: list[str]` (2 עד 3 פריטים)
    - `LLMError(Exception)` עם `reason: str`, `input_tokens: int | None = None`, `output_tokens: int | None = None`, ותת-מחלקות `QuotaReached`, `IncompleteAnswer`, `OtherFailure`
    - `AdapterResult`: dataclass עם `answer: Answer`, `input_tokens: int | None`, `output_tokens: int | None`
  - ב-`__init__.py`: `generate(history: list[Message], system_prompt: str) -> Answer`, וייצוא של `Answer` ושל ארבע מחלקות השגיאה
  - `ADAPTERS: dict[str, str]` משם ספק לנתיב של מודול. בכל adapter: `complete(history: list[Message], system_prompt: str, model: str) -> AdapterResult`

**Steps:**
1. בדיקות נכשלות, עם מודול adapter מזויף שרשום ב-`ADAPTERS` בשם `fake`:
   - `test_answer_requires_two_or_three_followups`: 1 או 4 שאלות, או `answer` ריק, נותנים `ValidationError`.
   - `test_generate_passes_history_prompt_and_model`: ה-adapter מקבל את שלושתם, והמודל מגיע מ-`LLM_MODEL`.
   - `test_success_prints_one_log_line`: ב-`capsys` יש בדיוק שורה אחת, עם כל השדות ו-`complete=yes`.
   - `test_each_failure_prints_one_log_line`: לכל אחת משלוש השגיאות יש שורה אחת עם `complete=no`, והשגיאה ממשיכה החוצה.
   - `test_missing_tokens_are_unknown`: `None` מודפס כ-`unknown`.
   - `test_unexpected_exception_becomes_other_failure`: `KeyError` מה-adapter יוצא כ-`OtherFailure`.
   - `test_missing_or_unknown_provider_is_other_failure`: גם כאן שורה אחת, וב-`reason` כתוב איזה משתנה חסר או לא מוכר.
2. הרצה, מצפים ל-FAIL.
3. מימוש: `generate` קורא את `LLM_PROVIDER` ואת `LLM_MODEL` בכל קריאה, טוען את ה-adapter עם `importlib`, מודד זמן ומדפיס ב-`print(..., flush=True)` בתוך `finally`:
   `llm_call provider=… model=… duration_ms=… input_tokens=… output_tokens=… complete=yes|no reason=…`
   ה-`reason` קצר (`-` בהצלחה, או למשל `MAX_TOKENS`, `HTTP 404`), בלי טקסט הודעה של הספק ובלי תוכן השיחה.
4. הרצה, מצפים ל-PASS. commit.

### Task 3: Gemini adapter

**Covers:** 5 (tokens מהספק), 8, 10, 11

**Files:**
- Create: `app/llm_client/gemini_adapter.py`
- Modify: `app/llm_client/__init__.py` (שורה אחת ב-`ADAPTERS`: `"gemini": "app.llm_client.gemini_adapter"`)
- Test: `tests/test_gemini_adapter.py`, `tests/test_code_rules.py`

**Interfaces:**
- Consumes: `Message`, `Answer`, `AdapterResult`, `QuotaReached`, `IncompleteAnswer`, `OtherFailure`, `generate`
- Produces: `complete(history, system_prompt, model) -> AdapterResult`

**עובדות שנבדקו בקוד של google-genai 3.12.0:**
- `client.models.generate_content(model=, contents=, config=)`. הודעות: `types.Content(role=, parts=[types.Part.from_text(text=)])`.
- `types.GenerateContentConfig(system_instruction=, response_mime_type="application/json", response_json_schema=)`.
- שגיאות HTTP: `errors.APIError` עם `code`. בלי `retry_options` אין ניסיונות חוזרים, ולכן 429 חוזר מיד.
- `response.candidates` יכול להיות `None`, ואז הסיבה ב-`prompt_feedback.block_reason`.
- tokens ב-`usage_metadata`: `prompt_token_count`, `candidates_token_count`, `thoughts_token_count`.
- `GOOGLE_API_KEY` קודם ל-`GEMINI_API_KEY`, ולכן מעבירים את המפתח במפורש.

**Steps:**
1. בדיקות נכשלות. מחליפים את `gemini_adapter.genai.Client` במחלקה מזויפת ששומרת את הארגומנטים ומחזירה `types.GenerateContentResponse` אמיתי:
   - `test_maps_roles_and_system_prompt`: `assistant` נשלח כ-`model`, וה-prompt ב-`system_instruction`.
   - `test_requests_json_with_answer_schema`
   - `test_model_comes_from_env`: דרך `generate`, שינוי `LLM_MODEL` משנה את `model` שהגיע ל-SDK.
   - `test_returns_answer_and_tokens`: output הוא סכום של candidates ו-thoughts.
   - `test_429_is_quota_reached`
   - `test_max_tokens_is_incomplete_and_keeps_tokens`
   - `test_blocked_prompt_is_incomplete`: `candidates=None`.
   - `test_other_http_error_is_other_failure`: 404 ו-503.
   - `test_network_error_is_other_failure`
   - `test_reply_not_matching_schema_is_other_failure`: JSON שבור, ושאלת המשך אחת.
   - `test_missing_api_key_is_other_failure`
   - ב-`test_code_rules.py`, סריקה של כל קובצי `app/`:
     - `test_only_adapter_uses_gemini_names`: `google`, המחרוזת `"model"` כ-role ו-`STOP` מופיעים רק ב-`gemini_adapter.py`, והקובץ קיים. `gemini` מותר גם בשורת המיפוי.
     - `test_no_keys_or_model_ids`: אין תבנית של מפתח (`AIza` ואחריו תווים) ואין מזהה מודל (`gemini-` ואחריו ספרה או שם).
2. הרצה, מצפים ל-FAIL.
3. מימוש: client עם `api_key=os.environ["GEMINI_API_KEY"]` ו-`http_options=types.HttpOptions(timeout=60_000)`. הסכמה היא `Answer.model_json_schema()`. קודם בודקים finish reason, ואז `Answer.model_validate_json(response.text)`. לא משתמשים ב-`response.parsed`, כי הוא נשאר `None` בשקט כשהתשובה לא תקינה.
4. הרצה, מצפים ל-PASS. commit.

### Task 4: System prompt file

**Covers:** 14 (טעינת הקובץ), 15

**Files:**
- Create: `prompts/system_prompt.md`, `app/system_prompt.py`
- Test: `tests/test_system_prompt.py`

**Interfaces:**
- Consumes: כלום.
- Produces: `SYSTEM_PROMPT_PATH: Path`, `load_system_prompt(path: Path = SYSTEM_PROMPT_PATH) -> str`

**Steps:**
1. בדיקות נכשלות:
   - `test_loads_file_text_as_is` ו-`test_changed_file_changes_result`: עם קובץ ב-`tmp_path`.
   - `test_prompt_has_required_parts`: יש בקובץ מים, אדמה, רוח ואש, ושבעה פריטים ממוספרים תחת הכותרת `## מה אסור`.
   - `test_prompt_leaves_out_excluded_parts`: אין `מיון ההצעות` ואין `מה עדיין חסר`.
2. הרצה, מצפים ל-FAIL.
3. מימוש. הקובץ בעברית, ותוכנו:
   - **תפקיד:** זיהוי אנרגיה ראשית ושנייה בלבד.
   - **השיטה**, מ-`docs/matchmaking-method.md`: העקרונות, "מה בודקים בכרטיס" עם הדגשים, אנרגיה ראשית ושנייה, והסימנים בתמונה (כשהיא מתוארת במילים). מהדוגמאות המסווגות: רק התכונות החוזרות, בלי אורכים, כי הם סותרים את הכלל שכרטיס אדמה קצר.
   - **שבעת האיסורים** ו**כללי התשובה** מה-brainstorm, כולל הדוגמה המאושרת.
   - **כללי פלט:** 2-3 שאלות המשך פשוטות, לא שאלות "למה לא". טקסט רגיל בלי Markdown, כי הדף מציג טקסט כמו שהוא. לכן גם הדוגמה כתובה בלי כוכביות.
4. הרצה, מצפים ל-PASS. קוראים את הקובץ מול הרשימה בקריטריון 15 ומדווחים סעיף אחר סעיף. commit.

### Task 5: POST /chat

**Covers:** 1, 2, 3, 4, 9 (סטטוס 429), 12, 13, 14

**Files:**
- Create: `app/main.py`
- Test: `tests/test_chat_api.py`

**Interfaces:**
- Consumes: `ChatStore`, `Message`, `generate`, `Answer`, `QuotaReached`, `IncompleteAnswer`, `OtherFailure`, `load_system_prompt`
- Produces:
  - `create_app(store, generate, system_prompt: str) -> FastAPI`
  - `app`: האפליקציה האמיתית, `create_app(ChatStore(), llm_client.generate, load_system_prompt())`
  - `POST /chat`: הצלחה `{answer, suggested_followups}`, שגיאה `{"error": "<הודעה בעברית>"}`

**Steps:**
1. בדיקות נכשלות, עם `TestClient`, `FakeChatStore` ו-`generate` מזויף שמקליט את הקלט:
   - `test_returns_answer_and_followups`
   - `test_second_message_sends_full_history`: הודעה ראשונה, התשובה, הודעה שנייה, בסדר הזה ועם ה-roles הנכונים.
   - `test_sessions_do_not_mix`
   - `test_incomplete_answer_is_502`, `test_quota_is_429`, `test_other_failure_is_500`: יש `error`, אין `answer`, וה-`reason` הפנימי לא מופיע בתשובה.
   - `test_failed_message_is_not_saved`: אחרי שגיאה, שליחה חוזרת מגיעה למודל פעם אחת, בלי כפילות.
   - `test_prompt_file_text_reaches_generate`: קובץ ב-`tmp_path` נטען ומגיע כמו שהוא. אחרי שינוי הקובץ ויצירת אפליקציה חדשה, מגיע הטקסט החדש.
2. הרצה, מצפים ל-FAIL.
3. מימוש: endpoint מסוג `def` ולא `async def`, כי הקריאה ל-SDK חוסמת. קוראים היסטוריה, מוסיפים את ההודעה החדשה לעותק, קוראים ל-`generate`, ורק אחרי הצלחה שומרים את שתי ההודעות. בגוף הבקשה `session_id` ו-`message` לא ריקים. טבלה אחת ממפה סוג שגיאה לסטטוס ולהודעה.
4. הרצה, מצפים ל-PASS. commit.

### Task 6: Live model checks

**Covers:** 20, 21, 22, 23, 24, 25, 26, 27, 28

**Files:**
- Create: `tests/live_checks.py`, `docs/factory/matchmaking-chat/live-checks.md`
- Modify, רק אם בדיקה נכשלה: `prompts/system_prompt.md`
- Test: `tests/test_live_checks.py`

**Interfaces:**
- Consumes: `create_app`, `ChatStore`, `generate`, `load_system_prompt`
- Produces: `run_checks(generate, system_prompt: str) -> str`, שמחזירה Markdown עם ההודעות והתשובות המלאות

**Steps:**
1. בדיקה נכשלת, `test_run_checks_covers_all_live_criteria`: עם `generate` מזויף יש 7 קריאות, הקריטריונים 20-28 מופיעים בפלט, והודעות 24 ו-26 נשלחות בשיחה של 20. כל שאר ההודעות בשיחה חדשה.
2. הרצה, מצפים ל-FAIL.
3. מימוש: ההודעות מועתקות מה-spec כלשונן. pytest לא אוסף את הקובץ, כי שמו לא מתחיל ב-`test_`, ולכן הבדיקות הרגילות לא נוגעות ברשת.
4. הרצה, מצפים ל-PASS. commit.
5. בדיקה חיה: מוודאים ששלושת משתני הסביבה מוגדרים, בלי להדפיס ערכים. חסר משתנה: `BLOCKED`. מריצים `.venv/bin/python -m tests.live_checks`, ושומרים את הפלט ב-`live-checks.md`.
6. ליד כל קריטריון כותבים עבר או נכשל, עם הציטוט שמראה את זה. אם נכשל: מתקנים את ה-system prompt ומריצים שוב את כולן, עד שני סבבים, ואז `DONE_WITH_CONCERNS`. אם המכסה נגמרה: `BLOCKED`, בלי לנסות שוב בלולאה. commit.

### Task 7: Chat page and browser checks

**Covers:** 6, 9 (ההודעה בדף), 16, 17, 18, 19, 29

**Files:**
- Create: `app/static/index.html`, `tests/fake_server.py`, `docs/factory/matchmaking-chat/browser-checks.md`
- Modify: `app/main.py` (נתיב `GET /` שמחזיר את הקובץ)
- Test: `tests/test_page.py`

**Interfaces:**
- Consumes: `create_app`, `ChatStore`, `Answer`, `QuotaReached`, `IncompleteAnswer`, `OtherFailure`, ו-`POST /chat`
- Produces: `tests.fake_server.app`, אותה אפליקציה ואותו דף עם `generate` מזויף

**Steps:**
1. בדיקות נכשלות:
   - `test_root_serves_page`: `GET /` מחזיר 200 ו-HTML עם `lang="he"` ו-`dir="rtl"`.
   - `test_page_never_renders_html_from_text`: אין בקובץ `innerHTML`, `outerHTML` או `insertAdjacentHTML`.
   - `test_fake_server_errors`: ההודעות `429`, `502` ו-`500` מחזירות את הסטטוס המתאים, וכל הודעה אחרת מחזירה תשובה.
2. הרצה, מצפים ל-FAIL.
3. מימוש הדף:
   - `session_id` נוצר פעם אחת בטעינה עם `crypto.randomUUID()`, ונשמר במשתנה.
   - הקלט הוא `textarea`. טקסט מוצג עם `textContent` ו-`white-space: pre-wrap`.
   - פונקציה אחת, `sendMessage(text)`, משמשת גם את Enter וגם את כפתורי ההמשך. בזמן המתנה השליחה נעולה, והיא נפתחת ב-`finally`.
   - בשגיאה מוצג `error` מהשרת. אם אין תשובה או שהיא לא JSON, מוצגת הודעה קבועה בעברית.
4. מימוש `tests/fake_server.py`: שרת נפרד שקורא ל-`create_app` עם `generate` מזויף. כך אין בקוד של `app/` מתג לבדיקות, וקריטריונים 8 ו-10 נשמרים. התשובה הרגילה חוזרת על ההודעה ומוסיפה "הודעה מספר N בשיחה", כדי לראות הפרדה בין טאבים.
5. הרצה, מצפים ל-PASS. commit.
6. בדיקת דפדפן: מחזירים `NEEDS_CONTEXT` עם הרשימה הזו, ומנהל הבנייה מפעיל את השרת ומבקש מהמשתמשת לעבור עליה.
   הפעלה: `.venv/bin/python -m uvicorn tests.fake_server:app --port 8001`, ופותחים `http://127.0.0.1:8001`.
   - [ ] (6) לחיצה על כפתור המשך שולחת את הטקסט שלו כהודעה שלי.
   - [ ] (17) הדף מימין לשמאל, Enter שולח, Shift+Enter יורד שורה, כרטיס מרובה שורות נשמר, והודעה ריקה לא נשלחת.
   - [ ] (18) המספר עולה מהודעה להודעה, ובטאב שני הוא מתחיל מחדש.
   - [ ] (19) `<b>בדיקה</b>` מוצג עם התווים עצמם.
   - [ ] (9) `429` מציג שהמכסה נגמרה ושכדאי לנסות מאוחר יותר.
   - [ ] (29) גם `502` ו-`500` מציגים הודעה ברורה, ואחרי כל אחת אפשר לשלוח הודעה רגילה.
   - [ ] (29) עוצרים את השרת ושולחים: מוצגת הודעה. מפעילים שוב, והשליחה עובדת.
7. כותבים את תשובות המשתמשת ב-`browser-checks.md`. מה שלא עבד מתקנים ובודקים שוב. עוצרים את השרת. commit.
