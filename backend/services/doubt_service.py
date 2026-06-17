import ollama
import re


# ================= CLEAN TEXT =================
def clean_lecture_text(text):
    text = " ".join(text.split())
    return text.strip()


# ================= MAIN FUNCTION =================
def generate_doubts_from_llm(text):
    try:
        if not text or len(text.strip()) < 20:
            return fallback_doubts()

        cleaned_text = clean_lecture_text(text)

        print("📘 Sending to LLM:\n", cleaned_text[:200])

        # 🔥 SIMPLE + ROBUST PROMPT
        prompt = f"""
Generate exactly 9 questions from the lecture.

Rules:
- Only questions
- One question per line
- No explanation
- No extra text

Lecture:
{cleaned_text}
"""

        response = ollama.chat(
            model="phi",
            messages=[{"role": "user", "content": prompt}]
        )

        result = response.get("message", {}).get("content", "")

        print("🧠 LLM Output:\n", result)

        if not result:
            return fallback_doubts()

        doubts = parse_doubts(result)

        if len(doubts) < 5:
            print("⚠️ Too few doubts, using fallback mix")
            doubts.extend(fallback_doubts())

        return doubts[:9]

    except Exception as e:
        print("❌ LLM Error:", str(e))
        return fallback_doubts()


# ================= PARSER =================
def parse_doubts(output):
    questions = []
    seen = set()

    lines = output.split("\n")

    for line in lines:
        line = line.strip()
        if not line:
            continue

        # remove bullets, numbers etc
        line = re.sub(r"^[\-\*\d\.\)\s]+", "", line)

        # must be a question
        if "?" not in line:
            continue

        question = line.strip()

        # filter weak lines
        if len(question.split()) < 4:
            continue

        if question.lower() in seen:
            continue

        seen.add(question.lower())
        questions.append(question)

    print("✅ Extracted Questions:", questions)

    return assign_levels(questions)


# ================= LEVEL ASSIGNMENT =================
def assign_levels(questions):
    result = []

    for i, q in enumerate(questions[:9]):
        if i < 3:
            level = "Beginner"
        elif i < 6:
            level = "Intermediate"
        else:
            level = "Advanced"

        result.append({
            "question": q,
            "level": level
        })

    # 🔥 Fill missing if needed
    while len(result) < 9:
        level = ["Beginner", "Intermediate", "Advanced"][len(result) // 3]
        result.append({
            "question": generate_fallback_question(level),
            "level": level
        })

    return result


# ================= FALLBACK =================
def generate_fallback_question(level):
    if level == "Beginner":
        return "What is the main idea explained here?"
    elif level == "Intermediate":
        return "How does this concept work in practice?"
    else:
        return "What are the limitations of this concept?"


def fallback_doubts():
    return [
        {"question": "What is the main concept discussed?", "level": "Beginner"},
        {"question": "How can this concept be applied?", "level": "Intermediate"},
        {"question": "What are the limitations of this concept?", "level": "Advanced"}
    ]