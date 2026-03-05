# SETUP.md — Complete Setup Guide

Follow every step in order. Takes about 15 minutes.

---

## STEP 1 — Install the tool

Open your Terminal and run:

```bash
# Clone the repo
git clone https://github.com/prashandinij1405/testing-what-snew.git
cd testing-what-snew

# Install
pip3 install -e . --break-system-packages

# Verify it works
whatsnews --help
```

---

## STEP 2 — Get your Zoho API credentials

### 2a. Create a Zoho Self Client

1. Go to: **https://api-console.zoho.com**
2. Click **Add Client** → choose **Self Client** → click **Create**
3. Note your **Client ID** and **Client Secret**

### 2b. Generate an Access Token

1. On the same page, click the **Self Client** tab
2. Click **Generate Code**
3. In **Scope**, paste:
   ```
   ZohoConnect.feeds.READ,ZohoConnect.groups.READ,ZohoConnect.network.READ
   ```
4. Set Time Duration: **10 minutes** → Click **Create** → copy the code

5. Run this in your terminal (replace the `YOUR_*` values):
```bash
curl -X POST "https://accounts.zoho.com/oauth/v2/token" \
  -d "grant_type=authorization_code" \
  -d "client_id=YOUR_CLIENT_ID" \
  -d "client_secret=YOUR_CLIENT_SECRET" \
  -d "redirect_uri=https://www.zoho.com" \
  -d "code=YOUR_CODE_FROM_STEP_4"
```

6. From the response JSON, save:
   - `access_token` → this is your **ZOHO_ACCESS_TOKEN**
   - `refresh_token` → save this somewhere safe for renewal later

### 2c. Find your Zoho Network ID

1. Go to: **https://connect.zoho.com**
2. Look at the URL: `https://connect.zoho.com/XXXXXXXX/home`
3. The number in the URL is your **ZOHO_NETWORK_ID**

---

## STEP 3 — Get your GitHub Token

1. Go to: **https://github.com/settings/tokens**
2. Click **Generate new token (classic)**
3. Name: `whatsnews-cli`
4. Expiration: No expiration (or 1 year)
5. Check the **`repo`** scope (full repo access)
6. Click **Generate token** — copy it immediately!

---

## STEP 4 — Get your Anthropic API Key

1. Go to: **https://console.anthropic.com**
2. Click **API Keys** → **Create Key**
3. Name it `whatsnews` → copy the key (starts with `sk-ant-...`)

---

## STEP 5 — Run the setup wizard

```bash
whatsnews --setup
```

Enter each value when prompted:

| Prompt | What to enter |
|---|---|
| Zoho Access Token | From Step 2b |
| Zoho Network ID | From Step 2c |
| GitHub Token | From Step 3 |
| GitHub username | `prashandinij1405` |
| GitHub repo name | `testing-what-snew` |
| Local repo path | Press Enter (uses `~/repos/testing-what-snew`) |
| Anthropic API Key | From Step 4 |

Your config is saved to `~/.whatsnews/.env` (private — only you can read it).

---

## STEP 6 — Test with a dry run

```bash
whatsnews --days 30 --dry-run
```

This fetches posts and shows what the YAML would look like — without pushing anything.

---

## STEP 7 — Run for real

```bash
whatsnews --days 30
```

This will:
1. Fetch posts from Zoho Connect
2. Compile them with Claude AI into What's New YAML
3. Create a branch `whats-new/YYYY-MM-DD-digest`
4. Commit and push to GitHub
5. Open a Pull Request — link printed in terminal

---

## Refreshing Your Zoho Token (when it expires)

Zoho access tokens expire after 1 hour. Use your refresh token:

```bash
curl -X POST "https://accounts.zoho.com/oauth/v2/token" \
  -d "grant_type=refresh_token" \
  -d "client_id=YOUR_CLIENT_ID" \
  -d "client_secret=YOUR_CLIENT_SECRET" \
  -d "refresh_token=YOUR_REFRESH_TOKEN"
```

Then update `~/.whatsnews/.env`:
```bash
nano ~/.whatsnews/.env
# Update ZOHO_ACCESS_TOKEN= with the new value
```

---

## Troubleshooting

| Error | Fix |
|---|---|
| `ZOHO_ACCESS_TOKEN is not set` | Run `whatsnews --setup` |
| `Group 'ZF Product Updates' not found` | Check exact group name in Zoho Connect |
| `GITHUB_TOKEN is not set` | Run `whatsnews --setup` |
| `git push` fails with 401 | Make sure GitHub token has `repo` scope |
| `Claude returned invalid JSON` | Run again — rare API glitch |
| `command not found: whatsnews` | Re-run `pip3 install -e . --break-system-packages` |
