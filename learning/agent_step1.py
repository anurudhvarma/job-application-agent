"""
STEP 1 - Your first agent: a "job triage" agent.

What it does:
  1. You copy a job description from LinkedIn into a .txt file in the jobs/ folder.
  2. The agent reads your profile, reads the job, decides how well you fit,
     and saves a row to tracker.csv.

Why start here: this file contains the WHOLE agent loop with nothing hidden.
Later steps reuse this exact loop - we only add more tools (open a browser,
fill a field, upload a resume...).

Run it:
    python agent_step1.py
"""

import csv
import json
from datetime import date
from pathlib import Path

import anthropic

# ---------------------------------------------------------------------------
# 0. Setup
# ---------------------------------------------------------------------------
# The client reads your API key from the ANTHROPIC_API_KEY environment variable.
# Never paste the key into this file.
client = anthropic.Anthropic()

MODEL = "claude-opus-5-5"  # the "brain". Swap to "claude-haiku-5-5" to make runs much cheaper.
HERE = Path(__file__).parent
JOBS_DIR = HERE / "jobs"
TRACKER = HERE / "tracker.csv"


# ---------------------------------------------------------------------------
# 1. TOOLS - plain Python functions. The model can't run code itself;
#    it can only ASK us to run one of these, and we send back the result.
# ---------------------------------------------------------------------------
def read_profile() -> str:
    """Return the candidate's profile (resume facts) as text."""
    return (HERE.parent / "profile" / "profile.md").read_text(encoding="utf-8")


def list_jobs() -> str:
    """List job posting files waiting in the jobs/ folder."""
    files = sorted(p.name for p in JOBS_DIR.glob("*.txt"))
    return json.dumps(files) if files else "No job files found."


def read_job(filename: str) -> str:
    """Return the full text of one job posting."""
    path = (JOBS_DIR / filename).resolve()
    # Safety: only allow files inside jobs/ (the model could ask for "../secret.txt").
    if JOBS_DIR.resolve() not in path.parents:
        return "Error: you may only read files inside the jobs/ folder."
    if not path.exists():
        return f"Error: {filename} does not exist."
    return path.read_text(encoding="utf-8")


def save_to_tracker(company: str, title: str, fit_score: int, reason: str,
                    apply_url: str = "") -> str:
    """Append one row to tracker.csv."""
    new_file = not TRACKER.exists()
    with TRACKER.open("a", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        if new_file:
            writer.writerow(["date", "company", "title", "fit_score", "reason", "apply_url", "status"])
        writer.writerow([date.today().isoformat(), company, title, fit_score, reason, apply_url, "to_apply"])
    return f"Saved {company} - {title} to tracker."


# Map the names the model uses -> the Python function that runs.
TOOL_FUNCTIONS = {
    "read_profile": read_profile,
    "list_jobs": list_jobs,
    "read_job": read_job,
    "save_to_tracker": save_to_tracker,
}

# ---------------------------------------------------------------------------
# 2. TOOL DEFINITIONS - what we TELL the model about each tool.
#    The model only ever sees these descriptions + JSON schemas, never the code.
#    Good descriptions = the model uses tools correctly. This is most of
#    "agent engineering".
# ---------------------------------------------------------------------------
TOOLS = [
    {
        "name": "read_profile",
        "description": "Read the candidate's profile: contact info, experience, skills, preferences.",
        "input_schema": {"type": "object", "properties": {}, "required": []},
    },
    {
        "name": "list_jobs",
        "description": "List the job posting files that are waiting to be reviewed.",
        "input_schema": {"type": "object", "properties": {}, "required": []},
    },
    {
        "name": "read_job",
        "description": "Read the full text of one job posting file returned by list_jobs.",
        "input_schema": {
            "type": "object",
            "properties": {"filename": {"type": "string", "description": "e.g. 'example_job.txt'"}},
            "required": ["filename"],
        },
    },
    {
        "name": "save_to_tracker",
        "description": "Save a reviewed job to the application tracker. Call once per job.",
        "input_schema": {
            "type": "object",
            "properties": {
                "company": {"type": "string"},
                "title": {"type": "string"},
                "fit_score": {"type": "integer", "description": "1 (poor fit) to 10 (excellent fit)"},
                "reason": {"type": "string", "description": "One sentence explaining the score."},
                "apply_url": {"type": "string", "description": "Company apply link if the posting contains one, else empty."},
            },
            "required": ["company", "title", "fit_score", "reason"],
        },
    },
]

# The SYSTEM PROMPT is the agent's job description / standing instructions.
SYSTEM_PROMPT = """You help a job seeker triage job postings.
For every job file: read the candidate profile, read the job, judge the fit honestly
(required skills, years of experience, location/visa, seniority), then save it to the tracker.
Only use facts from the profile - never invent experience the candidate does not have.
When every job is saved, reply with a short summary table of what you saved."""


# ---------------------------------------------------------------------------
# 3. THE AGENT LOOP - this is the "agent". Everything else is setup.
# ---------------------------------------------------------------------------
def run_agent(task: str, max_steps: int = 20) -> None:
    # `messages` is the agent's entire memory. The API is stateless: every
    # request re-sends the whole conversation so far.
    messages = [{"role": "user", "content": task}]

    for step in range(1, max_steps + 1):
        print(f"\n--- step {step}: asking the model what to do next ---")

        response = client.beta.messages.create(
            model=MODEL,
            max_tokens=16000,
            system=SYSTEM_PROMPT,
            tools=TOOLS,
            messages=messages,
            # If the model declines a request, automatically retry on a fallback model.
            betas=["server-side-fallback-2026-07-01"],
            fallbacks="default",
        )

        # Always record what the model said (including its tool requests) in memory.
        messages.append({"role": "assistant", "content": response.content})

        # stop_reason tells us WHY the model stopped talking:
        #   "tool_use" -> it wants us to run tool(s)
        #   "end_turn" -> it thinks the task is finished
        if response.stop_reason == "refusal":
            print("The model declined this request.")
            return
        if response.stop_reason == "end_turn":
            for block in response.content:
                if block.type == "text":
                    print("\n=== AGENT FINISHED ===\n" + block.text)
            return
        if response.stop_reason != "tool_use":
            print(f"Stopped unexpectedly: {response.stop_reason}")
            return

        # Run every tool the model asked for, and collect the results.
        tool_results = []
        for block in response.content:
            if block.type == "text" and block.text.strip():
                print(f"model says: {block.text}")
            if block.type != "tool_use":
                continue

            print(f"model calls: {block.name}({json.dumps(block.input)})")
            try:
                output = TOOL_FUNCTIONS[block.name](**block.input)
                is_error = False
            except Exception as e:  # report errors back so the model can recover
                output, is_error = f"Tool failed: {e}", True
            print(f"   -> {output[:120]}{'...' if len(output) > 120 else ''}")

            tool_results.append({
                "type": "tool_result",
                "tool_use_id": block.id,  # links this result to the request
                "content": output,
                "is_error": is_error,
            })

        # Send all results back in ONE user message, then loop again.
        messages.append({"role": "user", "content": tool_results})

    print("Hit max_steps - stopping so the agent can't loop forever.")


if __name__ == "__main__":
    run_agent("Review every job posting in the jobs folder and add each one to the tracker.")
