# 🚀 Automated Outreach Pipeline

A fully automated cold-outreach CLI pipeline — from a single seed domain to personalized emails sent, with zero human steps in between.

Built as part of a take-home engineering assignment for Vocallabs.

---

## 📌 Overview

You provide one company domain. The pipeline does everything else.

```
company.domain → lookalike companies → decision-makers + emails → outreach sent
```

### Pipeline Stages

| Stage | Tool | Input | Output |
|-------|------|-------|--------|
| 1 | **Ocean.io** | Seed domain | Lookalike company domains |
| 2 | **Prospeo** | Company domains | C-suite/VP contacts + LinkedIn URLs + verified emails |
| 3 | **Brevo** | Verified emails | Personalized outreach sent |

Each stage's output is the next stage's input — no copy-paste, no manual handoffs.

---

## 🗂️ Project Structure

```
outreach-pipeline/
├── main.py              # Entry point — orchestrates all 3 stages
├── stages/
│   ├── ocean.py         # Stage 1: Find lookalike companies
│   ├── prospeo.py       # Stage 2: Find decision-makers + verified emails
│   └── brevo.py         # Stage 3: Send outreach emails
├── utils.py             # Retry logic, rate limiting, logging helpers
├── .env.example         # Environment variable template
├── requirements.txt     # Python dependencies
└── README.md
```

---

## ⚙️ Setup

### 1. Clone the repository

```bash
git clone https://github.com/bm1105-debug/outreach-pipeline.git
cd outreach-pipeline
```

### 2. Create a virtual environment

```bash
python -m venv venv
source venv/bin/activate      # Windows: venv\Scripts\activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure environment variables

```bash
cp .env.example .env
```

Edit `.env` with your API keys:

```env
OCEAN_API_KEY=your_ocean_api_key
PROSPEO_API_KEY=your_prospeo_api_key
BREVO_API_KEY=your_brevo_api_key
```

---

## 🚀 Usage

```bash
python main.py --domain example.com
```

### What happens next

1. Ocean.io expands the seed domain into a list of lookalike companies
2. Prospeo surfaces C-suite and VP-level contacts with LinkedIn URLs and verified emails
3. A **summary checkpoint** is shown — review contacts before emails fire
4. On confirmation, Brevo sends personalized outreach to each contact

### Safety Checkpoint

Before any emails are sent, the pipeline prints a full summary:

```
──────────────────────────────────────────────
  OUTREACH SUMMARY — 12 contacts found
──────────────────────────────────────────────
  Company            Contact              Email
  ───────────────── ──────────────────── ──────────────────────────
  acmecorp.com       Sarah Lee (VP Sales) sarah@acmecorp.com
  globex.io          John Doe (CTO)       john@globex.io
  ...
──────────────────────────────────────────────
Proceed and send emails? [y/N]:
```

Type `y` to fire — anything else aborts cleanly.

---

## 🛠️ Tech Stack

- **Language:** Python 3.10+
- **HTTP:** `requests`
- **Env management:** `python-dotenv`
- **CLI output:** `rich`
- **Retry/resilience:** `tenacity`

---

## 🔌 API References

- [Ocean.io API Docs](https://ocean.io)
- [Prospeo API Docs](https://app.prospeo.io/api)
- [Brevo API Docs](https://app.brevo.com)

---

## 🧱 Resilience & Edge Cases

### Rate Limits
- All API calls are wrapped with `tenacity` for exponential backoff and automatic retries
- Each stage respects its tool's rate limit — requests are spaced to avoid hitting caps
- If a rate limit error is returned (HTTP 429), the pipeline waits and retries before failing

### Missing Contacts
- If Ocean.io returns no lookalike companies for a seed domain, the pipeline exits early with a clear message
- If Prospeo finds no decision-makers for a domain, that domain is skipped — the rest continue
- Empty stages are logged so you know exactly which companies had no results

### Undeliverable Emails
- Eazyreach verifies each email before it is passed to Brevo
- Contacts with unverified or unresolvable emails are filtered out and never reach the send stage
- A count of skipped contacts is shown in the safety checkpoint summary

### Partial Failures
- A failure in one domain at any stage does not crash the entire pipeline
- Each domain is processed independently — errors are caught, logged, and the pipeline moves on
- At the end of the run, a failure summary shows which domains/contacts were skipped and why

### De-duplication
- The same contact may appear across multiple lookalike companies
- Contacts are deduplicated by email address before the Brevo stage fires
- This prevents the same person from receiving multiple outreach emails in one run

### Safety Checkpoint
- Before any email is sent, the pipeline pauses and prints a full summary of all contacts
- This gives you a chance to review the list, catch bad data, and abort if something looks wrong
- Typing anything other than `y` at the prompt exits cleanly without sending a single email

### API Auth Failures
- If any API key is missing or invalid, the pipeline fails immediately at that stage with a clear error message — it does not silently skip or proceed with partial data

---

## 📋 Requirements

```
requests
python-dotenv
rich
tenacity
```

Install with:

```bash
pip install -r requirements.txt
```

---

## 📄 License

MIT
