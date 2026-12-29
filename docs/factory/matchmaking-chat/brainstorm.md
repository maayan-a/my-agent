Status: approved

# Brainstorm: matchmaking-chat

## The idea

The first version of the personal assistant: a chat in the browser that remembers the conversation. You paste the text of a matchmaking card, and it identifies the person's energies according to the Re'em method (air, fire, water, earth). It is not an agent yet: no tools and no loop.

- **Goal:** helps me understand a person's energies from their matchmaking card, according to the fire-water-air-earth method.
- **Character and tone:** short, warm answers, in Hebrew.

## Architecture decisions (closed)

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

## Answers to the questions

### 1. How does the assistant know the method?

From the user's own materials, not from the model's general knowledge. Their summary is in `docs/matchmaking-method.md`. The deciding rule about length: an earth card is short. Water people are deep, feel what is good for them and what is not, and are aware of what is happening.

### 2. What does it give in the end?

Identification only: the primary energy, the secondary energy, the signs that led to them, and the confidence level. No compatibility check and no sorting of proposals.

### 3. What is it not allowed to do?

1. **Don't invent.** It relies only on what is written in the card and on the method, and shows which signs led to the conclusion.
2. **Don't present full certainty.** If there are too few signs, it says that it is unclear and asks one question that would help. A short card is also a sign of earth, so it doesn't reject a card only because of its length.
3. **Don't decide for the user** whether to meet. If asked, it explains that it only identifies energies.
4. **Don't judge people,** don't belittle, and don't present one energy as better than another.
5. **Don't diagnose** a mental or medical condition, or things the person is "hiding".
6. **Don't go off topic.** It answers other questions warmly, saying that this is not its field.
7. **Don't ask for identifying details.** If any were pasted, it doesn't repeat them and reminds the user to use made-up cards.

### 4. How does it answer?

- Opens with the conclusion, followed by the signs and the confidence level.
- Short answers, with one emoji at most.
- Addresses the user in the feminine form, and speaks about itself in the masculine form.
- Analyzes cards of men and of women by the same rules.
- The follow-up buttons are simple questions that continue the conversation, such as "What characterizes fire energy?". Not "why not" questions that challenge the identification, such as "Why not earth, if the card is short?".

An approved example of an answer (the assistant writes it in Hebrew), for a made-up card ("A happy, easygoing guy with a great sense of humor. Self-employed, loves trips, soccer and guitar. Looking for a happy, good girl."):

> **Fire, with a bit of air** 🔥
>
> - **Fire:** he writes that he is happy, easygoing and has a sense of humor. He is also independent, and loves trips and sports.
> - **Air:** the guitar is a small hint, but only one.
>
> I'm fairly confident about fire, and less about air. If there is a photo, tell me what his smile and his gaze are like, it helps especially with identifying fire.

## The chosen approach

**A separate instructions file for the assistant.** The system prompt is one text file, outside the code. It contains who the assistant is, how it speaks, what it is not allowed to do, and only the parts of the method that are needed for identification. `docs/matchmaking-method.md` remains the source.

**Why:** the instructions can be improved without touching code, and the assistant doesn't get parts that confuse it (sorting the proposals, what is missing). The price: when the method changes, two files are updated.

**What was not chosen:** sending the method file as is, and writing the instructions inside the code.

## Out of this version

- Uploading photos. A photo can be described in words.
- Checking compatibility between energies and sorting proposals.
- Cards of real people. On Gemini's free tier, Google may use what is sent, and people may read it. Only made-up cards are used.

## Open questions

None of them blocks the spec:

- There are no examples of cards where water is the primary energy.
- There is no full list of traits for each energy, and the page for weighing the signs is missing.
- The transcript talks about men's cards. The assumption that the same rules fit women was not checked against the method.
- The assistant has no name yet.
