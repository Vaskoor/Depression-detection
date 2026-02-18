"""
Fusion Diagnosis Engine.

Combines the Naive Bayes quiz prediction with the CNN dominant emotion
to produce a final diagnosis label and severity score.
"""

# ─── Emotion → Depression Signal Mapping ─────────────────────────────────────

EMOTION_SIGNALS = {
    'Angry':    'ptsd',       # Anger often tied to trauma/hyperarousal
    'Disgust':  'ptsd',
    'Fear':     'anxiety',
    'Sad':      'depression', # General depressive signal
    'Surprise': 'anxiety',    # Startle / hyperarousal
    'Neutral':  'blunted',    # Emotional blunting
    'Happy':    'manic',      # Possible manic/euphoric signal
}

# ─── Fusion Rules ─────────────────────────────────────────────────────────────

FUSION_TABLE = {
    # (quiz_label, emotion_signal) → diagnosis_code
    ('anxiety', 'anxiety'):    'anxiety',
    ('anxiety', 'depression'): 'anxiety_mixed',
    ('anxiety', 'blunted'):    'anxiety_mixed',
    ('anxiety', 'manic'):      'anxiety_mixed',
    ('anxiety', 'ptsd'):       'anxiety_mixed',

    ('ptsd', 'ptsd'):          'ptsd',
    ('ptsd', 'anxiety'):       'ptsd',
    ('ptsd', 'depression'):    'ptsd_blunted',
    ('ptsd', 'blunted'):       'ptsd_blunted',
    ('ptsd', 'manic'):         'ptsd',

    ('bipolar', 'manic'):      'bipolar_manic',
    ('bipolar', 'anxiety'):    'bipolar_manic',
    ('bipolar', 'ptsd'):       'bipolar_manic',
    ('bipolar', 'depression'): 'bipolar_depressive',
    ('bipolar', 'blunted'):    'bipolar_depressive',

    ('none', 'depression'):    'mild_depression',
    ('none', 'anxiety'):       'mild_depression',
    ('none', 'ptsd'):          'mild_depression',
    ('none', 'blunted'):       'none',
    ('none', 'manic'):         'none',
}

# ─── Recommendations per diagnosis ───────────────────────────────────────────

RECOMMENDATIONS = {
    'anxiety': [
        'Consult a psychiatrist for a formal anxiety disorder evaluation.',
        'Cognitive Behavioural Therapy (CBT) is highly effective for anxiety.',
        'Consider mindfulness and breathing exercises as daily practice.',
        'Limit caffeine and alcohol, which can worsen anxiety symptoms.',
    ],
    'anxiety_mixed': [
        'Seek evaluation for a combined anxiety and depressive disorder.',
        'CBT or Acceptance and Commitment Therapy (ACT) may help.',
        'Discuss medication options (SSRIs/SNRIs) with a psychiatrist.',
        'Build a consistent sleep schedule to stabilise mood.',
    ],
    'ptsd': [
        'PTSD requires specialised trauma-focused therapy — please see a professional.',
        'EMDR (Eye Movement Desensitisation and Reprocessing) is NICE-recommended for PTSD.',
        'Trauma-focused CBT is also an evidence-based treatment.',
        'Reach out to a PTSD support group in your area.',
    ],
    'ptsd_blunted': [
        'PTSD with emotional numbing can be treated with prolonged exposure therapy.',
        'Speak to your GP about a psychiatrist referral as soon as possible.',
        'Journalling and creative expression can assist in reconnecting with emotions.',
    ],
    'bipolar_manic': [
        'Bipolar disorder requires specialist psychiatric care — do not self-diagnose.',
        'Mood-stabilising medication is typically the first-line treatment.',
        'Maintain a regular daily routine; avoid sleep deprivation.',
        'Avoid alcohol and recreational drugs, which can trigger episodes.',
    ],
    'bipolar_depressive': [
        'Discuss mood-stabilising treatment with a psychiatrist.',
        'Interpersonal and Social Rhythm Therapy (IPSRT) is effective for bipolar.',
        'Track your mood daily using an app or diary to identify patterns.',
    ],
    'mild_depression': [
        'Consider speaking to a counsellor or GP about how you have been feeling.',
        'Regular physical exercise (30 min/day) has proven antidepressant effects.',
        'Social connection is protective — try to maintain relationships.',
        'Practice good sleep hygiene and limit screen time before bed.',
    ],
    'none': [
        'Your results do not indicate significant depression at this time.',
        'Continue looking after your mental health through regular exercise, sleep, and social connection.',
        'If your mood changes significantly, take this assessment again.',
    ],
}

CRISIS_RESOURCES = [
    {'name': 'National Suicide Prevention Lifeline', 'contact': '988 (call or text, US)'},
    {'name': 'Crisis Text Line',                      'contact': 'Text HOME to 741741 (US)'},
    {'name': 'International Association for Suicide Prevention', 'contact': 'https://www.iasp.info/resources/Crisis_Centres/'},
    {'name': 'Samaritans (UK)',                       'contact': '116 123'},
]


# ─── Severity Computation ─────────────────────────────────────────────────────

def compute_severity(nb_confidence: float, emotion_ratio: float) -> tuple[str, float]:
    """
    Blend NB confidence (60%) + dominant emotion ratio (40%) into severity score.
    Returns (severity_label, raw_score).
    """
    score = (nb_confidence * 0.6) + (emotion_ratio * 0.4)
    if score >= 0.75:
        label = 'severe'
    elif score >= 0.50:
        label = 'moderate'
    elif score >= 0.25:
        label = 'mild'
    else:
        label = 'minimal'
    return label, round(score, 4)


# ─── Main Fusion ──────────────────────────────────────────────────────────────

def fuse_results(quiz_response, video_analysis=None) -> dict:
    """
    Combine quiz and video results into a final diagnosis.

    Args:
        quiz_response:  QuizResponse instance
        video_analysis: VideoAnalysis instance (optional)

    Returns:
        {
            'combined_diagnosis': str,
            'severity':           str,
            'severity_score':     float,
            'recommendations':    list,
            'crisis':             bool,
        }
    """
    nb_label   = quiz_response.nb_prediction
    nb_conf    = quiz_response.confidence_score
    answers    = quiz_response.answers

    # Crisis flag: Q18 (index 17) answer >= 3
    crisis = answers[17] >= 3 if answers else False

    if video_analysis:
        dominant   = video_analysis.dominant_emotion
        em_signal  = EMOTION_SIGNALS.get(dominant, 'blunted')
        key        = (nb_label, em_signal)
        diagnosis  = FUSION_TABLE.get(key, nb_label if nb_label != 'none' else 'none')

        # Emotion dominance ratio = dominant emotion count / total frames
        total_frames = sum(video_analysis.emotion_counts.values()) or 1
        dom_count    = video_analysis.emotion_counts.get(dominant, 0)
        em_ratio     = dom_count / total_frames
    else:
        # No video — fall back to quiz-only
        diagnosis = nb_label
        em_ratio  = 0.5  # neutral assumption

    severity, score = compute_severity(nb_conf, em_ratio)
    recommendations = RECOMMENDATIONS.get(diagnosis, RECOMMENDATIONS['none'])

    if crisis:
        recommendations = [
            "⚠️  Your responses suggest you may be experiencing thoughts of self-harm or suicide. "
            "Please contact a crisis helpline or emergency services immediately.",
        ] + CRISIS_RESOURCES + recommendations

    return {
        'combined_diagnosis': diagnosis,
        'severity':           severity,
        'severity_score':     score,
        'recommendations':    recommendations,
        'crisis':             crisis,
    }
