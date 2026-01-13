import os
from pathlib import Path

# Base Directory (Project Root)
BASE_DIR = Path(__file__).resolve().parent.parent

# Directories
DATA_RAW_DIR = BASE_DIR / "data" / "raw"
DATA_PROCESSED_DIR = BASE_DIR / "data" / "processed"
MODELS_DIR = BASE_DIR / "models"

# Files
RAW_DATA_FILE = DATA_RAW_DIR / "online_retail_II.csv"
INTERACTIONS_FILE = DATA_PROCESSED_DIR / "interactions.npz" # Sparse matrix
MAPPINGS_FILE = DATA_PROCESSED_DIR / "mappings.pkl"         # ID mappings
MODEL_FILE = MODELS_DIR / "als_model.pkl"

# Model Hyperparameters
ALS_FACTORS = 64
ALS_REGULARIZATION = 0.05
ALS_ITERATIONS = 20

# Redis Settings
REDIS_HOST = "localhost"
REDIS_PORT = 6379
REDIS_DB = 0