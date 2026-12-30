import joblib
import numpy as np
from pathlib import Path


# Load original training data
REFERENCE_PATH = (
    Path(__file__).resolve().parents[2]
    / "models"
    / "reference_data.pkl"
)


def calculate_psi(reference, current, bins=10):
    """
    Calculate Population Stability Index (PSI).
    """

    reference = np.asarray(reference, dtype=float)
    current = np.asarray(current, dtype=float)

    if reference.ndim != 1 or current.ndim != 1:
        raise ValueError("Input data must be one-dimensional.")

    if len(reference) == 0 or len(current) == 0:
        raise ValueError("Input datasets cannot be empty.")

    if not np.all(np.isfinite(reference)) or not np.all(np.isfinite(current)):
        raise ValueError("Input data must contain finite values.")

    if not isinstance(bins, int) or bins < 2:
        raise ValueError("Bins must be an integer greater than or equal to 2.")

    # Create bin boundaries using reference data
    quantiles = np.linspace(0, 1, bins + 1)[1:-1]

    internal_edges = np.unique(
        np.quantile(reference, quantiles)
    )

    edges = np.concatenate(([-np.inf], internal_edges, [np.inf]))

    # Calculate distributions
    reference_counts, _ = np.histogram(reference, bins=edges)
    current_counts, _ = np.histogram(current, bins=edges)

    # Calculate percentages
    epsilon = 0.0001

    reference_percentage = reference_counts / len(reference)
    current_percentage = current_counts / len(current)

    reference_percentage = np.clip(
        reference_percentage, epsilon, None
    )

    current_percentage = np.clip(
        current_percentage, epsilon, None
    )

    # Calculate PSI
    psi = np.sum(
        (current_percentage - reference_percentage)
        * np.log(current_percentage / reference_percentage)
    )

    return round(float(psi), 4)


def classify_drift(psi):
    """
    Classify data drift using PSI thresholds.
    """

    if not isinstance(psi, (int, float)) or not np.isfinite(psi) or psi < 0:
        raise ValueError("PSI must be a finite non-negative number.")

    if psi < 0.1:
        return "Normal"

    elif psi < 0.2:
        return "Warning"

    else:
        return "Critical"


def detect_data_drift(current_data, min_samples=30):
    """
    Compare incoming data against original training data.
    """

    reference_data = joblib.load(REFERENCE_PATH)

    reference_data = np.asarray(reference_data, dtype=float)
    current_data = np.asarray(current_data, dtype=float)

    if reference_data.ndim != 2 or current_data.ndim != 2:
        raise ValueError("Both datasets must be two-dimensional.")

    if current_data.shape[0] == 0:
        raise ValueError("Incoming dataset cannot be empty.")

    if reference_data.shape[1] != current_data.shape[1]:
        raise ValueError("Feature count does not match reference data.")

    if not np.all(np.isfinite(current_data)):
        raise ValueError("Incoming data must contain finite values.")

    # Check minimum sample size
    if not isinstance(min_samples, int) or min_samples < 1:
        raise ValueError("Minimum samples must be a positive integer.")

    if current_data.shape[0] < min_samples:
        return {
            "overall_psi": None,
            "status": "Insufficient Data",
            "current_samples": int(current_data.shape[0]),
            "minimum_samples_required": min_samples,
            "message": (
                f"At least {min_samples} samples are required "
                "for drift detection."
            ),
            "features": {}
        }

    feature_names = [
        "sepal_length",
        "sepal_width",
        "petal_length",
        "petal_width"
    ]

    if reference_data.shape[1] != len(feature_names):
        raise ValueError("Unexpected number of reference features.")

    feature_scores = {}

    for index, name in enumerate(feature_names):

        psi = calculate_psi(
            reference_data[:, index],
            current_data[:, index]
        )

        feature_scores[name] = {
            "psi": psi,
            "status": classify_drift(psi)
        }

    overall_psi = max(
        item["psi"] for item in feature_scores.values()
    )

    return {
        "overall_psi": overall_psi,
        "status": classify_drift(overall_psi),
        "features": feature_scores
    }