# Withings OAuth walkthrough

A standalone, runnable [marimo](https://marimo.io) notebook that walks
through the whole OAuth2 flow end to end and pulls your first real data
point (daily step count) from the Withings API. Run it, click through it,
and adapt it.

## What you get

- `withings_oauth.py` — the marimo notebook. Run it with `marimo edit`.
- This README, explaining every external link the notebook touches.

## The links, explained

| Link | What it is | Why you need it |
|---|---|---|
| https://developer.withings.com/dashboard/ | Withings **developer dashboard**. Create a free developer account here, then register an "app" to get a `client_id` and `client_secret`. | You need your own app credentials to run this walkthrough. |
| https://developer.withings.com/api-reference | Withings **API reference**. Full list of endpoints (`measure`, `getactivity`, `sleep`, `heart`, `user`, …), required parameters, and response shapes. | Use it to find other data you can pull once the walkthrough works (weight, heart rate, sleep, etc.). |
| https://developer.withings.com/developer-guide/v3/integration-guide/public-health-data-api/get-access/oauth-web-flow | Withings **OAuth2 web-flow guide**. Describes the authorize → code → token exchange implemented in this notebook. | Background reading if you want to understand *why* each request looks the way it does. |
| https://withings-token-show.lovable.app/ | A tiny page (built with [Lovable](https://lovable.dev)) that does one thing: read the `code` query parameter Withings puts on the redirect URL after login, and display it on screen. | Withings requires a callback URL to redirect to after login. This hosted page acts as that callback so you don't need to run a local web server just to catch one authorization code. |

> Withings' own developer dashboard link occasionally moves paths around as
> they redesign the portal — if a link 404s, search "Withings developer
> dashboard" from their homepage (withings.com) rather than guessing at a URL.

## Prerequisites

- Python environment with `marimo`, `requests`, and `python-dotenv` installed:
  ```bash
  pip install marimo requests python-dotenv
  ```
- A Withings account with some activity data (the Health Mate app syncing
  with your phone/watch is enough).
- Your own app registered at the developer dashboard above, so you get a
  `client_id` / `client_secret`.
- A `.env` file in this folder with those credentials (copy `.env.example`
  and fill in real values):
  ```bash
  cp .env.example .env
  ```
  ```
  WITHINGS_CLIENT_ID=...
  WITHINGS_CLIENT_SECRET=...
  ```
  The notebook reads these as defaults for the `client_id` / `client_secret`
  fields in step 1 below; you can still override them by hand in the UI.

## Setting up your own Withings app (optional but recommended)

1. Go to https://developer.withings.com/dashboard/ and create a developer
   account / log in.
2. Create a new application.
3. Set its **Callback URL** to exactly: `https://withings-token-show.lovable.app/`
4. Copy the generated `client_id` and `client_secret` — you'll paste them
   into the notebook.

## Running the notebook

```bash
cd withings_transfer
marimo edit withings_oauth.py
```

This opens the notebook in your browser. Follow the cells top to bottom:

1. **Configure** — `client_id` and `client_secret` are pre-filled from your
   `.env` file; callback URL and scope default to the Lovable callback page
   and `user.activity` scope. Edit any of these in the UI if needed.
2. **Authorize** — click the button to open the Withings login page. Log in
   and approve access. Withings redirects your browser to the Lovable page,
   which shows you a `code`.
3. **Paste the code** back into the notebook and exchange it for an access
   token + refresh token. Tokens are written to `config.json` next to the
   notebook (already git-ignored).
4. **Fetch your first data** — the notebook calls the `getactivity` endpoint
   for the last 7 days and shows your daily step counts as a table.

## Security notes

- `config.json` (and any `.env`) contain live access/refresh tokens that can
  read your real health data. Both are already excluded via `.gitignore` in
  this folder — never remove that exclusion.
- Authorization codes from Withings are single-use and expire quickly (about
  30 seconds). If the token exchange fails with an invalid/expired code,
  just redo the authorize step to get a fresh one.
- Access tokens expire (a few hours); refresh tokens do not print here for
  brevity beyond being saved to `config.json` — re-run the authorize step if
  a call starts failing with an auth error rather than implementing token
  refresh for this one-off walkthrough.
