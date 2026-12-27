# Job360

Career intelligence platform made of three FastAPI apps sharing one Python virtual environment (`env/`) and local XAMPP MySQL databases.

| App | Folder | Port | URL | MySQL Database |
| --- | --- | --- | --- | --- |
| **User Platform** | `production_side/` | `8000` | http://127.0.0.1:8000 | `job360` (reads `linkedin_jobs`) |
| **Developer Console** | `developer_side/` | `8001` | http://127.0.0.1:8001 | `linkedin_jobs` |
| **Admin Console** | `Admin_side/` | `8002` | http://127.0.0.1:8002 | `job360` |

---

## Prerequisites

- **Python 3.12**
- **XAMPP** (for local MySQL on `127.0.0.1:3306`)
- **Ollama** (optional, needed for AI Resume Optimizer & Mock Interview)
- **Google Chrome** (optional, needed for LinkedIn scraping in `developer_side` & AI Agent)

---

## Quick Start

### 1. Start MySQL
Open **XAMPP Control Panel** and click **Start** next to **MySQL**.

### 2. Activate the shared environment & install packages (first time only)
Open PowerShell in this project root folder (`Antigravity_work_sem3`):

```powershell
# Only needed if setting up a fresh machine without env\
python -m venv env
.\env\Scripts\Activate.ps1
```

Install all required packages from `requirements.txt`:
```powershell
pip install -r requirements.txt
```

Or install all required packages directly with `pip install`:
```powershell
pip install fastapi uvicorn jinja2 python-multipart pydantic pymysql pillow requests selenium beautifulsoup4
```

Individual `pip install` commands by purpose:
```powershell
# Web framework & server (all 3 apps)
pip install fastapi
pip install uvicorn
pip install jinja2
pip install python-multipart
pip install pydantic

# MySQL database connector (all 3 apps)
pip install pymysql

# Resume ATS image processing & Ollama HTTP calls (production_side)
pip install pillow
pip install requests

# LinkedIn job scraper (developer_side & AI Agent)
pip install selenium
pip install beautifulsoup4
```

If you don't want to activate `env`, run any app directly using `..\env\Scripts\uvicorn.exe` (shown below).

### 3. Start the apps (open a separate terminal for each one you need)

**Production Side (User Platform — port 8000):**
```powershell
cd production_side
..\env\Scripts\uvicorn.exe main:app --reload --port 8000
```

**Developer Side (LinkedIn Scraper Panel — port 8001):**
```powershell
cd developer_side
..\env\Scripts\uvicorn.exe main:app --reload --port 8001
```

**Admin Side (User Control Console — port 8002):**
```powershell
cd Admin_side
..\env\Scripts\uvicorn.exe main:app --reload --port 8002
```

Open the URLs in your browser:
- User site: **http://127.0.0.1:8000**
- Developer panel: **http://127.0.0.1:8001**
- Admin panel: **http://127.0.0.1:8002**

> **Default local Admin login:** `admin@job360.local` / `admin123` (change before deploying anywhere public).

---

## Optional Setup

### Local AI (Resume ATS & Mock Interview)
Install [Ollama](https://ollama.com/), then pull the model once:
```powershell
ollama pull qwen3.5:4b
```
Ollama starts automatically when you use Resume Optimizer or Mock Interview.

### Admin Gmail Alerts
To send notification emails from the Admin Console:
1. Copy `Admin_side/.env.example` to `Admin_side/.env`.
2. Fill in `SMTP_USER` and your 16-character Google App Password in `SMTP_PASSWORD`.
3. Never commit `Admin_side/.env` to Git.

---

## Project Structure

```text
Antigravity_work_sem3/
├── env/                # Shared Python virtual environment
├── requirements.txt    # Shared dependencies for all 3 apps
├── README.md
├── production_side/    # Landing, auth, dashboard, profile, resume ATS, job search, roadmap, interview, market analysis, AI agent
├── developer_side/     # LinkedIn scraper settings, live runner, JSON-to-MySQL import, DB browser
└── Admin_side/         # User management, activity & time tracking, suspend/block/delete, notifications
```

---

## Common Tips

- **Stop a server:** Press `Ctrl+C` in its terminal.
- **Avoid reload loops:** Always `cd` into the app folder (`production_side`, `developer_side`, or `Admin_side`) before running `uvicorn` so it does not watch `env/`.
- **UI changes not showing:** Hard-refresh the browser with `Ctrl+Shift+R`.
- **Database offline error:** Confirm **MySQL** is running in XAMPP and port `3306` is free.
