from fastapi import FastAPI, HTTPException
import redis
import pickle
import json
import scipy.sparse as sparse
from src import config  # Import from package src

app = FastAPI(title="E-Commerce RecSys API")

# Global variables (Loaded on startup)
model = None
user_item_matrix = None
mappings = None
redis_client = None

@app.on_event("startup")
async def startup_event():
    """Load model, data, and connect to Redis on startup."""
    global model, user_item_matrix, mappings, redis_client

    # 1. Load Artifacts
    try:
        with open(config.MODEL_FILE, 'rb') as f:
            model = pickle.load(f)
        
        user_item_matrix = sparse.load_npz(config.INTERACTIONS_FILE)
        
        with open(config.MAPPINGS_FILE, 'rb') as f:
            mappings = pickle.load(f)
            
        print("Model and data loaded successfully.")
    except Exception as e:
        print(f"WARNING: Could not load model/data. {e}")
        print("Ensure you have run preprocessing.py and train.py")

    # 2. Connect to Redis
    try:
        redis_client = redis.Redis(
            host=config.REDIS_HOST, 
            port=config.REDIS_PORT, 
            decode_responses=True
        )
        redis_client.ping()
        print("Connected to Redis successfully!")
    except Exception as e:
        print("WARNING: Redis is not running. Caching will be disabled.")
        redis_client = None

@app.get("/")
def home():
    return {"status": "active", "model": "Implicit ALS", "version": "1.0.0"}

@app.get("/recommend/{user_id}")
def recommend(user_id: int, n: int = 5):
    """
    Get recommendations for a user (by internal ID).
    """
    # 1. Check Cache
    cache_key = f"rec_user:{user_id}"
    if redis_client:
        cached = redis_client.get(cache_key)
        if cached:
            return json.loads(cached)

    if model is None or user_item_matrix is None:
        raise HTTPException(status_code=503, detail="Model not loaded")

    if user_id >= user_item_matrix.shape[0]:
        raise HTTPException(status_code=404, detail="User not found")

    # 2. Generate Recommendations
    # recommend() returns a tuple of (item_indices, scores)
    ids, scores = model.recommend(
        user_id, 
        user_item_matrix[user_id], 
        N=n, 
        filter_already_liked_items=True
    )

    recommendations = []
    for i in range(len(ids)):
        item_idx = ids[i]
        score = float(scores[i])
        
        # Map internal ID back to Real StockCode and Description
        real_stock_code = mappings['item_mapping'][item_idx]
        title = mappings['id_to_title'].get(item_idx, "Unknown")
        
        recommendations.append({
            "item_id": int(item_idx),
            "stock_code": real_stock_code,
            "description": str(title),
            "score": score
        })

    response = {"user_id": user_id, "recommendations": recommendations}

    # 3. Save to Cache (TTL: 1 hour)
    if redis_client:
        redis_client.set(cache_key, json.dumps(response), ex=3600)

    return response

@app.get("/similar/{item_id}")
def similar_items(item_id: int, n: int = 5):
    """
    Get items similar to a given item (by internal ID).
    """
    if model is None:
         raise HTTPException(status_code=503, detail="Model not loaded")

    if item_id >= user_item_matrix.shape[1]:
        raise HTTPException(status_code=404, detail="Item not found")

    # similar_items() returns (item_indices, scores)
    ids, scores = model.similar_items(item_id, N=n)

    similar = []
    for i in range(len(ids)):
        rec_idx = ids[i]
        score = float(scores[i])
        
        title = mappings['id_to_title'].get(rec_idx, "Unknown")
        real_stock_code = mappings['item_mapping'][rec_idx]

        similar.append({
            "item_id": int(rec_idx),
            "stock_code": real_stock_code,
            "description": title,
            "score": score
        })

    return {"source_item_id": item_id, "similar_items": similar}