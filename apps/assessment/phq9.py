# PHQ-9 scoring per the published instrument (Kroenke et al., 2001).
# Items are answered 0 (not at all) to 3 (nearly every day); item 9 is the
# self-harm item and always routes to crisis resources regardless of total.

SEVERITY = [
    (0, "minimal"), (5, "mild"), (10, "moderate"), (15, "moderately severe"), (20, "severe"),
]


def score_phq9(answers):
    if len(answers) != 9:
        raise ValueError("PHQ-9 expects exactly 9 item scores")
    for a in answers:
        if not 0 <= a <= 3:
            raise ValueError("item scores must be 0-3")
    total = sum(answers)
    label = "minimal"
    for floor, name in SEVERITY:
        if total >= floor:
            label = name
    return {
        "total": total,
        "severity": label,
        "self_harm_flag": answers[8] > 0,
        "major_depiction_threshold": total >= 10,
    }


def item9_guidance():
    return (
        "Any positive response on item 9 requires the clinician workflow: "
        "show crisis resources, do not automate follow-up."
    )
