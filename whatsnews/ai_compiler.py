"""
ai_compiler.py
Uses the Claude API to convert Zoho Connect posts into
properly formatted What's New timeline YAML entries.
"""

import os
import json
import anthropic

STYLE_GUIDE_SUMMARY = """
You are a technical writer for Zoho Billing. Convert raw product update posts into
What's New timeline entries following these strict rules:

TITLES (heading:):
- Use title case (capitalize all words except articles/short prepositions)
- Pattern A: Imperative verb phrase — e.g. "Set Purchase Limits for Plans and Addons"
- Pattern B: Noun phrase — e.g. "Revenue Recognition"
- Under 10 words, no trailing punctuation
- Hyphenate compound modifiers: one-time, usage-based, real-time

DESCRIPTIONS (description:):
- Open with "You can now…" OR "[Feature] now…" OR "Zoho Billing now…"
- NEVER open with "We've introduced…" or "We are delighted…"
- 2–4 sentences, factual, no exclamations, no promotional language
- Navigation paths: use "go to" and > separator (not →)
- Bold navigation paths: **Settings > Billing**
- Active voice only
- If plan-gated: end with "This feature is available only on certain Zoho Billing plans."
- Use "and" not "&" in descriptions
- Oxford comma in lists of 3+ items

YAML FIELDS (always in this exact order):
- heading, date, description, link, class, deviceType, modules
- date: D Month YYYY format (e.g. 3 February 2026) — no leading zero
- class: "release-label" for standard, "milestone-label" for major launches
- deviceType: all
- modules: one of — Reports, Subscriptions, Sales, Settings, Product Catalog,
  Integrations, Time Tracking, Taxes & Compliance, Marketplace,
  Revenue Recognition, Payments
- link: use the post URL if available, else ""

OUTPUT FORMAT — return ONLY a valid JSON array, no markdown fences, no explanation:
[
  {
    "heading": "...",
    "date": "D Month YYYY",
    "description": "...",
    "link": "url or empty string",
    "class": "release-label",
    "deviceType": "all",
    "modules": "..."
  }
]

Only include posts that are clearly about Zoho Billing product features or updates.
Skip posts that are announcements, HR updates, celebrations, or unrelated to product features.
If no posts qualify, return an empty array: []
"""


def compile_posts_to_yaml_entries(posts: list[dict]) -> list[dict]:
    """
    Send posts to Claude API and get back structured What's New entries.
    Returns a list of entry dicts ready to be written to YAML.
    """
    api_key = os.environ.get("ANTHROPIC_API_KEY")
    if not api_key:
        raise EnvironmentError(
            "ANTHROPIC_API_KEY is not set. Please add it to your .env file.\n"
            "See SETUP.md for instructions on getting your Anthropic API key."
        )

    client = anthropic.Anthropic(api_key=api_key)

    posts_text = ""
    for i, post in enumerate(posts, 1):
        posts_text += f"""
--- POST {i} ---
Title: {post['title']}
Author: {post['author']}
Date: {post['date']}
URL: {post['url']}
Content:
{post['content']}
"""

    print(f"🤖 Sending {len(posts)} posts to Claude AI for compilation...")

    message = client.messages.create(
        model="claude-sonnet-4-20250514",
        max_tokens=4000,
        system=STYLE_GUIDE_SUMMARY,
        messages=[
            {
                "role": "user",
                "content": f"Convert these Zoho Connect posts into What's New timeline entries:\n\n{posts_text}"
            }
        ]
    )

    raw = message.content[0].text.strip()

    # Strip markdown code fences if present
    if raw.startswith("```"):
        raw = raw.split("```")[1]
        if raw.startswith("json"):
            raw = raw[4:]
        raw = raw.strip()

    entries = json.loads(raw)
    print(f"   ✅ Claude generated {len(entries)} What's New entries.")
    return entries
