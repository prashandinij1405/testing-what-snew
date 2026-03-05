"""
zoho_fetcher.py
Fetches posts from a Zoho Connect group using the Zoho Connect REST API.
"""

import os
import requests
from datetime import datetime, timedelta, timezone


ZOHO_API_BASE = "https://connect.zoho.com/api/v1"


def get_headers():
    token = os.environ.get("ZOHO_ACCESS_TOKEN")
    if not token:
        raise EnvironmentError(
            "ZOHO_ACCESS_TOKEN is not set. Please add it to your .env file.\n"
            "See README.md → 'Getting Your Zoho API Token' for instructions."
        )
    return {
        "Authorization": f"Zoho-oauthtoken {token}",
        "Content-Type": "application/json",
    }


def get_network_id():
    """Fetch the user's Zoho Connect network ID."""
    url = f"{ZOHO_API_BASE}/networks"
    resp = requests.get(url, headers=get_headers(), timeout=15)
    resp.raise_for_status()
    data = resp.json()
    networks = data.get("networks", [])
    if not networks:
        raise ValueError("No Zoho Connect networks found for this account.")
    # Return the first network
    return networks[0]["id"]


def find_group_id(network_id: str, group_name: str) -> str:
    """Find a group ID by name within a network."""
    url = f"{ZOHO_API_BASE}/networks/{network_id}/groups"
    resp = requests.get(url, headers=get_headers(), timeout=15)
    resp.raise_for_status()
    data = resp.json()
    groups = data.get("groups", [])
    for group in groups:
        if group.get("name", "").strip().lower() == group_name.strip().lower():
            return group["id"]
    available = [g.get("name") for g in groups]
    raise ValueError(
        f"Group '{group_name}' not found.\nAvailable groups: {available}"
    )


def fetch_posts(group_name: str, days: int) -> list[dict]:
    """
    Fetch posts from a Zoho Connect group from the last `days` days.
    Returns a list of post dicts with keys: title, content, author, date, url.
    """
    since = datetime.now(timezone.utc) - timedelta(days=days)
    since_ts = int(since.timestamp() * 1000)  # Zoho uses milliseconds

    print(f"🔍 Connecting to Zoho Connect...")
    network_id = get_network_id()
    print(f"   Network ID: {network_id}")

    print(f"🔍 Looking for group: '{group_name}'...")
    group_id = find_group_id(network_id, group_name)
    print(f"   Group ID: {group_id}")

    print(f"📥 Fetching posts from the last {days} days...")
    url = f"{ZOHO_API_BASE}/networks/{network_id}/groups/{group_id}/feeds"
    params = {
        "since": since_ts,
        "limit": 100,
    }

    all_posts = []
    page = 1
    while True:
        resp = requests.get(url, headers=get_headers(), params=params, timeout=15)
        resp.raise_for_status()
        data = resp.json()
        feeds = data.get("feeds", [])
        if not feeds:
            break

        for feed in feeds:
            post_time_ms = feed.get("modifiedTime") or feed.get("createdTime", 0)
            post_time = datetime.fromtimestamp(post_time_ms / 1000, tz=timezone.utc)
            if post_time < since:
                continue

            # Build a clean post dict
            content = feed.get("content") or feed.get("message") or ""
            title = feed.get("title") or content[:80] + ("..." if len(content) > 80 else "")
            author = (
                feed.get("createdBy", {}).get("name")
                or feed.get("author", {}).get("name")
                or "Unknown"
            )
            post_url = feed.get("permalink") or feed.get("url") or ""

            all_posts.append({
                "title": title,
                "content": content,
                "author": author,
                "date": post_time.strftime("%-d %B %Y"),
                "url": post_url,
            })

        # Check if there are more pages
        if not data.get("hasMore"):
            break
        params["before"] = feeds[-1].get("modifiedTime") or feeds[-1].get("createdTime")
        page += 1
        if page > 20:  # Safety cap: max 2000 posts
            break

    print(f"   Found {len(all_posts)} posts in the last {days} days.")
    return all_posts
