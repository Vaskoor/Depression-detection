# 🛠 MindScan — Detailed Setup Guide

This guide walks you through every step to get MindScan running on your local machine, including troubleshooting common issues.

---

## Table of Contents

- [System Requirements](#system-requirements)
- [Step 1: Python Setup](#step-1-python-setup)
- [Step 2: Clone the Repository](#step-2-clone-the-repository)
- [Step 3: Virtual Environment](#step-3-virtual-environment)
- [Step 4: Install Dependencies](#step-4-install-dependencies)
- [Step 5: MySQL Setup](#step-5-mysql-setup)
- [Step 6: Environment Variables](#step-6-environment-variables)
- [Step 7: Django Migrations](#step-7-django-migrations)
- [Step 8: Train the Quiz Model](#step-8-train-the-quiz-model)
- [Step 9: Train the CNN Model (Optional)](#step-9-train-the-cnn-model-optional)
- [Step 10: Create Admin User](#step-10-create-admin-user)
- [Step 11: Run the Server](#step-11-run-the-server)
- [Troubleshooting](#troubleshooting)

---

## System Requirements

| Requirement | Minimum | Recommended |
|---|---|---|
| Python | 3.10 | 3.11+ |
| MySQL | 8.0 | 8.0 |
| RAM | 4 GB | 8 GB (16 GB for CNN training) |
| Storage | 2 GB free | 10 GB (for FER-2013 dataset) |
| OS | Windows 10 / Ubuntu 20.04 / macOS 11 | Any |
| GPU | Not required | CUDA-compatible (for CNN training) |

---

## Step 1: Python Setup

Check your Python version:
```bash
python --version
# or
python3 --version
```

If you don't have Python 3.10+, download it from: https://www.python.org/downloads/

---

## Step 2: Clone the Repository

```bash
git clone https://github.com/your-username/mindscan-depression-system.git
cd mindscan-depression-system
```

---

## Step 3: Virtual Environment

A virtual environment keeps dependencies isolated from your system Python.

**Linux / macOS:**
```bash
python3 -m venv venv
source venv/bin/activate
```

**Windows (Command Prompt):**
```cmd
python -m venv venv
venv\Scripts\activate.bat
```

**Windows (PowerShell):**
```powershell
python -m venv venv
venv\Scripts\Activate.ps1
```

You should see `(venv)` at the start of your terminal prompt.

---

## Step 4: Install Dependencies

```bash
pip install --upgrade pip
pip install -r requirements.txt
```

This installs: Django, mysqlclient, scikit-learn, TensorFlow, OpenCV, and all other packages.

> **Note for Windows users:** `mysqlclient` may require the MySQL C connector. Install [MySQL Connector/C](https://dev.mysql.com/downloads/connector/c/) first.

> **Note for Apple Silicon (M1/M2):** TensorFlow may need special installation:
> ```bash
> pip install tensorflow-macos tensorflow-metal
> ```

---

## Step 5: MySQL Setup

### Option A: Automated (recommended)
```bash
mysql -u root -p < scripts/setup_db.sql
```
This creates the `depression_db` database and a `mindscan_user` user.

### Option B: Manual
```sql
-- Run these commands in your MySQL client
CREATE DATABASE depression_db CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
CREATE USER 'root'@'localhost' IDENTIFIED BY 'your_password';
GRANT ALL PRIVILEGES ON depression_db.* TO 'root'@'localhost';
FLUSH PRIVILEGES;
```

### Verify MySQL is running
```bash
# Linux
sudo systemctl status mysql

# macOS (Homebrew)
brew services list | grep mysql

# Windows — check Services app for "MySQL80"
```

---

## Step 6: Environment Variables

```bash
cp .env.example .env
```

Open `.env` in any text editor and fill in:

```env
SECRET_KEY=replace-with-a-long-random-string
DEBUG=True
ALLOWED_HOSTS=localhost,127.0.0.1

DB_NAME=depression_db
DB_USER=root
DB_PASSWORD=your_mysql_root_password
DB_HOST=localhost
DB_PORT=3306

GOOGLE_MAPS_API_KEY=   # Leave blank for OpenStreetMap fallback
```

**Generate a Django secret key:**
```bash
python -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"
```

---

## Step 7: Django Migrations

```bash
python manage.py makemigrations accounts
python manage.py makemigrations quiz
python manage.py makemigrations video_analysis
python manage.py makemigrations clinics
python manage.py makemigrations results
python manage.py migrate
```

Or run all at once:
```bash
python manage.py makemigrations && python manage.py migrate
```

---

## Step 8: Train the Quiz Model

This step is **required** before the quiz works. It takes about 5 seconds:

```bash
python manage.py train_models --models quiz
```

Expected output:
```
── Training Naive Bayes Quiz Model ──
Generating synthetic dataset…
  Dataset: 1600 rows
              precision    recall  f1-score   support
     anxiety       0.87      0.91      0.89        80
     bipolar       0.91      0.89      0.90        80
        none       0.93      0.91      0.92        80
        ptsd       0.90      0.90      0.90        80
  ✓ Quiz model trained — Accuracy: 90.31%  CV: 89.81% ± 1.23%
```

---

## Step 9: Train the CNN Model (Optional)

The CNN model is used for facial emotion detection. You can skip this and the system will fall back to "Neutral" for the emotion analysis.

**To train the CNN:**

1. Download FER-2013 from Kaggle (free account required):
   ```
   https://www.kaggle.com/datasets/msambare/fer2013
   ```

2. Extract the downloaded archive and organise as:
   ```
   datasets/face_dataset/
     train/
       angry/
       disgust/
       fear/
       happy/
       neutral/
       sad/
       surprise/
     test/
       (same subdirs)
   ```

3. Run training:
   ```bash
   python manage.py train_models --models cnn
   ```

   This takes approximately:
   - CPU only: 4–8 hours
   - NVIDIA GPU (CUDA): 20–40 minutes

---

## Step 10: Create Admin User

```bash
python manage.py createsuperuser
```

Follow the prompts to set email, username, and password. You can then access `/admin/` to manage data.

---

## Step 11: Run the Server

```bash
python manage.py runserver
```

Open your browser and go to: **http://127.0.0.1:8000**

**Useful admin URL:** http://127.0.0.1:8000/admin/

---

## Troubleshooting

### `django.db.utils.OperationalError: (1045, "Access denied for user...")`
Your MySQL password in `.env` is wrong. Double-check `DB_PASSWORD`.

### `ModuleNotFoundError: No module named 'MySQLdb'`
The `mysqlclient` package failed to install. On Ubuntu:
```bash
sudo apt-get install libmysqlclient-dev
pip install mysqlclient
```
On Windows, install the MySQL Connector/C from mysql.com first.

### `ImportError: No module named 'tensorflow'`
TensorFlow failed to install. Try:
```bash
pip install tensorflow==2.13.0
```

### `ml_models/naive_bayes_model.pkl not found`
You haven't trained the model yet. Run:
```bash
python manage.py train_models --models quiz
```

### Camera not working on the recording page
- Make sure you're using `http://localhost` (not an IP address). Browsers block camera access on non-HTTPS origins except localhost.
- Check your browser permissions (click the lock icon in the address bar).

### `CSRF verification failed`
Clear your browser cookies and try again. Make sure `DEBUG=True` in your `.env`.

### Static files not loading
```bash
python manage.py collectstatic
```

---

## Production Deployment Notes

When deploying to production (e.g. AWS, DigitalOcean):

1. Set `DEBUG=False` in `.env`
2. Add your domain to `ALLOWED_HOSTS`
3. Use `gunicorn` instead of `runserver`:
   ```bash
   gunicorn depression_system.wsgi:application --bind 0.0.0.0:8000
   ```
4. Serve static files via Nginx
5. Use HTTPS — camera access requires it outside localhost
6. Set a strong `SECRET_KEY`
7. Store `.env` as environment variables in your hosting provider, not a file
