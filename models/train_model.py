import joblib

from sklearn.datasets import load_iris
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, classification_report


# Load Iris dataset
iris = load_iris()

X = iris.data
y = iris.target

# Split dataset into training and testing data
X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.2,
    random_state=42,
    stratify=y
)

# Create machine learning model
model = RandomForestClassifier(
    n_estimators=100,
    random_state=42
)

# Train model
model.fit(X_train, y_train)

# Test model
predictions = model.predict(X_test)

accuracy = accuracy_score(y_test, predictions)

print("Model Training Completed!")
print("Model Accuracy:", accuracy)

print("\nClassification Report:")
print(classification_report(y_test, predictions, target_names=iris.target_names))

# Save trained model and class names
joblib.dump(
    {
        "model": model,
        "target_names": iris.target_names.tolist()
    },
    "models/iris_model.pkl"
)

# Save original training data for drift detection
joblib.dump(
    X_train,
    "models/reference_data.pkl"
)

print("Reference dataset saved successfully!")

print("\nModel saved successfully!")