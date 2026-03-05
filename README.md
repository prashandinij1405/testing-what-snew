# whatsnews 🚀

A CLI tool that:
1. **Fetches** posts from the `ZF Product Updates` Zoho Connect group
2. **Compiles** them into What's New timeline YAML entries using Claude AI
3. **Raises a GitHub PR** automatically — ready for review

## Quick Start

```bash
whatsnews --days 30
```

## Installation

```bash
git clone https://github.com/prashandinij1405/testing-what-snew.git
cd testing-what-snew
pip3 install -e . --break-system-packages
```

## Setup

Run the setup wizard once to configure your credentials:

```bash
whatsnews --setup
```

See [SETUP.md](SETUP.md) for the full step-by-step guide (including how to get your API tokens).

## Usage

```bash
whatsnews --days 30           # Last 30 days → compile → PR
whatsnews --days 14           # Last 14 days
whatsnews --days 30 --dry-run # Preview output without pushing
whatsnews --setup             # Configure credentials
whatsnews --help              # All options
```

## How it works

```
Zoho Connect API  →  Claude AI (style guide)  →  whats-new.yaml  →  GitHub PR
```
