"""
yaml_writer.py
Reads the existing whats-new.yaml, inserts new entries grouped by month,
and writes the updated file back.
"""

import os
from datetime import datetime
from collections import defaultdict

YAML_FILE = "whats-new.yaml"

FIELD_ORDER = ["heading", "date", "description", "link", "class", "deviceType", "modules"]


def _needs_quotes(value: str) -> bool:
    """Check if a YAML string value needs quoting."""
    special_chars = [":", "#", "&", "*", "?", "|", ">", "!", "{", "}", "[", "]"]
    return any(c in str(value) for c in special_chars)


def _yaml_value(value: str) -> str:
    """Format a value for YAML — quote only if necessary."""
    s = str(value)
    if _needs_quotes(s):
        escaped = s.replace('"', '\\"')
        return f'"{escaped}"'
    return s


def _entry_to_yaml(entry: dict, indent: int = 6) -> str:
    """Convert a single entry dict to a YAML block string."""
    pad = " " * indent
    first_pad = " " * (indent - 2) + "- "
    lines = []
    for i, field in enumerate(FIELD_ORDER):
        value = entry.get(field, "")
        yaml_val = _yaml_value(value)
        prefix = first_pad if i == 0 else pad
        lines.append(f"{prefix}{field}: {yaml_val}")
    return "\n".join(lines)


def _parse_date(date_str: str) -> datetime:
    """Parse 'D Month YYYY' format to datetime."""
    try:
        return datetime.strptime(date_str.strip(), "%-d %B %Y")
    except ValueError:
        try:
            return datetime.strptime(date_str.strip(), "%d %B %Y")
        except ValueError:
            return datetime.min


def group_entries_by_month(entries: list[dict]) -> dict:
    """Group entries by (month_name, year) tuple."""
    grouped = defaultdict(list)
    for entry in entries:
        date_str = entry.get("date", "")
        try:
            dt = _parse_date(date_str)
            key = (dt.strftime("%B"), str(dt.year))
        except Exception:
            key = ("Unknown", "2026")
        grouped[key].append(entry)
    return grouped


def write_yaml(entries: list[dict], output_path: str = YAML_FILE):
    """
    Write all entries to the YAML file.
    If the file already exists, append new entries into the correct month blocks.
    If not, create a fresh file.
    """
    grouped = group_entries_by_month(entries)

    if os.path.exists(output_path):
        _append_to_existing(grouped, output_path)
    else:
        _create_new_file(grouped, output_path)

    print(f"✅ Written {len(entries)} entries to {output_path}")


def _create_new_file(grouped: dict, output_path: str):
    """Create a brand new whats-new.yaml from scratch."""
    lines = [
        'whatsnew: "New Releases"',
        "releases:",
    ]

    # Sort months newest first
    sorted_months = sorted(
        grouped.keys(),
        key=lambda k: datetime.strptime(f"1 {k[0]} {k[1]}", "%d %B %Y"),
        reverse=True,
    )

    for month_name, year in sorted_months:
        lines.append(f"  - month: {month_name}")
        lines.append(f"    year: {year}")
        lines.append(f"    events:")
        for entry in grouped[(month_name, year)]:
            lines.append(_entry_to_yaml(entry))

    with open(output_path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")


def _append_to_existing(grouped: dict, output_path: str):
    """
    Append new entries into an existing whats-new.yaml.
    Finds each month block and prepends entries, or adds new month blocks.
    """
    with open(output_path, "r", encoding="utf-8") as f:
        content = f.read()

    for (month_name, year), entries in grouped.items():
        new_entries_yaml = "\n".join(_entry_to_yaml(e) for e in entries) + "\n"

        # Try to find the existing month block
        month_marker = f"  - month: {month_name}\n    year: {year}"
        if month_marker in content:
            # Insert after "    events:" line in that block
            insert_after = f"    year: {year}\n    events:"
            idx = content.find(month_marker)
            events_idx = content.find(insert_after, idx)
            if events_idx != -1:
                insert_pos = events_idx + len(insert_after) + 1  # +1 for \n
                content = content[:insert_pos] + new_entries_yaml + content[insert_pos:]
        else:
            # Add a new month block at the top of releases
            new_month_block = (
                f"  - month: {month_name}\n"
                f"    year: {year}\n"
                f"    events:\n"
                f"{new_entries_yaml}"
            )
            releases_idx = content.find("releases:\n")
            if releases_idx != -1:
                insert_pos = releases_idx + len("releases:\n")
                content = content[:insert_pos] + new_month_block + content[insert_pos:]
            else:
                content += "\n" + new_month_block

    with open(output_path, "w", encoding="utf-8") as f:
        f.write(content)
