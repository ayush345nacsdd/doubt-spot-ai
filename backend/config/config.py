# ================= APP CONFIG =================

DEBUG = True
HOST = "127.0.0.1"
PORT = 5000


# ================= MODEL CONFIG =================

# 🔥 LLM CONFIG (UPDATED)
LLM_MODEL = "phi"


# 🔥 Whisper Model
WHISPER_MODEL_SIZE = "base"


# 🔥 ANN Model Paths
ANN_MODEL_PATH = "models/ann_model.h5"
SCALER_PATH = "models/scaler.pkl"


# ================= PIPELINE CONFIG =================

CHUNK_DURATION = 5
MIN_TEXT_LENGTH = 5


# ================= FUTURE =================

USE_GPU = False