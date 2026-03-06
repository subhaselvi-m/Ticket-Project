import pandas as pd
import numpy as np
from sklearn.ensemble import RandomForestRegressor
import joblib
import os
import random

# 1. ml folder create pannuvom
os.makedirs("ml", exist_ok=True)

def generate_realistic_dataset(num_rows=5000):
    data = []
    for _ in range(num_rows):
        base_fare = random.choice([400, 550, 600, 750, 900, 1200])
        total_seats = random.choice([40, 50, 60])
        available_seats = random.randint(0, total_seats)
        booked_seats = total_seats - available_seats
        
        demand = booked_seats / total_seats
        days_left = random.randint(0, 30)
        weekend = 1 if random.random() > 0.7 else 0 
        festival = 1 if random.random() > 0.9 else 0 
        
        fare = base_fare
        if demand > 0.8: fare *= 1.4
        elif demand > 0.5: fare *= 1.2
        if days_left < 3: fare *= 1.25
        if weekend: fare *= 1.15
        if festival: fare *= 1.35
        
        fare += random.uniform(-10, 10)
        
        data.append([
            base_fare, total_seats, booked_seats, 
            demand, days_left, weekend, festival, round(fare, 2)
        ])
    
    columns = ["base_fare", "total_seats", "booked_seats", "demand", "days_left", "weekend", "festival", "fare"]
    return pd.DataFrame(data, columns=columns)

# 2. Generate and Save CSV (Excel file)
print("Generating 5000 rows...")
df = generate_realistic_dataset(5000)
df.to_csv("ml/fare_data_large.csv", index=False) # Inga dhaan file create aagudhu

# 3. Train and Save Model
X = df.drop("fare", axis=1)
y = df["fare"]
model = RandomForestRegressor(n_estimators=100, random_state=42)
model.fit(X, y)
joblib.dump(model, "ml/fare_model.pkl")

print("✅ SUCCESS: 'ml/fare_data_large.csv' create aiyachu!")
print("✅ SUCCESS: 'ml/fare_model.pkl' update aiyachu!")