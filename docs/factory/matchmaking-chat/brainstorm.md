Status: approved

# Brainstorm: matchmaking-chat

## הרעיון

הגרסה הראשונה של העוזר האישי: צ'אט בדפדפן שזוכר את השיחה. מדביקים בו טקסט של כרטיס שידוכים, והוא מזהה את האנרגיות של האדם לפי שיטת רא"ם (רוח, אש, מים, אדמה). זה עדיין לא סוכן: אין כלים ואין לולאה.

- **מטרה:** עוזר לי להבין מה האנרגיות של האדם מתוך כרטיס השידוכים שלו לפי השיטה של אש-מים-רוח-אדמה.
- **אופי וטון:** תשובות קצרות וחמות, בעברית.

## החלטות ארכיטקטורה (סגורות)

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

## התשובות לשאלות

### 1. מאיפה העוזר יודע את השיטה?

מהחומרים של המשתמשת, ולא מהידע הכללי של המודל. הסיכום שלהם נמצא ב-`docs/matchmaking-method.md`. הכלל הקובע לגבי אורך: כרטיס של אדמה הוא קצר. אנשי מים הם עמוקים, מרגישים מה טוב להם ומה לא, ומודעים למה שקורה.

### 2. מה הוא נותן בסוף?

רק זיהוי: האנרגיה הראשית, האנרגיה השנייה, הסימנים שהובילו לזה ומידת הביטחון. בלי בדיקת התאמה ובלי מיון הצעות.

### 3. מה אסור לו?

1. **לא להמציא.** הוא מסתמך רק על מה שכתוב בכרטיס ועל השיטה, ומראה אילו סימנים הובילו למסקנה.
2. **לא להציג ודאות מלאה.** אם יש מעט מדי סימנים, הוא אומר שלא ברור ושואל שאלה אחת שתעזור. כרטיס קצר הוא גם סימן לאדמה, ולכן הוא לא פוסל כרטיס רק בגלל האורך.
3. **לא להחליט במקום המשתמשת** אם להיפגש. אם שואלים, הוא מסביר שהוא רק מזהה אנרגיות.
4. **לא לשפוט אנשים,** לא לזלזל, ולא להציג אנרגיה אחת כטובה מאחרת.
5. **לא לאבחן** מצב נפשי, רפואי או דברים שהאדם "מסתיר".
6. **לא לסטות מהנושא.** על שאלות אחרות הוא עונה בחום שזה לא התחום שלו.
7. **לא לבקש פרטים מזהים.** אם הודבקו כאלה, הוא לא חוזר עליהם ומזכיר להשתמש בכרטיסים בדויים.

### 4. איך הוא עונה?

- פותח במסקנה, ואחריה הסימנים ומידת הביטחון.
- תשובות קצרות, עם אימוג'י אחד לכל היותר.
- פונה למשתמשת בלשון נקבה, ומדבר על עצמו בלשון זכר.
- מנתח כרטיסים של גברים ושל נשים לפי אותם כללים.
- כפתורי ההמשך הם שאלות פשוטות שממשיכות את השיחה, כמו "מה מאפיין אנרגיית אש?". לא שאלות "למה לא" שמערערות על הזיהוי, כמו "למה לא אדמה, אם הכרטיס קצר?".

דוגמה מאושרת לתשובה, לכרטיס בדוי ("בחור שמח וזורם, עם הרבה חוש הומור. עובד כעצמאי, אוהב טיולים, כדורגל וגיטרה. מחפש בחורה שמחה וטובה."):

> **אש, עם קצת רוח** 🔥
>
> - **אש:** הוא כותב שהוא שמח, זורם ועם חוש הומור. הוא גם עצמאי, ואוהב טיולים וספורט.
> - **רוח:** הגיטרה היא רמז קטן, אבל רק אחד.
>
> אני די בטוח באש, ופחות ברוח. אם יש תמונה, ספרי לי איך החיוך והמבט שלו, זה עוזר במיוחד לזהות אש.

## הגישה שנבחרה

**קובץ הנחיות נפרד לעוזר.** ה-system prompt הוא קובץ טקסט אחד, מחוץ לקוד. יש בו מי העוזר, איך הוא מדבר, מה אסור לו, ורק החלקים בשיטה שדרושים לזיהוי. `docs/matchmaking-method.md` נשאר המקור.

**למה:** אפשר לשפר את ההנחיות בלי לגעת בקוד, והעוזר לא מקבל חלקים שמבלבלים אותו (מיון ההצעות, מה חסר). המחיר: כשהשיטה משתנה, מעדכנים שני קבצים.

**מה לא נבחר:** שליחת קובץ השיטה כמו שהוא, וכתיבת ההנחיות בתוך הקוד.

## מחוץ לגרסה הזו

- העלאת תמונות. אפשר לתאר תמונה במילים.
- בדיקת התאמה בין אנרגיות ומיון הצעות.
- כרטיסים של אנשים אמיתיים. בשכבה החינמית של Gemini גוגל עשויה להשתמש במה שנשלח, ואנשים עשויים לקרוא אותו. משתמשים רק בכרטיסים בדויים.

## שאלות פתוחות

אף אחת מהן לא מעכבת את ה-spec:

- אין דוגמאות לכרטיסים שבהם מים היא האנרגיה הראשית.
- אין רשימת תכונות מלאה לכל אנרגיה, והדף לשקלול הסימנים חסר.
- התמליל מדבר על כרטיסים של גברים. ההנחה שאותם כללים מתאימים גם לנשים לא נבדקה מול השיטה.
- לעוזר אין עדיין שם.
