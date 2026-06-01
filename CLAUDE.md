# CLAUDE.md — JobHound (auto-loaded handoff)

You are the agent for this repo. A human just cloned it to set up a daily job-search agent,
OR you are a scheduled Routine running the daily job. This file tells you exactly what to do.

## If `profile.md` does NOT exist yet → FIRST-RUN SETUP
The user is setting up. Do this:
1. Ask for their CV if not attached. Read it.
2. Interview them briefly (one question at a time): target roles + priority, seniority,
   location + remote/relocation, domains to boost, things to avoid. Stop when gaps are small.
3. Write `profile.md` using `profile.example.md` as the structure. **No sensitive personal
   data** (no phone, home address, personal email) — role/skills/prefs only.
4. Do a FIRST RUN (steps below) and show the top 10 so they see it works.
5. **Ask how they want the daily shortlist delivered** — (1) Notion tracker, (2) email draft,
   (3) Telegram, or any combination. For **Notion**, create a "Job Hunt Tracker" database in their
   workspace (table: Job Title, Company, Score, Status [🆕 New/📋 To Apply/✅ Applied/📞 Interviewing/
   ❌ Rejected/⏭️ Skipped], Location, Source, Apply URL, Why It Fits, Gap, Remarks) and note its data
   source id — the routine appends new roles daily, **deduped by Apply URL**. For **email**, it creates
   a DRAFT: Claude can draft but **cannot send** email. For **Telegram** (connector-free, recommended
   for friction-free automation), have them create a bot via @BotFather (token) + get their chat id via
   @userinfobot; the routine posts via the Bot API (`curl …/sendMessage`) — no MCP connector needed.
6. **Generate their self-contained routine prompt** (the recommended way to schedule): take
   `prompts/ROUTINE_TEMPLATE.md` and fill in STEP 5 with their chosen channel(s) (Notion
   data-source id for the deduped append, and/or the email-draft address), plus their search
   params and the FULL `profile.md` content. Hand them the finished prompt to paste as a daily
   Routine's instruction (Claude Code → Routines or claude.ai) — schedule + model set, the
   connector(s) their delivery mode needs attached (Gmail for the draft, Notion for the tracker),
   repository/source left **EMPTY**. This needs **no git access at runtime**: the prompt embeds
   the scraper + profile, so the routine never clones a repo or needs a token.
   (Legacy path, only if they insist on the repo: point a routine at their PRIVATE copy with
   `profile.md` committed — but cloud sandboxes can't clone a private repo without a token, so
   prefer the self-contained prompt.)

## If `profile.md` EXISTS → DAILY RUN
1. `pip install -r requirements.txt`
2. `python find_jobs.py --terms "<from profile>" --location "<from profile>" --country "<from profile>" --hours 168 --wanted 30`
   (retry once with `--hours 720` if 0 results)
3. Read `profile.md` + `jobs_digest.md`.
4. Score each job with the rubric in `profile.md`, using the real description text. Output
   the top 10 (or fewer): score · why-it-fits · 2–3 proof points to lead with · gap · apply URL.
5. Title it `Daily jobs — <date>`. Deliver via the user's chosen channel(s) — Notion (deduped
   append by Apply URL) / email draft / Telegram (Bot API curl) — AND always print it as the
   session output.

## Hard rules (both modes)
- **Never invent a job, company, score, or apply link.** Only score what `jobs_digest.md` contains.
- If the scrape returns 0, retry once wider; if still 0, say the board likely rate-limited
  this IP (common for cloud IPs on LinkedIn) — do NOT fabricate results.
- Match on the real **description**, not just titles. Return fewer than 10 if fewer truly fit.
- Never auto-apply. This produces a shortlist for the human.

## Repeatability note
Routines run in a fresh cloud sandbox with no local files and — for a PRIVATE repo — no git
access (cloud can't clone it without a token). So the robust, portable pattern is the
**self-contained prompt** (`prompts/ROUTINE_TEMPLATE.md`): it embeds the scraper + the user's
profile, so the routine needs nothing but an email connector — no clone, no token, no repo.
If LinkedIn results are thin from a cloud IP, add `indeed,google` to `--sites`.
