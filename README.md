E-Commerce Tavsiya Tizimi (Recommendation System)

Ushbu loyiha haqiqiy internet do‘kon ma’lumotlari asosida ishlovchi sun’iy intellekt tizimidir. Tizim foydalanuvchilarning xarid tarixi (Implicit Feedback) asosida ularga mos mahsulotlarni tavsiya qiladi.

Texnologiyalar: FastAPI (Backend), Streamlit (Frontend), Redis (Kesh), Implicit ALS (Machine Learning).

1. O‘rnatish

Loyihani kompyuteringizga yuklab oling va virtual muhit yarating:

Windows uchun:

# Loyihani klonlash
git clone [https://github.com/multi-modal-rtm/ecommerce-recsys.git](https://github.com/multi-modal-rtm/ecommerce-recsys.git)
cd ecommerce-recsys

# Virtual muhit yaratish
python -m venv venv

# Muhitni faollashtirish
venv\Scripts\activate


Mac/Linux uchun:

python3 -m venv venv
source venv/bin/activate


Kutubxonalarni o‘rnatish:

pip install -r requirements.txt


2. Ma’lumotlarni tayyorlash

Datasetni yuklash:
UCI Machine Learning Repository saytidan online_retail_II.xlsx faylini yuklab oling.

Faylni joylashtirish:
Faylni data/raw/ papkasiga joylashtiring. (Agar papka bo‘lmasa, o‘zingiz yarating).

Qayta ishlash (Preprocessing):
Ma’lumotlarni tozalash va modelga tayyorlash uchun quyidagi buyruqni bering:

python src/preprocessing.py


Natija: data/processed/ papkasida matritsalar paydo bo‘ladi.

3. Modelni o‘qitish

ALS (Alternating Least Squares) algoritmini o‘qitish uchun:

python src/train.py


Natija: models/als_model.pkl fayli yaratiladi.

4. Loyihani ishga tushirish

Loyiha to‘liq ishlashi uchun ikkita terminal ochishingiz kerak.

Terminal 1: Backend (API)
Serverni ishga tushirish (Redis dasturi kompyuteringizda yonib turganiga ishonch hosil qiling, bo'lmasa keshsiz ishlayveradi):

uvicorn src.app:app --reload


Terminal 2: Frontend (Dashboard)
Foydalanuvchi interfeysini ochish:

streamlit run src/dashboard.py


API Endpoints (Tizim imkoniyatlari)

GET /: Tizim holatini tekshirish.

GET /recommend/{user_id}: Foydalanuvchiga shaxsiy tavsiyalar berish.

GET /similar/{item_id}: Biror mahsulotga o‘xshash tovarlarni topish (Cross-selling).