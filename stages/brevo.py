import os
import requests

from utils import get_logger, retryable

logger = get_logger(__name__)

BREVO_API_URL = "https://api.brevo.com/v3/smtp/email"

SENDER = {
    "name": "Your Name",
    "email": "your@email.com",
}

def _build_email(contact: dict) -> dict:
    name = contact.get("name", "there")
    domain = contact.get("domain", "your company")

    return {
        "sender": SENDER,
        "to": [{"email": contact["email"], "name": name}],
        "subject": f"Quick question about {domain}",
        "htmlContent": f"""
            <p>Hi {name},</p>
            <p>I came across {domain} and was impressed by what you're building.</p>
            <p>I'd love to explore if there's a fit between our teams - would you be open to a quick 15-minute call?</p>
            <p>Best,<br>{SENDER['name']}</p>
        """,
    }

@retryable
def _post(payload: dict) -> None:
    api_key = os.getenv("BREVO_API_KEY")

    response = requests.post(
        BREVO_API_URL,
        headers={
            "api-key": api_key,
            "Content-Type": "application/json",
        },
        json=payload,
        timeout=10
    )

    response.raise_for_status()

def send_outreach(contacts: list[dict]) -> None:
    logger.info(f"Sending outreach to {len(contacts)} contacts")

    sent = 0
    failed = 0

    for contact in contacts:
        try:
            payload = _build_email(contact)
            _post(payload)
            logger.info(f"Sent -> {contact['email']}")
            sent += 1
        except Exception as e:
            logger.error(f"Failed -> {contact['email']}: {e}")
            failed += 1
    
    logger.info(f"Done - {sent} sent, {failed} failed")

                        