# MindScan — AI Depression Detection System

A Django platform that screens for depressive-signal patterns using a quiz
engine, an ML core, and video analysis, with clinician-facing results,
clinic discovery, and a personal mood journal.

## Modules

- **Quiz engine** — adaptive questions with a persisted response model
- **ML engine** — training command (`train_models`) and evaluation reports
- **Results and diagnosis** — scored outcomes with history
- **Video analysis** — expression-signal extraction (CNN engine stubs kept
  out of the request path)
- **Clinics** — a directory with a map view
- **Mood journal** (`apps/journal`) — daily entries with a lexicon-based
  mood score, streak tracking and a weekly trend summary
- **PHQ-9 scoring** (`apps/assessment/phq9.py`) — published severity bands,
  the item-9 self-harm workflow flag, and validation
- **Evaluation** (`ml/evaluation.py`) — pure-python confusion matrix,
  precision/recall/F1 and rank-based ROC-AUC so reports never need numpy

## Clinical safety

The PHQ-9 module follows the published instrument: any positive response on
item 9 routes the user to crisis resources and marks the result for clinician
review. Automated scores are screening signals, not diagnoses.

## Running

```bash
pip install -r requirements.txt
python manage.py migrate
python manage.py runserver
```

## Tests

```bash
python manage.py test apps.assessment
python manage.py test tests.test_evaluation
```

## License

MIT — see [LICENSE](LICENSE).
