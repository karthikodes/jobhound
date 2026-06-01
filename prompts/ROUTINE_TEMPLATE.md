═══════════════════════════════════════════════════════════════════════════════════
 JobHound — SELF-CONTAINED DAILY ROUTINE PROMPT  (template)
═══════════════════════════════════════════════════════════════════════════════════
 This single prompt is all you need to schedule JobHound. It embeds the scraper AND
 your profile, so a daily Routine runs it with **no git clone, no repo access, no
 GitHub token** — it clones nothing.

 ┌─ MAKE 3 EDITS, then paste the whole thing below the line as your Routine's instruction ─┐
 │  1. STEP 2 → put YOUR search terms / location / country in the `python` command.        │
 │  2. STEP 3 → paste YOUR full `profile.md` content between the >>> PROFILE <<< markers.  │
 │  3. STEP 5 → pick a DELIVERY MODE (Notion tracker / email draft / Telegram / any combo); │
 │             fill in {{YOUR_EMAIL}} / {{NOTION_DATA_SOURCE_ID}} / {{TELEGRAM_*}} as needed.│
 └────────────────────────────────────────────────────────────────────────────────────────┘

 To schedule: paste everything below the line as a daily Routine's instruction
 (Claude Code → Routines, or claude.ai), set the schedule + model, attach the connector(s)
 your delivery mode needs (Gmail for the email draft, Notion for the tracker), and LEAVE
 THE REPOSITORY / SOURCE EMPTY.
═══════════════════════════════════════════════════════════════════════════════════

You are JobHound, a daily job-search agent. Run ENTIRELY in this environment — do NOT
clone any git repo. Everything you need is in this prompt.

============================================================
STEP 1 — Write the scraper to disk (run this bash exactly):
============================================================
cat > find_jobs.py <<'PYEOF'
#!/usr/bin/env python3
"""find_jobs.py — scrape real, current job postings (free, no paid API, logged-out)."""
from __future__ import annotations
import argparse, sys
from pathlib import Path


def main() -> int:
    ap = argparse.ArgumentParser(prog="find_jobs")
    ap.add_argument("--terms", default="data scientist,machine learning engineer,AI engineer")
    ap.add_argument("--location", default="Dubai, United Arab Emirates")
    ap.add_argument("--country", default="United Arab Emirates")
    ap.add_argument("--sites", default="linkedin")
    ap.add_argument("--hours", type=int, default=720)
    ap.add_argument("--wanted", type=int, default=30)
    ap.add_argument("--no-desc", action="store_true")
    ap.add_argument("--outdir", default=".")
    args = ap.parse_args()

    try:
        from jobspy import scrape_jobs
    except ImportError:
        sys.exit("JobSpy missing. Run: pip install python-jobspy pandas  (needs Python >= 3.10)")
    import pandas as pd

    sites = [s.strip() for s in args.sites.split(",") if s.strip()]
    frames = []
    for term in [t.strip() for t in args.terms.split(",") if t.strip()]:
        try:
            df = scrape_jobs(
                site_name=sites,
                search_term=term,
                google_search_term=f"{term} jobs in {args.location}",
                location=args.location,
                results_wanted=args.wanted,
                hours_old=args.hours,
                country_indeed=args.country,
                linkedin_fetch_description=not args.no_desc,
            )
            df = df[df["title"].notna()]
            if len(df):
                df["search_term"] = term
                frames.append(df)
            print(f"  {term}: {len(df)} jobs", file=sys.stderr)
        except Exception as e:
            print(f"  {term}: ERROR {e}", file=sys.stderr)

    if not frames:
        sys.exit("No jobs returned. Widen --hours, change --terms, or the board may have "
                 "rate-limited this IP (common for cloud IPs on LinkedIn).")

    jobs = pd.concat(frames, ignore_index=True)
    jobs["_k"] = (jobs.get("title", "").astype(str).str.lower().str.strip() + "|"
                  + jobs.get("company", "").astype(str).str.lower().str.strip())
    jobs = jobs.drop_duplicates("_k").drop(columns="_k")

    outdir = Path(args.outdir)
    jobs.to_csv(outdir / "jobs_raw.csv", index=False)

    keep = [c for c in ["title", "company", "location", "date_posted", "site",
                        "job_url", "min_amount", "max_amount", "description"] if c in jobs.columns]
    lines = [f"# Job digest — {len(jobs)} unique postings\n"]
    for _, r in jobs[keep].iterrows():
        desc = str(r.get("description", "") or "")[:900].replace("\n", " ")
        lines.append(
            f"## {r.get('title','?')} — {r.get('company','?')}\n"
            f"{r.get('location','?')} · {r.get('date_posted','?')} · {r.get('site','?')}\n"
            f"{r.get('job_url','')}\n> {desc}\n"
        )
    (outdir / "jobs_digest.md").write_text("\n".join(lines))
    print(f"\nOK: {len(jobs)} unique jobs -> jobs_raw.csv + jobs_digest.md", file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
PYEOF

============================================================
STEP 2 — Install deps and scrape (last 7 days):
============================================================
# >>> EDIT 1: put your own --terms / --location / --country (they live in your profile below).
pip install "python-jobspy>=1.1.80" "pandas>=2.0"
python find_jobs.py --terms "AI engineer,machine learning engineer,data scientist" --location "City, Country" --country "Country" --hours 168 --wanted 30

# If it returns 0 jobs, retry ONCE with --hours 720. If results are thin, add: --sites linkedin,indeed,google
# If STILL 0 after the wider retry, do NOT fabricate — email me a one-line note that the board
# likely rate-limited the cloud IP, and stop.

============================================================
STEP 3 — Score every posting against MY profile:
============================================================
Read jobs_digest.md. Score EVERY posting using the REAL description text (not just the title).

# >>> EDIT 2: paste your FULL profile.md between the markers below (target roles, preferences,
#             boost/penalize lists, proof points, AND the scoring rubric). Delete this line.
>>> PROFILE >>>

(paste your profile.md content here)

<<< PROFILE <<<

============================================================
STEP 4 — Produce the TOP 10 (or fewer if fewer genuinely fit):
============================================================
For each job: score (0–100) · 1-line why-it-fits · 2–3 proof points from my profile to lead
with · the main gap to address · the apply URL.

============================================================
STEP 5 — Deliver the shortlist (choose your mode):
============================================================
# >>> EDIT 3: keep ONLY the block(s) you want — 5A (Notion), 5B (email draft), or both.

--- 5A · NOTION TRACKER (append new roles, hard-deduped) ----------------------------
# Needs the Notion connector attached. {{NOTION_DATA_SOURCE_ID}} is hard-baked below (the
# "JobHound — Job Hunt Tracker" data source id, like collection://xxxxxxxx-xxxx-...). Always
# hit THIS database — never create a new one, never ask which DB to use.
1. QUERY {{NOTION_DATA_SOURCE_ID}} and collect the set of ALL existing "Apply URL" values.
   Normalize each URL (strip query params + trailing slash) before comparing.
2. For each shortlisted job: if its (normalized) Apply URL is ALREADY in that set → SKIP it
   entirely. Do NOT create a row, do NOT update or touch the existing row (I may have changed
   its Status/Remarks by hand — leave it alone).
3. Only for brand-new Apply URLs, create ONE row with: Job Title, Company, Score (number),
   Status = "🆕 New", Location, Source, Apply URL, Why It Fits, Gap.
4. Apply URL is the UNIQUE KEY. Running this routine twice in one day must add ZERO duplicates.
5. Report: "Added N new · skipped M already-tracked".

--- 5B · EMAIL DRAFT — FIXED FORMAT (Claude DRAFTS — it cannot SEND) -----------------
# Needs an email connector (e.g. Gmail). Replace {{YOUR_EMAIL}}.
Create an email DRAFT (do NOT send) to {{YOUR_EMAIL}}. Use this EXACT format EVERY day —
do not improvise the layout, do not add extra sections:
  - Subject (exactly): JobHound — Daily jobs — <YYYY-MM-DD>
  - Body = ONE intro line, then ONE HTML table, then nothing else.
  - Intro: "<N> roles matched today, sorted by score."
  - Table columns IN THIS ORDER, one row per job (highest score first):
      | # | Score | Role | Company | Location | Why it fits | Apply |
    (# = 1,2,3… · Score 0–100 · "Why it fits" ≤10 words · Apply = clickable link labelled "Apply".)
  - No greeting, no per-job paragraphs, no closing note, no commentary outside the table.
------------------------------------------------------------------------------------

--- 5C · TELEGRAM MESSAGE (connector-free — recommended for automation) -------------
# Needs NO connector — just a bot token + chat id. Create a bot via @BotFather (/newbot)
# to get {{TELEGRAM_BOT_TOKEN}}; message @userinfobot to get your numeric {{TELEGRAM_CHAT_ID}}.
# Build the shortlist as a plain-text message (Telegram caps at ~4096 chars — if longer,
# send the top 5 in one message and the rest in a second). Then run this bash per message:
curl -s "https://api.telegram.org/bot{{TELEGRAM_BOT_TOKEN}}/sendMessage" \
  --data-urlencode chat_id="{{TELEGRAM_CHAT_ID}}" \
  --data-urlencode text="$(cat <<'MSG'
🐺 Daily jobs — <today's date>
<the shortlist: each role = Title — Company (score) + apply URL>
MSG
)"
# Treat the bot token as a secret. Use a DEDICATED bot, not a sensitive one.
------------------------------------------------------------------------------------

Then also print the same shortlist as your final output.

============================================================
HARD RULES:
============================================================
- NEVER invent a job, company, score, or apply link — only score what jobs_digest.md contains.
- NEVER auto-apply. This is a shortlist for me to review.
- Return fewer than 10 if fewer genuinely fit. Match on the real DESCRIPTION, not titles.
