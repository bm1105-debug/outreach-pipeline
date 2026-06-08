import os
import requests

from utils import get_logger, retryable

logger = get_logger(__name__)

OCEAN_API_URL = "https://api.ocean.io/v1/lookalike"

#MAKE THE CALL
@retryable #In Utils.py
def _post(seed_domain: str) -> dict:
    api_key = os.getenv("OCEAN_API_KEY")

    response = requests.post(
        OCEAN_API_URL,
        headers = {
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
        },
        json={"domain": seed_domain},
        timeout=10,
    )

    response.raise_for_status()
    return response.json()

# READ THE RESPONSE
def get_lookalike_domains(seed_domain: str) -> list[str]:
    logger.info(f"Fetching lookalike companies for: {seed_domain}")

    data = _post(seed_domain)

    domains = [
        company["domain"]
        for company in data.get("companies", [])
        if "domain" in company
    ]

    logger.info(f"Found {len(domains)} lookalike companies")
    return domains 



"""
Step 1 — Make the call (_post)

It dials Ocean.io, shows its ID badge (the API key from .env), and says: "Here's my seed domain — give me lookalikes."

If Ocean.io doesn't pick up, or the line is busy (timeout, server error), @retryable automatically redials — up to 4 times, waiting a little longer each time. If it's a hard rejection like a wrong API key, it stops immediately and raises the alarm.

---
Step 2 — Read the response (get_lookalike_domains)

Ocean.io replies with a list of companies. ocean.py reads through them one by one, picks out just the domain names, and skips any entry that's missing a domain — because sometimes the data is incomplete and we don't want one bad record to crash everything.

---
At the end, it hands the caller a clean list:

["acmecorp.com", "globex.io", "initech.com"]

That list gets passed straight to Stage 2 — prospeo.py — which will find the actual people at each of those companies.

ocean.py's job is done. It found the companies. Nothing more, nothing less.

"""

