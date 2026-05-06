# Thrift & Resale Item Pricer

An AI-powered full-stack application that analyzes images of resale items to predict their market price and automatically generate a ready-to-post listing description. 

## 🚀 How it Meets Project Requirements

- **A. ML Model:** A custom `RandomForestRegressor` trained on a Kaggle dataset of 3,000+ eBay listings, predicting the `sale_price` based on category, brand, condition, and other factors. (R-squared: 0.91)
- **B. AI Component:** Integrates Google's Multimodal **Gemini 1.5 Flash Vision** model to look at an uploaded photo of an item, extract its Category, Brand, Condition, and Size into structured JSON, and generate a highly optimized listing paragraph.
- **C. Decision Output:** The user instantly receives an actionable result: A predicted price point and a copy-paste ready description based on the integration of the visual AI and the ML model.

## 🛠️ Tech Stack

- **Backend / API:** Python, FastAPI, Uvicorn
- **Machine Learning:** Scikit-Learn, Pandas, Numpy
- **AI / Vision:** Google Generative AI (Gemini)
- **Frontend:** HTML, Vanilla CSS (Glassmorphism UI), JavaScript (Served statically by FastAPI)

---

## 💻 How to Run Locally (For Your Professor)

### Prerequisites
- Python 3.9+ installed on your computer.

### Step-by-Step Instructions

1. **Open Terminal / Command Prompt**
2. **Navigate to the `backend` folder** of this project:
   ```bash
   cd path/to/thrift_pricer/backend
   ```
3. **Install the dependencies:**
   ```bash
   pip install -r requirements.txt
   ```
4. **Add API Key:**
   Make sure the `.env` file exists in the `backend/` directory with your Gemini API key:
   ```env
   GEMINI_API_KEY="your_api_key_here"
   ```
5. **Start the Application:**
   ```bash
   uvicorn main:app --reload
   ```
6. **Use the App:**
   Open your web browser and go to:
   [http://127.0.0.1:8000/](http://127.0.0.1:8000/)

You will see the beautiful glassmorphism interface. Drag and drop any image of clothing, electronics, or shoes, and watch it work!

---

## 🌍 How to Deploy to Production (Free)

If you want to host this live on a URL so your professor can use it without touching any code or terminal, deploy it to **Render**.

1. **Push to GitHub:** Commit this entire folder to a public or private GitHub repository.
2. **Create a Render Web Service:** 
   - Go to [Render.com](https://render.com) and sign in.
   - Click "New +" and select "Web Service".
   - Connect your GitHub repository.
3. **Configure the Service:**
   - **Root Directory:** `backend` (if you only push the backend folder) or `thrift_pricer/backend`
   - **Environment:** `Python 3`
   - **Build Command:** `pip install -r requirements.txt`
   - **Start Command:** `uvicorn main:app --host 0.0.0.0 --port $PORT`
4. **Environment Variables:**
   - Click on "Environment Variables" in the Render dashboard.
   - Add a key: `GEMINI_API_KEY` and paste your actual API key as the value.
5. **Deploy:** Click "Create Web Service". Wait 2-3 minutes, and Render will give you a live `.onrender.com` URL that anyone can use!
