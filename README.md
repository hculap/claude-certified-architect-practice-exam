# Claude Certified Architect – Foundations: Free Practice Exam (60 Questions)

A free, unofficial **Claude Certified Architect practice exam** for the Anthropic **Claude Certified Architect – Foundations** certification (exam code **CCAR-F**): 60 original single-answer questions across all six exam scenarios, each with an explanation. Take it as a CCA Foundations mock exam in the browser, read the [whole question bank in Markdown](questions/ccar-f.md), or download it as a PDF.

**About the format.** [Anthropic’s December 2026 CCAR-F guide](https://cc.sj-cdn.net/instructor/34hhd92iyp94a0gtbr15cy5jk/public/1796944047/Claude+Certified+Architect+-+Foundations+Exam+Guide+%28v1.2%29.pdf) describes multiple-choice questions based on four of six scenarios. This mock covers all six with a single correct answer per question. Use the 120-minute timer to practise pacing. The mock uses its own scoring formula.

> **Unofficial practice material.** This project is not affiliated with, endorsed by, or sponsored by Anthropic. All questions are original, written from the publicly available exam guide. See [Disclaimer](#disclaimer).

## Study with a coach in your AI agent

**Cert Coach** is a free skill that turns Claude Code, Codex, Grok Build (formerly Cursor) and other agents into a study coach for **all five Claude certification exams**:

- **Topics:** notes for every topic of the current exam guides, with links to Anthropic's own pages.
- **Questions:** 340 original practice questions. You answer first, then see the key and the explanation.
- **Weak spots:** a 10-question diagnostic, then practice weighted towards the domains you get wrong. Missed questions come back.
- **Plan:** a day-by-day plan up to your exam date.
- **Progress** is saved where your agent runs. The Python script runs locally without network access. On shared machines, set `CERT_COACH_HOME` to a private folder.

[Install Cert Coach in your agent](https://szymonpaluch.com/certified-ai-consultant-program/skill) with the following command. This method needs Git and Node.js 22.20 or newer.

```bash
npx skills add hculap/claude-certified-architect-practice-exam --skill cert-coach
```

Or as a Claude Code plugin, which needs Git but not Node.js:

```
/plugin marketplace add hculap/claude-certified-architect-practice-exam
/plugin install cert-coach@cert-coach
```

On claude.ai (any plan, with code execution turned on), download `cert-coach.zip` from the [latest release](https://github.com/hculap/claude-certified-architect-practice-exam/releases/latest) and add it under **Plugins → Add → Upload plugin**. Files there may not survive until your next chat, so ask the coach to export your progress at the end and give it the file next time.

Then say what you need:

> Quiz me for the Claude Certified Developer exam
>
> Make me a study plan for CCAR-F, my exam is on 20 January
>
> Teach me domain 2 of the Architect Professional exam

The [local script](skills/cert-coach/scripts/coach.py) needs Python 3.8 or newer. For practice in chat without Python, [connect the MCP server](https://szymonpaluch.com/certified-ai-consultant-program/mcp).

[Watch a local review session](https://cdn.jsdelivr.net/gh/hculap/claude-certified-architect-practice-exam@ee808cdab0ce887b343bea9dd6c4744747ff6013/media/cert-coach-review.mp4) or try the refund question in [English](https://github.com/hculap/claude-certified-architect-practice-exam/blob/580c7bdd33920e67a3c2d47e541c75c51ede20df/media/mcp-en.md) or [Polish](https://github.com/hculap/claude-certified-architect-practice-exam/blob/580c7bdd33920e67a3c2d47e541c75c51ede20df/media/mcp-pl.md). You can check your answer on GitHub before connecting the MCP server.

**What you may see after a set.** Cert Coach is free. When you finish a set and have answered at least five questions, the summary can include a link to Szymon Paluch’s optional paid program, at most once a day per progress file. Ask the coach to hide it, or run `python3 /path/to/skills/cert-coach/scripts/coach.py quiet` in the same working directory with the same `CERT_COACH_HOME` setting you used for practice. You can practise without joining.

## Try it online

**▶ [Take the practice exam](https://szymonpaluch.com/claude-certified-architect-practice-exam)**: free, no account, runs in your browser.

Related reading:

- [Claude Certified Architect exam questions and answers](https://szymonpaluch.com/blog/posts/claude-certified-architect-practice-questions): three sample questions worked through, with the traps and study sources
- [Claude Certified Architect Foundations: my exam experience](https://szymonpaluch.com/blog/posts/claude-certified-architect-exam), the author's account of the exam day

## Choose a free practice exam

The downloadable app here is an earlier version of the Architect – Foundations mock. The current browser versions below include study mode, a timed attempt and a breakdown by domain. You can see your answers and explanations without an account.

| Path | Foundations | Professional |
|---|---|---|
| Associate | [CCAO-F](https://szymonpaluch.com/claude-certified-associate-practice-exam) | — |
| Developer | [CCDV-F](https://szymonpaluch.com/claude-certified-developer-practice-exam) | [CCDV-P](https://szymonpaluch.com/claude-certified-developer-professional-practice-exam) |
| Architect | [CCAR-F](https://szymonpaluch.com/claude-certified-architect-practice-exam) | [CCAR-P](https://szymonpaluch.com/claude-certified-architect-professional-practice-exam) |

[Compare the practice exams](https://szymonpaluch.com/claude-certification-practice-exams) to choose a starting point.

### Study with other consultants

Already shipped an LLM project? Szymon Paluch runs the [Certified AI Consultant Program](https://szymonpaluch.com/certified-ai-consultant-program?utm_source=github&utm_medium=readme&utm_campaign=cac-practice-community&utm_content=exam-repo), a paid membership with live sessions, extra practice sets and a private Discord. Applying is free. Members pay after acceptance, and exam fees are separate.

## The question bank

- **[questions/ccar-f.md](questions/ccar-f.md)**: all 60 questions grouped by domain, with the scenario, the options, the correct answer and its explanation. Answers are folded, so you can try each question first. Where an explanation names a wrong option by its letter, that sentence is shown as "Why B is wrong".
- **[PDF](https://szymonpaluch.com/downloads/claude-certified-architect-foundations-practice-questions.pdf)** — Architect Foundations practice questions with answers and explanations, no form to fill in.
- **Practise in chat over MCP** with Claude, Claude Code or Codex. Ask for a practice set without the answers, then submit your choices for grading. The remote server receives your choices and returns explanations. It needs no server account or API key.

`questions/ccar-f.md` and the question data in `index.html` (`window.EXAM_DATA`) are both written from the JSON bank behind the online exam, so do not edit either by hand. To regenerate them, or to check that they still match the bank:

```bash
node scripts/sync-bank.mjs path/to/cca-mock-exam.json          # rewrite both files
node scripts/sync-bank.mjs path/to/cca-mock-exam.json --check  # exit 1 if either differs
```

The script needs Node.js and nothing else, and refuses a bank with an empty stem, explanation or option, or an answer index out of range. In the Markdown, each explanation keeps its own sentences in their original order; the script adds headings and, where a sentence names a wrong option by its letter, a "Why B is wrong" label.

## What's inside the app

- **60 original single-answer questions**, framed in production scenarios and spread across the five domains in proportion to their published weights.
- **Study mode**: pick an answer (switch freely), then hit **Check answer** to reveal the explanation. The timer pauses while you read.
- **Exam mode**: timed practice. No feedback until you submit, and the timer runs the whole time.
- **Score on a 100–1000 scale**, computed as `100 + 900 × (correct ÷ total)`, with 720 as a practice reference. It is not Anthropic's scoring method or a prediction of your result.
- **Per-domain breakdown**: see which of the five domains needs more work.
- **Review with explanations**: every question explains why the right answer is right and the distractors are wrong.
- **Resume anytime**: progress is saved in `localStorage`, so you can close the tab and pick up where you left off.

## Domains

| Domain | Name | Weight | Questions here |
|--------|------|--------|----------------|
| D1 | Agentic Architecture & Orchestration | 27% | 16 |
| D2 | Tool Design & MCP Integration | 18% | 11 |
| D3 | Claude Code Configuration & Workflows | 20% | 12 |
| D4 | Prompt Engineering & Structured Output | 20% | 12 |
| D5 | Context Management & Reliability | 15% | 9 |

## Run locally

No build step, no dependencies, no server:

```bash
git clone https://github.com/hculap/claude-certified-architect-practice-exam.git
cd claude-certified-architect-practice-exam
open index.html   # or just double-click it
```

Everything (questions, scoring, timer, UI) is a single self-contained HTML file. It makes zero network requests.

## Who made this

[Szymon Paluch](https://szymonpaluch.com), AI engineer and consultant. I wrote these questions while preparing for the exam, then passed it on 2026-07-15 with a scaled score of **833/1000** (pass mark: 720). The questions here are the ones I built to test myself, cleaned up and verified afterwards.

## Disclaimer

This is **unofficial practice material**. It is not affiliated with, endorsed by, or sponsored by Anthropic. All questions are original work, written from the publicly available exam guides. They are not leaked, copied or reconstructed items from Anthropic's exam. Practising here does not guarantee any exam outcome. "Claude" is a trademark of Anthropic.

## License

Code, `questions/ccar-f.md` and `index.html`: [MIT](LICENSE). The coach's data in `skills/cert-coach/data`: [CC BY-NC 4.0](skills/cert-coach/data/LICENSE). © 2026 Szymon Paluch
