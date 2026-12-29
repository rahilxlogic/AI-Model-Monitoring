from app.ml.predictor import make_prediction


def test_valid_prediction():

    features = [5.1, 3.5, 1.4, 0.2]

    result = make_prediction(features)

    assert result in [
        "setosa",
        "versicolor",
        "virginica"
    ]


def test_setosa_prediction():

    features = [5.1, 3.5, 1.4, 0.2]

    result = make_prediction(features)

    assert result == "setosa"