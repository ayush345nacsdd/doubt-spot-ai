# ================= MAIN FUNCTION =================
def generate_suggestions(analysis, text):
    """
    Intelligent suggestion generator using:
    - ANN scores (primary logic)
    - Lecture text (context awareness)
    - Ensures minimum 3 teaching suggestions
    """

    # ================= SAFE INPUT =================
    if not isinstance(analysis, dict):
        analysis = {}

    scores = analysis.get("scores", {})
    text_lower = text.lower() if text else ""

    suggestions = {
        "missingConcepts": [],
        "skippedConcepts": [],
        "teachingTips": []
    }

    # ================= PRIORITY FLAGS =================
    high_priority = []
    medium_priority = []
    base_tips = []

    # ================= HIGH PRIORITY =================
    if scores.get("too_fast", 0) > 0.7:
        high_priority.append(
            "Slow down the lecture pace to allow students more time to process information"
        )

    if scores.get("not_clear", 0) > 0.7:
        high_priority.append(
            "Improve clarity by breaking down concepts into smaller, step-by-step explanations"
        )

    if scores.get("too_complex", 0) > 0.7:
        high_priority.append(
            "Reduce complexity by explaining one concept at a time with simple language"
        )

    # ================= MEDIUM PRIORITY =================
    if scores.get("missing_examples", 0) > 0.5:
        suggestions["missingConcepts"].append(
            "Add practical examples to improve understanding"
        )
        medium_priority.append(
            "Use real-world examples to make abstract concepts easier to understand"
        )

    if scores.get("too_complex", 0) > 0.5:
        suggestions["skippedConcepts"].append(
            "Avoid introducing multiple complex ideas together"
        )

    # ================= TEXT-AWARE INTELLIGENCE =================

    if "definition" not in text_lower:
        suggestions["skippedConcepts"].append(
            "Clearly define key terms before using them"
        )

    if "example" not in text_lower:
        suggestions["missingConcepts"].append(
            "Include at least one practical example for better clarity"
        )

    if "application" not in text_lower:
        suggestions["missingConcepts"].append(
            "Explain real-world applications of the concept"
        )

    if "why" not in text_lower:
        base_tips.append(
            "Explain why the concept is important to improve engagement"
        )

    if "how" not in text_lower:
        base_tips.append(
            "Explain how the concept works step-by-step"
        )

    # ================= SHORT LECTURE CHECK =================
    if len(text.split()) < 50:
        suggestions["skippedConcepts"].append(
            "Lecture is too brief to fully explain the topic"
        )
        base_tips.append(
            "Expand the explanation with more detail and examples"
        )

    # ================= BUILD FINAL TEACHING TIPS =================

    # Priority order → High → Medium → Base
    final_tips = []

    final_tips.extend(high_priority)
    final_tips.extend(medium_priority)
    final_tips.extend(base_tips)

    # ================= ENSURE MINIMUM 3 =================

    fallback_pool = [
        "Use visual aids or diagrams to support explanation",
        "Ask quick questions during lecture to check student understanding",
        "Summarize key points at the end of each concept",
        "Relate concepts to real-life scenarios for better understanding"
    ]

    i = 0
    while len(final_tips) < 3 and i < len(fallback_pool):
        final_tips.append(fallback_pool[i])
        i += 1

    # ================= CLEAN DUPLICATES =================
    suggestions["teachingTips"] = list(dict.fromkeys(final_tips))[:5]
    suggestions["missingConcepts"] = list(set(suggestions["missingConcepts"]))
    suggestions["skippedConcepts"] = list(set(suggestions["skippedConcepts"]))

    return suggestions