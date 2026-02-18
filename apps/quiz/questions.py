"""
All 20 depression screening questions.
Each question maps to one or more depression categories.
Scale: 0=Never, 1=Rarely, 2=Sometimes, 3=Often, 4=Always
"""

SCALE_CHOICES = [
    (0, 'Never'),
    (1, 'Rarely'),
    (2, 'Sometimes'),
    (3, 'Often'),
    (4, 'Always / Nearly every day'),
]

DURATION_CHOICES = [
    (0, 'Less than 2 weeks'),
    (1, '2 – 4 weeks'),
    (2, '1 – 3 months'),
    (3, '3 – 6 months'),
    (4, 'More than 6 months'),
]

IMPACT_CHOICES = [
    (0, 'Not at all'),
    (1, 'Slightly'),
    (2, 'Moderately'),
    (3, 'Severely'),
    (4, 'Extremely'),
]

QUESTIONS = [
    # ── Anxiety (Q1–Q4) ────────────────────────────────────────────────────
    {
        'id':       1,
        'text':     'How often do you feel excessive, uncontrollable worry?',
        'hint':     'e.g., worrying about work, health, family without a clear reason',
        'category': 'Anxiety',
        'choices':  SCALE_CHOICES,
    },
    {
        'id':       2,
        'text':     'Do you feel physically restless, tense, or on edge most days?',
        'hint':     'e.g., inability to sit still, muscle tension, feeling wound up',
        'category': 'Anxiety',
        'choices':  SCALE_CHOICES,
    },
    {
        'id':       3,
        'text':     'Do you experience sudden panic attacks (racing heart, shortness of breath, dizziness)?',
        'hint':     'Panic attacks are sudden surges of intense fear that peak within minutes',
        'category': 'Anxiety',
        'choices':  SCALE_CHOICES,
    },
    {
        'id':       4,
        'text':     'Do you avoid social situations because you fear being judged or embarrassed?',
        'hint':     'e.g., avoiding parties, meetings, public speaking, eating in public',
        'category': 'Anxiety / Social',
        'choices':  SCALE_CHOICES,
    },
    # ── PTSD (Q5–Q8) ───────────────────────────────────────────────────────
    {
        'id':       5,
        'text':     'Have you experienced or witnessed a traumatic or life-threatening event?',
        'hint':     'e.g., accident, assault, natural disaster, combat, childhood abuse',
        'category': 'PTSD',
        'choices':  SCALE_CHOICES,
    },
    {
        'id':       6,
        'text':     'Do you re-experience a traumatic event through vivid flashbacks or nightmares?',
        'hint':     'Feeling as if the event is happening again, intrusive memories',
        'category': 'PTSD',
        'choices':  SCALE_CHOICES,
    },
    {
        'id':       7,
        'text':     'Do you feel emotionally numb, detached, or cut off from people around you?',
        'hint':     'e.g., feeling like an outside observer, unable to feel positive emotions',
        'category': 'PTSD / Bipolar',
        'choices':  SCALE_CHOICES,
    },
    {
        'id':       8,
        'text':     'Are you easily startled or constantly on high alert for danger?',
        'hint':     'e.g., jumping at loud sounds, sleeping with one eye open, hypervigilance',
        'category': 'PTSD',
        'choices':  SCALE_CHOICES,
    },
    # ── Bipolar (Q9–Q12) ───────────────────────────────────────────────────
    {
        'id':       9,
        'text':     'Do you experience periods of unusually high energy where you need very little sleep?',
        'hint':     'e.g., sleeping 3 hours and feeling fully rested, racing thoughts at night',
        'category': 'Bipolar',
        'choices':  SCALE_CHOICES,
    },
    {
        'id':       10,
        'text':     'Have you had episodes lasting days where you feel extremely happy, irritable, or invincible?',
        'hint':     'This is distinct from a good day — it is a noticeable, unusual change',
        'category': 'Bipolar',
        'choices':  SCALE_CHOICES,
    },
    {
        'id':       11,
        'text':     'During your high-energy episodes, do you engage in impulsive or risky behaviour?',
        'hint':     'e.g., reckless spending, risky sexual behaviour, impulsive business decisions',
        'category': 'Bipolar',
        'choices':  SCALE_CHOICES,
    },
    {
        'id':       12,
        'text':     'Do you experience extreme mood swings that severely disrupt your daily life?',
        'hint':     'Swinging from very high (elated/irritable) to very low (sad/hopeless)',
        'category': 'Bipolar',
        'choices':  SCALE_CHOICES,
    },
    # ── General Depression (Q13–Q17) ───────────────────────────────────────
    {
        'id':       13,
        'text':     'How often do you feel persistently sad, hopeless, or empty?',
        'hint':     'Not just a bad day — a pervasive low mood that does not lift',
        'category': 'General Depression',
        'choices':  SCALE_CHOICES,
    },
    {
        'id':       14,
        'text':     'Have you lost interest or pleasure in activities you previously enjoyed?',
        'hint':     'e.g., hobbies, socialising, exercise, food, sex — things that used to bring joy',
        'category': 'General Depression',
        'choices':  SCALE_CHOICES,
    },
    {
        'id':       15,
        'text':     'Do you have persistent trouble sleeping, or do you sleep excessively?',
        'hint':     'Insomnia (cannot fall/stay asleep) or hypersomnia (sleeping too much)',
        'category': 'General Depression',
        'choices':  SCALE_CHOICES,
    },
    {
        'id':       16,
        'text':     'Do you experience significant fatigue or loss of energy nearly every day?',
        'hint':     'Feeling physically and mentally drained even after resting',
        'category': 'General Depression',
        'choices':  SCALE_CHOICES,
    },
    {
        'id':       17,
        'text':     'Do you have difficulty concentrating, remembering things, or making decisions?',
        'hint':     'Brain fog, forgetfulness, indecisiveness that is worse than usual',
        'category': 'General Depression',
        'choices':  SCALE_CHOICES,
    },
    # ── Severity & Impact (Q18–Q20) ────────────────────────────────────────
    {
        'id':       18,
        'text':     'Have you had thoughts of hurting yourself or that life is not worth living?',
        'hint':     'This is a sensitive but important question for your safety. Your answer is confidential.',
        'category': 'Severity',
        'choices':  SCALE_CHOICES,
        'crisis':   True,   # Flag: if answer >= 3, show crisis resources
    },
    {
        'id':       19,
        'text':     'How long have you been experiencing these feelings and symptoms?',
        'hint':     'Please select the option that best describes the overall duration',
        'category': 'Duration',
        'choices':  DURATION_CHOICES,
    },
    {
        'id':       20,
        'text':     'How much are these symptoms affecting your work, relationships, or daily life?',
        'hint':     'Consider all areas: professional performance, personal relationships, self-care',
        'category': 'Impact',
        'choices':  IMPACT_CHOICES,
    },
]
