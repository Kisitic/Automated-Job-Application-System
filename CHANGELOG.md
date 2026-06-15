# Changelog

All notable changes to CV Applier Bot will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [1.0.0] - 2024-06-15

### 🎉 Initial Release

#### Added
- **Multi-platform job scraping**: Indeed, LinkedIn, Glassdoor, RemoteOK, WeWorkRemotely, Jobicy, Himalayas
- **AI-powered job matching**: OpenAI GPT-4 integration for intelligent scoring
- **Automated cover letter generation**: Personalized letters for each job
- **Browser automation**: Playwright-based form filling and application submission
- **Web dashboard**: Streamlit interface for job management
- **CLI interface**: Command-line tools for power users
- **Background scheduler**: Automated job searches at configurable intervals
- **Desktop notifications**: Alerts for new high-match jobs
- **SQLite database**: Complete tracking of jobs, applications, and outcomes
- **Screenshot capture**: Visual proof of submitted applications
- **Google authentication**: Support for "Sign in with Google" quick-apply
- **Configuration system**: Environment-based settings via .env file
- **User profile management**: JSON-based profile storage
- **Comprehensive logging**: Multi-level logging with rich formatting

#### Features in Detail

**Scrapers**
- Indeed scraper with search and detail parsing
- LinkedIn scraper with authentication
- Glassdoor scraper for salary insights
- RemoteOK API integration for remote jobs
- WeWorkRemotely scraper for remote positions
- Jobicy scraper for tech jobs
- Himalayas scraper for startup jobs
- Base scraper class for easy extension

**AI Engine**
- Job matcher with 0-100 scoring
- Skill gap analysis (matched vs. missing)
- Detailed reasoning for each match
- Cover letter generator with customization
- Browser agent for intelligent form filling

**Automation**
- Headless browser automation
- Form field detection and filling
- Multi-step application support
- Error handling and retry logic
- Screenshot capture on submission
- Google OAuth integration

**Dashboard**
- Job statistics and charts
- Search interface with filtering
- Job board with sorting and status management
- Profile viewer and editor
- Settings configuration

**CLI Commands**
- `search` - Search for jobs
- `list` - List jobs by status
- `view` - View job details
- `score` - Score unscored jobs
- `cover` - Generate cover letter
- `apply` - Apply to specific jobs
- `status` - Update job status
- `stats` - View statistics

**Database Models**
- Job model with full details and tracking
- Application status tracking
- Cover letter storage
- Timestamps and metadata

**Configuration**
- OpenAI API integration
- Platform credentials management
- Search preferences
- Browser automation settings
- Scheduler configuration
- Notification settings

#### Technical Details
- Python 3.10+ support
- Async/await patterns throughout
- SQLAlchemy ORM with migrations
- Environment-based configuration
- Comprehensive error handling
- Rich console output
- Structured logging

### Security
- Environment variable protection
- Credential encryption in database
- HTTPS-only connections
- Rate limiting support
- .gitignore for sensitive files

### Documentation
- Comprehensive README
- Installation guide
- Configuration instructions
- Usage examples
- Troubleshooting guide
- Contributing guidelines
- Code of conduct

---

## [Unreleased]

### Planned Features
- [ ] Additional scrapers (Monster, Dice, ZipRecruiter)
- [ ] Resume tailoring per job
- [ ] Interview preparation assistant
- [ ] Email response tracking
- [ ] Chrome extension
- [ ] Mobile notifications (Telegram/Slack)
- [ ] Multi-language support
- [ ] A/B testing for cover letters
- [ ] Analytics dashboard improvements
- [ ] API endpoint for integrations

---

## Version History

### Version Numbering

We use Semantic Versioning:
- **MAJOR** version when making incompatible API changes
- **MINOR** version when adding functionality in a backwards compatible manner
- **PATCH** version when making backwards compatible bug fixes

### Release Schedule

- **Patch releases**: As needed for critical bugs
- **Minor releases**: Monthly or when significant features are ready
- **Major releases**: When breaking changes are necessary

---

## How to Update

### From Source

```bash
git pull origin main
pip install -r requirements.txt --upgrade
python -m database.migrate  # Run any database migrations
```

### Check Your Version

```python
from config.settings import settings
print(settings.APP_VERSION)
```

---

## Feedback & Issues

Found a bug or have a feature request? Please [open an issue](https://github.com/Kisitic/Automated-Job-Application-System/issues).

---

[1.0.0]: https://github.com/Kisitic/Automated-Job-Application-System/releases/tag/v1.0.0
[Unreleased]: https://github.com/Kisitic/Automated-Job-Application-System/compare/v1.0.0...HEAD
