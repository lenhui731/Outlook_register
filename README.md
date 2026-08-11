# Outlook Register

Automated batch registration tool for Microsoft Outlook / Hotmail accounts using browser automation (Playwright / Patchright / CloakBrowser). Supports optional OAuth2 token acquisition and concurrent multi-threaded registration.

> **Note:** Selectors are subject to change. Success rate depends heavily on IP quality and browser fingerprinting. Not guaranteed to work indefinitely without maintenance.

---

## What it does

- Opens Outlook's sign-up page in a real (or anti-detect) browser
- Fills in auto-generated identity info (name, birthday, email, password)
- Passes FunCaptcha ("press and hold") automatically
- Optionally completes OAuth2 consent flow and captures **refresh tokens**
- Runs **N concurrent flows** to register accounts in parallel
- Saves results to `Results/` (credentials, tokens)

### Quick overview

```
main.py
  └── ThreadPoolExecutor (concurrent_flows workers)
        └── process_single_flow()
              ├── generate random email + strong password
              ├── controller.outlook_register(page, email, password)
              │     ├── Navigate to sign-up page
              │     ├── Fill form (email → password → birthday → name)
              │     ├── handle_captcha()  (FunCaptcha press-and-hold)
              │     └── Save email/password to Results/
              └── (optional) get_access_token() → save refresh/access token
```

---

## Architecture

```
OutlookRegister-main/
├── main.py                          # Entry point — concurrent orchestration
├── config.json                      # All settings (browser, proxy, oauth2)
├── requirements.txt                 # Python dependencies
├── utils.py                         # Random email & password generator
├── get_token.py                     # OAuth2 PKCE authorization-code flow
│
├── controllers/
│   ├── base_controller.py           # Shared logic (smooth mouse, typing, form fill)
│   ├── patchright_controller.py     # Patchright-based (recommended, good anti-detect)
│   ├── playwright_controller.py     # Playwright + external Chromium binary
│   └── cloakbrowser_controller.py   # CloakBrowser (71 C++ patches, strongest anti-detect)
│
├── auto_reauth.py                   # Batch device-code re-auth for grok2api proxy
├── bulk_reauth.py                   # Trigger device code auth via grok2api API
├── check_poll.py / check_status.py  # Debug / poll grok2api device sessions
├── list_accounts.py                 # List grok2api accounts
├── generate_reauth_script.py        # Generate JS re-auth script
└── debug_auth.py / debug_page.py    # Debug helpers
```

### BaseController (shared registration logic)

All three browser controllers inherit from `BaseBrowserController`, which implements:

- **Human-like interaction** — smooth mouse movement, randomized click offsets, variable typing delays
- **Form automation** — email → password → birthday → first/last name → captcha
- **Captcha handling** — abstract `handle_captcha()` overridden per browser engine

### Browser engines

| Engine | Anti-detect | Notes |
|---|---|---|
| **CloakBrowser** | Strongest (71 C++ patches) | Recommended. Just set proxy. |
| **Patchright** | Good (Playwright fork with patches) | Also recommended. Just set proxy. |
| **Playwright** | Weakest | Needs fingerprint browser binary path in config. |

---

## Prerequisites

- Python 3.10+
- A **proxy pool** (residential/datacenter — IP quality directly impacts success rate)
- (Optional) Azure AD app registration for OAuth2 (see below)

---

## Installation

```bash
# 1. Clone
git clone https://github.com/lenhui731/Outlook_register.git
cd Outlook_register

# 2. Create venv
python -m venv .venv
.venv\Scripts\activate  # Windows
# source .venv/bin/activate  # Linux/Mac

# 3. Install dependencies
pip install -r requirements.txt

# 4. Install browser binary (if using Patchright or Playwright)
patchright install chromium
```

---

## Configuration

Edit `config.json` before running:

```jsonc
{
  "choose_browser": "cloakbrowser",  // "cloakbrowser" | "patchright" | "playwright"
  "email_suffix": "@outlook.com",    // "@outlook.com" or "@hotmail.com"
  "proxy": "http://127.0.0.1:7897",  // Your local proxy pool address
  "bot_protection_wait": 16,          // Seconds to wait before proceeding (anti-bot)
  "max_captcha_retries": 3,          // How many times to retry FunCaptcha
  "concurrent_flows": 3,             // Parallel browser threads
  "max_tasks": 5,                    // Total accounts to register per run

  "oauth2": {
    "enable_oauth2": false,          // Set true to capture OAuth2 tokens
    "client_id": "",                 // Azure AD App Registration client ID
    "redirect_url": "",              // e.g. "http://localhost:8000"
    "Scopes": [                      // Permissions to request
      "offline_access",
      "https://graph.microsoft.com/Mail.ReadWrite",
      "https://graph.microsoft.com/Mail.Send",
      "https://graph.microsoft.com/User.Read"
    ]
  },

  "playwright": {
    "browser_path": ""               // Path to Chromium binary (Playwright only)
  }
}
```

### OAuth2 setup (optional)

1. Go to [Azure Portal → App Registrations](https://portal.azure.com/#view/Microsoft_AAD_RegisteredApps/ApplicationsListBlade)
2. Create a new app registration
3. Add a redirect URI of type **Web** (e.g. `http://localhost:8000`)
4. Under **API permissions** → Add permissions → Microsoft Graph → Delegated → add the scopes you need
5. Copy the **Application (client) ID** into `config.json → oauth2.client_id`

---

## Usage

```bash
python main.py
```

### What gets saved

| File | Content |
|---|---|
| `Results/unlogged_email.txt` | `email: password` (registration only) |
| `Results/outlook_token.txt` | `email---password---refresh_token---access_token---expire_at` (with OAuth2) |

### Output example

```
[Success: Email Registration] - abcdefg1234567@outlook.com: Abc1!xyz
[Success: TokenAuth] - hijklmn8901234@outlook.com
[Result] - Total: 100, Success 87, Failed 13
```

---

## How registration works

1. Navigate to `https://outlook.live.com/mail/0/?prompt=create_account`
2. Accept consent ("同意并继续")
3. Enter random email address + strong password
4. Enter random birthday (year 1960-2005)
5. Enter fake first/last name (via Faker)
6. Wait for bot-protection cooldown (`bot_protection_wait` seconds)
7. Solve FunCaptcha (press-and-hold accessibility challenge)
8. Registration complete → credentials saved

### Anti-detection measures

- Randomized mouse movement with variable speed and jitter
- Human-like typing delays (40-110ms per character)
- Randomized click offsets (±5px)
- Cooldown wait matching bot-protection thresholds
- Patchright/CloakBrowser anti-fingerprint patches

---

## Troubleshooting

| Error | Cause | Fix |
|---|---|---|
| `[Error: IP]` — Cannot reach sign-up page | Bad IP / blocked | Use better proxy / rotate IP |
| `[Error: IP]` — Rate limited | Same IP registered too many accounts | Use proxy pool, lower concurrency |
| `[Error: FunCaptcha]` — Wrong captcha type | Page loaded non-standard captcha | Refresh IP, retry |
| `[Error: Timeout]` — Mailbox not initialized | Registration partial | Check IP quality, increase timeouts |
| OAuth2 token always fails | Wrong client_id / scopes / redirect | Verify Azure app config |

---

## Important notes

- **IP quality is everything.** Same IP should not register more than a few accounts. Use a residential proxy pool.
- This project is for **educational purposes only**. Automated account creation may violate Microsoft's Terms of Service.
- Selectors break when Microsoft updates the sign-up page. This tool requires maintenance.
- Never commit `config.json` with real credentials or API tokens.

---

## License

MIT
