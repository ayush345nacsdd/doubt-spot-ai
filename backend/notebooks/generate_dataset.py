import pandas as pd
import random
import os

# 🔹 Base path
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
file_path = os.path.join(BASE_DIR, "data", "ann_dataset.csv")

data = []

for _ in range(5000):  # 🔥 Large dataset

    # 🔹 Generate base features with relationships
    lecture_length = random.randint(120, 480)

    # sentence count depends on lecture length
    num_sentences = int(lecture_length / random.randint(10, 20))

    avg_sentence_length = random.randint(8, 30)
    avg_word_length = round(random.uniform(3.5, 7.5), 2)

    # keyword density slightly depends on complexity
    complexity = round(random.uniform(0.3, 0.9), 2)
    keyword_density = round(
        min(0.7, max(0.2, complexity + random.uniform(-0.2, 0.2))), 2
    )

    # 🔹 Smarter labeling logic

    # Too Fast → long lecture OR too many sentences
    too_fast = 1 if lecture_length > 320 or num_sentences > 28 else 0

    # Not Clear → long sentences OR difficult words
    not_clear = 1 if avg_sentence_length > 22 or avg_word_length > 6.5 else 0

    # Too Complex → high complexity + dense keywords
    too_complex = 1 if complexity > 0.75 and keyword_density > 0.5 else 0

    # Missing Examples → high density but low explanation length
    missing_examples = 1 if keyword_density > 0.55 and num_sentences < 12 else 0

    # 🔥 Light noise (real-world imperfection)
    if random.random() < 0.03:
        too_fast = 1 - too_fast
    if random.random() < 0.03:
        not_clear = 1 - not_clear
    if random.random() < 0.03:
        too_complex = 1 - too_complex
    if random.random() < 0.03:
        missing_examples = 1 - missing_examples

    data.append([
        lecture_length,
        avg_sentence_length,
        keyword_density,
        complexity,
        num_sentences,
        avg_word_length,
        too_fast,
        not_clear,
        missing_examples,
        too_complex
    ])

# 🔹 DataFrame
df = pd.DataFrame(data, columns=[
    "lecture_length",
    "avg_sentence_length",
    "keyword_density",
    "complexity",
    "num_sentences",
    "avg_word_length",
    "too_fast",
    "not_clear",
    "missing_examples",
    "too_complex"
])

# 🔹 Ensure folder exists
os.makedirs(os.path.join(BASE_DIR, "data"), exist_ok=True)

# 🔹 Save dataset
df.to_csv(file_path, index=False)

# 🔹 Debug
print("✅ High-quality dataset generated at:", file_path)
print("Total rows:", len(df))
print("\nSample data:")
print(df.head())