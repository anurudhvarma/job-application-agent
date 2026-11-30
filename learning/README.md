# Job Application Agent: Learn-as-you-build guide

## The plan

| Step | What gets built | Concept you learn |
|---|---|---|
| **1 (now)** | Triage agent: reads jobs you saved from LinkedIn, scores the fit, logs them to `tracker.csv` | The agent loop, tools, system prompts |
| 2 | Browser tools: open a LinkedIn job in *your* logged-in browser, read it, follow "Apply" to the company site | Browser automation (Playwright) |
| 3 | Form filler: on the company career page, read the form, fill it from `profile.json`, upload your resume, **stop before Submit** | Turning a web page into something the model can act on |
| 4 | Tailored answers: "Why us?" and cover letters drafted from the job and your real experience | Prompting with guardrails |
| 5 | Pipeline: paste 20 URLs, it works through them, and the tracker shows what still needs review | Batching, logging, recovering from errors |

### About LinkedIn
- **Searching**: you do it yourself on LinkedIn (filters, alerts, "Save" button). It takes 5 minutes, and your filters are better than any bot's.
- **Reading postings**: Step 2 opens each job URL *you* give it, at human speed, in your own browser. Avoid mass scraping (hundreds of pages, run on a schedule). LinkedIn's terms forbid it and it does detect bots, which can get your account restricted.
- **Easy Apply**: skipped. We only follow "Apply on company website".

---

## Setup (one time, about 10 minutes)

**1. Open a terminal in this folder**, then create a virtual environment (a private box of Python packages for this project):
```powershell
python -m venv .venv
```
```powershell
.\.venv\Scripts\Activate.ps1
```
If PowerShell blocks the script, run this once and try again: `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned`

**2. Install the Anthropic library:**
```powershell
python -m pip install -r requirements.txt
```

**3. Get an API key** at https://console.anthropic.com → API Keys (add a few dollars of credit), then save it as an environment variable. Type it yourself, and never put it in code or share it:
```powershell
setx ANTHROPIC_API_KEY "paste-your-key-here"
```
Close and reopen the terminal afterwards (`setx` only affects new terminals), then activate the environment again.

**4. Your profile** is read from `../profile/profile.md` (shared with the job-apply skill).

**5. Run it:**
```powershell
python agent_step1.py
```
It processes `jobs/example_job.txt`. Then copy real LinkedIn postings (select the job text, copy it, and save it as `jobs/company-role.txt`) and run it again.

---

## What happens behind the scenes

### The core idea
The model (Claude) is a **text-in, text-out** function running on Anthropic's servers. It can't open files, click buttons or browse the web. All it can do is reply with text, or with a structured request such as *"please run `read_job` with `filename='example_job.txt'`"*.

**Your Python program** is the part that actually does things. An "agent" is your program and the model taking turns:

```
 your program                                       Anthropic API (Claude)
 ────────────                                       ──────────────────────
 messages = [task]
 ── POST /v1/messages (system + tools + messages) ──►  reads everything, decides
 ◄─────── stop_reason="tool_use", call list_jobs() ──
 runs list_jobs() locally
 appends the result to messages
 ── POST /v1/messages (whole history again) ────────►  decides next step
 ◄─────── tool_use: read_profile(), read_job(...) ──
 runs them, appends the results
 ── POST ... ───────────────────────────────────────►
 ◄─────── tool_use: save_to_tracker(...) ──────────
 writes the CSV row
 ── POST ... ───────────────────────────────────────►
 ◄─────── stop_reason="end_turn", "Here's a summary…"
 done
```

### What's in each request
Every call to `client.beta.messages.create(...)` is an HTTPS request to `api.anthropic.com` with:

| Field | In our code | Purpose |
|---|---|---|
| `model` | `claude-opus-5-5` | Which model does the thinking |
| `system` | `SYSTEM_PROMPT` | Standing instructions: the agent's role and rules |
| `tools` | `TOOLS` | A menu: each tool's name, description and input schema (JSON Schema) |
| `messages` | the growing list | The full conversation so far |
| `max_tokens` | 16000 | Upper limit on the length of the reply |

The model **never sees your Python code**, only the tool *descriptions*. If a description is vague, the model will misuse the tool. Writing good tool descriptions and system prompts is most of the work in building agents.

### What's in a response
- `content`: a list of blocks: `text` (talking), `tool_use` (with an `id`, a `name` and an `input` dict) and `thinking` (its private reasoning, sent back unchanged).
- `stop_reason`: why it stopped. `tool_use` means "run these and tell me the results", `end_turn` means "I'm finished", and `refusal` means it declined.

### Memory
The API is **stateless**: it remembers nothing between requests. The `messages` list *is* the agent's memory, so we re-send the whole thing every time. As a result each step costs a bit more than the last, and very long sessions eventually need trimming.

### Tool results
Each `tool_result` carries the `tool_use_id` of the request it answers, so the model knows which output belongs to which call. If a tool crashes, we send the error back with `is_error: true` instead of crashing the program. The model reads the error and usually corrects itself (for example, by fixing a misspelled filename).

### Safety rails already in the code
- `max_steps`: stops the agent if it gets stuck in a loop and starts burning money.
- `read_job` only reads files inside `jobs/`. Treat whatever the model asks for as untrusted input.
- The system prompt says "never invent experience". In Step 3 we'll add a rule in code (not just in the prompt) that the Submit button is never clicked automatically.
- `fallbacks="default"`: if the main model declines a request, Anthropic retries it on a fallback model. This is a beta feature, so you can remove those two lines if you prefer.

### Cost
Each step sends the whole history again, so a 6-step run on the example job is a few thousand tokens, roughly a few cents on Opus. Set `MODEL = "claude-haiku-5-5"` to make it about 40× cheaper, which works well for simple triage.

---

## Exercises (to learn before Step 2)
1. Run it and match each printed `step` to the diagram above.
2. Add a `print(response.usage)` after the API call to see the token counts for each step.
3. Add a new tool, `already_in_tracker(company, title)`, so the agent skips duplicates. You need: a function, an entry in `TOOL_FUNCTIONS`, a definition in `TOOLS`, and one sentence in the system prompt.
4. Make a tool description deliberately vague and watch how the model's behavior changes.
