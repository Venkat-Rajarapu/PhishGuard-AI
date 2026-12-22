import csv
from pathlib import Path

from core.url_predictor import predict_url


# Project paths
BASE_DIR = Path(__file__).resolve().parent.parent

INPUT_FILE = BASE_DIR / "data" / "external" / "openphish_test.csv"

OUTPUT_FILE = (
    BASE_DIR
    / "data"
    / "external"
    / "openphish_evaluation_results.csv"
)


def evaluate_openphish():

    total_urls = 0
    successful_predictions = 0
    failed_predictions = 0

    actual_phishing_samples = 0
    evaluated_phishing_samples = 0

    true_positive = 0
    false_negative = 0

    results = []

    print("\n========== OPENPHISH EXTERNAL EVALUATION ==========")

    if not INPUT_FILE.exists():
        raise FileNotFoundError(
            f"Dataset not found: {INPUT_FILE}"
        )

    with INPUT_FILE.open(
        "r",
        encoding="utf-8-sig",
        newline=""
    ) as file:

        reader = csv.DictReader(file)

        required_columns = {
            "url",
            "actual_label",
            "source",
            "collected_at"
        }

        if not required_columns.issubset(reader.fieldnames or []):
            raise ValueError(
                "Input CSV is missing required columns."
            )

        for row in reader:

            total_urls += 1

            url = row["url"].strip()

            actual_label = ""

            try:

                actual_label = int(row["actual_label"])

                if actual_label not in (0, 1):
                    raise ValueError("Invalid actual label.")

                if not url:
                    raise ValueError("URL cannot be empty.")

                if actual_label == 1:
                    actual_phishing_samples += 1

                # Reuse existing URL prediction pipeline.
                prediction = predict_url(url)

                predicted_label = (
                    1
                    if prediction["classification"] == "Phishing"
                    else 0
                )

                # Count phishing evaluation results.
                if actual_label == 1:

                    evaluated_phishing_samples += 1

                    if predicted_label == 1:
                        true_positive += 1
                    else:
                        false_negative += 1

                successful_predictions += 1

                results.append({
                    "url": url,
                    "actual_label": actual_label,
                    "predicted_label": predicted_label,
                    "classification": prediction["classification"],
                    "phishing_probability": prediction[
                        "phishing_probability"
                    ],
                    "legitimate_probability": prediction[
                        "legitimate_probability"
                    ],
                    "risk_level": prediction["risk_level"],
                    "source": row["source"],
                    "prediction_status": "Success",
                    "error": ""
                })

                if successful_predictions % 25 == 0:
                    print(
                        f"Processed {successful_predictions} URLs..."
                    )

            except Exception as error:

                failed_predictions += 1

                results.append({
                    "url": url,
                    "actual_label": actual_label,
                    "predicted_label": "",
                    "classification": "Prediction Failed",
                    "phishing_probability": "",
                    "legitimate_probability": "",
                    "risk_level": "",
                    "source": row.get("source", ""),
                    "prediction_status": "Failed",
                    "error": str(error)
                })

    # Save individual predictions.
    fieldnames = [
        "url",
        "actual_label",
        "predicted_label",
        "classification",
        "phishing_probability",
        "legitimate_probability",
        "risk_level",
        "source",
        "prediction_status",
        "error"
    ]

    with OUTPUT_FILE.open(
        "w",
        encoding="utf-8-sig",
        newline=""
    ) as file:

        writer = csv.DictWriter(
            file,
            fieldnames=fieldnames
        )

        writer.writeheader()
        writer.writerows(results)

    # Calculate phishing-only evaluation metrics.
    if evaluated_phishing_samples > 0:

        phishing_recall = (
            true_positive / evaluated_phishing_samples
        ) * 100

        phishing_miss_rate = (
            false_negative / evaluated_phishing_samples
        ) * 100

    else:

        phishing_recall = 0
        phishing_miss_rate = 0

    # Display evaluation report.
    print("\n========== EXTERNAL EVALUATION RESULTS ==========")

    print("Dataset Source:", "OpenPhish")
    print("Total URLs:", total_urls)

    print("Successful Predictions:", successful_predictions)
    print("Failed Predictions:", failed_predictions)

    print("\n========== PHISHING DETECTION ==========")

    print("Actual Phishing Samples:", actual_phishing_samples)
    print("Evaluated Phishing Samples:", evaluated_phishing_samples)
    print("Correctly Detected Phishing:", true_positive)
    print("Missed Phishing URLs:", false_negative)

    print("\n========== EVALUATION METRICS ==========")

    print(f"Phishing Recall: {phishing_recall:.2f}%")
    print(f"Phishing Miss Rate: {phishing_miss_rate:.2f}%")

    print("\n========== OUTPUT FILE ==========")
    print(OUTPUT_FILE)

    print("\nExternal evaluation completed.")


if __name__ == "__main__":
    evaluate_openphish()