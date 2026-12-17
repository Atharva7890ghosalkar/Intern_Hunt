# LinkedIn Internship Email Draft Agent

A local Streamlit + Playwright + Gmail API automation tool that searches LinkedIn posts for target internship opportunities, extracts recruiter/HR email addresses, detects role/company/location metadata, stores results in SQLite, and creates **Gmail drafts only** (it never sends emails automatically).

---

## Features

- **Persistent LinkedIn Session:** Reuses a local Chrome profile (`browser_profiles/linkedin/`) so you only need to sign in when your session expires.
- **Automated Post Scraping:** Searches LinkedIn content for customizable queries, expands truncated `... more` posts, and targets internship roles:
  - `AI/ML Intern` (`aiml intern`, `ai ml intern`, `ai/ml intern`, `artificial intelligence intern`, `ml intern`)
  - `Data Science Intern` (`data science intern`, `data scientist intern`)
  - `Machine Learning Intern`
  - `Python Developer Intern` (`python developer intern`, `python intern`)
- **Draft-Only Gmail Integration:** Uses only the `https://www.googleapis.com/auth/gmail.compose` scope—never sends emails without your manual review in Gmail.
- **Resume Attachment Support:** Automatically attaches `data/resume.pdf` to created drafts if the file exists.
- **Local History & Diagnostics:** Tracks discovered opportunities and draft attempts in SQLite (`data/intern_drafts.db`) and logs errors/snapshots locally for troubleshooting.

---

## Project Structure & Ignored Local Files

Because this repository excludes sensitive credentials, personal data, and browser sessions via `.gitignore`, **several files must be created locally by you** before or during first run:

| Path | In Repo? | Purpose |
| --- | --- | --- |
| `app.py` | Yes | Main Streamlit web UI |
| `src/` | Yes | LinkedIn scraper, email parser, SQLite DB, and Gmail client |
| `requirements.txt` | Yes | Python package dependencies |
| `.env.example` | Yes | Example environment config (`GMAIL_ACCOUNT`) |
| `templates/email_template.example.txt` | Yes | Safe starter email template |
| `browser_network_diag.py` | Yes | Standalone Playwright network diagnostic script |
| **`.env`** | **No (create locally)** | Stores your `GMAIL_ACCOUNT` for OAuth login hint |
| **`credentials.json`** | **No (create locally)** | Google Cloud OAuth 2.0 Desktop client JSON |
| **`templates/email_template.txt`** | **No (auto-created / edit locally)** | Your personalized email template (name, phone, projects, links). Auto-copied from `email_template.example.txt` on first run if missing |
| **`data/resume.pdf`** | **No (optional, add locally)** | PDF resume attached to every Gmail draft |
| `token.json` | No (auto-generated) | Cached Google OAuth access & refresh token |
| `browser_profiles/linkedin/` | No (auto-generated) | Persistent Chrome profile with your LinkedIn login cookies |
| `data/intern_drafts.db` | No (auto-generated) | SQLite database of opportunities and draft history |
| `error.log` | No (auto-generated) | Runtime error log from search runs |

---

## Prerequisites

- **OS:** Windows (PowerShell commands below; adjust venv activation path for macOS/Linux)
- **Python:** 3.10+ (tested on Python 3.13)
- **Google Chrome:** Installed at `C:\Program Files\Google\Chrome\Application\chrome.exe` (configured in `src/browser_manager.py`; update `executable_path` there if Chrome is installed elsewhere)
- **Google Account & LinkedIn Account**

---

## Step-by-Step Setup

### 1. Clone and install dependencies

```powershell
git clone https://github.com/Atharva7890ghosalkar/Intern_Hunt.git
cd Intern_Hunt

python -m venv .venv
.\.venv\Scripts\Activate.ps1

pip install -r requirements.txt
playwright install chromium
```

### 2. Configure `.env`

Copy `.env.example` to `.env` and set the Gmail address you want to use for creating drafts:

```powershell
Copy-Item .env.example .env
```

Edit `.env`:

```env
GMAIL_ACCOUNT=your-email@gmail.com
```

### 3. Set up Gmail API & `credentials.json`

1. Open [Google Cloud Console](https://console.cloud.google.com/) and create (or select) a project.
2. Enable the **Gmail API** (**APIs & Services -> Library -> Gmail API -> Enable**).
3. Configure **OAuth consent screen / Google Auth Platform -> Audience**:
   - Choose **External** and keep publishing status as **Testing** (for personal use).
   - Under **Test users**, click **+ Add users** and add the exact Gmail address you put in `.env` (otherwise Google will show **Access blocked**).
   - Under **Data Access / Scopes**, add `https://www.googleapis.com/auth/gmail.compose` if prompted.
4. Go to **Clients / Credentials -> Create Credentials -> OAuth client ID**.
5. Select **Desktop app**, create it, and download the JSON file.
6. Rename the downloaded file to `credentials.json` and place it in the project root (`Intern_Hunt/credentials.json`).

> **Note:** When an OAuth app is in **Testing** mode, Google expires refresh tokens every 7 days. If you ever get `invalid_grant`, click **Reconnect Gmail Account** in the app sidebar to re-authorize in one click.

### 4. Customize your email template & resume

1. Run the app once (or copy the example file manually):
   ```powershell
   Copy-Item templates\email_template.example.txt templates\email_template.txt
   ```
2. Edit `templates/email_template.txt` (or use the **Email Template** tab in the app) with your real name, phone number, projects, GitHub, and LinkedIn URL.
3. *(Optional)* Place your PDF resume at:
   ```text
   data/resume.pdf
   ```
   If `data/resume.pdf` exists, it is automatically attached to all test and opportunity drafts.

#### Available template variables

You can use Jinja2 syntax (`{{ variable }}`) or legacy placeholders:

- `{{ recipient_email }}` (`{EMAIL}`)
- `{{ role }}` (`{ROLE_NAME}`)
- `{{ company }}` (`{COMPANY_NAME}`)
- `{{ location }}` (`{LOCATION}`)
- `{{ recruiter_name }}` (`{RECRUITER_NAME}`)
- `{{ title }}` (`{TITLE}`)
- `{{ source_url }}`
- `{{ post_excerpt }}`

*(If `company` is not detected in a post, trailing `at .` is automatically cleaned up to `.`.)*

---

## Running the Project

Start the Streamlit application:

```powershell
python -m streamlit run app.py
```

### First-time workflow inside the app

1. **Log into LinkedIn:**
   - Click **Open LinkedIn Login Browser** in the sidebar.
   - Sign in manually inside the Chrome window that opens (complete any 2FA/CAPTCHA if prompted).
   - Return to the new console window and **press `Enter`** so it saves the session to `browser_profiles/linkedin/` and closes Chrome cleanly.
2. **Verify Gmail draft creation (recommended):**
   - Open the **Gmail Test** tab and click **Create Test Draft**.
   - Approve the Google OAuth consent prompt in your browser (click **Continue** on the unverified-app warning if in Testing mode). This generates `token.json` locally and creates a draft in your Gmail Drafts folder.
3. **Search LinkedIn & create drafts:**
   - Go to the **Search** tab, review or edit the search queries, set **Max posts per query**, and optionally enable **Create Gmail drafts after search** in the sidebar.
   - Click **Search LinkedIn Posts**.
   - Review detected emails, previews, and created drafts in the **Search** and **History** tabs.

---

## Optional CLI & Diagnostic Commands

- **Log in to LinkedIn from CLI:**
  ```powershell
  python -m src.linkedin_login_cli
  ```
- **Run LinkedIn post search directly from CLI:**
  ```powershell
  python -m src.linkedin_search_cli --queries data\linkedin_queries.json --output data\linkedin_results.json --max-posts 8
  ```
- **Test Playwright browser connectivity:**
  ```powershell
  python browser_network_diag.py
  ```

---

## Troubleshooting

- **`LinkedIn session expired. Please login again.`**
  - Click **Open LinkedIn Login Browser**, sign in, and press `Enter` in the console window.
  - Make sure no leftover automated LinkedIn Chrome window is still open, or Chrome will lock `browser_profiles/linkedin/`.
- **`Access blocked: This app has not completed the Google verification process`**
  - Add your Gmail address under **Google Cloud Console -> Google Auth Platform / OAuth consent screen -> Test users** for the project in `credentials.json`.
- **`Draft failed: ('invalid_grant: Bad Request', ...)`**
  - Your `token.json` expired or was revoked. Click **Reconnect Gmail Account** in the sidebar to sign in again.
- **LinkedIn CAPTCHA or verification prompt**
  - Complete it manually in the visible browser window during login or search.

---

## Safety Notes

- The application **never** calls Gmail send APIs—it only creates drafts via `gmail.compose`.
- All credentials (`credentials.json`, `token.json`, `.env`), personal template (`templates/email_template.txt`), resume (`data/resume.pdf`), SQLite database, logs, and browser cookies (`browser_profiles/`) are excluded by `.gitignore`. Never commit them to a public repository.
