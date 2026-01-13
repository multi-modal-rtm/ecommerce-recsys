import implicit
import scipy.sparse as sparse
import pickle
import os
import sys

# Ensure imports work whether run as module or script
try:
    import config
except ImportError:
    from src import config

def train_model():
    """
    Loads sparse matrix and trains ALS model.
    """
    print("Loading interaction matrix...")
    if not os.path.exists(config.INTERACTIONS_FILE):
        print("Error: Interaction file not found. Run preprocessing.py first.")
        return

    # Load User-Item matrix
    user_item_matrix = sparse.load_npz(config.INTERACTIONS_FILE)

    # 1. Initialize Model
    print(f"Training ALS model (Factors={config.ALS_FACTORS})...")
    
    model = implicit.als.AlternatingLeastSquares(
        factors=config.ALS_FACTORS,
        regularization=config.ALS_REGULARIZATION,
        iterations=config.ALS_ITERATIONS,
        random_state=42
    )

    # 2. Train
    # implicit expects (item, user) matrix for training efficiency
    item_user_matrix = user_item_matrix
    model.fit(item_user_matrix)

    # 3. Save Model
    os.makedirs(config.MODELS_DIR, exist_ok=True)
    
    with open(config.MODEL_FILE, 'wb') as f:
        pickle.dump(model, f)
        
    print(f"Model saved to {config.MODEL_FILE}")

if __name__ == "__main__":
    train_model()