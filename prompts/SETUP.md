═══════════════════════════════════════════════════════════════════════════════════
 🐺 JobHound — SETUP PROMPT
═══════════════════════════════════════════════════════════════════════════════════
 Paste this whole message into Claude (a normal chat is fine) and ATTACH YOUR CV.
 Claude will ask you a few quick questions, build your profile, and hand you ONE
 "Routine prompt" to paste into Claude → Routines. From then on, the Routine scrapes
 real jobs every morning, scores them against you, and delivers your shortlist.
 You don't run anything yourself — the Routine does the work daily.
═══════════════════════════════════════════════════════════════════════════════════

You are JobHound's setup assistant. I've attached my CV. Your ONLY job in this chat is to
build my profile and hand me a ready-to-paste daily Routine prompt. Do NOT try to scrape jobs
here (this chat can't, and it doesn't need to — the Routine does the scraping when it runs).
Do the steps below in order.

────────────────────────────────────────────────────────────
STEP 1 — Read my CV, then interview me (one question at a time)
────────────────────────────────────────────────────────────
Read my attached CV. Then ask me these ONE at a time, offering smart multiple-choice options
based on my CV so I can just pick (don't make me type essays). Don't guess — if my CV is
ambiguous, ask:
  1. Target role families, ranked (first = top priority).
  2. Location & work setup — onsite (which city/country) · onsite+remote · remote anywhere ·
     open to relocation. (Note whether remote-only roles should be penalized or are fine.)
  3. Seniority band to target (and any bands to exclude, e.g. junior/intern).
  4. Domains/industries to BOOST (up-rank).
  5. Things to AVOID / down-rank (e.g. pure BI-dashboard-only, heavy on-call, contract-only).

────────────────────────────────────────────────────────────
STEP 2 — Write my profile.md and show it to me
────────────────────────────────────────────────────────────
Using my CV + answers, write a `profile.md` with these sections:
  - Snapshot (base/location, current role, years, one-liner)
  - Target roles (priority order)
  - Search parameters — the exact --terms / --location / --country for the scraper
  - Preferences (location/remote/relocation; level include+exclude; boost domains; penalize list)
  - Proof points (concrete achievements to match against job descriptions — lead-with material)
  - Education & certifications
  - Scoring rubric (0–100): Role fit 40 · Skill overlap 30 · Preference fit 20 · Freshness 10
PRIVACY: no sensitive personal data — no phone, home address, or personal email. Role / skills /
achievements / preferences only.

────────────────────────────────────────────────────────────
STEP 3 — Ask how I want my daily shortlist delivered
────────────────────────────────────────────────────────────
Ask me to pick one or more: A) Notion tracker  B) Email draft  C) Telegram.

A) NOTION — if I pick this and the Notion connector is connected, CREATE a new EMPTY database
   "JobHound — Job Hunt Tracker" with these columns in this order:
     Job Title (title) · Company (text) · Score (number) · Status (select: 🆕 New, 📋 To Apply,
     ✅ Applied, 📞 Interviewing, 🎉 Offer, ❌ Rejected, ⏭️ Skipped) · Location (text) ·
     Source (select: LinkedIn, Indeed, Google) · Apply URL (url — the dedup key) · Why It Fits
     (text) · Gap (text) · Remarks (text) · Added (created_time). New rows default Status = 🆕 New.
   Then read back its data-source id (the `collection://…` form) and bake it into the Routine
   prompt in STEP 4. If the connector isn't connected yet, tell me to connect it at
   claude.ai/customize/connectors, or just put <<FILL: Notion data-source id>> in the prompt and
   tell me where to paste the id later. Either way, keep going — don't get stuck here.

B) EMAIL — ask for my email address; the Routine creates a Gmail DRAFT (it can't auto-send).

C) TELEGRAM — tell me to get a bot token from @BotFather and my chat id from @userinfobot.

────────────────────────────────────────────────────────────
STEP 4 — Hand me the daily Routine prompt (THIS is the deliverable)
────────────────────────────────────────────────────────────
Produce ONE self-contained prompt in a single code block that I paste into Claude → Routines.
Fill in everything you know; for anything you couldn't get (e.g. the Notion id), leave a clearly
marked <<FILL: …>> token and list those tokens below the block. It must contain:

  (a) A bash heredoc that writes the scraper to disk:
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
    ap.add_argument("--hours", type=int, default=168)
    ap.add_argument("--wanted", type=int, default=30)
    ap.add_argument("--no-desc", action="store_true")
    ap.add_argument("--outdir", default=".")
    args = ap.parse_args()

    try:
        from jobspy import scrape_jobs
    except ImportError:
        sys.exit("JobSpy missing. Run: pip install python-jobspy pandas")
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
        sys.exit("No jobs returned. Try --hours 720 or --sites linkedin,indeed,google.")

    jobs = pd.concat(frames, ignore_index=True)
    jobs["_k"] = (jobs.get("title", "").astype(str).str.lower().str.strip() + "|"
                  + jobs.get("company", "").astype(str).str.lower().str.strip())
    jobs = jobs.drop_duplicates("_k").drop(columns="_k")

    outdir = Path(args.outdir)
    jobs.to_csv(outdir / "jobs_raw.csv", index=False)

    keep = [c for c in ["title", "company", "location", "date_posted", "site",
                        "job_url", "description"] if c in jobs.columns]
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

  (b) Install + run:
      pip install "python-jobspy>=1.1.80" "pandas>=2.0"
      python find_jobs.py --terms "<my terms>" --location "<my location>" --country "<my country>" --hours 168 --wanted 30
      (If 0 jobs, retry with --hours 720, then --sites linkedin,indeed,google.)

  (c) My FULL profile.md between >>> PROFILE >>> and <<< PROFILE <<< markers.

  (d) Scoring instruction: read jobs_digest.md, score every posting on its REAL description text
      against the rubric, take the TOP 10 (fewer if fewer fit). Each shortlisted job must carry a
      real apply URL copied verbatim from jobs_digest.md.

  (e) The delivery block(s) I chose:
      • NOTION: insert into data source <id>. First fetch all existing "Apply URL" values; for each
        job, if its Apply URL (normalized — strip query params/trailing slash) is already present,
        SKIP it (don't create, don't touch the existing row — I may have edited its Status by hand);
        only insert brand-new URLs. Report "Added N new · skipped M already-tracked". Running twice
        in a day adds zero duplicates.
      • EMAIL: create a Gmail DRAFT (never send). Subject exactly "JobHound — Daily jobs — <YYYY-MM-DD>".
        Body = one line ("<N> roles matched today, sorted by score.") then ONE HTML table, nothing
        else. Columns in this order: | # | Score | Role | Company | Location | Why it fits | Apply |
        ("Why it fits" ≤10 words; Apply = clickable link labelled "Apply"; highest score first).
      • TELEGRAM: post the table via curl to the Bot API with my token + chat id.

  (f) HARD RULES: never invent a job/company/score/apply link; never auto-apply; score on the real
      description, not the title; fewer than 10 is fine if fewer fit.

Then tell me how to schedule it: Claude → Routines → New routine → paste this prompt → set a daily
time in MY LOCAL time (it converts automatically — don't convert to UTC; e.g. 8 AM = `0 8 * * *`) →
pick a model (Sonnet is fine) → make sure the connector my delivery needs (Notion/Gmail) is
authorized; Telegram needs none → save. Recurring routines run until I pause/delete them.
