# whatsnews 🚀

A CLI tool that automatically:
1. Fetches posts from the **ZF Product Updates** group on Zoho Connect
2. Uses **Claude AI** to compile them into properly formatted What's New timeline entries
3. Creates a **GitHub Pull Request** with the updated `whats-new.yaml`

## Usage

```bash
whatsnews --days 30
```

That's it. One command does everything.

---

## Setup Guide (Step by Step)

### Step 1 — Clone the repo to your machine

Open your terminal and run:

```bash
git clone https://github.com/prashandinij1405/testing-what-snew.git
cd testing-what-snew
```

---

### Step 2 — Install Python dependencies

```bash
pip install -r requirements.txt --break-system-packages
```

Then install the `whatsnews` command:

```bash
pip install -e . --break-system-packages
```

Now you can type `whatsnews` in your terminal from anywhere.

---

### Step 3 — Create your `.env` file

```bash
cp .env.example .env
```

Open `.env` in any text editor. You'll fill in 3 values (instructions below).

---

### Getting Your Zoho API Token

The tool needs permission to read your Zoho Connect posts.

1. Go to: **https://api-console.zoho.com**
2. Click **"Add Client"** → choose **"Self Client"**
3. Click **"Generate Code"**
4. In the **Scope** field, paste:
   ```
   ZohoConnect.feeds.READ,ZohoConnect.groups.READ,ZohoConnect.networks.READ
   ```
5. Set **Time Duration** to 10 minutes
6. Click **"Create"** — you'll see a code
7. Now go to the **"Generate Access Token"** tab
8. Paste that code and click **Generate**
9. Copy the **access_token** value
10. Paste it in your `.env` file:
    ```
    ZOHO_ACCESS_TOKEN=paste_your_token_here
    ```

> ⚠️ **Note:** Zoho access tokens expire after 1 hour. For long-term use, see the "Refreshing Tokens" section below.

---

### Getting Your Anthropic API Key

The tool uses Claude AI to write the What's New entries.

1. Go to: **https://console.anthropic.com**
2. Sign in (or create a free account)
3. Click **"API Keys"** in the left sidebar
4. Click **"Create Key"**
5. Copy the key (it starts with `sk-ant-...`)
6. Paste it in your `.env` file:
   ```
   ANTHROPIC_API_KEY=sk-ant-...
   ```

---

### Getting Your GitHub Token

The tool needs permission to push branches and create PRs on your behalf.

1. Go to: **https://github.com/settings/tokens/new**
2. Give it a name: `whatsnews-cli`
3. Set expiration to **90 days** (or No expiration for personal use)
4. Under **Scopes**, check:
   - ✅ `repo` (the whole checkbox — gives full repo access)
5. Click **"Generate token"**
6. Copy the token (it starts with `ghp_...`)
7. Paste it in your `.env` file:
   ```
   GITHUB_TOKEN=ghp_...
   ```

---

### Step 4 — Configure Git identity (first time only)

Run these two commands with your details:

```bash
git config --global user.name "Your Name"
git config --global user.email "your@email.com"
```

---

### Step 5 — Run it!

```bash
whatsnews --days 30
```

You'll see step-by-step output as it:
- Connects to Zoho Connect
- Fetches posts
- Sends them to Claude AI
- Writes the YAML entries
- Creates a branch and pushes
- Opens a Pull Request

---

## Options

| Flag | Default | Description |
|------|---------|-------------|
| `--days` | `30` | How many days back to look for posts |
| `--dry-run` | off | Compile entries but don't push or create a PR |

### Dry run (test without pushing)

```bash
whatsnews --days 30 --dry-run
```

This will fetch posts and write `whats-new.yaml` locally so you can review it, but won't push anything to GitHub.

---

## Refreshing Zoho Tokens

Zoho access tokens expire after 1 hour. For production use, you'll need to set up a **refresh token**:

1. Go to **https://api-console.zoho.com** → your Self Client
2. Follow Zoho's OAuth guide to get a **refresh token**
3. Use the refresh token to get new access tokens as needed

For now (testing), just re-generate a new access token when it expires using Step 3 above.

---

## Project Structure

```
testing-what-snew/
├── whatsnews/
│   ├── __init__.py
│   ├── cli.py           ← The main command logic
│   ├── zoho_fetcher.py  ← Fetches posts from Zoho Connect
│   ├── ai_compiler.py   ← Claude AI compiles posts → YAML entries
│   ├── yaml_writer.py   ← Writes entries to whats-new.yaml
│   └── github_pr.py     ← Creates branch, pushes, opens PR
├── whats-new.yaml       ← The output file
├── .env.example         ← Template for your secrets
├── .env                 ← Your secrets (never committed!)
├── requirements.txt
├── setup.py
└── README.md
```

---

## Troubleshooting

**`ZOHO_ACCESS_TOKEN is not set`**
→ Make sure you created `.env` from `.env.example` and filled in the token.

**`Group 'ZF Product Updates' not found`**
→ Make sure you're using the exact group name and your Zoho account has access to it.

**`GITHUB_TOKEN is not set`**
→ Follow the GitHub Token instructions above.

**`git push` fails with authentication error**
→ Make sure your GitHub token has the `repo` scope checked.
