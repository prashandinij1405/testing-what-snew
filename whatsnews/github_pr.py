"""
github_pr.py
Creates a Git branch, commits changes, pushes to GitHub,
and opens a Pull Request automatically.
"""

import os
import subprocess
import requests
from datetime import datetime


GITHUB_API = "https://api.github.com"


def _run(cmd: list[str], cwd: str = None, check: bool = True) -> str:
    """Run a shell command and return stdout."""
    result = subprocess.run(
        cmd,
        cwd=cwd,
        capture_output=True,
        text=True,
    )
    if check and result.returncode != 0:
        raise RuntimeError(
            f"Command failed: {' '.join(cmd)}\n"
            f"stdout: {result.stdout}\n"
            f"stderr: {result.stderr}"
        )
    return result.stdout.strip()


def get_github_headers():
    token = os.environ.get("GITHUB_TOKEN")
    if not token:
        raise EnvironmentError(
            "GITHUB_TOKEN is not set. Please add it to your .env file.\n"
            "See README.md → 'Getting Your GitHub Token' for instructions."
        )
    return {
        "Authorization": f"token {token}",
        "Accept": "application/vnd.github+json",
        "X-GitHub-Api-Version": "2022-11-28",
    }


def create_branch_and_pr(
    repo_path: str,
    yaml_file: str,
    days: int,
    github_repo: str,  # e.g. "prashandinij1405/testing-what-snew"
) -> str:
    """
    1. Creates a new branch
    2. Commits the updated yaml file
    3. Pushes to GitHub
    4. Opens a Pull Request
    Returns the PR URL.
    """
    timestamp = datetime.now().strftime("%Y%m%d-%H%M%S")
    branch_name = f"whats-new/digest-{timestamp}"
    pr_title = f"What's New: Auto-digest for last {days} days ({datetime.now().strftime('%d %b %Y')})"
    pr_body = (
        f"## 🤖 Auto-generated What's New entries\n\n"
        f"This PR was created automatically by `whatsnews` CLI.\n\n"
        f"- **Source:** ZF Product Updates (Zoho Connect)\n"
        f"- **Period:** Last {days} days\n"
        f"- **Generated on:** {datetime.now().strftime('%d %B %Y at %H:%M')}\n\n"
        f"Please review the entries in `whats-new.yaml` before merging."
    )

    print(f"🌿 Creating branch: {branch_name}")
    _run(["git", "checkout", "-b", branch_name], cwd=repo_path)

    print(f"📝 Staging changes...")
    _run(["git", "add", yaml_file], cwd=repo_path)

    print(f"💾 Committing...")
    _run(
        ["git", "commit", "-m", f"feat: add What's New entries for last {days} days"],
        cwd=repo_path,
    )

    print(f"🚀 Pushing to GitHub...")
    _run(["git", "push", "-u", "origin", branch_name], cwd=repo_path)

    print(f"📬 Creating Pull Request...")
    owner, repo = github_repo.split("/")
    url = f"{GITHUB_API}/repos/{owner}/{repo}/pulls"

    # Get default branch name
    repo_info = requests.get(
        f"{GITHUB_API}/repos/{owner}/{repo}",
        headers=get_github_headers(),
        timeout=15,
    )
    repo_info.raise_for_status()
    default_branch = repo_info.json().get("default_branch", "main")

    payload = {
        "title": pr_title,
        "body": pr_body,
        "head": branch_name,
        "base": default_branch,
    }

    resp = requests.post(
        url,
        headers=get_github_headers(),
        json=payload,
        timeout=15,
    )
    resp.raise_for_status()
    pr_url = resp.json()["html_url"]
    return pr_url
