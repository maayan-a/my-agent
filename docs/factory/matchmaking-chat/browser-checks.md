# Browser checks: matchmaking-chat

The browser criteria of `spec.md`, checked by the user by hand on 2026-12-29, in Chrome, on commit `dff9a00`. The server was `tests.fake_server`: the real page and app with a fake model, which repeats the message and adds its number in the conversation. The real model was not used.

"Pasted" and "screenshot" mean that the user sent the page's text or picture. "Reported" means that the user said it works, without sending the text.

## Results

All the checks passed, and nothing needed a fix.

| Criterion | Result | What was seen | Evidence |
|---|---|---|---|
| 6. Follow-up button | Passed | Clicking "מה מאפיין אנרגיית אש?" showed it as the user's message, followed by the answer with number 2 | Screenshot |
| 17. Right to left | Passed | The page is right to left | Screenshot |
| 17. Multi-line card | Passed | A made-up card of four lines kept its lines in the answer | Pasted |
| 17. Keys | Passed | Enter sends, Shift+Enter starts a new line, and Enter on an empty box sends nothing | Reported |
| 18. Number in one tab | Passed | 1, 2, 3, and then 4 and 5 after errors, so failed messages are not counted | 1-3 pasted, 4-5 reported |
| 18. Second tab | Passed | The second tab started at 1, and the first tab continued at 6 | Reported |
| 19. Text, not HTML | Passed | `<b>test</b>` came back with the characters themselves | Pasted |
| 9. Quota | Passed | `429` showed "המכסה נגמרה. כדאי לנסות שוב מאוחר יותר." | Pasted |
| 29. Other errors | Passed | `502` and `500` showed their messages, and a regular message was answered after each | Reported |
| 29. Server stopped | Passed | "לא התקבלה תשובה מהשרת. נסי לשלוח שוב בעוד רגע." | Pasted |
| 29. Server started again | Passed | Sending worked without refreshing the page, and the number started again at 1 | Reported |

## Not checked by the user

- A message of only spaces. In a one-off run of the page's script with a stub page, before the commit, it was not sent.
- Browsers other than Chrome.
