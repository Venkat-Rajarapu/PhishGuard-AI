import csv
from collections import Counter, defaultdict
from pathlib import Path

from core.feature_extractor import extract_url_features
from core.url_predictor import URL_FEATURE_NAMES


BASE_DIR = Path(__file__).resolve().parent.parent

INPUT_FILE = (
    BASE_DIR
    / "data"
    / "external"
    / "openphish_evaluation_results.csv"
)


def analyze_external_errors():

    groups = {
        "Detected Phishing": [],
        "Missed Phishing": []
    }

    with INPUT_FILE.open(
        "r",
        encoding="utf-8-sig",
        newline=""
    ) as file:

        reader = csv.DictReader(file)

        for row in reader:

            if row["prediction_status"] != "Success":
                continue

            features = extract_url_features(
                row["url"]
            )["features"]

            score = float(
                row["phishing_probability"]
            )

            if row["predicted_label"] == "1":
                group = "Detected Phishing"
            else:
                group = "Missed Phishing"

            groups[group].append({
                "features": features,
                "score": score
            })

    print("\n========== FEATURE-LEVEL ERROR ANALYSIS ==========")

    for group_name, samples in groups.items():

        print(f"\n========== {group_name} ==========")

        print("Sample Count:", len(samples))

        scores = [
            sample["score"]
            for sample in samples
        ]

        print(
            f"Average Phishing Score: "
            f"{sum(scores) / len(scores):.2f}%"
        )

        print("\nFeature Value Distribution:")

        for feature_name in URL_FEATURE_NAMES:

            values = Counter(
                sample["features"][feature_name]
                for sample in samples
            )

            print(f"\n{feature_name}")

            for value in sorted(values):
                count = values[value]

                percentage = (
                    count / len(samples)
                ) * 100

                print(
                    f"  Value {value}: "
                    f"{count} ({percentage:.2f}%)"
                )

    print("\n========== ANALYSIS COMPLETED ==========")


if __name__ == "__main__":
    analyze_external_errors()