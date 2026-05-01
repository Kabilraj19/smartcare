import pickle
import numpy as np
from sklearn.ensemble import RandomForestClassifier
import os

# Ensure model folder exists
os.makedirs("model", exist_ok=True)

# Sample training data (8 features)
X = np.array([
    [25, 1, 110, 180, 65, 21, 0, 0],
    [55, 0, 150, 260, 85, 29, 1, 1],
    [40, 1, 120, 200, 72, 24, 0, 0],
    [65, 0, 160, 310, 90, 32, 1, 1]
])

# Target labels
y = np.array([0, 1, 0, 1])  # 0 = Low Risk, 1 = High Risk

# Train model
model = RandomForestClassifier(n_estimators=100, random_state=42)
model.fit(X, y)

# Save model
with open("model/heart_model.pkl", "wb") as file:
    pickle.dump(model, file)

print("✅ heart_model.pkl created successfully")
