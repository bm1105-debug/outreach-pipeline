# utils.py — What It Does and Why

`utils.py` is the shared foundation that all 3 stage files import.
It handles 3 cross-cutting concerns so you don't repeat them in every stage.

---

## 1. Environment Validation — `validate_env()`

Called once at startup in `main.py`. Checks that all 3 API keys exist in `.env`
before the pipeline does anything. If any key is missing, it prints a clear error
and exits immediately.

**Why:** Better to fail fast at launch than to run 2 stages and crash on stage 3
because a key was missing.

---

## 2. Logging — `get_logger(name)`

Every stage file calls `get_logger(__name__)` to get its own named logger.
All logs share the same format:

```
14:32:01 ocean        INFO     Fetching lookalike companies...
14:32:02 prospeo      INFO     Found 5 contacts for acmecorp.com
```

**Why:** Without a shared logger setup, each file would configure logging
differently — or not at all.

---

## 3. Retry Logic — `retryable` decorator

A decorator you put on any API call function. If the call fails with a transient
error (rate limit 429, server errors 5xx, connection drop), it automatically
retries up to 4 times with exponential backoff: 2s → 4s → 8s → 16s.

```python
@retryable
def call_ocean_api(...):
    ...
```

**Why:** APIs fail temporarily all the time. Without retries, one flaky response
kills the whole run.

---

## Summary

`utils.py` gives every stage file — retry resilience, consistent logging,
and guaranteed API keys — for free, with one import.

---

# stages/ocean.py — What It Does and Why

`ocean.py` is Stage 1 of the pipeline. It takes one seed domain and returns
a list of lookalike company domains by calling the Ocean.io API.

```
"example.com"  →  ["acmecorp.com", "globex.io", "initech.com"]
```

---

## 1. `_post(seed_domain)` — Make the API Call

A private helper (the `_` prefix means: don't call this from outside the file).
Sends a POST request to Ocean.io with the seed domain and returns the raw response
as a dictionary.

Wrapped with `@retryable` from `utils.py` — if Ocean.io is busy or down,
it automatically retries up to 4 times before giving up.

**Why separate from parsing?** So `@retryable` only wraps the network call,
not the data processing.

---

## 2. `get_lookalike_domains(seed_domain)` — Read the Response

The public function that `main.py` calls. It orchestrates everything:

1. Logs that it's starting
2. Calls `_post()` to hit the API
3. Parses the response — extracts just the domain strings
4. Skips any company entry missing a `domain` key (defensive — bad data won't crash the run)
5. Logs how many companies were found
6. Returns a clean list of domains

**Why two functions?** `_post` handles the network. `get_lookalike_domains` handles
the logic. Each does one thing — easier to test and debug separately.

---

# stages/prospeo.py — What It Does and Why

`prospeo.py` is Stage 2. It takes the list of company domains from Ocean.io,
finds decision-maker contacts at each company, and returns their names, titles,
LinkedIn URLs, and verified work emails.

```
["acmecorp.com", "globex.io"]  →  [{"name": ..., "email": ..., ...}, ...]
```

Prospeo replaced Eazyreach — it returns emails directly, so no separate
verification step is needed.

---

## 1. `_post(domain)` — Make the API Call

Same pattern as ocean.py but with Prospeo's auth format (`X-KEY` header instead
of `Authorization: Bearer`). Sends one domain, gets back a list of contacts.
Capped at 10 contacts per company to avoid pulling hundreds of people.

---

## 2. `get_contacts(domains)` — Loop and Collect

Loops through every domain, calls `_post()` once per company, and collects all
contacts into one flat list. Filters out any contact missing an email — a contact
without an email is useless to Brevo.

---

# stages/brevo.py — What It Does and Why

`brevo.py` is Stage 3 and the last stage. It takes the contacts list and sends
each person a personalized outreach email. Nothing is returned — this is the end
of the pipeline.

---

## 1. `_build_email(contact)` — Personalize the Email

Builds the email payload for one contact — injects their name and company into
the subject line and body. Falls back to `"there"` if name is missing and
`"your company"` if domain is missing, so a bad record never crashes the run.

---

## 2. `_post(payload)` — Send the Email

Sends the built email to Brevo's API. Uses `api-key` auth header — Brevo's own
convention. No return value — we only care that it didn't fail.

---

## 3. `send_outreach(contacts)` — Loop and Fire

Loops through every contact, builds and sends their email one by one. Wraps each
send in a `try/except` so one failed email doesn't stop the rest. Logs a final
count of sent vs failed at the end.

---

# main.py — What It Does and Why

`main.py` is the entry point — the conductor that runs all 3 stages in order.

```
python main.py --domain example.com
```

---

## 1. `parse_args()` — Read the Command Line

Uses Python's built-in `argparse` to read the `--domain` flag the user types.
If `--domain` is missing, argparse prints a helpful error and exits automatically.

---

## 2. `print_summary(contacts)` — Show Before Sending

Prints a formatted table of all contacts and emails before anything is sent.
Gives the user a chance to review and abort if something looks wrong.

---

## 3. `main()` — Orchestrate Everything

Runs the full pipeline in sequence:
1. `validate_env()` — check API keys exist
2. `get_lookalike_domains()` — Stage 1
3. `get_contacts()` — Stage 2
4. `print_summary()` — show checkpoint
5. Wait for `y` confirmation
6. `send_outreach()` — Stage 3

Exits early with a clear message if any stage returns nothing, or if the user
types anything other than `y` at the confirmation prompt.
