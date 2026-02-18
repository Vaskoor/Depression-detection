# Contributing to MindScan

Thank you for your interest in contributing! This document outlines the process for contributing to this project.

---

## 🐛 Reporting Bugs

Before submitting a bug report:
1. Check the [existing issues](../../issues) to avoid duplicates.
2. Use the **Bug Report** issue template.
3. Include your Python version, OS, and steps to reproduce.

---

## 💡 Suggesting Features

1. Check if the feature is already in the [roadmap](../../projects).
2. Open an issue with the **Feature Request** template.
3. Explain the problem your feature solves.

---

## 🔧 Development Setup

```bash
git clone https://github.com/your-username/mindscan-depression-system.git
cd mindscan-depression-system
python -m venv venv && source venv/bin/activate
pip install -r requirements.txt
cp .env.example .env   # fill in your values
python manage.py migrate
python manage.py train_models --models quiz
python manage.py runserver
```

---

## 📝 Pull Request Process

1. **Fork** the repository and create a branch from `main`:
   ```bash
   git checkout -b feature/your-feature-name
   # or
   git checkout -b fix/bug-description
   ```

2. **Write clean code** — follow the existing code style (PEP 8 for Python).

3. **Test your changes** before submitting.

4. **Write a clear commit message** using Conventional Commits:
   ```
   feat: add password reset via email
   fix: correct severity score calculation
   docs: update API endpoint table in README
   refactor: extract fusion logic into separate module
   style: format quiz/views.py with black
   test: add unit tests for ml_engine.predict()
   ```

5. **Update documentation** if your change affects the README, API, or URL routes.

6. **Submit the PR** against the `main` branch with:
   - A description of the change
   - A reference to the related issue (e.g. `Closes #42`)
   - Screenshots if the change affects the UI

---

## 📐 Code Style

- **Python**: Follow [PEP 8](https://pep8.org/). Use 4-space indentation.
- **HTML/CSS**: Indent with 2 spaces.
- **JavaScript**: Use `const`/`let`, no `var`. Semicolons required.
- **Commit messages**: Use [Conventional Commits](https://www.conventionalcommits.org/).

---

## 🧪 Running Tests

```bash
python manage.py test
```

---

## ⚠️ Important Notes

- **Never commit `.env`** or any real API keys.
- **Never commit trained model files** (`.pkl`, `.h5`) — they are git-ignored.
- **Mental health content**: Be thoughtful and accurate when modifying quiz questions or diagnosis logic. Always cite clinical sources.

---

Thank you for making MindScan better! 🧠
