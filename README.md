<div align="center">

# 🧠 MindScan — AI Depression Detection System

[![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://python.org)
[![Django](https://img.shields.io/badge/Django-4.2-092E20?style=for-the-badge&logo=django&logoColor=white)](https://djangoproject.com)
[![MySQL](https://img.shields.io/badge/MySQL-8.0-4479A1?style=for-the-badge&logo=mysql&logoColor=white)](https://mysql.com)
[![TensorFlow](https://img.shields.io/badge/TensorFlow-2.13-FF6F00?style=for-the-badge&logo=tensorflow&logoColor=white)](https://tensorflow.org)
[![scikit-learn](https://img.shields.io/badge/scikit--learn-1.3-F7931E?style=for-the-badge&logo=scikitlearn&logoColor=white)](https://scikit-learn.org)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg?style=for-the-badge)](LICENSE)

**A multi-modal depression screening tool combining an AI quiz classifier with real-time facial emotion detection — built with Django, Naive Bayes, and a custom CNN.**

[Report Bug](../../issues) · [Request Feature](../../issues)

</div>

---

## ⚠️ Medical Disclaimer

> **MindScan is a self-evaluation and research tool only. It does NOT constitute a clinical diagnosis and must NOT be used as a substitute for professional psychiatric assessment. If you are in crisis, please contact a mental health professional or emergency services immediately.**

---

## 📋 Table of Contents

- [About the Project](#-about-the-project)
- [Features](#-features)
- [Tech Stack](#-tech-stack)
- [System Architecture](#-system-architecture)
- [Project Structure](#-project-structure)
- [URL Routes](#-url-routes)
- [Database Schema](#-database-schema)
- [ML Models](#-ml-models)
- [Getting Started](#-getting-started)
- [Environment Variables](#-environment-variables)
- [Running the Project](#-running-the-project)
- [Training the Models](#-training-the-models)
- [API Endpoints](#-api-endpoints)
- [Contributing](#-contributing)
- [License](#-license)

---

## 🔍 About the Project

Depression affects over **300 million people worldwide** and is a leading cause of disability. MindScan is a research-grade screening system that combines:

1. **A 20-question psychometric quiz** — answers are classified by a **Gaussian Naive Bayes** model into one of four categories: Anxiety Disorder, PTSD, Bipolar Disorder, or No Significant Depression.
2. **A 60-second webcam session** — a **Convolutional Neural Network (CNN)** analyses facial expressions in real-time to detect the dominant emotional state across 7 classes.
3. **A fusion diagnosis engine** — both signals are weighted and combined to produce a final diagnosis with severity scoring.
4. **A clinic finder** — GPS-based lookup using Google Maps Places API (with OpenStreetMap fallback) to locate nearby psychiatrists.

---

## ✨ Features

| Feature | Description |
|---|---|
| 🔐 User Auth | Custom Django User model, session auth, register / login / logout |
| 📋 Psychometric Quiz | 20 clinically-informed questions across anxiety, PTSD, bipolar, and general depression domains |
| 🤖 Naive Bayes Classifier | Gaussian NB trained on quiz features; ~85–90% accuracy on held-out test set |
| 🎥 Webcam Recording | 60-second browser-based recording via `MediaRecorder API` with live countdown |
| 🧠 CNN Emotion Detection | 3-block CNN (32→64→128 filters) trained on FER-2013; classifies 7 facial emotions |
| 🔀 Fusion Engine | Rule-based + weighted fusion of quiz and video signals into a final diagnosis |
| ⚠️ Crisis Detection | Auto-flags self-harm responses (Q18 ≥ 3) and surfaces emergency resources |
| 📍 Clinic Finder | Google Maps Places API with haversine distance sorting; OpenStreetMap fallback |
| 📊 Results Dashboard | Chart.js doughnut (quiz probabilities) + bar chart (emotion distribution) |
| 📁 Assessment History | Full history of past assessments per user |
| 🛡️ Admin Panel | Django admin for users, quiz responses, video analyses, clinics |

---

## 🛠 Tech Stack

| Layer | Technology |
|---|---|
| Language | Python 3.10+ |
| Web Framework | Django 4.2 |
| Database | MySQL 8.0 |
| ML — Quiz | scikit-learn `GaussianNB` |
| ML — Video | TensorFlow / Keras CNN |
| Computer Vision | OpenCV (`cv2`) |
| Frontend | HTML5, CSS3 (custom design system), Vanilla JavaScript |
| Charts | Chart.js v4 |
| Maps | Google Maps Places API / OpenStreetMap Nominatim |
| REST | Django REST Framework |
| Config | python-decouple (`.env` file) |

---

## 🏗 System Architecture

```
┌─────────────────────────────────────────────────────────┐
│                     Browser (Client)                     │
│   HTML/CSS/JS  ·  MediaRecorder API  ·  Chart.js        │
└──────────────────────┬──────────────────────────────────┘
                       │  HTTP / AJAX / FormData
┌──────────────────────▼──────────────────────────────────┐
│                   Django (Backend)                        │
│                                                           │
│  ┌──────────┐ ┌──────────┐ ┌──────────┐ ┌───────────┐  │
│  │ accounts │ │   quiz   │ │  video   │ │  results  │  │
│  │  auth    │ │  views   │ │ analysis │ │  fusion   │  │
│  └──────────┘ └────┬─────┘ └────┬─────┘ └─────┬─────┘  │
│                    │            │              │         │
│  ┌─────────────────▼────────────▼──────────────▼──────┐ │
│  │                   MySQL Database                    │ │
│  │  users · quiz_responses · video_analysis           │ │
│  │  final_results · clinics                           │ │
│  └────────────────────────────────────────────────────┘ │
│                    │            │                         │
│  ┌─────────────────▼──┐  ┌──────▼────────────────────┐  │
│  │  Naive Bayes Model │  │  CNN Emotion Model         │  │
│  │  (naive_bayes.pkl) │  │  (cnn_emotion_model.h5)   │  │
│  └────────────────────┘  └───────────────────────────┘  │
└─────────────────────────────────────────────────────────┘
                       │
         ┌─────────────▼────────────┐
         │   Google Maps Places API  │
         │   (clinic finder)         │
         └──────────────────────────┘
```

---

## 📁 Project Structure

```
depression_system/
│
├── manage.py
├── requirements.txt
├── .env.example
├── .gitignore
├── LICENSE
├── README.md
│
├── depression_system/                 # Django project config
│   ├── settings.py
│   ├── urls.py
│   ├── context_processors.py
│   └── wsgi.py
│
├── apps/
│   ├── accounts/                      # User auth & profiles
│   │   ├── models.py                  # Custom User model
│   │   ├── forms.py
│   │   ├── views.py
│   │   ├── urls.py
│   │   └── templates/accounts/
│   │       ├── register.html
│   │       ├── login.html
│   │       └── dashboard.html
│   │
│   ├── quiz/                          # Naive Bayes quiz module
│   │   ├── models.py
│   │   ├── questions.py               # 20 structured questions
│   │   ├── ml_engine.py               # Dataset gen + training + prediction
│   │   ├── views.py
│   │   ├── urls.py
│   │   ├── api_urls.py
│   │   ├── management/commands/
│   │   │   └── train_models.py        # python manage.py train_models
│   │   └── templates/quiz/
│   │       ├── intro.html
│   │       └── quiz.html
│   │
│   ├── video_analysis/                # CNN facial emotion module
│   │   ├── models.py
│   │   ├── cnn_engine.py              # CNN architecture + training + inference
│   │   ├── views.py
│   │   ├── urls.py
│   │   ├── api_urls.py
│   │   └── templates/video/
│   │       └── record.html
│   │
│   ├── results/                       # Fusion diagnosis & history
│   │   ├── models.py
│   │   ├── diagnosis.py               # Fusion engine + severity scoring
│   │   ├── views.py
│   │   ├── urls.py
│   │   └── templates/results/
│   │       ├── result.html
│   │       └── history.html
│   │
│   └── clinics/                       # Clinic finder
│       ├── models.py
│       ├── views.py
│       ├── urls.py
│       ├── api_urls.py
│       └── templates/clinics/
│           └── map.html
│
├── ml_models/                         # Trained artefacts (git-ignored)
│   ├── naive_bayes_model.pkl
│   ├── label_encoder.pkl
│   └── cnn_emotion_model.h5
│
├── static/
│   ├── css/main.css
│   └── js/
│       ├── quiz.js
│       ├── recorder.js
│       └── clinics.js
│
├── templates/
│   ├── base.html
│   └── home.html
│
├── datasets/
│   ├── quiz_dataset.csv               # Auto-generated
│   └── face_dataset/                  # Place FER-2013 here
│
└── scripts/
    └── setup_db.sql
```

---

## 🗺 URL Routes

### Page Routes

| Method | URL | View | Description |
|--------|-----|------|-------------|
| `GET` | `/` | `accounts.landing` | Public landing page |
| `GET/POST` | `/register/` | `accounts.register_view` | User registration |
| `GET/POST` | `/accounts/login/` | `accounts.login_view` | User login |
| `GET` | `/accounts/logout/` | `accounts.logout_view` | Logout |
| `GET` | `/dashboard/` | `accounts.dashboard` | User dashboard 🔒 |
| `GET/POST` | `/profile/` | `accounts.profile_view` | Edit profile 🔒 |
| `GET` | `/quiz/` | `quiz.quiz_intro` | Quiz intro 🔒 |
| `GET` | `/quiz/start/` | `quiz.quiz_form` | 20-question quiz 🔒 |
| `GET` | `/video/` | `video.record_intro` | Video intro 🔒 |
| `GET` | `/video/record/` | `video.record_page` | Webcam recording 🔒 |
| `GET` | `/results/` | `results.result_page` | Final results 🔒 |
| `GET` | `/results/history/` | `results.history` | Past assessments 🔒 |
| `GET` | `/clinics/` | `clinics.clinic_map` | Clinic map 🔒 |
| `GET` | `/admin/` | Django Admin | Admin panel |

> 🔒 = Login required

### REST API

| Method | URL | Description |
|--------|-----|-------------|
| `POST` | `/api/quiz/submit/` | Submit quiz answers, get NB prediction |
| `POST` | `/api/video/analyze/` | Upload video blob, get emotion analysis |
| `GET` | `/api/clinics/nearby/` | Get nearby clinics by GPS coords |

---

## 🗄 Database Schema

```sql
users                   -- Custom User (extends AbstractUser)
  id, email, username, first_name, last_name,
  date_of_birth, gender, phone, avatar, created_at

quiz_responses          -- Naive Bayes results
  id, user_id(FK), answers(JSON),
  nb_prediction, confidence_score, probabilities(JSON), created_at

video_analysis          -- CNN emotion results
  id, user_id(FK), video_path, dominant_emotion,
  emotion_timeline(JSON), emotion_counts(JSON),
  frames_processed, duration_seconds, created_at

final_results           -- Fusion diagnosis
  id, user_id(FK), quiz_response_id(1:1), video_analysis_id(1:1),
  combined_diagnosis, severity, severity_score,
  recommendations(JSON), created_at

clinics                 -- Psychiatric clinic directory
  id, name, address, city, country, phone,
  latitude, longitude, rating, is_active, created_at
```

---

## 🤖 ML Models

### Naive Bayes Quiz Classifier

| Property | Detail |
|---|---|
| Algorithm | `sklearn.naive_bayes.GaussianNB` |
| Input | 20 integers (answers, scale 0–4) |
| Output classes | `anxiety` · `ptsd` · `bipolar` · `none` |
| Training samples | 1,600 synthetic (400 per class) |
| Accuracy | ~85–90% |
| Training time | ~3 seconds |

### CNN Facial Emotion Model

| Property | Detail |
|---|---|
| Architecture | Conv2D(32) → Conv2D(64) → Conv2D(128) → Dense(512) → Dense(7) |
| Input | 48×48 grayscale face crop |
| Output classes | Angry · Disgust · Fear · Happy · Sad · Surprise · Neutral |
| Dataset | [FER-2013](https://www.kaggle.com/datasets/msambare/fer2013) |
| Accuracy | ~65–70% on FER-2013 test set |

### Fusion Logic

```
Quiz: anxiety  + Video: Fear/Surprise   →  Anxiety Disorder
Quiz: anxiety  + Video: Sad/Neutral     →  Anxiety with Depressive Features
Quiz: ptsd     + Video: Fear/Angry      →  PTSD (High Confidence)
Quiz: ptsd     + Video: Sad/Neutral     →  PTSD with Emotional Blunting
Quiz: bipolar  + Video: Happy/Angry     →  Bipolar — Manic Phase
Quiz: bipolar  + Video: Sad/Neutral     →  Bipolar — Depressive Phase
Quiz: none     + Video: Sad/Fear        →  Possible Mild Depression
Quiz: none     + Video: Neutral/Happy   →  No Depression Detected
```

**Severity** = `(NB confidence × 0.6) + (emotion dominance ratio × 0.4)`

---

## 🚀 Getting Started

### Prerequisites

- Python 3.10+
- MySQL 8.0+
- Git

### Installation

```bash
# 1. Clone
git clone https://github.com/your-username/mindscan-depression-system.git
cd mindscan-depression-system

# 2. Virtual environment
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate

# 3. Install packages
pip install -r requirements.txt

# 4. MySQL setup
mysql -u root -p < scripts/setup_db.sql

# 5. Environment variables
cp .env.example .env
# Edit .env with your DB password and API keys

# 6. Migrations
python manage.py makemigrations
python manage.py migrate

# 7. Train Naive Bayes model (~5 seconds)
python manage.py train_models --models quiz

# 8. Create admin
python manage.py createsuperuser

# 9. Run
python manage.py runserver
# → http://127.0.0.1:8000
```

---

## ⚙️ Environment Variables

```env
# Django
SECRET_KEY=your-very-long-secret-key
DEBUG=True
ALLOWED_HOSTS=localhost,127.0.0.1

# MySQL
DB_NAME=depression_db
DB_USER=root
DB_PASSWORD=your_mysql_password
DB_HOST=localhost
DB_PORT=3306

# Google Maps (optional)
GOOGLE_MAPS_API_KEY=your_key_here

# Email (optional)
EMAIL_HOST=smtp.gmail.com
EMAIL_PORT=587
EMAIL_HOST_USER=your@email.com
EMAIL_HOST_PASSWORD=your_app_password
```

> `.env` is in `.gitignore` — never commit it.

---

## ▶ Running the Project

```bash
python manage.py runserver            # Development server
python manage.py runserver 8080       # Custom port
python manage.py collectstatic        # Production static files
```

---

## 🧬 Training the Models

```bash
# Naive Bayes only (no dataset needed, ~5 sec)
python manage.py train_models --models quiz

# CNN (requires FER-2013 dataset — see README)
python manage.py train_models --models cnn

# Both
python manage.py train_models --models all
```

**CNN dataset setup:**
```
datasets/face_dataset/
  train/
    angry/ disgust/ fear/ happy/ neutral/ sad/ surprise/
  test/
    angry/ disgust/ fear/ happy/ neutral/ sad/ surprise/
```
Download from: https://www.kaggle.com/datasets/msambare/fer2013

---

## 📡 API Endpoints

**Submit Quiz**
```http
POST /api/quiz/submit/
{"answers": [3, 2, 1, 3, 0, 0, 1, 0, 0, 0, 0, 1, 2, 2, 3, 2, 2, 0, 2, 3]}
```

**Analyze Video**
```http
POST /api/video/analyze/
FormData: video=<blob>
```

**Nearby Clinics**
```http
GET /api/clinics/nearby/?lat=40.7128&lng=-74.0060
```

---

## 🤝 Contributing

1. Fork the repo
2. Create a branch: `git checkout -b feature/your-feature`
3. Commit: `git commit -m "feat: description"`
4. Push: `git push origin feature/your-feature`
5. Open a Pull Request

---

## 📄 License

MIT License — see [LICENSE](LICENSE) for details.

---

## 🙏 Acknowledgements

- [FER-2013 Dataset](https://www.kaggle.com/datasets/msambare/fer2013)
- [scikit-learn](https://scikit-learn.org)
- [TensorFlow / Keras](https://tensorflow.org)
- [OpenCV](https://opencv.org)
- [Chart.js](https://chartjs.org)
- [Django](https://djangoproject.com)

---

<div align="center">Made for mental health awareness</div>
