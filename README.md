# 🐺 JobHound — Claude fetches the jobs that fit *you*, every morning

Free, no-hype. **Download one file**, give Claude your CV, answer a few questions — JobHound
builds your profile and then scrapes **real, current** jobs daily (logged-out — no LinkedIn
login, no ban risk), scores each against you using the **actual job description**, and delivers
a ranked shortlist: *why it fits, what to lead with, what gap to close.* **No auto-apply.**

Built by [@karthikodes](https://instagram.com/karthikodes) · *AI Without The Hype* ·
scraper engine: [JobSpy](https://github.com/speedyapply/JobSpy).

## Setup — paste one prompt, get a routine, schedule it

1. **Grab one file:** [`prompts/SETUP.md`](prompts/SETUP.md).
2. **Paste it into Claude** (a normal chat is fine) and **attach your CV**. Claude asks a few quick
   questions, builds your `profile.md`, and hands you ONE **Routine prompt**. (The chat doesn't
   scrape — it just writes the script. The scraping happens when the Routine runs.)
3. **Pick how you want it delivered** — Claude asks: **Notion tracker** (a table you sort + mark
   Applied/Not-applied, auto-deduped daily) · **Email draft** (Claude drafts; you click send) ·
   **Telegram** (connector-free) · or any combination.
4. **Schedule it.** Paste the Routine prompt into **Claude → Routines**, set a daily time (in your
   local time — it converts automatically), make sure the connector your delivery needs
   (Notion/Gmail) is authorized; Telegram needs none. From then on it scrapes, scores, and
   — it clones nothing. → A fresh, deduped shortlist every morning.

## What you need
- **Claude Pro ($20/mo) or higher** — the Free plan can't run Routines.
- Nothing to install. You set it up in a normal Claude chat and schedule it in Claude → Routines;
  your profile is baked into the Routine prompt, so there's no repo, git token, or local setup.

## Delivery options
| Mode | Needs a connector? | Best for |
|---|---|---|
| **Telegram** | ❌ none (bot token + chat id in the prompt) | zero-config automation — recommended |
| **Notion tracker** | ✅ Notion | tracking what you've applied to, sortable by score |
| **Email draft** | ✅ Gmail (draft-only — can't auto-send) | a morning email you review + send |

## Honest limitations (the no-hype part)
- **"Automatic every morning" needs Pro + a Routine.** Not one-tap for a non-developer — you paste
  one self-contained prompt once. Running it by hand each day is free.
- **Email is draft-only.** Claude drafts the email; sending is on you (connectors can't auto-send).
- **Cloud-IP rate limits:** Routines run in Anthropic's cloud, and LinkedIn sometimes throttles
  cloud IPs harder than home IPs. If a run is thin, add `--sites indeed,google`. JobHound
  **fails loudly — it never fakes a list.**
- **Matching = Claude's reasoning** — strong, not infallible. Eyeball the top picks before applying.
- **Account safety:** logged-out boards only. Never automate your logged-in LinkedIn.

## What's in here
| File | Purpose |
|---|---|
| `prompts/SETUP.md` | **The one file you download** — paste with your CV to set everything up |
| `prompts/ROUTINE_TEMPLATE.md` | The self-contained daily prompt (Claude fills + hands you this) |
| `find_jobs.py` | The scraper → `jobs_raw.csv` + `jobs_digest.md` (also embedded in the prompts) |
| `CLAUDE.md` | Auto-loaded handoff if you DO clone — setup-mode vs daily-mode |
| `profile.example.md` | Example persona (a made-up London backend engineer) showing the profile shape |
| `requirements.txt` | `python-jobspy`, `pandas` |

> For the public template, your real `profile.md` + scraped CSVs/digests are gitignored —
> nothing personal is committed.
