import streamlit as st
import requests
import pandas as pd
import os

# Configuration
# 1. LOCAL MODE: Defaults to http://127.0.0.1:8000 if no environment variable is set.
# 2. CLOUD MODE: Set 'API_URL' in your Streamlit Cloud Secrets or Environment Variables to your Render/Railway URL.
API_URL = os.getenv("API_URL", "http://127.0.0.1:8000")

st.set_page_config(page_title="E-Commerce RecSys", page_icon="🛒", layout="wide")

st.title("E-Commerce Recommendation System")
st.markdown(f"### AI-Powered Suggestions based on Implicit Feedback")
# Optional: Display current API connection for debugging
st.caption(f"Connected to API: `{API_URL}`")

# Sidebar for Navigation
page = st.sidebar.selectbox("Choose a Mode", ["User Recommendations", "Similar Products", "System Status"])

# --- PAGE 1: USER RECOMMENDATIONS ---
if page == "User Recommendations":
    st.header("User-Based Recommendations")
    st.write("Enter a User ID to see what they might buy next.")

    col1, col2 = st.columns([1, 2])
    with col1:
        user_id = st.number_input("User ID (Internal ID)", min_value=0, value=12, step=1)
        btn = st.button("Get Recommendations")

    if btn:
        try:
            with st.spinner("Fetching AI recommendations..."):
                response = requests.get(f"{API_URL}/recommend/{user_id}")
            
            if response.status_code == 200:
                data = response.json()
                recs = data.get("recommendations", [])
                
                if recs:
                    df = pd.DataFrame(recs)
                    # Clean up dataframe for display
                    df = df[['description', 'score', 'stock_code']]
                    df.columns = ['Product Name', 'Confidence Score', 'Stock Code']
                    
                    st.success(f"Top 5 Recommendations for User {user_id}")
                    st.table(df)
                else:
                    st.warning("No recommendations found for this user.")
            else:
                st.error(f"Error {response.status_code}: {response.json().get('detail', 'Unknown error')}")
                
        except requests.exceptions.ConnectionError:
            st.error(f"🚨 Could not connect to API at {API_URL}.")
            st.markdown("If running locally, make sure `uvicorn src.app:app` is active.")

# --- PAGE 2: SIMILAR PRODUCTS ---
if page == "Similar Products":
    st.header("Item-Based Recommendations (Cross-Selling)")
    st.write("Select a product to see items frequently bought together.")

    # Input for Item ID
    col1, col2 = st.columns([1, 2])
    with col1:
        item_id = st.number_input("Item ID (Internal ID)", min_value=0, value=100, step=1)
        btn_item = st.button("Find Similar Items")

    if btn_item:
        try:
            response = requests.get(f"{API_URL}/similar/{item_id}")
            if response.status_code == 200:
                data = response.json()
                similar = data.get("similar_items", [])
                
                if similar:
                    st.info(f"Customers who bought item #{item_id} also bought:")
                    
                    # Display as cards (columns)
                    cols = st.columns(len(similar))
                    for i, item in enumerate(similar):
                        with cols[i]:
                            st.markdown(f"**{item['description']}**")
                            st.caption(f"Score: {item['score']:.4f}")
                            st.code(item['stock_code'])
                else:
                    st.warning("No similar items found.")
            else:
                st.error(f"Error {response.status_code}: {response.json().get('detail')}")
        except requests.exceptions.ConnectionError:
            st.error(f"Could not connect to API at {API_URL}.")

# --- PAGE 3: SYSTEM STATUS ---
if page == "System Status":
    st.header("System Health")
    try:
        response = requests.get(f"{API_URL}/")
        st.json(response.json())
        st.success("API is Online")
    except:
        st.error("API is Offline")
        st.warning(f"Could not reach {API_URL}. Please ensure the backend server is running.")