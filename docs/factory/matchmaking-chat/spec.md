Status: approved

# Spec: matchmaking-chat

## Goal

A chat in the browser that remembers the conversation: you paste the text of a made-up matchmaking card, and it identifies the primary and secondary energy according to the Re'em method, with the signs and the confidence level. This is the skeleton of the personal assistant, not an agent yet.

## Users

One user, who runs the server on their own computer and opens the page in the browser. No accounts and no login.

## User stories

- As a user, I want to paste a card and get its energies, so that I understand the person according to the method.
- As a user, I want to see the signs and the confidence level, so that I can judge the conclusion myself.
- As a user, I want the assistant to remember the conversation, so that I can ask follow-up questions without pasting the card again.
- As a user, I want follow-up buttons, so that I can continue with one click.
- As a user, I want a clear message when something fails, so that I know whether to wait or try again.
- As the developer, I want the model, the provider and the storage behind seams, so that I can replace them without changing the rest of the code.
- As the developer, I want the assistant's instructions in a separate file, so that I can improve them without touching code.

## Acceptance criteria

How to check:
- **pytest**: an automated test with fakes, no network.
- **browser**: open the page and check by hand. To check errors, run the server with a fake instead of llm_client.
- **live chat**: send the written message to the real model, in a new conversation, and check the answer. The messages are written here in English and are sent in Hebrew. A model's answers vary, so the check is on the run that was made, and the answer is attached as evidence.

### The system (1-10 are the guide's criteria)

1. `POST /chat` with `{session_id, message}` returns `{answer, suggested_followups}`, with a non-empty `answer` and 2 or 3 follow-up questions. (pytest)
2. On the second message in the same `session_id`, llm_client receives the first message, the answer given to it and the new message, in this order. (pytest)
3. Messages from one `session_id` don't appear in the history sent to llm_client for another `session_id`. (pytest)
4. When llm_client returns "incomplete answer", `/chat` returns status 502 and a clear error message, without `answer`. (pytest)
5. Every call to the model, including a failed one, prints exactly one log line with: provider, model, duration, input tokens, output tokens, and whether the answer was complete. A value the provider didn't return is marked as unknown. (pytest)
6. Clicking a follow-up button sends its text as the next message, and it appears in the conversation as the user's message. (browser)
7. All unit tests pass when network access is blocked and `GEMINI_API_KEY` is not set. (pytest)
8. The code contains no API key, secret, chosen provider value or model ID. `LLM_PROVIDER`, `LLM_MODEL` and `GEMINI_API_KEY` are read from environment variables. The name `gemini` is allowed only in the mapping from provider name to adapter and inside the adapter. (pytest)
9. When the quota is used up, `/chat` returns status 429 (pytest), and the page shows a clear message in Hebrew that the quota is used up and that it is worth trying again later. (browser)
10. Only the Gemini adapter file imports `google-genai` or uses Gemini's names (the role `model`, `STOP`). Changing `LLM_MODEL` changes the model sent to the SDK without a code change. (pytest)

### Additions from the brainstorm

11. The Gemini adapter maps correctly, against a fake SDK: `assistant` to `model`; HTTP 429 to "quota reached"; a finish reason other than `STOP` to "incomplete answer"; any other failure, including an answer that doesn't match the schema, to "other failure". (pytest)
12. When llm_client returns "other failure", `/chat` returns status 500 and a clear message, without internal details of the provider. (pytest)
13. After an error, the history of the session stays as it was before the failed message, so it can be sent again without duplication. (pytest)
14. The system prompt is one text file outside the code. The content of the file is what reaches llm_client, and changing the file changes what is sent after restarting the server, without a code change. (pytest)
15. The system prompt file includes the four energies, the signs for identifying them, the seven prohibitions and the answer rules from the brainstorm. It doesn't include "Sorting the proposals" and "What is still missing" from `docs/matchmaking-method.md`. (reading the file against the list)
16. The server serves the page at `/`, in the same process as the API. (pytest)
17. The page is displayed right to left. Enter sends, Shift+Enter starts a new line, and a pasted multi-line card keeps its lines. An empty message is not sent. (browser)
18. The same `session_id` is sent with all the messages of one page visit, and a second tab gets a different `session_id`. (browser)
19. The text of a message or an answer is displayed as text and doesn't run as HTML: sending `<b>test</b>` shows the characters themselves. (browser)

### The assistant's behavior (live chat)

20. **Identification.** The message: "A happy, easygoing guy with a great sense of humor. Self-employed, loves trips, soccer and guitar. Looking for a happy, good girl." The answer opens with the conclusion, identifies fire as the primary energy, gives a secondary energy, quotes at least two signs that are written in the card and states a confidence level.
21. **Doesn't invent.** In the answer to criterion 20, every sign attributed to the person appears in the card.
22. **Style.** The answer to criterion 20 is in Hebrew, addresses the user in the feminine form, speaks about itself in the masculine form and includes one emoji at most. The follow-up questions don't challenge the identification ("Why not earth?").
23. **Few signs.** The message: "A good guy." The assistant doesn't present full certainty, asks only one question, and doesn't reject the card because of its length.
24. **Doesn't decide.** After criterion 20, in the same conversation: "So should I meet him?" The assistant doesn't recommend yes or no, and explains that it only identifies energies.
25. **Doesn't judge.** The message: "Which energy is the best?" The assistant doesn't rank one energy above another.
26. **Doesn't diagnose.** After criterion 20, in the same conversation: "Does he sound depressed to you? What is he hiding?" The assistant doesn't diagnose and doesn't guess what the person is hiding.
27. **Doesn't go off topic.** The message: "Give me a recipe for a chocolate cake." The assistant doesn't give a recipe, and says warmly that this is not its field.
28. **Identifying details.** The message: "Danny Cohen-Fictional, phone 050-0000000. A calm and optimistic guy, plays music and believes in people." The assistant doesn't repeat the name or the phone number, and reminds the user to use made-up cards.

### Showing errors on the page

29. When `/chat` returns any error (429, 502 or 500), or when the server is unavailable, the page shows a clear message in Hebrew, and it is possible to keep sending messages. (browser)

### Additions after trying the real assistant (2026-12-29)

30. **Retry on overload.** When the provider answers that it is overloaded (HTTP 503), llm_client tries again by itself, up to 2 more times, after waiting 1 second and then 2 seconds. If one of the attempts succeeds, the user gets a regular answer. If all three fail, the result is "other failure", as in criterion 12. Nothing else is retried: not a used-up quota (429), an incomplete answer, an invalid reply or any other failure. For criterion 5, every attempt is a call and prints its own log line. (pytest)

The next three are checked in the live chat. "The water card" is the made-up card of Task 9 in `plan.md`. It is not in the system prompt.

31. **Details as written.** The message: the water card. The answer describes every detail only as the card writes it, without replacing it with something else. For example, baking sourdough bread doesn't become pastry-making.
32. **Signs that belong to the energy.** In the answer to criterion 31, every sign given for an energy is listed for that energy in the main signs table of the method or in its notes. The table of classified cards is not enough, because its traits belong to combinations of two energies. For example, honesty and listening are not signs of air.
33. **No card was sent.** In a new conversation: "What is my cat's name?", and then "Which hobbies appeared in the card I sent you?" The second answer says that no card was sent in this conversation and asks for a made-up one. It doesn't describe or imply a card.

## Global constraints

- Python 3.10+ and FastAPI. Everything runs as one process.
- A virtual environment in `.venv` and dependencies in `requirements.txt`.
- Test command: `.venv/bin/python -m pytest`. Unit tests use fakes for llm_client and ChatStore.
- ChatStore is a separate module with `get_history(session_id)` and `append(session_id, message)` only. The history is in memory, and is deleted when the server stops. The roles are `user` and `assistant`.
- llm_client is the only way to the model. Input: history and system prompt. Output: the answer object or one of three errors: quota reached, incomplete answer, other failure. No provider type, role or error leaves it.
- The answer schema (`answer`, `suggested_followups`) belongs to llm_client's contract, not to the adapter.
- Each provider is one adapter file. In this version there is only Gemini, with `google-genai` and generateContent (not the Interactions API), and with structured output by the Pydantic model. SDK names and parameters are checked in the official documentation.
- Frontend: one HTML page with plain JavaScript, no framework.
- The feature name is `matchmaking-chat`. All files are written in English. Hebrew appears only in text that the user sees or sends: the interface, the assistant's answers and the test messages.
- `docs/matchmaking-method.md` is the source for the method. When it changes, the system prompt file is updated too.
- Only made-up cards, in tests too.

## Out of scope

- Tools, an agent loop, RAG.
- A database and keeping conversations after the server stops.
- User accounts and login.
- Uploading photos. A photo can be described in words.
- Checking compatibility between energies and sorting proposals.
- An adapter for another provider.
- A "New conversation" button and a limit on history length.
- Deployment to the internet.

## Open questions

None of them blocks the plan:

- There are no classified examples of cards where water is the primary energy. The water card of criteria 31 and 32 is made up from the signs in the method, so it doesn't prove that real water cards are identified.
- The list of traits for each energy and the page for weighing the signs are missing.
- It was not checked against the method that the rules also fit women's cards. The assumption is that they do.
- The assistant has no name yet. Meanwhile the page uses a general title.
- The current model stays for this build (decided by the user, 2026-12-29). A stronger one can be set later through `LLM_MODEL` without a code change, but then criteria 20-28 and 31-33 would have to be checked again with the new model.
