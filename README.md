# 🤖 CV Applier Bot

> **AI-Powered Job Application Automation Platform**  
> Automate your job search with intelligent matching, personalized cover letters, and automated applications across multiple job boards.

[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![OpenAI](https://img.shields.io/badge/Powered%20by-OpenAI-412991.svg)](https://openai.com/)
[![Playwright](https://img.shields.io/badge/Browser-Playwright-45ba4b.svg)](https://playwright.dev/)

---

## 📋 Table of Contents

- [Overview](#-overview)
- [Features](#-features)
- [Architecture](#-architecture)
- [Installation](#-installation)
- [Configuration](#-configuration)
- [Usage](#-usage)
- [Project Structure](#-project-structure)
- [Supported Job Platforms](#-supported-job-platforms)
- [Troubleshooting](#-troubleshooting)
- [Contributing](#-contributing)
- [License](#-license)

---

## 🌟 Overview

**CV Applier Bot** is an intelligent job application automation system that combines AI-powered job matching, automated cover letter generation, and browser automation to streamline your job search process. It searches for jobs across multiple platforms, scores them based on your profile, generates personalized cover letters, and can automatically submit applications—saving you hours of repetitive work.

### Why Use CV Applier Bot?

- ⏱️ **Save Time**: Automate hours of daily job searching and application filling
- 🎯 **Smart Matching**: AI-powered scoring ensures you focus on the best opportunities
- ✍️ **Personalized Applications**: Auto-generated cover letters tailored to each job
- 📊 **Track Everything**: Comprehensive database tracking all jobs and applications
- 🔒 **Privacy First**: All data stored locally, full control over applications
- 🌐 **Multi-Platform**: Search across 7+ job platforms simultaneously

---

## ✨ Features

### 🔍 Multi-Platform Job Discovery
- **7+ Job Platforms**: Indeed, LinkedIn, Glassdoor, RemoteOK, WeWorkRemotely, Jobicy, Himalayas
- **Unified Search**: Single query searches across all enabled platforms
- **Real-Time Scraping**: Up-to-date job listings with deduplication
- **Remote-First**: Filter for remote, hybrid, or location-specific roles

### 🤖 AI-Powered Intelligence
- **Smart Matching**: OpenAI GPT-4 analyzes job fit against your profile
- **Skill Analysis**: Identifies matched skills and gaps for each position
- **Detailed Scoring**: 0-100 match score with reasoning for each job
- **Cover Letter Generation**: Contextual, personalized letters for each application

### 🎭 Browser Automation
- **Playwright Integration**: Robust, headless browser automation
- **Form Intelligence**: AI-driven agent adapts to different application portals
- **Auto-Fill**: Automatically fills forms with your profile data
- **Authentication Support**: Google Sign-In and platform-specific logins
- **Screenshot Capture**: Tracks submitted applications with visual proof

### 📊 Management & Tracking
- **SQLite Database**: Complete history of jobs, applications, and outcomes
- **Status Tracking**: New, Applied, Interview, Rejected, Offer stages
- **Web Dashboard**: Streamlit-based UI for easy management
- **CLI Interface**: Quick terminal commands for power users
- **Desktop Notifications**: Alerts for high-match jobs and status changes

### ⏰ Automation & Scheduling
- **Background Scheduler**: Automated job searches at set intervals
- **Batch Applications**: Apply to multiple jobs with one command
- **Rate Limiting**: Respect daily application limits
- **Review Mode**: Option to review before auto-applying

---

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                       CV Applier Bot                        │
├─────────────────────────────────────────────────────────────┤
│                                                             │
│  ┌──────────────┐    ┌──────────────┐    ┌─────────────┐ │
│  │   Scrapers   │───▶│  AI Engine   │───▶│ Automation  │ │
│  │              │    │              │    │             │ │
│  │ • Indeed     │    │ • Job Match  │    │ • Applier   │ │
│  │ • LinkedIn   │    │ • Cover      │    │ • Browser   │ │
│  │ • Glassdoor  │    │   Letter Gen │    │   Agent     │ │
│  │ • RemoteOK   │    │ • Scoring    │    │ • Auth      │ │
│  │ • Others...  │    │              │    │             │ │
│  └──────────────┘    └──────────────┘    └─────────────┘ │
│         │                    │                    │        │
│         └────────────────────┼────────────────────┘        │
│                              │                             │
│                    ┌─────────▼──────────┐                 │
│                    │   SQLite Database   │                 │
│                    │   • Jobs            │                 │
│                    │   • Applications    │                 │
│                    │   • Cover Letters   │                 │
│                    └─────────┬──────────┘                 │
│                              │                             │
│         ┌────────────────────┼────────────────────┐       │
│         │                    │                    │       │
│  ┌──────▼──────┐    ┌───────▼──────┐    ┌───────▼─────┐│
│  │  Dashboard  │    │     CLI      │    │  Scheduler  ││
│  │ (Streamlit) │    │  (Terminal)  │    │  (APSched)  ││
│  └─────────────┘    └──────────────┘    └─────────────┘│
└─────────────────────────────────────────────────────────────┘
```

### Tech Stack

| Component | Technology |
|-----------|-----------|
| **Language** | Python 3.10+ |
| **AI/LLM** | OpenAI GPT-4o-mini |
| **Browser Automation** | Playwright |
| **Web Scraping** | httpx, BeautifulSoup4, lxml |
| **Database** | SQLAlchemy + SQLite |
| **UI Dashboard** | Streamlit |
| **Scheduling** | APScheduler |
| **Notifications** | Plyer |
| **Logging** | Rich |

---

## 🚀 Installation

### Prerequisites

- **Python 3.10+** installed
- **OpenAI API Key** ([Get one here](https://platform.openai.com/api-keys))
- **Git** (optional, for cloning)

### Step 1: Clone or Download

```bash
# Option 1: Clone with Git
git clone https://github.com/Kisitic/Automated-Job-Application-System.git
cd Automated-Job-Application-System

# Option 2: Download ZIP and extract
```

### Step 2: Create Virtual Environment

```bash
# Windows
python -m venv .venv
.venv\Scripts\activate

# Linux/Mac
python3 -m venv .venv
source .venv/bin/activate
```

### Step 3: Install Dependencies

```bash
pip install -r requirements.txt
```

### Step 4: Install Playwright Browsers

```bash
playwright install chromium
```

### Step 5: Environment Configuration

Copy the example environment file:

```bash
# Windows
copy .env.example .env

# Linux/Mac
cp .env.example .env
```

Edit `.env` with your configuration (see [Configuration](#-configuration) section).

### Step 6: Set Up Your Profile

Edit `setup_profile.py` with your personal information, then run:

```bash
python setup_profile.py
```

This creates your `data/user_profile.json` file.

---

## ⚙️ Configuration

### Essential Settings

Edit your `.env` file with these required settings:

```env
# === REQUIRED ===
# OpenAI API Key (required for AI matching and cover letters)
OPENAI_API_KEY=sk-your-api-key-here

# Model to use (gpt-4o-mini is recommended for cost-effectiveness)
LLM_MODEL=gpt-4o-mini
LLM_TEMPERATURE=0.7

# === JOB SEARCH PREFERENCES ===
# Comma-separated job titles
JOB_TITLES=Software Engineer,Python Developer,AI Engineer

# Comma-separated locations (leave empty for remote/anywhere)
JOB_LOCATIONS=Remote,San Francisco,New York

# Remote preference
REMOTE_ONLY=false

# Salary range (0 = no minimum/maximum)
SALARY_MIN=80000
SALARY_MAX=150000

# Job type
JOB_TYPE=full-time

# === ENABLED SCRAPERS ===
# Platforms to search (comma-separated)
ENABLED_SCRAPERS=indeed,linkedin,remoteok,glassdoor,jobicy,weworkremotely,himalayas

# === BROWSER AUTOMATION ===
# Run browser in headless mode (no visible window)
HEADLESS_BROWSER=true
BROWSER_TIMEOUT=30000
SLOW_MO=100

# === PLATFORM CREDENTIALS (Optional but recommended) ===
# LinkedIn
LINKEDIN_EMAIL=your.email@example.com
LINKEDIN_PASSWORD=your-password

# Indeed
INDEED_EMAIL=your.email@example.com
INDEED_PASSWORD=your-password

# Google (for "Sign in with Google" quick-apply)
GOOGLE_EMAIL=your.email@gmail.com
GOOGLE_PASSWORD=your-password

# === APPLICATION SETTINGS ===
# Automatically submit applications (USE WITH CAUTION)
AUTO_APPLY=false

# Review each application before submitting
REVIEW_BEFORE_APPLY=true

# === SCHEDULER ===
# How often to search for new jobs (in hours)
SEARCH_INTERVAL_HOURS=6

# Daily application limit (to avoid spam detection)
MAX_APPLICATIONS_PER_DAY=20
```

### Profile Configuration

Edit `setup_profile.py` to include:

- **Personal Information**: Name, email, phone, location
- **Professional Summary**: Headline, summary, years of experience
- **Work Experience**: Past positions with descriptions
- **Education**: Degrees and institutions
- **Skills**: Technical and soft skills
- **Preferences**: Desired roles, locations, salary range

---

## 📖 Usage

### Quick Start

#### 1. Search for Jobs

```bash
# Search with your configured preferences
python run_search.py

# Or use CLI for custom searches
python cli.py search "Python Developer" --location "Remote"
```

#### 2. Score Jobs

```bash
# Score all new jobs against your profile
python score_jobs.py

# Or use CLI
python cli.py score --limit 50
```

#### 3. Review Jobs

```bash
# Launch web dashboard
streamlit run dashboard/app.py

# Or use CLI to list jobs
python cli.py list --status new --limit 20

# View specific job details
python cli.py view 123
```

#### 4. Apply to Jobs

```bash
# Apply to specific jobs (with review mode)
python apply_jobs.py --job-ids 123,124,125

# Or use CLI
python cli.py apply 123 124 125

# Auto-apply to top matches (CAREFUL!)
python run_apply.py --min-score 80 --limit 10
```

### Command Reference

#### CLI Commands

```bash
# Search for jobs
python cli.py search "<query>" [--location "<location>"] [--sources "<source1,source2>"]

# List jobs by status
python cli.py list [--status new|applied|interview|rejected|offer] [--limit N]

# View job details
python cli.py view <job_id>

# Score jobs
python cli.py score [--limit N]

# Generate cover letter
python cli.py cover <job_id>

# Apply to jobs
python cli.py apply <job_id1> [job_id2] [job_id3]...

# Update job status
python cli.py status <job_id> <new_status>

# View statistics
python cli.py stats
```

#### Standalone Scripts

| Script | Purpose |
|--------|---------|
| `run_search.py` | Run job search with configured preferences |
| `score_jobs.py` | Score all unscored jobs |
| `apply_jobs.py` | Apply to specific jobs by ID |
| `run_apply.py` | Auto-apply to top-scoring jobs |
| `test_search.py` | Test scrapers without saving |
| `cli.py` | Interactive command-line interface |

#### Web Dashboard

```bash
streamlit run dashboard/app.py
```

Access at: `http://localhost:8501`

**Dashboard Features:**
- 📊 Overview statistics and charts
- 🔍 Job search interface
- 📋 Job board with filtering and sorting
- 👤 Profile viewer
- ⚙️ Settings management

### Automation & Scheduling

#### Start Scheduled Job Search

```bash
# Run scheduler (searches every X hours)
python -m automation.scheduler
```

The scheduler will:
- Search for jobs at configured intervals
- Auto-score new jobs
- Send notifications for high matches
- Optionally auto-apply (if `AUTO_APPLY=true`)

---

## 📁 Project Structure

```
cv-applier-bot/
├── 📄 main.py                  # Main bot orchestrator
├── 📄 cli.py                   # CLI interface
├── 📄 requirements.txt         # Python dependencies
├── 📄 .env                     # Environment configuration (create from .env.example)
├── 📄 setup_profile.py         # Profile setup script
│
├── 📁 ai_engine/               # AI-powered components
│   ├── __init__.py
│   ├── job_matcher.py          # Job scoring and matching
│   ├── cover_letter.py         # Cover letter generation
│   ├── form_filler.py          # Form auto-fill logic
│   └── browser_agent.py        # AI browser automation agent
│
├── 📁 automation/              # Automation engines
│   ├── __init__.py
│   ├── applier.py              # Job application automation
│   ├── scheduler.py            # Background task scheduler
│   └── google_auth.py          # Google authentication handler
│
├── 📁 scrapers/                # Job board scrapers
│   ├── __init__.py
│   ├── manager.py              # Scraper orchestrator
│   ├── base_scraper.py         # Base scraper class
│   ├── indeed_scraper.py       # Indeed.com
│   ├── linkedin_scraper.py     # LinkedIn Jobs
│   ├── glassdoor_scraper.py    # Glassdoor
│   ├── remoteok_scraper.py     # RemoteOK
│   ├── weworkremotely_scraper.py # WeWorkRemotely
│   ├── jobicy_scraper.py       # Jobicy
│   └── himalayas_scraper.py    # Himalayas
│
├── 📁 database/                # Data persistence
│   ├── __init__.py
│   └── models.py               # SQLAlchemy models
│
├── 📁 config/                  # Configuration
│   ├── __init__.py
│   ├── settings.py             # App settings loader
│   └── user_profile.py         # User profile management
│
├── 📁 dashboard/               # Web UI
│   ├── __init__.py
│   └── app.py                  # Streamlit dashboard
│
├── 📁 notifications/           # Alert system
│   ├── __init__.py
│   └── notifier.py             # Desktop notifications
│
├── 📁 utils/                   # Utilities
│   ├── __init__.py
│   └── helpers.py              # Helper functions
│
├── 📁 data/                    # Data directory (auto-created)
│   ├── job_bot.db              # SQLite database
│   ├── user_profile.json       # Your profile
│   ├── cover_letters/          # Generated cover letters
│   ├── resumes/                # Your resumes
│   └── screenshots/            # Application screenshots
│
└── 📁 logs/                    # Log files (auto-created)
    ├── bot.log
    ├── scraper.log
    └── automation.log
```

---

## 🌐 Supported Job Platforms

| Platform | Status | Features | Authentication |
|----------|--------|----------|----------------|
| **Indeed** | ✅ Full | Search, scrape, auto-apply | Email/Password |
| **LinkedIn** | ✅ Full | Search, scrape, apply | Email/Password |
| **Glassdoor** | ✅ Search | Search, scrape | Optional |
| **RemoteOK** | ✅ Full | Search, scrape, API | None |
| **WeWorkRemotely** | ✅ Search | Search, scrape | None |
| **Jobicy** | ✅ Search | Search, scrape | None |
| **Himalayas** | ✅ Search | Search, scrape | None |

### Adding New Platforms

To add a new job platform:

1. Create a new scraper in `scrapers/` extending `BaseScraper`
2. Implement required methods: `search()`, `parse_listing()`, `get_job_details()`
3. Register in `scrapers/manager.py`
4. Add credentials to `.env` if needed

---

## 🐛 Troubleshooting

### Common Issues

#### **"ModuleNotFoundError" when running scripts**

```bash
# Ensure virtual environment is activated
.venv\Scripts\activate  # Windows
source .venv/bin/activate  # Linux/Mac

# Reinstall dependencies
pip install -r requirements.txt
```

#### **Playwright browsers not installed**

```bash
playwright install chromium
```

#### **OpenAI API errors**

- Check your API key in `.env`
- Verify you have credits: https://platform.openai.com/usage
- Check rate limits if getting 429 errors

#### **Scraper not finding jobs**

- Some platforms have rate limiting or anti-bot measures
- Try increasing `SLOW_MO` in `.env`
- Check if platform changed their HTML structure
- Verify credentials for authenticated platforms

#### **Applications failing to submit**

- Enable headless mode off (`HEADLESS_BROWSER=false`) to see what's happening
- Check screenshot captures in `data/screenshots/`
- Review logs in `logs/automation.log`
- Some sites have CAPTCHAs that require manual intervention

#### **Database locked errors**

```bash
# Close all instances of the bot
# Delete the database lock file
rm data/job_bot.db-journal  # Linux/Mac
del data\job_bot.db-journal  # Windows
```

### Debug Mode

Run with verbose logging:

```bash
# Set environment variable for debug logs
export LOG_LEVEL=DEBUG  # Linux/Mac
set LOG_LEVEL=DEBUG     # Windows

# Run your command
python run_search.py
```

### Log Files

Check these log files for diagnostics:

- `logs/bot.log` - Main application logs
- `logs/scraper.log` - Scraper activity
- `logs/automation.log` - Application automation
- `apply_output.log` - Detailed application attempts

---

## 🔒 Security & Privacy

### Best Practices

1. **Never commit `.env` file**: Contains sensitive credentials
2. **Use app-specific passwords**: For Gmail, use [App Passwords](https://support.google.com/accounts/answer/185833)
3. **Regular key rotation**: Change API keys and passwords periodically
4. **Review before applying**: Keep `REVIEW_BEFORE_APPLY=true` until confident
5. **Rate limiting**: Respect `MAX_APPLICATIONS_PER_DAY` to avoid bans
6. **Local storage**: All data stays on your machine

### Data Storage

All data is stored locally in the `data/` directory:

- `job_bot.db` - SQLite database (job listings, applications)
- `user_profile.json` - Your profile information
- `cover_letters/` - Generated cover letters
- `screenshots/` - Application proof captures

**No data is sent to external services except:**
- OpenAI API for job matching and cover letter generation
- Job platforms during application submission

---

## 🤝 Contributing

Contributions are welcome! Here's how you can help:

### Areas for Improvement

- 🆕 Add new job platform scrapers
- 🧠 Improve AI prompts for better matching
- 🎨 Enhance dashboard UI/UX
- 🐛 Fix bugs and issues
- 📚 Improve documentation
- ✅ Add tests

### Development Setup

```bash
# Fork and clone the repository
git clone https://github.com/yourusername/cv-applier-bot.git

# Create a feature branch
git checkout -b feature/your-feature-name

# Make your changes and commit
git add .
git commit -m "Description of changes"

# Push and create pull request
git push origin feature/your-feature-name
```

### Code Style

- Follow PEP 8 guidelines
- Add docstrings to functions
- Comment complex logic
- Update README for new features

---

## 📄 License

This project is licensed under the **MIT License** - see below for details:

```
MIT License

Copyright (c) 2024 CV Applier Bot

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```

---

## 🙏 Acknowledgments

- **OpenAI** - For GPT models powering intelligent matching
- **Playwright** - For robust browser automation
- **Streamlit** - For rapid dashboard development
- **SQLAlchemy** - For elegant database management
- All contributors and users of this project

---

## 📞 Support

Having issues or questions?

1. Check the [Troubleshooting](#-troubleshooting) section
2. Review existing [GitHub Issues](https://github.com/Kisitic/Automated-Job-Application-System/issues)
3. Create a new issue with details:
   - Python version
   - Operating system
   - Error messages and logs
   - Steps to reproduce

---

## ⚠️ Disclaimer

This tool is for educational and personal use. Always:

- Review applications before submission
- Follow job platforms' Terms of Service
- Respect rate limits and anti-bot measures
- Use responsibly and ethically
- Verify all information before applying

**Note**: Automated job applications may violate some platforms' ToS. Use at your own risk.

---

## 🗺️ Roadmap

Planned features and improvements:

- [ ] **Additional platforms**: Monster, Dice, ZipRecruiter
- [ ] **Resume tailoring**: Auto-adjust resume per job
- [ ] **Interview prep**: AI-generated interview questions
- [ ] **Analytics dashboard**: Application success metrics
- [ ] **Email integration**: Track application responses
- [ ] **Chrome extension**: One-click apply from job pages
- [ ] **Mobile notifications**: Push alerts via Telegram/Slack
- [ ] **Multi-language support**: Cover letters in different languages
- [ ] **A/B testing**: Test different cover letter styles
- [ ] **API endpoint**: Integrate with other tools

---

<div align="center">

**Made with ❤️ for job seekers everywhere**

⭐ Star this repo if you find it helpful!

[Report Bug](https://github.com/Kisitic/Automated-Job-Application-System/issues) · [Request Feature](https://github.com/Kisitic/Automated-Job-Application-System/issues) · [Documentation](https://github.com/Kisitic/Automated-Job-Application-System/wiki)

</div>
