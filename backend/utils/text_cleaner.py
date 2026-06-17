import re


def clean_text(text: str) -> str:
    """
    Clean and normalize lecture text without losing meaning.
    """

    if not text or not isinstance(text, str):
        return ""

    # ================= BASIC CLEANING =================
    text = text.strip()

    # Remove multiple spaces
    text = re.sub(r"\s+", " ", text)

    # Fix spacing around punctuation
    text = re.sub(r"\s+([.,!?])", r"\1", text)
    text = re.sub(r"([.,!?])([^\s])", r"\1 \2", text)

    # ================= REMOVE FILLER NOISE =================
    filler_words = [
        "um", "uh", "hmm", "ah", "like", "you know"
    ]

    pattern = r"\b(" + "|".join(filler_words) + r")\b"
    text = re.sub(pattern, "", text, flags=re.IGNORECASE)

    # Clean again after removal
    text = re.sub(r"\s+", " ", text)

    # ================= REMOVE REPEATED WORDS (SAFE) =================
    words = text.split()
    cleaned_words = []

    for word in words:
        if not cleaned_words or cleaned_words[-1].lower() != word.lower():
            cleaned_words.append(word)

    text = " ".join(cleaned_words)

    # ================= FINAL CLEAN =================
    text = text.strip()

    return text