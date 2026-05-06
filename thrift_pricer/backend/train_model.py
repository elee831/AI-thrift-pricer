import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestRegressor
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline
from sklearn.metrics import mean_squared_error, r2_score
import joblib
import os

def train_model():
    data_path = os.path.join(os.path.dirname(__file__), 'data', 'thrift_listings.csv')
    print(f"Loading data from {data_path}...")
    
    if not os.path.exists(data_path):
        print(f"Error: Could not find {data_path}")
        return

    df = pd.read_csv(data_path)
    
    # Drop rows with missing target
    df = df.dropna(subset=['sale_price'])
    
    # Features and Target
    X = df.drop('sale_price', axis=1)
    y = df['sale_price']
    
    # Identify categorical and numerical columns
    categorical_cols = ['category', 'brand', 'condition', 'size']
    numerical_cols = ['age_years', 'num_photos', 'seller_feedback', 'free_shipping']
    
    # Create preprocessing steps
    categorical_transformer = Pipeline(steps=[
        ('onehot', OneHotEncoder(handle_unknown='ignore'))
    ])
    
    numerical_transformer = Pipeline(steps=[
        ('scaler', StandardScaler())
    ])
    
    preprocessor = ColumnTransformer(
        transformers=[
            ('num', numerical_transformer, numerical_cols),
            ('cat', categorical_transformer, categorical_cols)
        ])
    
    # Create the model pipeline
    model = Pipeline(steps=[
        ('preprocessor', preprocessor),
        ('regressor', RandomForestRegressor(n_estimators=100, random_state=42))
    ])
    
    # Split the data
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
    
    print("Training model...")
    model.fit(X_train, y_train)
    
    # Evaluate
    y_pred = model.predict(X_test)
    mse = mean_squared_error(y_test, y_pred)
    r2 = r2_score(y_test, y_pred)
    
    print(f"Model Evaluation:")
    print(f"MSE: {mse:.2f}")
    print(f"R-squared: {r2:.4f}")
    
    # Save the model
    model_path = os.path.join(os.path.dirname(__file__), 'model.pkl')
    joblib.dump(model, model_path)
    print(f"Model saved to {model_path}")

if __name__ == "__main__":
    train_model()
