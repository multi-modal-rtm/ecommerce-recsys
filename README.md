E-Commerce Recommendation System

This project is a real-world recommendation system based on e-commerce transaction data (Implicit Feedback). It utilizes FastAPI for the backend, Redis for caching, and the Implicit (ALS) library for the machine learning model.

1. Setup

Clone the project and create a virtual environment:

# Windows
python -m venv venv
venv\Scripts\activate

# Mac/Linux
python3 -m venv venv
source venv/bin/activate


Install dependencies:

pip install -r requirements.txt


2. Data Preparation

Download Dataset:
Download the Online Retail II dataset (Excel format) and rename it/ensure it is named online_retail_II.xlsx.

Place File:
Move the file to data/raw/online_retail_II.xlsx (create the folders if they don't exist).

Run Preprocessing:

python src/preprocessing.py


This will create processed matrices in data/processed/.

3. Train Model

Train the ALS (Alternating Least Squares) model:

python src/train.py


This saves the trained model to models/als_model.pkl.

4. Run API

Start the web server (ensure Redis is running locally):

uvicorn src.app:app --reload


API Endpoints

GET /: System Status.

GET /recommend/{user_id}: Get personalized recommendations for a user (by internal ID).

GET /similar/{item_id}: Get items similar to a specific product (Cross-selling).