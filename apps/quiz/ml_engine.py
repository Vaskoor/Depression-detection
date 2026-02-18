"""
Naive Bayes ML Engine for Depression Quiz Classification.

Usage:
    python -m apps.quiz.ml_engine          # Generate dataset + train model
    from apps.quiz.ml_engine import predict
"""

import os
import pickle
import logging
import numpy as np
import pandas as pd
from pathlib import Path
from sklearn.naive_bayes import GaussianNB
from sklearn.model_selection import train_test_split, cross_val_score
from sklearn.preprocessing import LabelEncoder
from sklearn.metrics import classification_report, confusion_matrix, accuracy_score

logger = logging.getLogger(__name__)

# ─── Paths ────────────────────────────────────────────────────────────────────
BASE_DIR      = Path(__file__).resolve().parent.parent.parent
MODELS_DIR    = BASE_DIR / 'ml_models'
DATASET_PATH  = BASE_DIR / 'datasets' / 'quiz_dataset.csv'
MODEL_PATH    = MODELS_DIR / 'naive_bayes_model.pkl'
ENCODER_PATH  = MODELS_DIR / 'label_encoder.pkl'

MODELS_DIR.mkdir(parents=True, exist_ok=True)
(BASE_DIR / 'datasets').mkdir(parents=True, exist_ok=True)

LABELS = ['anxiety', 'ptsd', 'bipolar', 'none']
N_SAMPLES_PER_CLASS = 400   # 400 × 4 = 1,600 training samples


# ─── Dataset Generation ───────────────────────────────────────────────────────

def _gaussian(mu, sigma, n, low=0, high=4):
    """Generate clipped Gaussian integer samples."""
    return np.clip(np.round(np.random.normal(mu, sigma, n)), low, high).astype(int)


def generate_dataset(n_per_class: int = N_SAMPLES_PER_CLASS, save: bool = True) -> pd.DataFrame:
    """
    Generate a synthetic quiz dataset with realistic feature distributions per class.

    Feature order matches QUESTIONS list (Q1–Q20).
    """
    np.random.seed(42)
    rows = []

    # Q columns: q1…q20
    cols = [f'q{i}' for i in range(1, 21)] + ['label']

    # ── Anxiety profiles ──────────────────────────────────────────────────────
    # High: q1-q4 (anxiety), q13-q17 (general depression)
    for _ in range(n_per_class):
        r  = [0] * 20
        r[0]  = _gaussian(3.2, 0.6, 1)[0]   # Q1  excessive worry
        r[1]  = _gaussian(3.0, 0.7, 1)[0]   # Q2  restlessness
        r[2]  = _gaussian(2.5, 0.8, 1)[0]   # Q3  panic attacks
        r[3]  = _gaussian(2.8, 0.7, 1)[0]   # Q4  social avoidance
        r[4]  = _gaussian(1.0, 0.8, 1)[0]   # Q5  trauma (low)
        r[5]  = _gaussian(0.8, 0.7, 1)[0]   # Q6  flashbacks (low)
        r[6]  = _gaussian(1.5, 0.8, 1)[0]   # Q7  emotional numbness
        r[7]  = _gaussian(1.2, 0.8, 1)[0]   # Q8  hypervigilance
        r[8]  = _gaussian(0.5, 0.5, 1)[0]   # Q9  high energy (low)
        r[9]  = _gaussian(0.5, 0.5, 1)[0]   # Q10 euphoria (low)
        r[10] = _gaussian(0.4, 0.5, 1)[0]   # Q11 impulsivity (low)
        r[11] = _gaussian(1.0, 0.7, 1)[0]   # Q12 mood swings
        r[12] = _gaussian(2.2, 0.8, 1)[0]   # Q13 sadness
        r[13] = _gaussian(2.0, 0.8, 1)[0]   # Q14 anhedonia
        r[14] = _gaussian(2.5, 0.7, 1)[0]   # Q15 sleep issues
        r[15] = _gaussian(2.2, 0.7, 1)[0]   # Q16 fatigue
        r[16] = _gaussian(2.0, 0.7, 1)[0]   # Q17 concentration
        r[17] = _gaussian(0.6, 0.6, 1)[0]   # Q18 self-harm (low)
        r[18] = _gaussian(2.0, 1.0, 1)[0]   # Q19 duration
        r[19] = _gaussian(2.5, 0.7, 1)[0]   # Q20 impact
        rows.append(r + ['anxiety'])

    # ── PTSD profiles ─────────────────────────────────────────────────────────
    for _ in range(n_per_class):
        r  = [0] * 20
        r[0]  = _gaussian(1.5, 0.8, 1)[0]   # Q1  worry (moderate)
        r[1]  = _gaussian(2.0, 0.8, 1)[0]   # Q2  restlessness
        r[2]  = _gaussian(1.8, 0.9, 1)[0]   # Q3  panic
        r[3]  = _gaussian(2.0, 0.8, 1)[0]   # Q4  social avoidance
        r[4]  = _gaussian(3.5, 0.5, 1)[0]   # Q5  trauma (HIGH)
        r[5]  = _gaussian(3.2, 0.6, 1)[0]   # Q6  flashbacks (HIGH)
        r[6]  = _gaussian(3.0, 0.6, 1)[0]   # Q7  emotional numbness (HIGH)
        r[7]  = _gaussian(3.2, 0.6, 1)[0]   # Q8  hypervigilance (HIGH)
        r[8]  = _gaussian(0.8, 0.7, 1)[0]   # Q9  high energy (low)
        r[9]  = _gaussian(0.7, 0.6, 1)[0]   # Q10 euphoria (low)
        r[10] = _gaussian(0.6, 0.6, 1)[0]   # Q11 impulsivity
        r[11] = _gaussian(1.8, 0.8, 1)[0]   # Q12 mood swings
        r[12] = _gaussian(2.5, 0.7, 1)[0]   # Q13 sadness
        r[13] = _gaussian(2.2, 0.8, 1)[0]   # Q14 anhedonia
        r[14] = _gaussian(2.8, 0.7, 1)[0]   # Q15 sleep issues
        r[15] = _gaussian(2.3, 0.7, 1)[0]   # Q16 fatigue
        r[16] = _gaussian(1.8, 0.7, 1)[0]   # Q17 concentration
        r[17] = _gaussian(1.0, 0.8, 1)[0]   # Q18 self-harm
        r[18] = _gaussian(2.5, 1.0, 1)[0]   # Q19 duration
        r[19] = _gaussian(3.0, 0.7, 1)[0]   # Q20 impact
        rows.append(r + ['ptsd'])

    # ── Bipolar profiles ──────────────────────────────────────────────────────
    for _ in range(n_per_class):
        r  = [0] * 20
        r[0]  = _gaussian(1.5, 0.9, 1)[0]   # Q1  worry
        r[1]  = _gaussian(2.0, 0.9, 1)[0]   # Q2  restlessness
        r[2]  = _gaussian(1.2, 0.8, 1)[0]   # Q3  panic
        r[3]  = _gaussian(1.0, 0.8, 1)[0]   # Q4  social avoidance (low)
        r[4]  = _gaussian(1.2, 0.8, 1)[0]   # Q5  trauma
        r[5]  = _gaussian(0.8, 0.7, 1)[0]   # Q6  flashbacks (low)
        r[6]  = _gaussian(2.0, 0.9, 1)[0]   # Q7  emotional numbness
        r[7]  = _gaussian(1.0, 0.7, 1)[0]   # Q8  hypervigilance
        r[8]  = _gaussian(3.2, 0.6, 1)[0]   # Q9  high energy (HIGH)
        r[9]  = _gaussian(3.0, 0.6, 1)[0]   # Q10 euphoria (HIGH)
        r[10] = _gaussian(2.8, 0.7, 1)[0]   # Q11 impulsivity (HIGH)
        r[11] = _gaussian(3.5, 0.5, 1)[0]   # Q12 mood swings (HIGH)
        r[12] = _gaussian(2.8, 0.7, 1)[0]   # Q13 sadness (high — depressive phase)
        r[13] = _gaussian(2.5, 0.7, 1)[0]   # Q14 anhedonia
        r[14] = _gaussian(2.8, 0.7, 1)[0]   # Q15 sleep
        r[15] = _gaussian(2.0, 0.7, 1)[0]   # Q16 fatigue
        r[16] = _gaussian(2.2, 0.8, 1)[0]   # Q17 concentration
        r[17] = _gaussian(1.2, 0.9, 1)[0]   # Q18 self-harm
        r[18] = _gaussian(2.5, 1.0, 1)[0]   # Q19 duration
        r[19] = _gaussian(3.0, 0.6, 1)[0]   # Q20 impact
        rows.append(r + ['bipolar'])

    # ── None / No depression ──────────────────────────────────────────────────
    for _ in range(n_per_class):
        r  = [0] * 20
        r[0]  = _gaussian(0.5, 0.5, 1)[0]
        r[1]  = _gaussian(0.6, 0.5, 1)[0]
        r[2]  = _gaussian(0.3, 0.4, 1)[0]
        r[3]  = _gaussian(0.5, 0.5, 1)[0]
        r[4]  = _gaussian(0.4, 0.4, 1)[0]
        r[5]  = _gaussian(0.3, 0.4, 1)[0]
        r[6]  = _gaussian(0.5, 0.5, 1)[0]
        r[7]  = _gaussian(0.4, 0.4, 1)[0]
        r[8]  = _gaussian(0.7, 0.6, 1)[0]
        r[9]  = _gaussian(0.6, 0.5, 1)[0]
        r[10] = _gaussian(0.4, 0.4, 1)[0]
        r[11] = _gaussian(0.5, 0.5, 1)[0]
        r[12] = _gaussian(0.6, 0.5, 1)[0]
        r[13] = _gaussian(0.5, 0.5, 1)[0]
        r[14] = _gaussian(0.8, 0.6, 1)[0]
        r[15] = _gaussian(0.6, 0.5, 1)[0]
        r[16] = _gaussian(0.6, 0.5, 1)[0]
        r[17] = _gaussian(0.1, 0.2, 1)[0]
        r[18] = _gaussian(0.5, 0.5, 1)[0]
        r[19] = _gaussian(0.4, 0.5, 1)[0]
        rows.append(r + ['none'])

    df = pd.DataFrame(rows, columns=cols)
    df = df.sample(frac=1, random_state=42).reset_index(drop=True)

    if save:
        df.to_csv(DATASET_PATH, index=False)
        logger.info(f"Dataset saved to {DATASET_PATH}  ({len(df)} rows)")

    return df


# ─── Training ────────────────────────────────────────────────────────────────

def train_model(df: pd.DataFrame = None) -> dict:
    """Train Gaussian Naive Bayes on quiz data. Returns performance metrics."""
    if df is None:
        if DATASET_PATH.exists():
            df = pd.read_csv(DATASET_PATH)
        else:
            df = generate_dataset()

    X = df.drop('label', axis=1).values
    y = df['label'].values

    le = LabelEncoder()
    y_enc = le.fit_transform(y)

    X_train, X_test, y_train, y_test = train_test_split(
        X, y_enc, test_size=0.2, random_state=42, stratify=y_enc
    )

    model = GaussianNB()
    model.fit(X_train, y_train)

    y_pred = model.predict(X_test)
    acc    = accuracy_score(y_test, y_pred)
    cv     = cross_val_score(model, X, y_enc, cv=5, scoring='accuracy')

    report = classification_report(y_test, y_pred, target_names=le.classes_, output_dict=True)
    cm     = confusion_matrix(y_test, y_pred)

    # Persist artefacts
    with open(MODEL_PATH,   'wb') as f: pickle.dump(model, f)
    with open(ENCODER_PATH, 'wb') as f: pickle.dump(le,    f)

    metrics = {
        'accuracy':      round(acc, 4),
        'cv_mean':       round(cv.mean(), 4),
        'cv_std':        round(cv.std(),  4),
        'report':        report,
        'confusion_matrix': cm.tolist(),
        'classes':       list(le.classes_),
    }

    logger.info(
        f"Model trained — Accuracy: {acc:.2%}  |  CV: {cv.mean():.2%} ± {cv.std():.2%}"
    )
    print(classification_report(y_test, y_pred, target_names=le.classes_))
    return metrics


# ─── Prediction ───────────────────────────────────────────────────────────────

_model   = None
_encoder = None


def _load_artefacts():
    global _model, _encoder
    if _model is None:
        if not MODEL_PATH.exists():
            print("Model not found — training now…")
            train_model()
        with open(MODEL_PATH,   'rb') as f: _model   = pickle.load(f)
        with open(ENCODER_PATH, 'rb') as f: _encoder = pickle.load(f)


def predict(answers: list) -> dict:
    """
    Predict depression type from a list of 20 integer answers.

    Returns:
        {
            'label':        str,       # 'anxiety' | 'ptsd' | 'bipolar' | 'none'
            'confidence':   float,     # highest class probability
            'probabilities': dict,     # {class: prob} for all classes
        }
    """
    _load_artefacts()
    X     = np.array(answers, dtype=float).reshape(1, -1)
    pred  = _model.predict(X)[0]
    proba = _model.predict_proba(X)[0]
    label = _encoder.inverse_transform([pred])[0]
    prob_dict = {cls: round(float(p), 4) for cls, p in zip(_encoder.classes_, proba)}
    return {
        'label':         label,
        'confidence':    round(float(max(proba)), 4),
        'probabilities': prob_dict,
    }


# ─── CLI entry-point ─────────────────────────────────────────────────────────
if __name__ == '__main__':
    print("Generating dataset…")
    df = generate_dataset()
    print(f"Dataset: {df.shape}  Label counts:\n{df['label'].value_counts()}\n")
    print("Training Naive Bayes model…")
    metrics = train_model(df)
    print(f"\nAccuracy : {metrics['accuracy']:.2%}")
    print(f"CV Score : {metrics['cv_mean']:.2%} ± {metrics['cv_std']:.2%}")
    print("\nModel and encoder saved to ml_models/")
