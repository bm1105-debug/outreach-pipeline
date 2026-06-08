import argparse
from utils import validate_env, get_logger
from stages.ocean import get_lookalike_domains
from stages.prospeo import get_contacts
from stages.brevo import send_outreach

logger = get_logger(__name__)

def parse_args():
    parser = argparse.ArgumentParser(
        description="Automated outreach pipeline - from one domain to emails sent."
    )

    parser.add_argument(
        "--domain",
        required=True,
        help="Seed company domain to start the pipeline (e.g. example.com)",
    )

    return parser.parse_args()

def print_summary(contacts: list[dict]) -> None:
    print("\n" + "─" * 60)
    print(f"  OUTREACH SUMMARY — {len(contacts)} contacts found")
    print("─" * 60)
    print(f"  {'Company':<20} {'Name':<20} {'Email'}")
    print(f"  {'───────':<20} {'────':<20} {'─────'}")

    for c in contacts:
        print(f"  {c['domain']:<20} {c['name']:<20} {c['email']}")

    print("─" * 60 + "\n")

def main():
    args = parse_args()

    validate_env()
    logger.info(f"Starting pipeline for: {args.domain}")

    domains = get_lookalike_domains(args.domain)
    if not domains:
        logger.error(f"No lookalike comapanies found. Exiting.")
        return
    
    contacts = get_contacts(domains)
    if not contacts:
        logger.error("No contacts found. Exiting.")
        return
    
    print_summary(contacts)

    confirm = input("Proceed and send emails? [Y/N]:").strip().lower()
    if confirm != "y":
        logger.info("Aborted by user. No emails sent.")
        return
    
    send_outreach(contacts)

if __name__ == "__main__":
    main()


