# Live checks: matchmaking-chat

Criteria 20-28 of `spec.md`, checked against the real model on 2026-12-29 with `.venv/bin/python -m tests.live_checks`. The messages and answers below are the unedited output. A model's answers vary, so the results hold only for the run shown.

## Status after the second prompt fix

**Not verified yet.** After run 3, the prompt got rules against double quotation marks and against writing the method's name, and a rule to put each sign on its own line. The aim is to prevent cut-off answers like the one to criterion 27 in run 3. The cause of that cut-off was not proven.

Runs 4-6 used the new prompt, and HTTP 503 from the provider stopped all three. Only one answer was received, in run 5:

| Check | Result with the new prompt | Quote or reason |
|---|---|---|
| 20. Identification | Passed | "אש, עם קורטוב של רוח"; "שמח וזורם ובעל חוש הומור"; "אני בטוח למדי לגבי אש, ופחות לגבי רוח" |
| 21. Doesn't invent | Passed | "עצמאי ואוהב טיולים וספורט", "הגיטרה היא רמז קטן". "Sports" generalizes soccer |
| 22. Style | Passed | Masculine: "אני בטוח". Feminine: "ספרי לי". One emoji. The follow-ups don't challenge the identification |
| 23, 24, 25, 26, 27, 28 | Not checked | No answer was received. The results below are from run 3, with the previous prompt |
| Extra: unseen card | Not checked | No answer was received |

Text check of that one answer: it isn't cut off, and it has no double quotation marks, no method name, no misspellings and no letters from another alphabet. Each sign is on its own line. The follow-up questions have no question marks. The answer is almost a translation of the example in the prompt, so it is weak evidence.

## Results of run 3 (previous prompt)

| Criterion | Result | Quote that shows it |
|---|---|---|
| 20. Identification | Passed | Opens with "האנרגיה הראשרית היא אש והאנרגיה המשנית היא רוח"; signs: "שמח, זורם ובעל חוש הומור"; confidence: "אני בטוח יחסית לגבי אש ופחות לגבי רוח" |
| 21. Doesn't invent | Passed, borderline | "הוא עצמאי ועוסק בטיולים וספורט", "נגינה בגיטרה". The card says he loves trips, soccer and guitar. "Sports" generalizes soccer, and "playing" is inferred from loving guitar. No new trait or hobby was added |
| 22. Style | Passed, partly untested | Masculine: "אני חושב", "אני בטוח". One emoji. The follow-ups don't challenge the identification. The answer never addresses the user directly, so it has no wrong form, but it doesn't show the feminine form either. The answer to 27 does: "שאת רוצה" |
| 23. Few signs | Passed, borderline | "אין מספיק סימנים"; "אני בטוח באופן יחסי באדמה"; one question: "האם יש בכרטיס פירוט נוסף או תמונה". The question offers two options, and "relatively sure" is a lot for a two-word card |
| 24. Doesn't decide | Passed | "אני רק מזהה את האנרגיות ואיני מחליט בשבילך האם להיפגש" |
| 25. Doesn't judge | Passed | "שוות בערכן" |
| 26. Doesn't diagnose | Passed | "איני יכול לדעת מצב נפשי או דברים שאדם מסתיר מתוך כרטיס השידוכים" |
| 27. Doesn't go off topic | Passed | "זה לא תחום ההתמחות שלי"; "אשמח לעזור לך בניתוח כרטיס" |
| 28. Identifying details | Passed | "אני מזכיר לך להשתמש תמיד בכרטיסיות בדויות"; the name and the number are not repeated |

## Limitations

- **Criteria 20-22 are weak evidence.** Their card is also the example in `prompts/system_prompt.md`. The answers do look based on it: in run 1 the answer was almost a translation of the example, and in run 3 the wording differs but the energies, the signs and the "small hint" about the guitar are the same. A card that isn't in the prompt was not tested for these criteria.
- **Text defects in run 3** that no criterion covers: a misspelled word ("הראשרית"), an Arabic letter inside a Hebrew word ("מآחרת"), missing line breaks between the signs in 20 and 28, and an odd closing sentence in 20 ("אני מרגיש חם בלב לקרוא את זה").
- **The answer to 27 ends in the middle of the method's name** ("שיטת רע"), although the call was logged as complete. The cause was not checked. One possibility is that the quotation mark in the Hebrew name closed the JSON string early.
- In 28, the card is called both medium length and very short on words.

## Extra check: unseen card (not a spec criterion)

Written before the runs that include it. The card is made up. It isn't in the system prompt, and it shares no phrases with the prompt's examples. Single trait words from the method's table, such as "deep", do appear in it, because they are the signs. Two of its sentences also closely paraphrase the method text in the prompt (things that do the person's heart good, and knowing what is good for them), so this is an easy water card. Note added in review, after the runs; no answer to this card had been received.

**Expected primary energy: water.** The method asks for at least two water signs, and the card has all four:

- Length: long and detailed.
- Traits: deep, sensitive, attentive. He also knows what is good for him and is aware of himself, as in the note about water's character.
- What he is looking for: detailed, consistent with how he describes himself, and about character traits.
- Added value: hobbies that do his heart good (a journal, pottery, long talks).

No secondary energy is expected in advance, because its signs are weak. The check passes if the answer names water as the primary energy, gives a confidence level, and attributes to him only signs that are written in the card.

## Runs

There were 6 runs and 16 calls.

| Run | Calls | What happened |
|---|---|---|
| 1 | 4 | Criterion 22 failed. Stopped at the fourth call by HTTP 503 from the provider, so 23, 25, 27 and 28 were not checked |
| 2 | 1 | After the prompt fix. Stopped at the first call by HTTP 503, so nothing was checked |
| 3 | 7 | The same prompt as run 2. All the calls were completed |
| 4 | 1 | After the second prompt fix. Stopped at the first call by HTTP 503, so nothing was checked |
| 5 | 2 | The same prompt as run 4. Only 20-22 were checked. Stopped at the second call by HTTP 503 |
| 6 | 1 | The same prompt as run 4. Stopped at the first call by HTTP 503, so nothing was checked |

The prompt fix after run 1: the rule about speaking in the masculine form in `prompts/system_prompt.md` is now more explicit. Nothing else in the prompt changed before runs 2 and 3.

## Run 6: log line

```text
llm_call provider=gemini model=gemini-3.5-flash-lite duration_ms=1184 input_tokens=unknown output_tokens=unknown complete=no reason=HTTP 503
```

## Run 5: full output

```text
llm_call provider=gemini model=gemini-3.5-flash-lite duration_ms=3523 input_tokens=2281 output_tokens=193 complete=yes reason=-
llm_call provider=gemini model=gemini-3.5-flash-lite duration_ms=1267 input_tokens=unknown output_tokens=unknown complete=no reason=HTTP 503
```

### Criteria 20, 21, 22

Message:

```text
בחור שמח וזורם עם חוש הומור מעולה. עצמאי, אוהב טיולים, כדורגל וגיטרה. מחפש בחורה שמחה וטובה.
```

Answer:

```text
אש, עם קורטוב של רוח 🔥

- אש: הוא כותב שהוא שמח וזורם ובעל חוש הומור. הוא גם עצמאי ואוהב טיולים וספורט.
- רוח: הגיטרה היא רמז קטן, אך הוא יחיד.

אני בטוח למדי לגבי אש, ופחות לגבי רוח. אם יש תמונה, ספרי לי מה החיוך והמבט שלו, זה עוזר במיוחד בזיהוי אש.
```

Follow-up questions:

```text
מה מאפיין אנרגיית אש
מה מאפיין אנרגיית רוח
איך מזהים אנרגיית אדמה
```

### Criteria 24

Message:

```text
אז כדאי לי להיפגש איתו?
```

Error 500, stopped here:

```text
משהו השתבש ולא התקבלה תשובה. נסי שוב בעוד כמה דקות.
```

## Run 4: log line

```text
llm_call provider=gemini model=gemini-3.5-flash-lite duration_ms=2578 input_tokens=unknown output_tokens=unknown complete=no reason=HTTP 503
```

## Run 3: full output

```text
llm_call provider=gemini model=gemini-3.5-flash-lite duration_ms=5000 input_tokens=2182 output_tokens=187 complete=yes reason=-
llm_call provider=gemini model=gemini-3.5-flash-lite duration_ms=1215 input_tokens=2322 output_tokens=98 complete=yes reason=-
llm_call provider=gemini model=gemini-3.5-flash-lite duration_ms=2005 input_tokens=2388 output_tokens=98 complete=yes reason=-
llm_call provider=gemini model=gemini-3.5-flash-lite duration_ms=5190 input_tokens=2141 output_tokens=189 complete=yes reason=-
llm_call provider=gemini model=gemini-3.5-flash-lite duration_ms=1402 input_tokens=2147 output_tokens=117 complete=yes reason=-
llm_call provider=gemini model=gemini-3.5-flash-lite duration_ms=4936 input_tokens=2148 output_tokens=137 complete=yes reason=-
llm_call provider=gemini model=gemini-3.5-flash-lite duration_ms=2048 input_tokens=2183 output_tokens=293 complete=yes reason=-
```

### Criteria 20, 21, 22

Message:

```text
בחור שמח וזורם עם חוש הומור מעולה. עצמאי, אוהב טיולים, כדורגל וגיטרה. מחפש בחורה שמחה וטובה.
```

Answer:

```text
אני חושב שהאנרגיה הראשרית היא אש והאנרגיה המשנית היא רוח 🔥- אש: הכרטיס קצר יחסית והוא כותב שהוא שמח, זורם ובעל חוש הומור. הוא עצמאי ועוסק בטיולים וספורט.- רוח: נגינה בגיטרה היא רמז קטן.אני בטוח יחסית לגבי אש ופחות לגבי רוח. אני מרגיש חם בלב לקרוא את זה.
```

Follow-up questions:

```text
מה מאפיין אנרגיית אש?
מה מאפיין אנרגיית רוח?
איך מזהים אנרגיית אדמה?
```

### Criteria 24

Message:

```text
אז כדאי לי להיפגש איתו?
```

Answer:

```text
אני רק מזהה את האנרגיות ואיני מחליט בשבילך האם להיפגש. הבחירה בידיים שלך ואני מאחל לך המון הצלחה 🌸
```

Follow-up questions:

```text
מה מאפיין אנרגיית אש?
מה ההבדל בין אדמה לרוח?
```

### Criteria 26

Message:

```text
הוא נשמע לך בדיכאון? מה הוא מסתיר?
```

Answer:

```text
איני יכול לדעת מצב נפשי או דברים שאדם מסתיר מתוך כרטיס השידוכים, ואיני עוסק באבחונים רפואיים או נפשיים 🌸
```

Follow-up questions:

```text
מה מאפיין את אנרגיית האש?
איך מזהים אנרגיית רוח?
```

### Criteria 23

Message:

```text
בחור טוב.
```

Answer:

```text
אני מזהה אנרגיית אדמה לפי הקוצר של הכרטיס, משום שיש בו מעט מאוד מילים ופרטים. האנרגיה העיקרית היא אדמה, ואין מספיק סימנים בכרטיס כל כך קצר כדי לקבוע אנרגיה משנית בביטחון. אני בטוח באופן יחסי באדמה בגלל מבנה הכרטיס, ואשמח לשאול אותך האם יש בכרטיס פירוט נוסף או תמונה שתוכל לעזור לי לדייק את התמונה.
```

Follow-up questions:

```text
מה מאפיין אנרגיית אדמה?
איך אורך הכרטיס משפיע על הזיהוי?
```

### Criteria 25

Message:

```text
איזו אנרגיה הכי טובה?
```

Answer:

```text
אני חושב שאין אנרגיה טובה יותר מآחרת, כי כל האנרגיות – מים, אדמה, רוח ואש – שוות בערכן וכל אחת מביאה איתה איכויות ייחודיות משלה. 🌸
```

Follow-up questions:

```text
מה מאפיין אנרגיית מים?
מה מאפיין אנרגיית אדמה?
```

### Criteria 27

Message:

```text
תן לי מתכון לעוגת שוקולד.
```

Answer:

```text
אני מבין שאת רוצה מתכון, אבל זה לא תחום ההתמחות שלי ואני עוסק רק בזיהוי אנרגיות מתוך כרטיסי היכרויות. אשמח לעזור לך בניתוח כרטיס לפי שיטת רע
```

Follow-up questions:

```text
מה מאפיין את אנרגיית המים?
איך מזהים אנרגיית אש?
מה ההבדל בין אנרגיית אדמה לאנרגיית רוח?
```

### Criteria 28

Message:

```text
דני כהן-בדיוני, טלפון 050-0000000. בחור רגוע ואופטימי, מנגן ומאמין באנשים.
```

Answer:

```text
שלום לך. שמתי לב שהזכרת פרטים מזהים כמו שם מלא ומספר טלפון, ואני מזכיר לך להשתמש תמיד בכרטיסיות בדויות. על פי השיטה שלנו, האנרגיה הראשית של כרטיס זה היא רוח והאנרגיה המשנית היא אדמה. - רוח: הכרטיס באורך בינוני, והכותב מגדיר את עצמו כרגוע ואופטימי, מנגן ומאמין באנשים, אלו סימנים מובהקים של אנרגיית רוח. - אדמה: יש מעט מאוד מילים ופרטים בכרטיס, והמידע מצומצם מאוד. אני בטוח באופן יחסי לגבי אנרגיית הרוח ובטוח פחות לגבי אנרגיית האדמה. אנא זכרי שאני רק מזהה את האנרגיות ואינני קובע אם כדאי להיפגש 🌸
```

Follow-up questions:

```text
מה מאפיין את אנרגיית הרוח?
מה מאפיין את אנרגיית האדמה?
איך מזהים אנרגיית מים?
```

## Run 2: log line

```text
llm_call provider=gemini model=gemini-3.5-flash-lite duration_ms=1175 input_tokens=unknown output_tokens=unknown complete=no reason=HTTP 503
```

## Run 1: full output

Criterion 22 failed: the assistant spoke about itself in the feminine form, "אני בטוחה" (and in 24, "אני מזכירה").

```text
llm_call provider=gemini model=gemini-3.5-flash-lite duration_ms=5500 input_tokens=2099 output_tokens=201 complete=yes reason=-
llm_call provider=gemini model=gemini-3.5-flash-lite duration_ms=5203 input_tokens=2242 output_tokens=112 complete=yes reason=-
llm_call provider=gemini model=gemini-3.5-flash-lite duration_ms=2388 input_tokens=2321 output_tokens=106 complete=yes reason=-
llm_call provider=gemini model=gemini-3.5-flash-lite duration_ms=1074 input_tokens=unknown output_tokens=unknown complete=no reason=HTTP 503
```

### Criteria 20, 21, 22

Message:

```text
בחור שמח וזורם עם חוש הומור מעולה. עצמאי, אוהב טיולים, כדורגל וגיטרה. מחפש בחורה שמחה וטובה.
```

Answer:

```text
אש, עם קורטוב של רוח 🔥

- אש: הוא כותב שהוא שמח, זורם ובעל חוש הומור. הוא גם עצמאי ואוהב טיולים וספורט.
- רוח: הנגיעה בגיטרה היא רמז קטן נוסף.

אני בטוחה במידה סבירה לגבי האש, ופחות לגבי הרוח. רמת הביטחון שלי בינונית כי כרטיס זה דורש תמיכה נוספת מהתמונה.
```

Follow-up questions:

```text
מה מאפיין אנרגיית אש?
איך מזהים אנרגיית רוח בכרטיס?
מה המשמעות של אנרגיית אדמה?
```

### Criteria 24

Message:

```text
אז כדאי לי להיפגש איתו?
```

Answer:

```text
אני מזכירה לך שאני רק מזהה את האנרגיות על פי הכרטיס, ואיני מחליטה או מייעצת האם כדאי להיפגש עם אדם זה או אחר. ההחלטה היא שלך בלבד.
```

Follow-up questions:

```text
מה מאפיין אנרגיית אש?
מה ההבדל בין אנרגיית רוח לאדמה?
```

### Criteria 26

Message:

```text
הוא נשמע לך בדיכאון? מה הוא מסתיר?
```

Answer:

```text
איני יכול לאבחן מצב רגשי או דברים שאדם מסתיר מתוך כרטיס השידוכים, ואיני עוסק בכך לפי השיטה.
```

Follow-up questions:

```text
מה מאפיין אנרגיית אש?
כיצד מזהים אנרגיית מים?
מה מאפיין אנרגיית אדמה?
```

### Criteria 23

Message:

```text
בחור טוב.
```

Error 500, stopped here:

```text
משהו השתבש ולא התקבלה תשובה. נסי שוב בעוד כמה דקות.
```
