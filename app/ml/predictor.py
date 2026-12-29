import joblib
from pathlib import Path

# Find the trained model
MODEL_PATH = (
    Path(__file__).resolve().parents[2]
    / "models"
    / "iris_model.pkl"
)

# Load model
model_data = joblib.load(MODEL_PATH)

model = model_data["model"]
target_names = model_data["target_names"]


def make_prediction(features):

    prediction = model.predict([features])[0]

    predicted_class = target_names[prediction]

    return predicted_class