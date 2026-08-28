# /// script
# requires-python = ">=3.13"
# dependencies = [
#     "marimo",
#     "pandas==3.0.5",
#     "python-dotenv==1.0.1",
#     "requests==2.34.2",
# ]
# ///

import marimo

__generated_with = "0.24.0"
app = marimo.App(width="medium", app_title="Withings OAuth Walkthrough")


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    # Withings API — complete OAuth walkthrough

    This notebook runs the whole OAuth2 "authorization code" flow against the
    Withings API and pulls your first real data point: daily step counts for
    the last 7 days.

    It is the runnable companion to the "Use Your Own Withings Data" section of
    `04_transfer_workshop.ipynb`. See `README.md` in this folder for a full
    explanation of every link used below (developer dashboard, API reference,
    OAuth guide, and the Lovable callback page).

    **Flow:** configure app credentials → open the Withings login page → log in
    and approve access → Withings redirects to a hosted page that shows you a
    one-time `code` → paste that code back here → exchange it for tokens →
    call the API.
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## 0. Links used in this walkthrough

    | What | Link |
    |---|---|
    | Withings developer dashboard (create an app, get credentials) | https://developer.withings.com/dashboard/ |
    | Withings API reference (all endpoints) | https://developer.withings.com/api-reference |
    | Withings OAuth2 web-flow guide | https://developer.withings.com/developer-guide/v3/integration-guide/public-health-data-api/get-access/oauth-web-flow |
    | Callback page that displays your authorization code (Lovable) | https://withings-token-show.lovable.app/ |

    > The callback URL **must** be registered exactly in your Withings app
    > settings for step 2 to work.
    """)
    return


@app.cell
def _():
    import json
    import os
    import random
    import webbrowser
    from datetime import date, timedelta
    from pathlib import Path
    from urllib.parse import urlencode

    import pandas as pd
    import requests
    from dotenv import load_dotenv

    load_dotenv()
    return (
        Path,
        date,
        json,
        os,
        pd,
        random,
        requests,
        timedelta,
        urlencode,
        webbrowser,
    )


@app.cell(hide_code=True)
def _(mo):
    mo.md("""
    ## 1. Configure your app credentials
    """)
    return


@app.cell
def _(mo, os):
    client_id_input = mo.ui.text(
        value=os.environ.get("WITHINGS_CLIENT_ID", ""),
        label="client_id",
        full_width=True,
    )
    client_secret_input = mo.ui.text(
        value=os.environ.get("WITHINGS_CLIENT_SECRET", ""),
        label="client_secret",
        kind="password",
        full_width=True,
    )
    callback_url_input = mo.ui.text(
        value="https://withings-token-show.lovable.app/",
        label="callback URL",
        full_width=True,
    )
    scope_input = mo.ui.text(
        value="user.activity",
        label="scope",
        full_width=True,
    )
    mo.vstack(
        [
            mo.md(
                "Defaults below are loaded from `WITHINGS_CLIENT_ID` / "
                "`WITHINGS_CLIENT_SECRET` in `.env` (see `.env.example`). Swap "
                "in your own `client_id` / `client_secret` from the developer "
                "dashboard if you registered your own app."
            ),
            client_id_input,
            client_secret_input,
            callback_url_input,
            scope_input,
        ]
    )
    return (
        callback_url_input,
        client_id_input,
        client_secret_input,
        scope_input,
    )


@app.cell(hide_code=True)
def _(mo):
    mo.md("""
    ## 2. Authorize: get a one-time code
    """)
    return


@app.cell
def _(callback_url_input, client_id_input, mo, random, scope_input, urlencode):
    AUTH_URL = "https://account.withings.com/oauth2_user/authorize2"

    _params = {
        "response_type": "code",
        "client_id": client_id_input.value,
        "redirect_uri": callback_url_input.value,
        "scope": scope_input.value,
        "state": random.randint(0, 999_999_999),
    }
    authorize_url = f"{AUTH_URL}?{urlencode(_params)}"

    open_auth_button = mo.ui.run_button(label="Open Withings login in a new tab")

    mo.vstack(
        [
            mo.md(
                f"Authorization URL (also opened by the button below):\n\n`{authorize_url}`"
            ),
            open_auth_button,
        ]
    )
    return authorize_url, open_auth_button


@app.cell
def _(authorize_url, mo, open_auth_button, webbrowser):
    if open_auth_button.value:
        webbrowser.open(authorize_url)
        _status = mo.md(
            "Opened the login page. After you approve access, Withings "
            "redirects your browser to the callback URL, which displays a "
            "`code` — copy it into the next cell."
        )
    else:
        _status = mo.md("Click the button above when you're ready to log in.")
    _status
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md("""
    ## 3. Exchange the code for tokens
    """)
    return


@app.cell
def _(mo):
    code_input = mo.ui.text(label="code (from the callback page)", full_width=True)
    code_input
    return (code_input,)


@app.cell
def _(mo):
    exchange_button = mo.ui.run_button(label="Exchange code for tokens")
    exchange_button
    return (exchange_button,)


@app.cell
def _(
    Path,
    callback_url_input,
    client_id_input,
    client_secret_input,
    code_input,
    exchange_button,
    json,
    mo,
    requests,
):
    TOKEN_URL = "https://wbsapi.withings.net/v2/oauth2"
    CONFIG_FILE = Path("config.json")

    tokens = None

    if exchange_button.value:
        if not code_input.value:
            _result = mo.md("**Paste the code from the callback page first.**")
        else:
            _data = {
                "action": "requesttoken",
                "grant_type": "authorization_code",
                "client_id": client_id_input.value,
                "client_secret": client_secret_input.value,
                "code": code_input.value,
                "redirect_uri": callback_url_input.value,
            }
            _resp = requests.post(TOKEN_URL, data=_data)
            _resp.raise_for_status()
            _body = _resp.json()

            if _body.get("status") != 0:
                _result = mo.md(f"**Withings returned an error:** `{_body}`")
            else:
                tokens = _body["body"]
                _config = {
                    "client_id": client_id_input.value,
                    "client_secret": client_secret_input.value,
                    "access_token": tokens["access_token"],
                    "refresh_token": tokens["refresh_token"],
                    "userid": tokens["userid"],
                }
                CONFIG_FILE.write_text(json.dumps(_config, indent=2))
                _result = mo.md(
                    f"Tokens saved to `{CONFIG_FILE}` (git-ignored). "
                    f"userid: `{tokens['userid']}`"
                )
    else:
        _result = mo.md("Paste the code above, then click **Exchange code for tokens**.")

    _result
    return (CONFIG_FILE,)


@app.cell(hide_code=True)
def _(mo):
    mo.md("""
    ## 4. Fetch your first data: last 7 days of step counts
    """)
    return


@app.cell
def _(mo):
    fetch_button = mo.ui.run_button(label="Fetch my activity data")
    fetch_button
    return (fetch_button,)


@app.cell
def _(CONFIG_FILE, date, fetch_button, json, mo, pd, requests, timedelta):
    MEASURE_URL = "https://wbsapi.withings.net/v2/measure"

    activity_df = None

    if fetch_button.value:
        if not CONFIG_FILE.exists():
            _out = mo.md("**No `config.json` yet — complete step 3 first.**")
        else:
            _config = json.loads(CONFIG_FILE.read_text())
            _end = date.today()
            _start = _end - timedelta(days=30)

            _headers = {"Authorization": f"Bearer {_config['access_token']}"}
            _data = {
                "action": "getactivity",
                "startdateymd": _start.isoformat(),
                "enddateymd": _end.isoformat(),
            }
            _resp = requests.post(MEASURE_URL, headers=_headers, data=_data)
            _resp.raise_for_status()
            _body = _resp.json()

            if _body.get("status") != 0:
                _out = mo.md(
                    "**Withings returned an error (access token may have "
                    f"expired — redo step 2/3):** `{_body}`"
                )
            else:
                activity_df = pd.DataFrame(_body["body"]["activities"])
                _cols = [
                    c
                    for c in ["date", "steps", "distance", "calories"]
                    if c in activity_df.columns
                ]
                activity_df = activity_df[_cols]
                _out = activity_df
    else:
        _out = mo.md("Click **Fetch my activity data** once tokens are saved.")

    _out
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## Next steps

    - Browse https://developer.withings.com/api-reference for other
      endpoints (`getmeas` for weight/body composition, `sleep` for sleep
      data, `heart` for ECG/heart rate).
    - Reuse `find_most_active_day()` and `longest_streak()` from
      `04_transfer_workshop.ipynb` on `activity_df` above once you have
      more than 7 days of data.
    - If the access token expires, redo the authorize step (step 2) —
      this walkthrough doesn't implement refresh-token renewal.
    """)
    return


@app.cell
def _():
    import marimo as mo

    return (mo,)


if __name__ == "__main__":
    app.run()
