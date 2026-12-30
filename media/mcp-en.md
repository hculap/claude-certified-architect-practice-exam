# The bot said goodbye. Where’s the refund?

[Watch in English](https://cdn.jsdelivr.net/gh/hculap/claude-certified-architect-practice-exam@media-cert-coach/media/cert-coach-mcp-en.mp4) · [Po polsku](mcp-pl.md) · [Set up the free MCP server](https://szymonpaluch.com/certified-ai-consultant-program/mcp)

A support agent writes “Let me know if there’s anything else.” The app treats that phrase as the end of the conversation. A refund tool call is still pending. The customer never gets their refund.

**What should drive the agent loop?**

- **A** · Read the API’s `stop_reason`.
- **B** · Match more farewell phrases.
- **C** · Add an iteration cap and count consecutive text-only replies.
- **D** · Classify the intent of each reply.

<details>
<summary>Check your answer</summary>

**A.** A polite message can arrive alongside a tool request. Expanding the list of phrases still leaves the request unhandled. An iteration limit can help contain a runaway loop, but it does not tell the app what work is pending.

In this example, `stop_reason` is `tool_use`. The client checks the request and its permissions, executes an authorized action and returns a `tool_result` for the next turn. The tool’s actual result tells you whether the refund succeeded.

[Stop reasons in the Messages API](https://platform.claude.com/docs/en/build-with-claude/handling-stop-reasons)

</details>

## Try a different question in your chat

[Connect the server](https://szymonpaluch.com/certified-ai-consultant-program/mcp) at `https://szymonpaluch.com/mcp`. Try this prompt in your chat.

> Give me an Architect quiz with practice_set. Wait for my choices before calling check_answers.

The first tool returns questions without the answer key. The second receives your answers for remote grading and explains the choices. A quiz summary can link to the author’s optional paid program.

Prefer to save your progress in a local file? [Set up Cert Coach](https://szymonpaluch.com/certified-ai-consultant-program/skill) or [watch a review session](https://cdn.jsdelivr.net/gh/hculap/claude-certified-architect-practice-exam@media-cert-coach/media/cert-coach-review.mp4).

Adapted from [Szymon Paluch’s original Architect practice question](https://github.com/hculap/claude-certified-architect-practice-exam/blob/v1.0.1/questions/ccar-f.md#question-1). The video shows an edited local replay with a fixed question and a sample answer. Your question can differ. The material is unofficial and independent of Anthropic. Prepared with AI assistance.

