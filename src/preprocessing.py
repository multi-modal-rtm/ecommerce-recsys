import pandas as pd
import scipy.sparse as sparse
import pickle
import os
import sys

# Ensure we can import config relative to this script
try:
    import config
except ImportError:
    # Fallback if run from root
    from src import config

def process_data():
    """
    Reads Excel file, cleans data, and converts to Sparse Matrix (CSR).
    """
    print("Loading dataset (this might take a moment)...")
    
    # 1. Read CSV
    if not os.path.exists(config.RAW_DATA_FILE):
        raise FileNotFoundError(f"File not found: {config.RAW_DATA_FILE}. Please check README.")

    df = pd.read_csv(config.RAW_DATA_FILE)
    
    print(f"Initial row count: {len(df)}")

    # 2. Cleaning
    # Quantity > 0 (Sales only, no returns)
    # Customer ID must exist
    df = df[(df['Quantity'] > 0) & (df['Customer ID'].notna())]
    
    # 3. Convert IDs to 0-based integers (Label Encoding)
    df['Customer ID'] = df['Customer ID'].astype("int")
    df['StockCode'] = df['StockCode'].astype("str")

    # Create categorical codes
    df['user_id'] = df['Customer ID'].astype("category").cat.codes
    df['item_id'] = df['StockCode'].astype("category").cat.codes

    # 4. Create Mappings (Internal ID <-> Real ID)
    user_mapping = dict(enumerate(df['Customer ID'].astype("category").cat.categories))
    item_mapping = dict(enumerate(df['StockCode'].astype("category").cat.categories))
    
    # Map StockCode to Description
    item_titles = df.set_index('StockCode')['Description'].to_dict()
    id_to_title = {code: item_titles.get(stock_code, "Unknown") for code, stock_code in item_mapping.items()}

    # 5. Create Sparse Matrix (User-Item interaction)
    # Rows: Users, Cols: Items, Data: Quantity (Confidence)
    sparse_user_item = sparse.csr_matrix(
        (df['Quantity'].astype(float), (df['user_id'], df['item_id']))
    )
    
    print(f"Post-cleaning transactions: {len(df)}")
    print(f"Users: {sparse_user_item.shape[0]}, Items: {sparse_user_item.shape[1]}")

    # 6. Save Artifacts
    os.makedirs(config.DATA_PROCESSED_DIR, exist_ok=True)
    
    sparse.save_npz(config.INTERACTIONS_FILE, sparse_user_item)
    
    with open(config.MAPPINGS_FILE, 'wb') as f:
        pickle.dump({
            'user_mapping': user_mapping,
            'item_mapping': item_mapping,
            'id_to_title': id_to_title
        }, f)
        
    print("Data processing complete. Artifacts saved.")

if __name__ == "__main__":
    process_data()