import pandas as pd
import os
import joblib

from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler

from tensorflow.keras.models import Sequential
from tensorflow.keras.layers import Dense, Dropout, Input
from tensorflow.keras.callbacks import EarlyStopping

# 🔹 Base path
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# 🔹 Load dataset
data_path = os.path.join(BASE_DIR, "data", "ann_dataset.csv")
df = pd.read_csv(data_path)

print("✅ Dataset Loaded Successfully!")

# 🔹 Features
X = df[[
    "lecture_length",
    "avg_sentence_length",
    "keyword_density",
    "complexity",
    "num_sentences",
    "avg_word_length"
]]

# 🔹 Labels
y = df[[
    "too_fast",
    "not_clear",
    "missing_examples",
    "too_complex"
]]

# 🔹 Normalize
scaler = StandardScaler()
X = scaler.fit_transform(X)

# 🔹 Save scaler
scaler_path = os.path.join(BASE_DIR, "models", "scaler.pkl")
joblib.dump(scaler, scaler_path)
print("✅ Scaler saved at:", scaler_path)

# 🔹 Split
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42
)

# 🔹 ANN Model
model = Sequential([
    Input(shape=(6,)),
    Dense(32, activation='relu'),
    Dense(16, activation='relu'),
    Dropout(0.2),
    Dense(8, activation='relu'),
    Dense(4, activation='sigmoid')
])

# 🔹 Compile
model.compile(
    loss='binary_crossentropy',
    optimizer='adam',
    metrics=['accuracy']
)

# 🔥 Early stopping (IMPORTANT)
early_stop = EarlyStopping(
    monitor='val_loss',
    patience=5,
    restore_best_weights=True
)

# 🔹 Train
model.fit(
    X_train,
    y_train,
    epochs=80,              # reduced (smart training)
    batch_size=32,          # better for large data
    validation_split=0.2,
    callbacks=[early_stop]
)

# 🔹 Evaluate
loss, accuracy = model.evaluate(X_test, y_test)
print(f"\n🚀 Model Accuracy: {accuracy * 100:.2f}%")

# 🔹 Save original model (backup)
model_path = os.path.join(BASE_DIR, "models", "ann_model.h5")
model.save(model_path)
print("✅ ANN model saved at:", model_path)

# 🔹 Save fixed model (FOR API USE)
fixed_model_path = os.path.join(BASE_DIR, "models", "ann_model_fixed.h5")
model.save(fixed_model_path)
print("✅ Model converted successfully:", fixed_model_path)