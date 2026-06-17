from services.feature_service import extract_features
from services.ann_service import predict_issues
from services.doubt_service import generate_doubts_from_llm
from services.suggestion_service import generate_suggestions

# 🔥 Track last processed length
last_processed_length = 0

# 🔥 Store full lecture (CRITICAL FIX)
full_lecture_text = ""


def process_lecture(text):
    global last_processed_length, full_lecture_text

    print("📥 Received lecture:", text)

    # ======================================================
    # 🔥 Step 1: Clean
    # ======================================================
    cleaned_text = text.strip()

    if not cleaned_text:
        return {
            "doubts": [],
            "analysis": {},
            "suggestions": {}
        }

    # 🔥 ACCUMULATE FULL LECTURE
    full_lecture_text += " " + cleaned_text
    full_lecture_text = full_lecture_text.strip()

    # ======================================================
    # 🔥 Step 2: Ensure meaningful content
    # ======================================================
    word_count = len(full_lecture_text.split())

    if word_count < 20:
        print("⚠️ Not enough total lecture yet...")
        return {
            "doubts": [],
            "analysis": {},
            "suggestions": {}
        }

    # ======================================================
    # 🔥 NEW CHUNK EXTRACTION (FIXED)
    # ======================================================
    if last_processed_length > len(full_lecture_text):
        print("🔄 Resetting chunk pointer")
        last_processed_length = 0

    new_text = full_lecture_text[last_processed_length:].strip()

    # 🔥 FIX: If empty → use current chunk
    if not new_text:
        print("⚠️ No new content detected — using latest chunk")
        new_text = cleaned_text

    print("🆕 New Chunk:", new_text[:200])

    # 🔥 Update pointer
    last_processed_length = len(full_lecture_text)

    # ======================================================
    # 🔥 DOUBTS → NEW CHUNK
    # ======================================================
    try:
        trimmed_new_text = " ".join(new_text.split()[-150:])

        doubts = generate_doubts_from_llm(trimmed_new_text)

        print("🤖 Doubts Generated:", doubts)

        if not isinstance(doubts, list):
            print("⚠️ Invalid doubts format")
            doubts = []

    except Exception as e:
        print("❌ Doubt Generation Error:", str(e))
        doubts = []

    # ======================================================
    # 🔥 ANALYSIS → FULL TEXT
    # ======================================================
    try:
        features = extract_features(full_lecture_text)

        if (
            not features or
            not isinstance(features, list) or
            len(features) != 6
        ):
            print("⚠️ Invalid features for ANN")
            features = None

        print("📊 Features:", features)

    except Exception as e:
        print("❌ Feature Extraction Error:", str(e))
        features = None

    # ======================================================
    # 🔥 ANN → API CALL
    # ======================================================
    try:
        issues = predict_issues(features) if features else {}

        print("📊 Analysis:", issues)

        if not isinstance(issues, dict):
            issues = {}

    except Exception as e:
        print("❌ ANN Error:", str(e))
        issues = {}

    # ======================================================
    # 🔥 SUGGESTIONS → FULL TEXT + ANN
    # ======================================================
    try:
        suggestions = generate_suggestions(issues, full_lecture_text)

        print("💡 Suggestions:", suggestions)

        if not isinstance(suggestions, dict):
            suggestions = {}

    except Exception as e:
        print("❌ Suggestion Error:", str(e))
        suggestions = {}

    return {
        "doubts": doubts,
        "analysis": issues,
        "suggestions": suggestions
    }