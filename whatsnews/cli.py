#!/usr/bin/env python3
"""
whatsnews — CLI tool to auto-generate What's New timeline entries
from Zoho Connect posts and raise a GitHub Pull Request.

Usage:
    whatsnews --days 30
    whatsnews --days 7
    whatsnews --days 30 --dry-run
"""

import os
import sys
import argparse
from pathlib import Path
from dotenv import load_dotenv

# Load .env from the repo root (where this is run from)
load_dotenv(Path(__file__).parent.parent / ".env")

from whatsnews.zoho_fetcher import fetch_posts
from whatsnews.ai_compiler import compile_posts_to_yaml_entries
from whatsnews.yaml_writer import write_yaml
from whatsnews.github_pr import create_branch_and_pr

# ─── Config ──────────────────────────────────────────────────────────────────
ZOHO_GROUP_NAME = "ZF Product Updates"
GITHUB_REPO = "prashandinij1405/testing-what-snew"
YAML_FILE = "whats-new.yaml"
# ─────────────────────────────────────────────────────────────────────────────


def main():
    parser = argparse.ArgumentParser(
        prog="whatsnews",
        description="Auto-generate What's New timeline entries from Zoho Connect and raise a GitHub PR.",
    )
    parser.add_argument(
        "--days",
        type=int,
        default=30,
        help="How many days back to fetch posts (default: 30)",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Fetch and compile entries but don't push or create a PR",
    )
    args = parser.parse_args()

    print()
    print("╔══════════════════════════════════════════╗")
    print("║         whatsnews — Zoho Billing         ║")
    print("╚══════════════════════════════════════════╝")
    print()

    try:
        # Step 1: Fetch posts from Zoho Connect
        posts = fetch_posts(group_name=ZOHO_GROUP_NAME, days=args.days)
        if not posts:
            print("⚠️  No posts found in the selected date range. Exiting.")
            sys.exit(0)

        # Step 2: Use Claude AI to compile into What's New entries
        entries = compile_posts_to_yaml_entries(posts)
        if not entries:
            print("⚠️  Claude found no Zoho Billing product updates in these posts. Exiting.")
            sys.exit(0)

        # Step 3: Write to whats-new.yaml
        repo_root = Path(__file__).parent.parent
        yaml_path = repo_root / YAML_FILE
        write_yaml(entries, str(yaml_path))

        # Step 4: Print preview
        print()
        print("📋 Preview of generated entries:")
        print("─" * 50)
        for e in entries:
            print(f"  • {e['heading']} ({e['date']})")
        print("─" * 50)
        print()

        if args.dry_run:
            print("🧪 Dry run mode — skipping Git push and PR creation.")
            print(f"   Check {YAML_FILE} to review the entries.")
            return

        # Step 5: Create branch, commit, push, open PR
        pr_url = create_branch_and_pr(
            repo_path=str(repo_root),
            yaml_file=YAML_FILE,
            days=args.days,
            github_repo=GITHUB_REPO,
        )

        print()
        print("🎉 Done! Pull Request created:")
        print(f"   {pr_url}")
        print()

    except EnvironmentError as e:
        print(f"\n❌ Configuration error:\n   {e}\n")
        sys.exit(1)
    except Exception as e:
        print(f"\n❌ Error: {e}\n")
        raise


if __name__ == "__main__":
    main()
