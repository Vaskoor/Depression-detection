# 🗺 MindScan — Complete Route Reference

This document is the single source of truth for all URLs, API endpoints, and their corresponding views, templates, and authentication requirements.

---

## Page Routes

### Public Routes (no login required)

| Method | URL | View Function | Template | Description |
|--------|-----|---------------|----------|-------------|
| `GET` | `/` | `apps.accounts.views.landing` | `templates/home.html` | Landing page |
| `GET/POST` | `/register/` | `apps.accounts.views.register_view` | `accounts/register.html` | User registration |
| `GET/POST` | `/accounts/login/` | `apps.accounts.views.login_view` | `accounts/login.html` | User login |
| `GET` | `/accounts/logout/` | `apps.accounts.views.logout_view` | — (redirect) | Logout user |
| `GET` | `/admin/` | Django admin | Django built-in | Admin panel |

---

### Authenticated Routes 🔒

#### Accounts App (`apps/accounts/`)

| Method | URL | View Function | Template | Description |
|--------|-----|---------------|----------|-------------|
| `GET` | `/dashboard/` | `accounts.views.dashboard` | `accounts/dashboard.html` | User dashboard with stats and history |
| `GET/POST` | `/profile/` | `accounts.views.profile_view` | `accounts/profile.html` | View and edit user profile |

#### Quiz App (`apps/quiz/`)

| Method | URL | View Function | Template | Description |
|--------|-----|---------------|----------|-------------|
| `GET` | `/quiz/` | `quiz.views.quiz_intro` | `quiz/intro.html` | Quiz introduction and instructions |
| `GET` | `/quiz/start/` | `quiz.views.quiz_form` | `quiz/quiz.html` | Interactive 20-question quiz form |

#### Video Analysis App (`apps/video_analysis/`)

| Method | URL | View Function | Template | Description |
|--------|-----|---------------|----------|-------------|
| `GET` | `/video/` | `video_analysis.views.record_intro` | `video/intro.html` | Video recording introduction |
| `GET` | `/video/record/` | `video_analysis.views.record_page` | `video/record.html` | 60-second webcam recording page |

#### Results App (`apps/results/`)

| Method | URL | View Function | Template | Description |
|--------|-----|---------------|----------|-------------|
| `GET` | `/results/` | `results.views.result_page` | `results/result.html` | Final diagnosis with charts |
| `GET` | `/results/history/` | `results.views.history` | `results/history.html` | All past assessments |

#### Clinics App (`apps/clinics/`)

| Method | URL | View Function | Template | Description |
|--------|-----|---------------|----------|-------------|
| `GET` | `/clinics/` | `clinics.views.clinic_map` | `clinics/map.html` | Google Maps clinic finder |

---

## REST API Endpoints

All API endpoints require session authentication (login first via `/accounts/login/`). All `POST` requests require the `X-CSRFToken` header.

---

### Quiz API — `apps/quiz/api_urls.py`

#### `POST /api/quiz/submit/`

Submit 20 quiz answers and receive a Naive Bayes depression classification.

**Request Headers:**
```
Content-Type: application/json
X-CSRFToken: <csrf_token>
```

**Request Body:**
```json
{
  "answers": [3, 2, 1, 3, 0, 0, 1, 0, 0, 0, 0, 1, 2, 2, 3, 2, 2, 0, 2, 3]
}
```

| Field | Type | Constraints | Description |
|-------|------|-------------|-------------|
| `answers` | `array[int]` | Length = 20, values 0–4 | Quiz answers in question order |

**Success Response `200`:**
```json
{
  "success": true,
  "quiz_response_id": 42,
  "prediction": "anxiety",
  "confidence": 0.8734,
  "probabilities": {
    "anxiety": 0.8734,
    "bipolar": 0.0521,
    "none":    0.0412,
    "ptsd":    0.0333
  },
  "crisis": false,
  "redirect_url": "/results/?quiz_id=42"
}
```

**Error Responses:**

| Status | Body | Cause |
|--------|------|-------|
| `400` | `{"error": "Please answer all 20 questions."}` | `answers` array length ≠ 20 |
| `400` | `{"error": "Invalid answer values."}` | Values outside 0–4 |
| `400` | `{"error": "Invalid JSON payload."}` | Malformed request body |
| `405` | `{"error": "POST required"}` | Wrong HTTP method |
| `500` | `{"error": "An unexpected error occurred."}` | Server/model error |

**Crisis flag:** If `answers[17]` (Q18 — self-harm) ≥ 3, `"crisis": true` is returned. The frontend will display emergency resources before redirecting.

---

### Video API — `apps/video_analysis/api_urls.py`

#### `POST /api/video/analyze/`

Upload a recorded video blob. The server runs OpenCV + CNN analysis frame-by-frame and returns emotion aggregates.

**Request Headers:**
```
Content-Type: multipart/form-data
X-CSRFToken: <csrf_token>
```

**Request Body (FormData):**

| Field | Type | Constraints | Description |
|-------|------|-------------|-------------|
| `video` | `File` | Max 100 MB, `.webm` / `.mp4` | Recorded webcam video |

**Success Response `200`:**
```json
{
  "success": true,
  "video_analysis_id": 17,
  "dominant_emotion": "Sad",
  "emotion_counts": {
    "Angry":    2,
    "Disgust":  0,
    "Fear":     3,
    "Happy":    1,
    "Sad":      14,
    "Surprise": 1,
    "Neutral":  5
  },
  "frames_processed": 26
}
```

**Notes:**
- Frames are sampled every 15 frames (configurable in `cnn_engine.py`).
- If the CNN model is not yet trained, returns `dominant_emotion: "Neutral"` as fallback (does not fail).
- Video is saved to `media/videos/` on the server.

**Error Responses:**

| Status | Body | Cause |
|--------|------|-------|
| `400` | `{"error": "No video file received."}` | Missing `video` field |
| `400` | `{"error": "Video file too large (max 100 MB)."}` | File exceeds 100 MB |

---

### Clinics API — `apps/clinics/api_urls.py`

#### `GET /api/clinics/nearby/`

Find psychiatric clinics near a GPS coordinate. Tries Google Maps → local DB → OpenStreetMap in order.

**Query Parameters:**

| Param | Type | Required | Description |
|-------|------|----------|-------------|
| `lat` | `float` | ✅ | Latitude (e.g. `40.7128`) |
| `lng` | `float` | ✅ | Longitude (e.g. `-74.0060`) |

**Example:**
```
GET /api/clinics/nearby/?lat=40.7128&lng=-74.0060
```

**Success Response `200`:**
```json
{
  "clinics": [
    {
      "name":     "NYC Psychiatry & Mental Health",
      "address":  "350 5th Ave, New York, NY 10118",
      "lat":      40.7484,
      "lng":      -73.9967,
      "rating":   4.6,
      "distance": 0.83,
      "open_now": true,
      "phone":    "+1 212-555-0100",
      "source":   "google"
    }
  ]
}
```

Results are sorted by `distance` (ascending, in km).

**Error Responses:**

| Status | Body | Cause |
|--------|------|-------|
| `400` | `{"error": "lat and lng are required."}` | Missing parameters |
| `400` | `{"error": "Invalid coordinates."}` | Non-numeric values |

**Fallback chain:**
1. Google Maps Places API (if `GOOGLE_MAPS_API_KEY` is set)
2. Local MySQL `clinics` table (within 50 km)
3. OpenStreetMap Nominatim (free, rate-limited)

---

## URL Configuration Files

```
depression_system/urls.py          ← Root dispatcher
apps/accounts/urls.py              ← accounts namespace
apps/quiz/urls.py                  ← quiz namespace
apps/quiz/api_urls.py              ← /api/quiz/
apps/video_analysis/urls.py        ← video namespace
apps/video_analysis/api_urls.py    ← /api/video/
apps/results/urls.py               ← results namespace
apps/clinics/urls.py               ← clinics namespace
apps/clinics/api_urls.py           ← /api/clinics/
```

---

## User Flow (Happy Path)

```
/                          ← Landing (public)
  ↓  click "Get Started"
/register/                 ← Register account
  ↓  redirect on success
/dashboard/                ← Dashboard
  ↓  click "Take New Assessment"
/quiz/                     ← Quiz intro
  ↓  click "Start Quiz"
/quiz/start/               ← Answer 20 questions
  ↓  submit via POST /api/quiz/submit/
/video/record/             ← 60-second webcam recording
  ↓  auto-upload to POST /api/video/analyze/
/results/?quiz_id=N        ← Final diagnosis + charts
  ↓  click "Find Clinics"
/clinics/                  ← Map + clinic list
```

---

## Authentication Notes

- Login URL: `/accounts/login/`
- Redirect after login: `/dashboard/`
- Redirect after logout: `/` (landing)
- Unauthenticated users visiting protected routes are redirected to `/accounts/login/?next=<original_url>`
- CSRF protection is enforced on all `POST` requests via Django's `CsrfViewMiddleware`
