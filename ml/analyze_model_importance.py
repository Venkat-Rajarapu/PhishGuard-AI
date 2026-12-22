from core.url_model_loader import load_url_model
from core.url_predictor import URL_FEATURE_NAMES


def analyze_model_importance():

    model = load_url_model()

    importance = model.feature_importances_

    feature_importance = sorted(
        zip(URL_FEATURE_NAMES, importance),
        key=lambda item: item[1],
        reverse=True
    )

    print("\n========== XGBOOST FEATURE IMPORTANCE ==========")

    for feature, score in feature_importance:

        percentage = score * 100

        print(
            f"{feature:<30} {percentage:.2f}%"
        )

    print("\n========== ANALYSIS COMPLETED ==========")


if __name__ == "__main__":
    analyze_model_importance()
    