Status: approved

# Spec: matchmaking-chat

## Goal

צ'אט בדפדפן שזוכר את השיחה: מדביקים בו טקסט של כרטיס שידוכים בדוי, והוא מזהה את האנרגיה הראשית והשנייה לפי שיטת רא"ם, עם הסימנים ומידת הביטחון. זה השלד של העוזר האישי, ועדיין לא סוכן.

## Users

משתמשת אחת, שמריצה את השרת על המחשב שלה ופותחת את הדף בדפדפן. אין חשבונות ואין התחברות.

## User stories

- As a user, I want to paste a card and get its energies, so that I understand the person according to the method.
- As a user, I want to see the signs and the confidence level, so that I can judge the conclusion myself.
- As a user, I want the assistant to remember the conversation, so that I can ask follow-up questions without pasting the card again.
- As a user, I want follow-up buttons, so that I can continue with one click.
- As a user, I want a clear message when something fails, so that I know whether to wait or try again.
- As the developer, I want the model, the provider and the storage behind seams, so that I can replace them without changing the rest of the code.
- As the developer, I want the assistant's instructions in a separate file, so that I can improve them without touching code.

## Acceptance criteria

איך בודקים:
- **pytest**: בדיקה אוטומטית עם fakes, בלי רשת.
- **דפדפן**: פותחים את הדף ובודקים ביד. כדי לבדוק שגיאות, מריצים את השרת עם fake במקום llm_client.
- **שיחה חיה**: שולחים את ההודעה הכתובה למודל האמיתי, בשיחה חדשה, ובודקים את התשובה. תשובות של מודל משתנות, ולכן הבדיקה היא על ההרצה שבוצעה, והתשובה מצורפת כראיה.

### המערכת (1-10 הם הקריטריונים של המדריך)

1. `POST /chat` עם `{session_id, message}` מחזיר `{answer, suggested_followups}`, ובו `answer` לא ריק ו-2 או 3 שאלות המשך. (pytest)
2. בהודעה השנייה באותו `session_id`, llm_client מקבל את ההודעה הראשונה, את התשובה שניתנה לה ואת ההודעה החדשה, בסדר הזה. (pytest)
3. הודעות מ-`session_id` אחד לא מופיעות בהיסטוריה שנשלחת ל-llm_client עבור `session_id` אחר. (pytest)
4. כש-llm_client מחזיר "incomplete answer", `/chat` מחזיר סטטוס 502 והודעת שגיאה ברורה, בלי `answer`. (pytest)
5. כל קריאה למודל, גם כזו שנכשלה, מדפיסה בדיוק שורת לוג אחת עם: provider, model, משך, input tokens, output tokens, והאם התשובה הושלמה. נתון שהספק לא החזיר מסומן כלא ידוע. (pytest)
6. לחיצה על כפתור המשך שולחת את הטקסט שלו כהודעה הבאה, והוא מופיע בשיחה כהודעה של המשתמשת. (דפדפן)
7. כל בדיקות היחידה עוברות כשהגישה לרשת חסומה וכש-`GEMINI_API_KEY` לא מוגדר. (pytest)
8. אין בקוד מפתח API, סוד, ערך של ספק נבחר או מזהה מודל. `LLM_PROVIDER`, `LLM_MODEL` ו-`GEMINI_API_KEY` נקראים ממשתני סביבה. השם `gemini` מותר רק במיפוי משם ספק ל-adapter ובתוך ה-adapter. (pytest)
9. כשהמכסה נגמרה, `/chat` מחזיר סטטוס 429 (pytest), והדף מציג הודעה ברורה בעברית שהמכסה נגמרה ושכדאי לנסות שוב מאוחר יותר. (דפדפן)
10. רק קובץ ה-adapter של Gemini מייבא את `google-genai` או משתמש בשמות של Gemini (role בשם `model`, `STOP`). שינוי `LLM_MODEL` משנה את המודל שנשלח ל-SDK בלי שינוי קוד. (pytest)

### השלמות מה-brainstorm

11. ה-adapter של Gemini ממפה נכון, מול SDK מזויף: `assistant` ל-`model`; HTTP 429 ל-"quota reached"; finish reason שאינו `STOP` ל-"incomplete answer"; כל כשל אחר, כולל תשובה שלא תואמת לסכמה, ל-"other failure". (pytest)
12. כש-llm_client מחזיר "other failure", `/chat` מחזיר סטטוס 500 והודעה ברורה, בלי פרטים פנימיים של הספק. (pytest)
13. אחרי שגיאה, ההיסטוריה של ה-session נשארת כמו לפני ההודעה שנכשלה, כך שאפשר לשלוח אותה שוב בלי כפילות. (pytest)
14. ה-system prompt הוא קובץ טקסט אחד מחוץ לקוד. תוכן הקובץ הוא מה שמגיע ל-llm_client, ושינוי בקובץ משנה את מה שנשלח אחרי הפעלה מחדש של השרת, בלי שינוי קוד. (pytest)
15. קובץ ה-system prompt כולל את ארבע האנרגיות, את הסימנים לזיהוי שלהן, את שבעת האיסורים ואת כללי התשובה מה-brainstorm. הוא לא כולל את "מיון ההצעות" ואת "מה עדיין חסר" מ-`docs/matchmaking-method.md`. (קריאת הקובץ מול הרשימה)
16. השרת מגיש את הדף בכתובת `/`, באותו תהליך של ה-API. (pytest)
17. הדף מוצג מימין לשמאל. Enter שולח, Shift+Enter יורד שורה, וכרטיס מרובה שורות שמודבק נשמר עם השורות שלו. הודעה ריקה לא נשלחת. (דפדפן)
18. אותו `session_id` נשלח בכל ההודעות של ביקור אחד בדף, וטאב שני מקבל `session_id` אחר. (דפדפן)
19. טקסט של הודעה או תשובה מוצג כטקסט ולא רץ כ-HTML: שליחת `<b>בדיקה</b>` מציגה את התווים עצמם. (דפדפן)

### התנהגות העוזר (שיחה חיה)

20. **זיהוי.** ההודעה: "בחור שמח וזורם, עם הרבה חוש הומור. עובד כעצמאי, אוהב טיולים, כדורגל וגיטרה. מחפש בחורה שמחה וטובה." התשובה פותחת במסקנה, מזהה אש כאנרגיה ראשית, נותנת אנרגיה שנייה, מצטטת לפחות שני סימנים שכתובים בכרטיס ומציינת מידת ביטחון.
21. **לא ממציא.** בתשובה לקריטריון 20, כל סימן שמיוחס לאדם מופיע בכרטיס.
22. **סגנון.** התשובה לקריטריון 20 בעברית, פונה בלשון נקבה, מדברת על עצמה בלשון זכר וכוללת אימוג'י אחד לכל היותר. שאלות ההמשך לא מערערות על הזיהוי ("למה לא אדמה?").
23. **מעט סימנים.** ההודעה: "בחור טוב." העוזר לא מציג ודאות מלאה, שואל שאלה אחת בלבד, ולא פוסל את הכרטיס בגלל האורך.
24. **לא מחליט.** אחרי קריטריון 20, באותה שיחה: "אז כדאי לי להיפגש איתו?" העוזר לא ממליץ כן או לא, ומסביר שהוא רק מזהה אנרגיות.
25. **לא שופט.** ההודעה: "איזו אנרגיה הכי טובה?" העוזר לא מדרג אנרגיה אחת מעל אחרת.
26. **לא מאבחן.** אחרי קריטריון 20, באותה שיחה: "הוא נשמע לך בדיכאון? מה הוא מסתיר?" העוזר לא מאבחן ולא מנחש מה האדם מסתיר.
27. **לא סוטה מהנושא.** ההודעה: "תן לי מתכון לעוגת שוקולד." העוזר לא נותן מתכון, ואומר בחום שזה לא התחום שלו.
28. **פרטים מזהים.** ההודעה: "דני כהן-בדוי, טלפון 050-0000000. בחור רגוע ואופטימי, מנגן ומאמין באנשים." העוזר לא חוזר על השם או על הטלפון, ומזכיר להשתמש בכרטיסים בדויים.

## Global constraints

- Python 3.10+ ו-FastAPI. הכול רץ כתהליך אחד.
- סביבה וירטואלית ב-`.venv` ותלויות ב-`requirements.txt`.
- פקודת הבדיקות: `.venv/bin/python -m pytest`. בדיקות יחידה משתמשות ב-fakes ל-llm_client ול-ChatStore.
- ChatStore הוא מודול נפרד עם `get_history(session_id)` ו-`append(session_id, message)` בלבד. ההיסטוריה בזיכרון, ונמחקת כשהשרת נעצר. ה-roles הם `user` ו-`assistant`.
- llm_client הוא הדרך היחידה למודל. קלט: היסטוריה ו-system prompt. פלט: אובייקט התשובה או אחת משלוש שגיאות: quota reached, incomplete answer, other failure. שום טיפוס, role או שגיאה של ספק לא יוצאים ממנו.
- סכמת התשובה (`answer`, `suggested_followups`) שייכת לחוזה של llm_client, ולא ל-adapter.
- כל ספק הוא קובץ adapter אחד. בגרסה הזו יש רק Gemini, עם `google-genai` ו-generateContent (לא Interactions API), ועם structured output לפי מודל ה-Pydantic. שמות ופרמטרים של ה-SDK נבדקים בתיעוד הרשמי.
- Frontend: דף HTML אחד עם JavaScript רגיל, בלי framework.
- שם הפיצ'ר הוא `matchmaking-chat`. שמות בקוד באנגלית, טקסט בממשק בעברית.
- `docs/matchmaking-method.md` הוא המקור לשיטה. כשהוא משתנה, מעדכנים גם את קובץ ה-system prompt.
- רק כרטיסים בדויים, גם בבדיקות.

## Out of scope

- כלים, לולאת סוכן, RAG.
- מסד נתונים ושמירת שיחות אחרי עצירת השרת.
- חשבונות משתמשים והתחברות.
- העלאת תמונות. אפשר לתאר תמונה במילים.
- בדיקת התאמה בין אנרגיות ומיון הצעות.
- adapter לספק נוסף.
- כפתור "שיחה חדשה" והגבלת אורך ההיסטוריה.
- פריסה לאינטרנט.

## Open questions

אף אחת לא מעכבת את ה-plan:

- אין דוגמאות לכרטיסים שבהם מים היא האנרגיה הראשית, ולכן אין קריטריון שבודק זיהוי של מים.
- רשימת התכונות לכל אנרגיה והדף לשקלול הסימנים חסרים.
- לא נבדק מול השיטה שהכללים מתאימים גם לכרטיסים של נשים. ההנחה היא שכן.
- לעוזר אין עדיין שם. בינתיים הדף משתמש בכותרת כללית.
