import os
import io
import json
import pandas as pd
from fastapi import FastAPI, UploadFile, File, Form
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import google.generativeai as genai
import joblib
from dotenv import load_dotenv
from PIL import Image

load_dotenv()

app = FastAPI()

# Enable CORS for the frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse

# Mount static files
app.mount("/static", StaticFiles(directory=os.path.join(os.path.dirname(__file__), "static")), name="static")

@app.get("/")
def read_index():
    return FileResponse(os.path.join(os.path.dirname(__file__), "static", "index.html"))

# Load the trained model
MODEL_PATH = os.path.join(os.path.dirname(__file__), 'model.pkl')
try:
    model = joblib.load(MODEL_PATH)
    print("Model loaded successfully.")
except Exception as e:
    print(f"Error loading model: {e}")
    model = None

# Configure Gemini
genai.configure(api_key=os.getenv("GEMINI_API_KEY"))
# Using gemini-2.5-flash as it's the standard for multimodal tasks
vision_model = genai.GenerativeModel('gemini-2.5-flash')

class PredictionResponse(BaseModel):
    predicted_price: float
    features: dict
    listing_description: str

KNOWN_BRANDS = ['Mansur Gavriel', 'Jordan', 'Ralph Lauren', 'Vitamix', 'Rare Print', 'JanSport', 'Dyson', 'Roomba', 'Nikon', 'New Balance', 'Coach', 'Converse', 'Dr. Martens', 'Tory Burch', 'Staub', 'Uniqlo', 'H&M', 'Nike', 'Gap', 'Vans', 'Patagonia', 'All-Clad', 'Paperback', 'Textbook', 'Lodge', 'Apple', 'Prada', 'IKEA', 'Longchamp', 'First Edition', 'Instant Pot', 'Sony', "Levi's", 'Canon', 'Dell', 'Mass Market', 'Fjallraven', 'Lenovo', 'Vintage', 'Fossil', 'Yeezy', 'Limited Edition', 'Book Club', 'LG', 'Bose', 'Adidas', 'North Face', 'Le Creuset', 'Asus', 'Cuisinart', 'Signed Copy', 'Puma', 'Louis Vuitton', 'Timberland', 'Michael Kors', 'Gucci', 'Reebok', 'KitchenAid', 'OXO', 'Zara', 'Skechers', 'Ex-Library', 'Samsung', 'JBL', 'Vera Bradley', 'Hardcover', 'HP', 'Graphic Novel', 'Herschel', 'Kate Spade']

@app.post("/predict", response_model=PredictionResponse)
async def predict(file: UploadFile = File(...), description: str = Form(""), condition: str = Form("Good"), size: str = Form("One Size")):
    # 1. Read Image
    contents = await file.read()
    image = Image.open(io.BytesIO(contents))
    
    # 2. Prepare Prompt for Gemini
    prompt = f"""
    You are an expert thrift and resale appraiser. I am providing you with an image of an item and an optional user description: "{description}".
    The user has specified the condition is "{condition}" and the size is "{size}".
    
    First, determine if the image is actually a valid resale item (clothing, shoes, bags, home goods, electronics, books). 
    If the image contains predominantly animals, food, people (without a clear focus on the clothing they are wearing for sale), or random objects not meant for resale, set "is_valid_item" to false.

    Analyze the item and extract the following information. Return the information strictly as a JSON object with the following keys. Do not include any markdown formatting like ```json.
    
    - "is_valid_item": boolean (true if it's a valid resale item, false if it's an animal, food, person, etc.)
    - "category": Must be exactly one of: ["Bags", "Shoes", "Clothing", "Home & Kitchen", "Books", "Electronics"]
    - "brand": The brand of the item (guess if not obvious).
    - "brand_multiplier": A float representing the luxury/hype tier of the brand. 1.0 for standard mall brands (e.g., Abercrombie, Gap, H&M), 1.5 for premium, and 2.0 to 5.0 for luxury/celebrity merch (e.g., True Religion, Kanye West, Gucci).
    - "age_years": A rough estimate of the item's age in years (float).
    - "generated_listing_description": A catchy, SEO-optimized paragraph describing the item for sale on eBay or Poshmark. Include the brand, condition ("{condition}"), and estimated size ("{size}"). Highlight its best features. Do not generate this if is_valid_item is false.
    
    JSON Output:
    """
    
    # 3. Call Gemini
    response = vision_model.generate_content([prompt, image])
    response_text = response.text.strip()
    
    # Clean markdown if present
    if response_text.startswith("```json"):
        response_text = response_text[7:-3]
    if response_text.startswith("```"):
        response_text = response_text[3:-3]
        
    try:
        extracted_data = json.loads(response_text)
    except json.JSONDecodeError:
        print("Failed to decode JSON from Gemini:", response_text)
        return {"error": "Failed to extract information from the image."}
        
    if not extracted_data.get("is_valid_item", True):
        return {"error": "Invalid item detected. Animals, food, and people cannot be priced for resale. Please upload a valid item."}
        
    # 4. Prepare data for ML Model
    # Use user input for condition and size, and gemini for the rest
    user_size = size.strip() if size.strip() else "One Size"
    extracted_brand = extracted_data.get('brand', 'Unknown')
    
    features_dict = {
        'category': [extracted_data.get('category', 'Clothing')],
        'brand': [extracted_brand],
        'condition': [condition],
        'age_years': [float(extracted_data.get('age_years', 1.0))],
        'num_photos': [5], # Average
        'seller_feedback': [1000], # Average
        'free_shipping': [1], # Assume free shipping for higher conversion
        'size': [user_size]
    }
    
    input_df = pd.DataFrame(features_dict)
    
    # 5. Predict Price
    if model:
        try:
            predicted_price = model.predict(input_df)[0]
            
            # Adjust price based on Gemini's luxury multiplier IF the brand is not in our training set
            if extracted_brand not in KNOWN_BRANDS:
                multiplier = float(extracted_data.get('brand_multiplier', 1.0))
                predicted_price = predicted_price * multiplier
                
        except Exception as e:
            print("Prediction error:", e)
            predicted_price = 0.0
    else:
        predicted_price = 0.0
        
    # Build final response
    return {
        "predicted_price": round(predicted_price, 2),
        "features": {
            "category": features_dict['category'][0],
            "brand": features_dict['brand'][0],
            "condition": features_dict['condition'][0],
            "size": features_dict['size'][0],
            "age_years": features_dict['age_years'][0]
        },
        "listing_description": extracted_data.get('generated_listing_description', '')
    }
