import pandas as pd
import numpy as np
from sklearn.ensemble import RandomForestRegressor
import joblib
import os
import random

# ml folder create pannuvom
os.makedirs("ml", exist_ok=True)

def generate_realistic_dataset(num_rows=5000):
    data = []
    for _ in range(num_rows):
        # 1. Base Features
        base_fare = random.choice([400, 550, 600, 750, 900, 1200])
        total_seats = random.choice([40, 50, 60])
        available_seats = random.randint(0, total_seats)
        booked_seats = total_seats - available_seats
        
        # 2. Derived Features
        demand = booked_seats / total_seats
        days_left = random.randint(0, 30)
        weekend = 1 if random.random() > 0.7 else 0 
        festival = 1 if random.random() > 0.9 else 0 
        
        # 3. Dynamic Price Logic
        fare = base_fare

        # Demand based surge
        if demand > 0.8: fare += 200  # ₹200 extra for high demand
        elif demand > 0.5: fare += 100  # ₹100 extra for medium demand

        # Last minute booking surge
        if days_left < 3: fare += 150  # ₹150 extra for last minute
        elif days_left < 7: fare += 75   # ₹75 extra for short notice

        # Weekend and Festival fixed amount increases
        if weekend: fare += 100  # ₹100 extra for weekends
        if festival: fare += 250  # ₹250 extra for festivals

        # Random variance (-20 to +20)
        fare += random.uniform(-20, 20)
        
        data.append([
            base_fare, total_seats, booked_seats, 
            demand, days_left, weekend, festival, round(fare, 2)
        ])
    
    columns = [
        "base_fare", "total_seats", "booked_seats", 
        "demand", "days_left", "weekend", "festival", "fare"
    ]
    return pd.DataFrame(data, columns=columns)

# Generate and Save
print("Generating 5000 rows...")
df = generate_realistic_dataset(5000)
df.to_csv("ml/fare_data_large.csv", index=False)

# Train model
X = df.drop("fare", axis=1)
y = df["fare"]

print("Training model with 7 features...")
model = RandomForestRegressor(n_estimators=200, random_state=42)
model.fit(X, y)

# Save
joblib.dump(model, "ml/fare_model.pkl")
print("✅ fare_model.pkl created with 5000 rows! Check 'ml/fare_data_large.csv' in Excel.")