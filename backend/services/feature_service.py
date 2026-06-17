import numpy as np
import re

def extract_features(text):
    """
    Convert lecture text → numerical features
    """

    try:
        if not text or len(text.strip()) == 0:
            print("⚠️ Empty lecture text")
            return None

        # 🔥 CLEAN TEXT
        text = text.lower()
        text = re.sub(r"[^\w\s.?!]", "", text)

        words = text.split()

        #  SENTENCE SPLIT
        sentences = re.split(r'[.?!]+', text)
        sentences = [s for s in sentences if s.strip()]

        lecture_length = len(words)
        num_sentences = len(sentences)

        #  SAFE CALCULATIONS
        avg_sentence_length = lecture_length / max(num_sentences, 1)
        avg_word_length = sum(len(w) for w in words) / max(len(words), 1)

        #  KEYWORD DENSITY
        unique_words = len(set(words))
        keyword_density = unique_words / max(len(words), 1)

        #  COMPLEXITY
        complexity = avg_word_length / 10

        # FINAL FEATURE VECTOR (VERY IMPORTANT )
        features = [
            float(lecture_length),
            float(avg_sentence_length),
            float(keyword_density),
            float(complexity),
            float(num_sentences),
            float(avg_word_length)
        ]

        # 🔥 EXTRA SAFETY (VERY IMPORTANT FOR ANN API)
        if len(features) != 6:
            print("❌ Feature length mismatch:", len(features))
            return None

        # 🔥 CHECK FOR NaN / INF
        if any(np.isnan(f) or np.isinf(f) for f in features):
            print("❌ Invalid feature values detected")
            return None

        print("📊 Extracted Features:", features)

        return features  # MUST be 1D list

    except Exception as e:
        print("❌ Feature Extraction Error:", str(e))
        return None