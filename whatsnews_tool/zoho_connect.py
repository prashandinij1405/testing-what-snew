"""
Fetches posts from a Zoho Connect group using the Zoho Connect API.
"""

import os
import requests
from datetime import datetime, timedelta, timezone


ZOHO_CONNECT_BASE = "https://connect.zoho.com/api/v1"


def get_headers():
    token = os.environ.get("ZOHO_ACCESS_TOKEN")
    if not token:
        raise EnvironmentError(
            "ZOHO_ACCESS_TOKEN is not set. Please add it to your .env file.\n"
            "See SETUP.md for instructions on getting your Zoho access token."
        )
    return {"Authorization": f"Zylker {token}"}


def get_network_url():
    """Returns the base URL with the correct network (org) identifier."""
    network = os.environ.get("ZOHO_NETWORK_ID")
    if not network:
        raise EnvironmentError(
            "ZOHO_NETWORK_ID is not set. Please add it to your .env file.\n"
            "See SETUP.md for instructions on finding your Network ID."
        )
    return f"{ZOHO_CONNECT_BASE}/networks/{network}"


def find_group_by_name(group_name: str) -> str:
    """Find the group ID for a given group name."""
    base = get_network_url()
    headers = get_headers()

    url = f"{base}/groups"
    params = {"limit": 100}

    response = requests.get(url, headers=headers, params=params, timeout=30)
    response.raise_for_status()

    data = response.json()
    groups = data.get("groups", [])

    for group in groups:
        if group.get("name", "").strip().lower() == group_name.strip().lower():
            return str(group["id"])

    # Print available groups to help user
    names = [g.get("name", "unknown") for g in groups]
    raise ValueError(
        f"Group '{group_name}' not found.\n"
        f"Available groups: {', '.join(names)}\n"
        f"Check ZOHO_GROUP_NAME in your .env file."
    )


def fetch_posts(days: int) -> list[dict]:
    """
    Fetch posts from the configured Zoho Connect group
    from the last `days` days.
    Returns a list of post dicts.
    """
    group_name = os.environ.get("ZOHO_GROUP_NAME", "ZF Product Updates")
    base = get_network_url()
    headers = get_headers()

    print(f"🔍 Looking for group: '{group_name}'...")
    group_id = find_group_by_name(group_name)
    print(f"✅ Found group ID: {group_id}")

    cutoff = datetime.now(tz=timezone.utc) - timedelta(days=days)
    cutoff_ts = int(cutoff.timestamp() * 1000)  # Zoho uses milliseconds

    url = f"{base}/groups/{group_id}/feeds"
    params = {"limit": 100}

    all_posts = []
    page = 1

    while True:
        print(f"📥 Fetching page {page} of posts...")
        response = requests.get(url, headers=headers, params=params, timeout=30)
        response.raise_for_status()

        data = response.json()
        feeds = data.get("feeds", [])

        if not feeds:
            break

        for post in feeds:
            created_ts = post.get("createdTime", 0)
            if created_ts < cutoff_ts:
                # Posts are in reverse chronological order; stop when too old
                print(f"✅ Collected {len(all_posts)} posts within the last {days} days.")
                return all_posts

            all_posts.append(post)

        # Check if there are more pages
        if len(feeds) < 100:
            break

        # Use the last post's time as cursor for next page
        params["before"] = feeds[-1].get("createdTime")
        page += 1

    print(f"✅ Collected {len(all_posts)} posts within the last {days} days.")
    return all_posts


def format_posts_for_ai(posts: list[dict]) -> str:
    """Format fetched posts into a readable string for the AI."""
    if not posts:
        return "No posts found."

    lines = []
    for i, post in enumerate(posts, 1):
        created_ts = post.get("createdTime", 0)
        created_dt = datetime.fromtimestamp(created_ts / 1000, tz=timezone.utc)
        date_str = created_dt.strftime("%-d %B %Y")

        author = post.get("author", {}).get("name", "Unknown")
        content = post.get("content", "").strip()
        title = post.get("title", "").strip()

        lines.append(f"--- Post {i} ---")
        lines.append(f"Date: {date_str}")
        lines.append(f"Author: {author}")
        if title:
            lines.append(f"Title: {title}")
        lines.append(f"Content: {content}")
        lines.append("")

    return "\n".join(lines)
