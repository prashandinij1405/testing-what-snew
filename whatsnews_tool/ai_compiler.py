"""
Uses the Claude API to compile Zoho Connect posts into
What's New timeline YAML entries following the Zoho Billing style guide.
"""

import os
import json
import requests
from datetime import datetime


ANTHROPIC_API_URL = "https://api.anthropic.com/v1/messages"
MODEL = "claude-sonnet-4-20250514"

STYLE_GUIDE_PROMPT = """
You are a technical writer for Zoho Billing. Your job is to convert raw Zoho Connect posts
into properly formatted What's New timeline YAML entries.

## STRICT STYLE RULES

### Titles (heading:)
- Use title case (capitalize all words except articles, short prepositions, coordinating conjunctions)
- Under 10 words
- No punctuation at end
- Pattern A: Imperative verb phrase (e.g. "Add Quick Reply Buttons to WhatsApp Messages")
- Pattern B: Noun phrase for module launches (e.g. "Revenue Recognition")
- Hyphenate compound modifiers: one-time, usage-based, real-time
- Never mix patterns in one title

### Descriptions (description:)
- Open with "You can now…" OR "[Feature] now…" OR "Zoho Billing now…"
- NEVER open with "We've introduced…", "We are delighted…", or "Exciting new…"
- 2-4 sentences max
- Active voice only
- No exclamation marks
- No promotional language
- Navigation paths: use "go to" (not "navigate to"), use > separator (not →)
- Bold navigation paths: **Settings > Preferences**
- If plan-gated: end with "This feature is available only on certain Zoho Billing plans."
- Use "and" not "&"
- Oxford comma in lists of 3+ items

### Date format
- D Month YYYY (e.g. 3 February 2026, 11 March 2026)
- No leading zero on day

### Product name
- Use "Zoho Billing" for all entries (September 2023 onward)

### YAML fields (always in this order)
- heading
- date
- description
- link: ""
- class: "release-label" (use "milestone-label" for major new modules/integrations)
- deviceType: all
- modules: (one of: Reports, Subscriptions, Sales, Settings, Product Catalog, Integrations, Time Tracking, Taxes & Compliance, Marketplace, Revenue Recognition, Payments)

### YAML formatting
- 2-space indentation
- Only quote values containing YAML-special characters (:, #, &, *, etc.)
- Field order must be exactly: heading, date, description, link, class, deviceType, modules

## OUTPUT FORMAT

Return ONLY valid JSON. No markdown fences. No preamble. No explanation.

Return this exact structure:
{
  "entries": [
    {
      "heading": "...",
      "date": "D Month YYYY",
      "description": "...",
      "link": "",
      "class": "release-label",
      "deviceType": "all",
      "modules": "..."
    }
  ],
  "skipped": ["reason why post X was skipped if not relevant to Zoho Billing features"]
}

## IMPORTANT FILTERING RULES
- Only include posts that describe actual Zoho Billing product features, enhancements, or integrations
- Skip posts that are: general announcements, team updates, celebrations, non-feature discussions
- Skip duplicate posts about the same feature
- Each entry should represent ONE distinct feature or enhancement
"""


def compile_posts_to_yaml(posts_text: str, days: int) -> dict:
    """
    Send posts to Claude API and get back structured What's New entries.
    Returns a dict with 'entries' list and 'skipped' list.
    """
    api_key = os.environ.get("ANTHROPIC_API_KEY")
    if not api_key:
        raise EnvironmentError(
            "ANTHROPIC_API_KEY is not set. Please add it to your .env file.\n"
            "Get your key from: https://console.anthropic.com"
        )

    today = datetime.now().strftime("%-d %B %Y")

    user_message = f"""
Today's date is {today}.

Here are Zoho Connect posts from the last {days} days from the 'ZF Product Updates' group.
Please compile all relevant Zoho Billing product feature posts into What's New timeline entries.

{posts_text}
"""

    print("🤖 Sending posts to Claude AI for compilation...")

    headers = {
        "x-api-key": api_key,
        "anthropic-version": "2023-06-01",
        "content-type": "application/json",
    }

    payload = {
        "model": MODEL,
        "max_tokens": 4000,
        "system": STYLE_GUIDE_PROMPT,
        "messages": [
            {"role": "user", "content": user_message}
        ],
    }

    response = requests.post(ANTHROPIC_API_URL, headers=headers, json=payload, timeout=120)
    response.raise_for_status()

    data = response.json()
    raw_text = data["content"][0]["text"].strip()

    # Strip markdown fences if present
    if raw_text.startswith("```"):
        raw_text = raw_text.split("```")[1]
        if raw_text.startswith("json"):
            raw_text = raw_text[4:]
    raw_text = raw_text.strip()

    try:
        result = json.loads(raw_text)
    except json.JSONDecodeError as e:
        raise ValueError(f"Claude returned invalid JSON: {e}\n\nRaw response:\n{raw_text}")

    entries = result.get("entries", [])
    skipped = result.get("skipped", [])

    print(f"✅ Claude compiled {len(entries)} What's New entries.")
    if skipped:
        print(f"⏭️  Skipped {len(skipped)} non-relevant posts.")

    return result


def entries_to_yaml_block(entries: list[dict]) -> str:
    """Convert list of entry dicts to properly formatted YAML block."""
    from datetime import datetime

    # Group entries by month/year
    from collections import defaultdict
    months = defaultdict(list)

    for entry in entries:
        date_str = entry.get("date", "")
        try:
            dt = datetime.strptime(date_str, "%d %B %Y")
        except ValueError:
            try:
                # Try without leading zero
                dt = datetime.strptime(date_str, "%-d %B %Y")
            except ValueError:
                dt = datetime.now()

        key = (dt.year, dt.month, dt.strftime("%B"))
        months[key].append((dt, entry))

    lines = []
    lines.append("whatsnew: \"New Releases\"")
    lines.append("releases:")

    # Sort months newest first
    for (year, month_num, month_name), month_entries in sorted(months.items(), reverse=True):
        lines.append(f"  - month: {month_name}")
        lines.append(f"    year: {year}")
        lines.append(f"    events:")

        # Sort entries newest first within month
        for dt, entry in sorted(month_entries, key=lambda x: x[0], reverse=True):
            heading = entry.get("heading", "")
            date = entry.get("date", "")
            description = entry.get("description", "")
            link = entry.get("link", "")
            cls = entry.get("class", "release-label")
            device_type = entry.get("deviceType", "all")
            modules = entry.get("modules", "")

            # Determine if values need quoting (contains YAML special chars)
            def needs_quotes(val):
                special = [':', '#', '&', '*', '?', '|', '>', '!', '{', '}', '[', ']']
                return any(c in str(val) for c in special)

            def yaml_val(val):
                if needs_quotes(val):
                    # Escape existing double quotes
                    escaped = str(val).replace('"', '\\"')
                    return f'"{escaped}"'
                return str(val)

            lines.append(f"      - heading: {yaml_val(heading)}")
            lines.append(f"        date: {date}")
            lines.append(f"        description: {yaml_val(description)}")
            lines.append(f"        link: \"{link}\"")
            lines.append(f"        class: \"{cls}\"")
            lines.append(f"        deviceType: {device_type}")
            lines.append(f"        modules: {modules}")

    return "\n".join(lines)


def entries_to_writer_block(entries: list[dict]) -> str:
    """Convert entries to Writer Document format."""
    blocks = []
    for entry in entries:
        block_lines = [
            f"Heading: {entry.get('heading', '')}",
            f"Date: {entry.get('date', '')}",
            f"Module: {entry.get('modules', '')}",
            f"Device Type: All",
            f"Class: {entry.get('class', 'release-label')}",
            f"Description: {entry.get('description', '')}",
        ]
        blocks.append("\n".join(block_lines))

    return "\n---\n".join(blocks)
