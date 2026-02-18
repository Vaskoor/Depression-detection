"""
CNN Facial Emotion Detection Engine.

Training:
    python -m apps.video_analysis.cnn_engine --train

Inference:
    from apps.video_analysis.cnn_engine import analyze_video
"""

import os
import cv2
import logging
import numpy as np
from pathlib import Path

logger = logging.getLogger(__name__)

BASE_DIR   = Path(__file__).resolve().parent.parent.parent
MODEL_PATH = BASE_DIR / 'ml_models' / 'cnn_emotion_model.h5'
DATASET_DIR = BASE_DIR / 'datasets' / 'face_dataset'

EMOTIONS = ['Angry', 'Disgust', 'Fear', 'Happy', 'Sad', 'Surprise', 'Neutral']
IMG_SIZE  = (48, 48)

# Lazy-loaded globals
_cnn_model    = None
_face_cascade = None


# ─── Model Loading ────────────────────────────────────────────────────────────

def _load_face_cascade():
    global _face_cascade
    if _face_cascade is None:
        cascade_path = cv2.data.haarcascades + 'haarcascade_frontalface_default.xml'
        _face_cascade = cv2.CascadeClassifier(cascade_path)
    return _face_cascade


def _load_cnn():
    global _cnn_model
    if _cnn_model is None:
        if not MODEL_PATH.exists():
            logger.warning("CNN model not found. Please run training first.")
            return None
        from tensorflow.keras.models import load_model
        _cnn_model = load_model(str(MODEL_PATH))
        logger.info("CNN model loaded.")
    return _cnn_model


# ─── Architecture ─────────────────────────────────────────────────────────────

def build_cnn() -> 'tf.keras.Model':
    """Build the CNN architecture for 7-class facial emotion recognition."""
    import tensorflow as tf
    from tensorflow.keras import layers, models

    model = models.Sequential([
        # ── Block 1 ──────────────────────────────────────────────────────────
        layers.Conv2D(32, (3, 3), activation='relu', padding='same',
                      input_shape=(48, 48, 1), name='conv1a'),
        layers.BatchNormalization(),
        layers.Conv2D(32, (3, 3), activation='relu', padding='same', name='conv1b'),
        layers.BatchNormalization(),
        layers.MaxPooling2D((2, 2)),
        layers.Dropout(0.25),

        # ── Block 2 ──────────────────────────────────────────────────────────
        layers.Conv2D(64, (3, 3), activation='relu', padding='same', name='conv2a'),
        layers.BatchNormalization(),
        layers.Conv2D(64, (3, 3), activation='relu', padding='same', name='conv2b'),
        layers.BatchNormalization(),
        layers.MaxPooling2D((2, 2)),
        layers.Dropout(0.25),

        # ── Block 3 ──────────────────────────────────────────────────────────
        layers.Conv2D(128, (3, 3), activation='relu', padding='same', name='conv3a'),
        layers.BatchNormalization(),
        layers.Conv2D(128, (3, 3), activation='relu', padding='same', name='conv3b'),
        layers.BatchNormalization(),
        layers.MaxPooling2D((2, 2)),
        layers.Dropout(0.25),

        # ── Dense ─────────────────────────────────────────────────────────────
        layers.Flatten(),
        layers.Dense(512, activation='relu'),
        layers.BatchNormalization(),
        layers.Dropout(0.5),
        layers.Dense(256, activation='relu'),
        layers.Dropout(0.3),
        layers.Dense(7, activation='softmax', name='output'),
    ], name='EmotionCNN')

    model.compile(
        optimizer='adam',
        loss='categorical_crossentropy',
        metrics=['accuracy'],
    )
    return model


# ─── Training ────────────────────────────────────────────────────────────────

def train_cnn(epochs: int = 50, batch_size: int = 64):
    """Train CNN on face_dataset. Requires FER-2013 or similar dataset."""
    import tensorflow as tf
    from tensorflow.keras.preprocessing.image import ImageDataGenerator
    from tensorflow.keras.callbacks import EarlyStopping, ModelCheckpoint, ReduceLROnPlateau

    train_dir = DATASET_DIR / 'train'
    test_dir  = DATASET_DIR / 'test'

    if not train_dir.exists():
        raise FileNotFoundError(
            f"Training data not found at {train_dir}\n"
            "Download FER-2013 from Kaggle: https://www.kaggle.com/datasets/msambare/fer2013"
        )

    train_gen = ImageDataGenerator(
        rescale=1. / 255,
        rotation_range=15,
        horizontal_flip=True,
        zoom_range=0.1,
        width_shift_range=0.1,
        height_shift_range=0.1,
    )
    val_gen = ImageDataGenerator(rescale=1. / 255)

    train_data = train_gen.flow_from_directory(
        str(train_dir), target_size=IMG_SIZE, color_mode='grayscale',
        batch_size=batch_size, class_mode='categorical',
    )
    val_data = val_gen.flow_from_directory(
        str(test_dir), target_size=IMG_SIZE, color_mode='grayscale',
        batch_size=batch_size, class_mode='categorical',
    )

    MODEL_PATH.parent.mkdir(parents=True, exist_ok=True)

    model = build_cnn()
    model.summary()

    callbacks = [
        EarlyStopping(monitor='val_accuracy', patience=10, restore_best_weights=True),
        ModelCheckpoint(str(MODEL_PATH), monitor='val_accuracy', save_best_only=True, verbose=1),
        ReduceLROnPlateau(monitor='val_loss', factor=0.5, patience=5, min_lr=1e-6, verbose=1),
    ]

    history = model.fit(
        train_data,
        validation_data=val_data,
        epochs=epochs,
        callbacks=callbacks,
    )
    logger.info(f"Training complete. Best val_accuracy: {max(history.history['val_accuracy']):.2%}")
    return history


# ─── Frame-level Prediction ───────────────────────────────────────────────────

def predict_frame(frame_bgr: np.ndarray) -> dict | None:
    """
    Detect face in frame and predict emotion.
    Returns {'emotion': str, 'confidence': float} or None if no face found.
    """
    cnn  = _load_cnn()
    casc = _load_face_cascade()
    if cnn is None:
        return None

    gray  = cv2.cvtColor(frame_bgr, cv2.COLOR_BGR2GRAY)
    faces = casc.detectMultiScale(gray, scaleFactor=1.3, minNeighbors=5, minSize=(30, 30))

    if len(faces) == 0:
        return None

    # Use the largest face
    x, y, w, h = max(faces, key=lambda f: f[2] * f[3])
    roi = gray[y:y + h, x:x + w]
    roi = cv2.resize(roi, IMG_SIZE).astype('float32') / 255.0
    roi = roi.reshape(1, 48, 48, 1)

    proba   = cnn.predict(roi, verbose=0)[0]
    idx     = int(np.argmax(proba))
    emotion = EMOTIONS[idx]
    return {'emotion': emotion, 'confidence': round(float(proba[idx]), 3), 'bbox': (x, y, w, h)}


# ─── Video Analysis ───────────────────────────────────────────────────────────

def analyze_video(video_path: str, sample_every_n_frames: int = 15) -> dict:
    """
    Analyse a video file frame-by-frame and aggregate emotion results.

    Returns:
        {
            'dominant_emotion': str,
            'emotion_counts':   {emotion: int},
            'emotion_timeline': [{second, frame, emotion, confidence}],
            'frames_processed': int,
        }
    """
    cap = cv2.VideoCapture(str(video_path))
    if not cap.isOpened():
        raise IOError(f"Cannot open video: {video_path}")

    fps              = cap.get(cv2.CAP_PROP_FPS) or 25
    emotion_counts   = {e: 0 for e in EMOTIONS}
    emotion_timeline = []
    frames_processed = 0
    frame_no         = 0

    while cap.isOpened():
        ret, frame = cap.read()
        if not ret:
            break

        if frame_no % sample_every_n_frames == 0:
            result = predict_frame(frame)
            if result:
                emotion = result['emotion']
                emotion_counts[emotion] += 1
                frames_processed        += 1
                emotion_timeline.append({
                    'frame':      frame_no,
                    'second':     round(frame_no / fps, 1),
                    'emotion':    emotion,
                    'confidence': result['confidence'],
                })

        frame_no += 1

    cap.release()

    dominant = max(emotion_counts, key=emotion_counts.get) if frames_processed else 'Neutral'

    return {
        'dominant_emotion': dominant,
        'emotion_counts':   emotion_counts,
        'emotion_timeline': emotion_timeline,
        'frames_processed': frames_processed,
    }


# ─── CLI ─────────────────────────────────────────────────────────────────────
if __name__ == '__main__':
    import sys
    if '--train' in sys.argv:
        print("Starting CNN training…")
        train_cnn()
    else:
        print("Usage: python -m apps.video_analysis.cnn_engine --train")
