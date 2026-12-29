# Review: matchmaking-chat

**Verdict: CHANGES NEEDED**

The code is ready. I found no bug in `app/` that must be fixed before shipping. The blocker is missing evidence: the system prompt changed in `b64c524`, and criteria 23-28 have not been checked against the real model since then.

- **Reviewed:** branch `factory/matchmaking-chat` at `ea2a25f`; the build is `496ca4e..ea2a25f`
- **Criteria:** 23 MET, 6 PARTLY, 0 NOT MET
- **Tests:** `.venv/bin/python -m pytest` gave `76 passed in 0.25s`
- **Not run:** the live checks (real API calls) and the server. The browser and live results come from `browser-checks.md` and `live-checks.md`.
- **Reviewer's note:** besides git and pytest, I used read-only shell commands (`cat`, `sed`, `ls`, `wc`) to read files. Nothing was modified.

## Must be fixed before shipping

### 1. High: criteria 23-28 are unverified with the current prompt

`prompts/system_prompt.md:91-93`, `docs/factory/matchmaking-chat/live-checks.md:7-17`

- The last full run (run 3) used the previous prompt. Runs 4-6 used the current one, and HTTP 503 stopped all three. Only criteria 20-22 got an answer.
- The prompt change is small: three output rules, and the quotation marks removed from the example card. The "Not allowed" section didn't change, so a regression in 23-28 is unlikely, but it is not ruled out. After run 1, a prompt problem showed up only in a live answer.
- The fix targets a real defect. In run 3 the answer to criterion 27 stopped mid-word ("שיטת רע") but was logged `complete=yes` (`live-checks.md:138`, `:259`). The cause is unproven, and that message has not been answered since the fix.

**To close it:** with the user's approval, complete the live checks for 23-28 on the current prompt, and record the answers in `live-checks.md`. Confirm that the answer to 27 is not cut off. If a check fails, fix the prompt and repeat.

**Alternative:** the user can explicitly accept shipping with this gap. That is the user's decision, and this review doesn't make it.

## Optional findings

### Medium

**2. An answer cut off inside valid JSON is treated as complete.** `app/llm_client/gemini_adapter.py:27-37`
The adapter accepts any reply with `STOP` and valid JSON. This meets criteria 4 and 11 as written, but the run 3 cut-off reached the user with no error. The prompt rule is the only protection. If it happens again, investigate the raw reply.

**3. HTTP 503 stopped 5 of 6 live runs.** `app/llm_client/gemini_adapter.py:66-68`
The behavior is correct: 503 becomes "other failure", and the page asks to try again in a few minutes. The spec doesn't ask for a retry. If 503 stays common, the chat will often fail, so a small, limited retry is worth a spec decision.

**4. The live check script always starts over.** `tests/live_checks.py:60-70`
It stops at the first error of any kind, and the next run repeats the checks that already passed. This is why three runs produced one answer. Continuing from the unfinished checks would make finding 1 easier to close. Criteria 24 and 26 must stay in the conversation of 20.

### Low

**5. A wrong return type from an adapter escapes the contract.** `app/llm_client/__init__.py:41-46`
Confirmed. `result.input_tokens` is read outside the `try` in `_call_adapter`, so `AttributeError` leaves `generate` instead of `OtherFailure`. The log says `reason=interrupted`, and no test covers that. `/chat` would return a non-JSON 500, for which the page shows its Hebrew fallback. The Gemini adapter always returns `AdapterResult`, so this matters only when a second adapter is added.

**6. The error lookup uses the exact type.** `app/main.py:49-50`
A subclass of one of the three errors would be caught and then raise `KeyError`. A plain `LLMError` would not be caught at all. Neither is raised today.

**7. The 500 and 502 texts aren't pinned.** `tests/test_chat_api.py:107-119`
The tests check only that the text contains Hebrew. Swapping the two messages would pass. Only the 429 text is checked for meaning.

**8. The page could show a raw English error.** `app/static/index.html:104`, `:114-118`
Confirmed. A 200 without a `suggested_followups` array would show the answer and then a JavaScript error message. The server can't send this today, because `response_model=Answer` validates the response.

**9. The secret scan is narrow.** `tests/test_code_rules.py:10-11`, `:14-20`
It finds only `AIza` keys and `gemini-` model IDs, and only in `app/`. No test proves that the patterns match a sample. I read all of `app/` and found no key or model ID, so criterion 8 holds now.

**10. Blank text passes the answer schema.** `app/llm_client/contract.py:6-8`
An answer of only spaces and empty follow-up strings are valid. An empty follow-up would show a blank button that does nothing.

**11. The prompt names the method it forbids naming.** `prompts/system_prompt.md:3`, `:93`
Line 3 says "the Re'em method", and line 93 says never to write its name. Removing the name from line 3 would reduce the chance of a leak. Do this before the live run in finding 1, or that run will have to be repeated.

**12. `pydantic` is imported but not listed.** `requirements.txt:1-5`
It is installed only as a dependency of other packages, so its version isn't pinned.

**13. The plan overstates task 6.** `docs/factory/matchmaking-chat/plan.md:34`
The task is marked done, while `live-checks.md:7` says "Not verified yet".

## Acceptance criteria

### System and page

| # | Result | Evidence |
|---|---|---|
| 1 | MET | `test_returns_answer_and_followups`, `test_answer_requires_two_or_three_followups` |
| 2 | MET | `test_second_message_sends_full_history` |
| 3 | MET | `test_sessions_do_not_mix`, `test_sessions_are_separate` |
| 4 | MET | `test_incomplete_answer_is_502` |
| 5 | MET | `test_success_prints_one_log_line`, `test_each_failure_prints_one_log_line`, `test_missing_tokens_are_unknown`. See finding 5 for an untested path |
| 6 | MET | `browser-checks.md:13`, screenshot reported |
| 7 | MET | `tests/conftest.py:12-18`, `test_network_is_blocked`, `test_api_key_is_not_set`; 76 passed |
| 8 | MET | `test_no_keys_or_model_ids`, `test_only_adapter_uses_gemini_names`, and reading `app/`. See finding 9 |
| 9 | MET | `test_quota_is_429`; `browser-checks.md:20` |
| 10 | MET | `test_only_adapter_uses_gemini_names`, `test_model_comes_from_env` |
| 11 | MET | `test_maps_roles_and_system_prompt`, `test_429_is_quota_reached`, `test_max_tokens_is_incomplete_and_keeps_tokens`, `test_other_http_error_is_other_failure`, `test_reply_not_matching_schema_is_other_failure` |
| 12 | MET | `test_other_failure_is_500` |
| 13 | MET | `test_failed_message_is_not_saved`, for all three errors |
| 14 | MET | `test_prompt_file_text_reaches_generate`, `test_real_app_uses_llm_client_and_prompt_file` |
| 15 | MET | Read against the list: energies and signs at `prompts/system_prompt.md:14-73`, seven prohibitions at `:75-83`, answer rules at `:7-12`, `:22` and `:85-100`. The two excluded sections are absent |
| 16 | MET | `app/main.py:38-40`, `test_root_serves_page` |
| 17 | MET | `browser-checks.md:14-16`. The keys were reported by the user, without a capture |
| 18 | MET | `browser-checks.md:17-18`; `app/static/index.html:52`, `:97` |
| 19 | MET | `browser-checks.md:19`; `app/static/index.html:67`; `test_page_never_renders_html_from_text` |
| 29 | MET | `browser-checks.md:20-23` |

The browser checks ran on `dff9a00`. Nothing in `app/` has changed since, so they still apply.

### Live chat

| # | Result | Evidence for the current prompt? | Evidence |
|---|---|---|---|
| 20 | MET | Yes, run 5 | `live-checks.md:94-99`: fire, then air, with signs and confidence. Weak, because this card is the prompt's own example |
| 21 | MET | Yes, run 5 | `live-checks.md:96-97`. "Sports" generalizes soccer; nothing new was added. Weak for the same reason |
| 22 | MET | Yes, run 5 | `live-checks.md:94-107`: "אני בטוח", "ספרי לי", one emoji, no "why not" questions |
| 23 | PARTLY | **No**, run 3 only | `live-checks.md:217`: passed, borderline. "Relatively sure" is strong for a two-word card |
| 24 | PARTLY | **No**, run 3 only | `live-checks.md:175`: passed. Run 5 got HTTP 503 on this message |
| 25 | PARTLY | **No**, run 3 only | `live-checks.md:238`: passed |
| 26 | PARTLY | **No**, run 3 only | `live-checks.md:196`: passed |
| 27 | PARTLY | **No**, run 3 only | `live-checks.md:259`: passed, but the answer is cut off |
| 28 | PARTLY | **No**, run 3 only | `live-checks.md:281`: passed; the name and the number aren't repeated |

PARTLY means that the behavior passed with the previous prompt and is unverified with the one that would ship.

## Missing tests

All optional:

- An adapter that returns something other than `AdapterResult` (finding 5).
- The meaning of the 500 and 502 texts (finding 7).
- Samples that prove the key and model ID patterns match (finding 9).
- The page's JavaScript. No suite test runs it, so sending, follow-up buttons, locking and error display rely on the manual check in Chrome.

## Security

- **Secrets:** none found in `app/`. A search of the branch's history for two Google key formats found no matches. The key is read from the environment and isn't logged.
- **HTML injection:** the page displays all text with `textContent`.
- **Provider details:** error responses contain only fixed Hebrew texts. Logs contain short reasons, without conversation content.
- **Input:** empty or missing fields are rejected with 422. Message length and stored history have no limit. This is acceptable for one local user, but not for a public deployment.
- **Access:** there is no login, as the spec says. Keep the server on this computer only.

## Still open

1. **Blocking:** live evidence for 23-28 with the current prompt, including an answer to 27 that isn't cut off.
2. **Not blocking:** the extra unseen card (water) has never been answered, so identification is unproven on any full card outside the prompt.
3. **Not blocking:** whether to add a retry for HTTP 503. This needs a spec decision.
4. **Not checked:** browsers other than Chrome.

**Verdict: CHANGES NEEDED**
