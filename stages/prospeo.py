import os
import requests

from utils import get_logger, retryable

logger = get_logger(__name__)

PROSPEO_API_URL = "https://api.prospeo.io/domain-search"

@retryable
def _post(domain: str) -> dict:
    api_key = os.getenv("PROSPEO_API_KEY")

    response = requests.post(
        PROSPEO_API_URL,
        headers={
            "X-KEY": api_key,
            "Content-Type": "application/json",
        },
        json={"url": domain, "limit": 10},
        timeout=10,
    )

    response.raise_for_status()
    return response.json()

def get_contacts(domains: list[str]) -> list[dict]:
    logger.info(f"Fetching contacts for {len(domains)} domains")

    all_contacts = []

    for domain in domains:
        data = _post(domain)

        contacts = [
            {
                "name": c.get("full_name", ""),
                "title": c.get("job_title", ""),
                "linkedin": c.get("linkedin_url", ""),
                "email": c.get("email", {}).get("value", ""),
                "domain": domain,
            }
            for c in data.get("response", {}).get("email_list", [])
            if c.get("email", {}).get("value")
        ]

        logger.info(f"{domain} -> {len(contacts)} contacts found")
        all_contacts.extend(contacts)

    logger.info(f"Total contacts: {len(all_contacts)}")
    return all_contacts 


"""
Imagine you now have a list of company names from Ocean.io — acmecorp.com, globex.io, initech.com. But company names alone are useless. You need real people to email. Specifically, the decision-makers — the VPs, the CTOs, the people who can actually say yes.

So you hire a private investigator called Prospeo. You hand him the list of companies and say: "For each of these, find me the senior people, their LinkedIn profiles, and their work emails."

That's exactly what prospeo.py does. It replaced Eazyreach — instead of a separate step to find emails, Prospeo gives us everything in one shot.

---
When prospeo.py wakes up, it grabs the same tools as ocean.py — requests to make calls, get_logger to write notes, retryable as a safety net. It also writes down Prospeo's phone number at the top.

---
Now the work happens in two steps, just like ocean.py:

Step 1 — Make the call (_post)

For each company domain, it calls Prospeo and shows its ID badge — but this time the badge looks different. Prospeo doesn't use Authorization: Bearer, it uses its own format called X-KEY. Every API has its own style of checking identity — same idea, different words.

It sends the domain and says: "Give me up to 10 decision-makers from this company." The limit of 10 stops us from pulling hundreds of people from one big company when we only need a handful.

If Prospeo is busy or down, @retryable automatically tries again — same safety net as before.

Step 2 — Read the response (get_contacts)

prospeo.py loops through every domain in the list, calling Prospeo once per company.

For each company, it reads the contacts Prospeo returns and picks out five things per person:
- Their name
- Their job title
- Their LinkedIn URL
- Their verified work email
- Which company domain they came from

It applies one strict filter — if a contact has no email, they're skipped. A contact without an email is useless to Brevo, which needs it to send outreach.

After looping through all companies, it combines all contacts into one flat list.

---
At the end, it hands the caller something like:

[
    {"name": "Sarah Lee", "title": "VP Sales", "linkedin": "linkedin.com/in/sarah", "email": "sarah@acmecorp.com", "domain": "acmecorp.com"},
    {"name": "John Doe",  "title": "CTO",      "linkedin": "linkedin.com/in/john",  "email": "john@globex.io",    "domain": "globex.io"},
]

That list goes straight to Stage 3 — brevo.py — which sends personalized outreach to each contact.

prospeo.py's job is done. It found the people and their emails. Nothing more, nothing less.
"""