# 🚀 Quick Start Guide

Get your CV Applier Bot up and running in 10 minutes!

## Prerequisites

Before you begin, make sure you have:

- ✅ Python 3.10 or higher installed
- ✅ An OpenAI API key ([Get one here](https://platform.openai.com/api-keys))
- ✅ Your resume/CV information handy
- ✅ About 10-15 minutes

## Step-by-Step Setup

### 1️⃣ Download and Install (3 minutes)

```bash
# Clone or download the repository
git clone https://github.com/Kisitic/Automated-Job-Application-System.git
cd Automated-Job-Application-System

# Create virtual environment
python -m venv .venv

# Activate virtual environment
# Windows:
.venv\Scripts\activate
# Mac/Linux:
source .venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Install browser for automation
playwright install chromium
```

### 2️⃣ Configure Your Settings (3 minutes)

```bash
# Copy example environment file
# Windows:
copy .env.example .env
# Mac/Linux:
cp .env.example .env
```

**Edit `.env` file with your information:**

```env
# Minimum required settings:
OPENAI_API_KEY=sk-your-api-key-here
JOB_TITLES=Software Engineer,Python Developer
JOB_LOCATIONS=Remote,San Francisco
ENABLED_SCRAPERS=indeed,remoteok
```

### 3️⃣ Set Up Your Profile (3 minutes)

**Edit `setup_profile.py` with your information:**

```python
profile = UserProfile(
    # Personal
    first_name="Your",
    last_name="Name",
    email="your.email@example.com",
    phone="+1234567890",
    location="Your City, State",
    
    # Professional
    headline="Your Job Title",
    summary="Brief professional summary...",
    years_of_experience=5,
    
    # Skills
    skills=["Python", "JavaScript", "SQL", "Docker"],
    
    # Preferences
    desired_titles=["Software Engineer", "Backend Developer"],
    desired_locations=["Remote", "San Francisco"],
    remote_preference="remote_only",  # remote_only, hybrid, or onsite
    desired_salary_min=80000,
    desired_salary_max=150000,
)
```

**Run the setup:**

```bash
python setup_profile.py
```

### 4️⃣ Your First Job Search (1 minute)

```bash
# Search for jobs
python run_search.py
```

This will:
- Search across all enabled platforms
- Save new jobs to your database
- Automatically score jobs against your profile
- Show you the results!

### 5️⃣ Review Your Matches

**Option A: Web Dashboard** (Recommended for beginners)

```bash
streamlit run dashboard/app.py
```

Then open your browser to: `http://localhost:8501`

**Option B: Command Line**

```bash
# List top matches
python cli.py list --status new --limit 20

# View specific job
python cli.py view 1
```

## What's Next?

### ✍️ Generate Cover Letters

```bash
# Generate for a specific job
python cli.py cover 1

# Or generate in dashboard (easier!)
streamlit run dashboard/app.py
```

### 🤖 Apply to Jobs

**⚠️ IMPORTANT: Start in Review Mode!**

By default, the bot is set to **review mode**, which means:
- It will prepare applications but won't submit them
- You review each application before submission
- You're in complete control

```bash
# Make sure these settings are in .env:
AUTO_APPLY=false
REVIEW_BEFORE_APPLY=true

# Then apply to specific jobs:
python cli.py apply 1 2 3
```

### ⏰ Set Up Automation (Optional)

Once you're comfortable with the bot:

```bash
# Configure search interval in .env:
SEARCH_INTERVAL_HOURS=6
MAX_APPLICATIONS_PER_DAY=20

# Start the scheduler:
python -m automation.scheduler
```

This will automatically search for new jobs every 6 hours!

## Common First-Time Issues

### "No jobs found"

**Try this:**
1. Check your `ENABLED_SCRAPERS` in `.env`
2. Try broader job titles: `JOB_TITLES=Software Engineer,Developer`
3. Leave location empty for remote jobs: `JOB_LOCATIONS=`
4. Run test search: `python test_search.py`

### "OpenAI API Error"

**Try this:**
1. Verify your API key in `.env`
2. Check you have credits: https://platform.openai.com/usage
3. Try a different model: `LLM_MODEL=gpt-3.5-turbo`

### "Playwright not installed"

```bash
playwright install chromium
```

### "Module not found"

```bash
# Make sure virtual environment is activated
.venv\Scripts\activate  # Windows
source .venv/bin/activate  # Mac/Linux

# Reinstall dependencies
pip install -r requirements.txt
```

## Quick Command Reference

| What You Want | Command |
|---------------|---------|
| Search for jobs | `python run_search.py` |
| View matches | `streamlit run dashboard/app.py` |
| List jobs | `python cli.py list --status new` |
| View job details | `python cli.py view <job_id>` |
| Generate cover letter | `python cli.py cover <job_id>` |
| Apply to jobs | `python cli.py apply <job_id>` |
| View statistics | `python cli.py stats` |

## Understanding Job Scores

Jobs are scored 0-100 based on:

- 🎯 **80-100**: Excellent match - highly recommended
- 👍 **60-79**: Good match - worth considering
- 🤔 **40-59**: Moderate match - review carefully
- 👎 **0-39**: Poor match - probably skip

The AI considers:
- Title match with your preferences
- Location match (remote, hybrid, onsite)
- Required skills vs. your skills
- Salary range (if specified)
- Experience level
- Job description content

## Tips for Best Results

### 🎯 Optimize Your Profile

1. **Be specific with skills**: List all relevant technologies
2. **Detailed experience**: Include achievements and metrics
3. **Multiple job titles**: Different companies use different terms
4. **Flexible locations**: More options = more opportunities

### 🔍 Smart Searching

1. **Start broad**: Use general titles first
2. **Multiple searches**: Try different keyword combinations
3. **Remote-first**: Enable remote for more results
4. **Regular searches**: New jobs posted daily!

### 📝 Better Applications

1. **Review before applying**: Always check the auto-fill worked correctly
2. **Customize cover letters**: Edit before submitting
3. **Track your applications**: Use status updates
4. **Follow up**: Track interviews and offers

## Safety First! 🔒

**Before auto-applying:**

1. ✅ Test with `REVIEW_BEFORE_APPLY=true` first
2. ✅ Start with low `MAX_APPLICATIONS_PER_DAY` (like 5)
3. ✅ Review generated cover letters
4. ✅ Check form filling accuracy
5. ✅ Use headless mode off initially: `HEADLESS_BROWSER=false`

**Never:**

- ❌ Use real credentials on untested sites
- ❌ Apply to jobs you're not qualified for
- ❌ Exceed reasonable daily limits (20-30 max)
- ❌ Apply to same company multiple times

## Getting Help

### Check the Logs

```bash
# View logs
# Windows:
type logs\bot.log
# Mac/Linux:
cat logs/bot.log
```

### Common Log Locations

- `logs/bot.log` - Main application logs
- `logs/scraper.log` - Search and scraping logs
- `logs/automation.log` - Application automation logs
- `apply_output.log` - Detailed application attempts

### Still Stuck?

1. Read the full [README.md](README.md)
2. Check [Troubleshooting](README.md#-troubleshooting) section
3. Review [CONTRIBUTING.md](CONTRIBUTING.md) for community help
4. Open an issue on GitHub with:
   - Your Python version
   - Error messages from logs
   - Steps to reproduce

## Success Stories

Once you're up and running:

- 📊 Track your progress in the dashboard
- 📈 Monitor match scores to refine your profile
- 🎯 Focus on high-scoring opportunities
- 📝 Save time with automated cover letters
- 🚀 Apply to more jobs in less time!

## Next Steps

1. ✅ Complete this quick start
2. 📖 Read the full [README.md](README.md)
3. ⚙️ Explore advanced features
4. 🎨 Customize for your needs
5. 🤝 Contribute improvements!

---

**Happy job hunting! 🎉**

Questions? Check the [FAQ](README.md#-troubleshooting) or open an issue!
