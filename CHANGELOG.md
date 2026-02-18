# Changelog

All notable changes to MindScan will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

---

## [1.0.0] — 2025-02-17

### Added
- 🎉 Initial release of MindScan Depression Detection System
- Custom Django User model with profile (DOB, gender, phone, avatar)
- 20-question psychometric quiz (Anxiety, PTSD, Bipolar, General Depression domains)
- Gaussian Naive Bayes classifier with synthetic dataset generator
- `python manage.py train_models` management command
- 60-second webcam recording via browser `MediaRecorder API`
- CNN architecture (3 Conv blocks + BatchNorm + Dropout + Dense) for FER-2013
- OpenCV-based frame-by-frame facial emotion inference
- Rule-based fusion engine combining quiz + video signals
- Severity scoring: `(NB confidence × 0.6) + (emotion ratio × 0.4)`
- Crisis detection: Q18 ≥ 3 triggers emergency resources
- Google Maps Places API clinic finder with haversine distance sorting
- OpenStreetMap Nominatim fallback for clinic search
- Chart.js doughnut chart (quiz probabilities) and bar chart (emotion counts)
- Django REST Framework API endpoints for quiz, video, clinics
- Complete CSS design system with CSS custom properties
- Multi-step quiz JavaScript with keyboard navigation and crisis modal
- Assessment history page per user
- Django admin registrations for all models
- MySQL setup script (`scripts/setup_db.sql`)
- Comprehensive `.gitignore`, `LICENSE`, `CONTRIBUTING.md`

---

## [Unreleased]

### Planned
- [ ] Email verification on registration
- [ ] Password reset via email
- [ ] PDF export of assessment results
- [ ] Multilingual support (i18n)
- [ ] Mobile app (React Native / Flutter)
- [ ] Transfer learning with pre-trained FaceNet for improved CNN accuracy
- [ ] Real-time emotion overlay on webcam feed
- [ ] Therapist portal (separate user role)
- [ ] Appointment booking integration with clinic API
- [ ] Weekly mood check-in reminders via email
