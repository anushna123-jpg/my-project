import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import joblib
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_absolute_error, r2_score, confusion_matrix
import numpy as np

# Load dataset
df = pd.read_excel("academic_performance_dataset_updated.xlsx")

# Define features and target
X = df.drop(columns=["Student_ID", "GPA"])  # Features
y = df["GPA"]  # Target variable

# Split the dataset into training and testing sets
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

# Initialize and train the Random Forest model
rf_model = RandomForestRegressor(n_estimators=100, random_state=42)
rf_model.fit(X_train, y_train)

# Save the trained model
joblib.dump(rf_model, "academic_performance_rf_model.pkl")

# Make predictions
y_pred = rf_model.predict(X_test)

# Convert GPA predictions to categories for confusion matrix
def categorize_gpa(gpa):
    if gpa >= 9:
        return "Excellent"
    elif gpa >= 7:
        return "Good"
    elif gpa >= 5:
        return "Average"
    else:
        return "Poor"

actual_categories = np.array([categorize_gpa(gpa) for gpa in y_test])
predicted_categories = np.array([categorize_gpa(gpa) for gpa in y_pred])

# Compute confusion matrix
conf_matrix = confusion_matrix(actual_categories, predicted_categories, labels=["Excellent", "Good", "Average", "Poor"])

# Plot confusion matrix
plt.figure(figsize=(8, 6))
sns.heatmap(conf_matrix, annot=True, fmt="d", cmap="Blues", xticklabels=["Excellent", "Good", "Average", "Poor"], yticklabels=["Excellent", "Good", "Average", "Poor"])
plt.xlabel("Predicted")
plt.ylabel("Actual")
plt.title("Confusion Matrix for GPA Prediction")
plt.show()

# Evaluate the model
mae = mean_absolute_error(y_test, y_pred)
r2 = r2_score(y_test, y_pred)

print(f"Mean Absolute Error: {mae}")
print(f"R^2 Score: {r2}")
