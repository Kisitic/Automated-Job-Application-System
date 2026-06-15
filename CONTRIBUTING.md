# Contributing to CV Applier Bot

Thank you for your interest in contributing to CV Applier Bot! This document provides guidelines and instructions for contributing.

## 🤝 How to Contribute

### Reporting Bugs

If you find a bug, please create an issue with:

- **Clear title**: Summarize the problem
- **Description**: Detailed explanation of the issue
- **Steps to reproduce**: How to recreate the bug
- **Expected behavior**: What should happen
- **Actual behavior**: What actually happens
- **Environment**: OS, Python version, relevant dependencies
- **Logs**: Error messages and relevant log files

### Suggesting Features

Feature requests are welcome! Please include:

- **Use case**: Why is this feature needed?
- **Description**: What should the feature do?
- **Examples**: How would it work in practice?
- **Alternatives**: Have you considered other solutions?

### Pull Requests

1. **Fork the repository**
   ```bash
   git clone https://github.com/Kisitic/Automated-Job-Application-System.git
   cd Automated-Job-Application-System
   ```

2. **Create a feature branch**
   ```bash
   git checkout -b feature/your-feature-name
   ```

3. **Make your changes**
   - Write clear, commented code
   - Follow existing code style
   - Add docstrings to functions
   - Update documentation if needed

4. **Test your changes**
   ```bash
   # Run the bot to ensure it works
   python run_search.py
   python score_jobs.py
   ```

5. **Commit your changes**
   ```bash
   git add .
   git commit -m "Add feature: description of your changes"
   ```

6. **Push to your fork**
   ```bash
   git push origin feature/your-feature-name
   ```

7. **Create a Pull Request**
   - Go to the original repository
   - Click "New Pull Request"
   - Provide clear description of changes
   - Reference any related issues

## 📋 Development Guidelines

### Code Style

- **Follow PEP 8**: Python style guide
- **Use type hints**: Where appropriate
- **Write docstrings**: For all public functions/classes
- **Comment complex logic**: Help others understand your code
- **Keep it DRY**: Don't Repeat Yourself

Example:

```python
def score_job(job: dict, profile: UserProfile) -> dict:
    """
    Score a job against the user's profile.
    
    Args:
        job: Dictionary containing job details (title, company, description, etc.)
        profile: UserProfile object with candidate information
        
    Returns:
        Dictionary with score, reasons, matched skills, and missing skills
        
    Example:
        >>> score = matcher.score_job(job_dict, my_profile)
        >>> print(score['score'])
        85.5
    """
    # Implementation here...
```

### Project Structure

When adding new features:

- **Scrapers**: Add to `scrapers/` directory
- **AI features**: Add to `ai_engine/` directory
- **Automation**: Add to `automation/` directory
- **Utils**: Add to `utils/` directory
- **Database changes**: Update `database/models.py`

### Testing

While we don't have a formal test suite yet, please:

- Test your changes thoroughly
- Try different scenarios and edge cases
- Check error handling
- Verify it works with existing features

### Documentation

Update documentation when:

- Adding new features
- Changing existing behavior
- Adding new configuration options
- Creating new scripts or commands

Files to update:
- `README.md` - Main documentation
- `CHANGELOG.md` - Version history (create if needed)
- Inline code comments
- Docstrings

## 🎯 Areas We Need Help

### High Priority

1. **Additional scrapers**: Monster, Dice, ZipRecruiter, etc.
2. **Testing**: Unit tests, integration tests
3. **Error handling**: More robust error recovery
4. **Resume tailoring**: Auto-adjust resume per job
5. **Analytics**: Better tracking and reporting

### Medium Priority

6. **UI improvements**: Better dashboard design
7. **Mobile notifications**: Telegram/Slack integration
8. **Interview prep**: Generate interview questions
9. **Email integration**: Track responses
10. **Multi-language**: Support other languages

### Low Priority (But Welcome!)

11. **Performance optimization**: Speed improvements
12. **Code refactoring**: Clean up technical debt
13. **Documentation**: More examples and guides
14. **Accessibility**: Better screen reader support
15. **Internationalization**: UI in multiple languages

## 🔧 Setting Up Development Environment

### 1. Clone and Install

```bash
git clone https://github.com/Kisitic/Automated-Job-Application-System.git
cd Automated-Job-Application-System
python -m venv .venv
source .venv/bin/activate  # or .venv\Scripts\activate on Windows
pip install -r requirements.txt
playwright install chromium
```

### 2. Configure Environment

```bash
cp .env.example .env
# Edit .env with your settings
```

### 3. Set Up Profile

```bash
# Edit setup_profile.py with test data
python setup_profile.py
```

### 4. Test Run

```bash
# Test search
python test_search.py

# Test scoring
python score_jobs.py

# Launch dashboard
streamlit run dashboard/app.py
```

## 📝 Commit Message Guidelines

Use clear, descriptive commit messages:

```
<type>: <subject>

<body>

<footer>
```

**Types:**
- `feat`: New feature
- `fix`: Bug fix
- `docs`: Documentation changes
- `style`: Code style changes (formatting, etc.)
- `refactor`: Code refactoring
- `test`: Adding or updating tests
- `chore`: Maintenance tasks

**Examples:**

```
feat: Add Monster.com scraper

Implemented Monster.com scraper with search and detail parsing.
Supports location filtering and salary ranges.

Closes #123
```

```
fix: Handle missing job descriptions gracefully

Some job listings don't include descriptions, causing crashes.
Added null checks and default values.

Fixes #456
```

## 🐛 Debugging Tips

### Enable Debug Logging

```python
# In your code
import logging
logging.basicConfig(level=logging.DEBUG)
```

### Common Issues

**Import errors**: Make sure project root is in path
```python
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
```

**Database locked**: Close all instances before running
```bash
rm data/job_bot.db-journal
```

**Browser issues**: Disable headless to see what's happening
```env
HEADLESS_BROWSER=false
```

## 🔐 Security Considerations

When contributing:

- **Never commit credentials**: Use `.env` for secrets
- **Sanitize user input**: Always validate and clean inputs
- **Review scrapers**: Ensure they respect robots.txt
- **Rate limiting**: Add delays to avoid overwhelming servers
- **HTTPS only**: Use secure connections for API calls

## 📜 Code of Conduct

### Our Standards

- Be respectful and inclusive
- Welcome newcomers
- Accept constructive criticism
- Focus on what's best for the community
- Show empathy towards others

### Unacceptable Behavior

- Harassment or discriminatory language
- Trolling or insulting comments
- Publishing others' private information
- Other unprofessional conduct

## 🙋 Questions?

- **General questions**: Open a [GitHub Discussion](https://github.com/Kisitic/Automated-Job-Application-System/discussions)
- **Bug reports**: Create an [Issue](https://github.com/Kisitic/Automated-Job-Application-System/issues)
- **Feature requests**: Create an Issue with [Feature Request] tag
- **Security issues**: Email directly (don't post publicly)

## 📄 License

By contributing, you agree that your contributions will be licensed under the MIT License.

---

Thank you for contributing to CV Applier Bot! 🎉
