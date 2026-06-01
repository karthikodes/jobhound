#!/usr/bin/env python3
"""find_jobs.py — scrape real, current job postings (free, no paid API, logged-out).

Engine: JobSpy (https://github.com/speedyapply/JobSpy). Logged-out boards only —
no LinkedIn login, no account-ban risk. NO auto-apply.

Outputs (in --outdir):
    jobs_raw.csv    full scrape: title, company, location, date, url, description
    jobs_digest.md  trimmed list Claude reads to score against profile.md

Matching/scoring is done BY Claude (reads profile.md + jobs_digest.md) — not here.
That keeps the smart part as reasoning over the real JD text, not keyword counting.

Usage:
    python find_jobs.py --terms "data scientist,ml engineer" \
        --location "Dubai, United Arab Emirates" --hours 720 --wanted 30
"""
from __future__ import annotations
import argparse, sys
from pathlib import Path


def main() -> int:
    ap = argparse.ArgumentParser(prog="find_jobs")
    ap.add_argument("--terms", default="data scientist,machine learning engineer,AI engineer",
                    help="comma-separated search terms")
    ap.add_argument("--location", default="Dubai, United Arab Emirates")
    ap.add_argument("--country", default="United Arab Emirates", help="country_indeed value")
    ap.add_argument("--sites", default="linkedin",
                    help="comma list: linkedin,indeed,google,glassdoor,zip_recruiter")
    ap.add_argument("--hours", type=int, default=720, help="max posting age in hours")
    ap.add_argument("--wanted", type=int, default=30, help="results per term")
    ap.add_argument("--no-desc", action="store_true",
                    help="skip description fetch (faster, but weaker matching)")
    ap.add_argument("--outdir", default=".")
    args = ap.parse_args()

    try:
        from jobspy import scrape_jobs
    except ImportError:
        sys.exit("JobSpy missing. Run: pip install -r requirements.txt  (needs Python >= 3.10)")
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
        sys.exit("No jobs returned. Widen --hours, change --terms, or a board may have "
                 "rate-limited this IP (common for cloud IPs on LinkedIn — see README).")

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
