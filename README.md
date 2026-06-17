# 🧠 DoubtSpot AI

## 📌 Project Overview
DoubtSpot AI is a real-time classroom assistant that detects confusion in lectures and generates possible student doubts for different levels (Beginner, Intermediate, Advanced).

---

## 🎯 Features
- 🎤 Speech-to-text lecture input (Whisper)
- 🧠 ANN-based confusion detection
- ❓ Multi-level doubt generation
- 📊 Dashboard with confusion & depth analysis
- 💡 Teaching suggestions

---

## 🛠️ Tech Stack
- Backend: Flask (Python)
- AI Models:
  - ANN (TensorFlow/Keras)
  - Whisper (Speech-to-Text)
  - Phi (via Ollama)
- Frontend: HTML, CSS, JavaScript

---

## ⚙️ Setup Instructions

### 1. Install Python Dependencies
```bash
pip install -r requirements.txt

# Install Ollama from official website
https://ollama.com

# Check installation
ollama list

# Run Phi model
ollama run phi


 3 Run ANN API:
   python models/ann_api.py

4. Run backend:
   python backend/app.py

5. Run Phi model:
   ollama run phi