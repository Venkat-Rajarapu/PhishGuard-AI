import json
import joblib
import pandas as pd
import matplotlib.pyplot as plt

from pathlib import Path

from xgboost import XGBClassifier

from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    roc_auc_score,
    classification_report,
    confusion_matrix,
    ConfusionMatrixDisplay,
    roc_curve
)


# ============================================================
# PROJECT CONFIGURATION
# ============================================================

PROJECT_ROOT = Path(__file__).resolve().parent.parent

TRAIN_PATH = PROJECT_ROOT / "data/processed/train.csv"
TEST_PATH = PROJECT_ROOT / "data/processed/test.csv"

MODEL_DIR = PROJECT_ROOT / "models"
RESULT_DIR = PROJECT_ROOT / "results/v1/url_only"
FIGURE_DIR = RESULT_DIR / "figures"

MODEL_PATH = MODEL_DIR / "xgboost_url_only.joblib"


FEATURES = [
    "having_IP_Address",
    "URL_Length",
    "Shortining_Service",
    "having_At_Symbol",
    "double_slash_redirecting",
    "Prefix_Suffix",
    "having_Sub_Domain",
    "HTTPS_token"
]

TARGET = "Result"

RANDOM_STATE = 42


# ============================================================
# CREATE DIRECTORIES
# ============================================================

MODEL_DIR.mkdir(parents=True, exist_ok=True)
RESULT_DIR.mkdir(parents=True, exist_ok=True)
FIGURE_DIR.mkdir(parents=True, exist_ok=True)


print("=" * 65)
print("AI-BASED PHISHING WEBSITE DETECTION")
print("URL-ONLY XGBOOST MODEL TRAINING")
print("=" * 65)


# ============================================================
# STEP 1 - LOAD DATASETS
# ============================================================

print("\n[STEP 1] Loading datasets...")

train_df = pd.read_csv(TRAIN_PATH)
test_df = pd.read_csv(TEST_PATH)

print("Training records:", len(train_df))
print("Testing records :", len(test_df))


# ============================================================
# STEP 2 - VALIDATE DATA
# ============================================================

print("\n[STEP 2] Validating features...")

required_columns = FEATURES + [TARGET]

for column in required_columns:

    if column not in train_df.columns:
        raise ValueError(f"Missing training column: {column}")

    if column not in test_df.columns:
        raise ValueError(f"Missing testing column: {column}")


if train_df[FEATURES].isnull().any().any():
    raise ValueError("Missing values found in training features.")

if test_df[FEATURES].isnull().any().any():
    raise ValueError("Missing values found in testing features.")


print("Feature validation successful!")
print("Total URL features:", len(FEATURES))


# ============================================================
# STEP 3 - PREPARE TRAINING DATA
# ============================================================

print("\n[STEP 3] Preparing training data...")

X_train = train_df[FEATURES]
y_train = train_df[TARGET]

X_test = test_df[FEATURES]
y_test = test_df[TARGET]

print("X_train:", X_train.shape)
print("X_test :", X_test.shape)

print("\nTraining class distribution:")
print(y_train.value_counts().to_string())


# ============================================================
# STEP 4 - INITIALIZE MODEL
# ============================================================

print("\n[STEP 4] Initializing XGBoost...")

model = XGBClassifier(
    n_estimators=300,
    max_depth=5,
    learning_rate=0.05,
    subsample=0.9,
    colsample_bytree=0.9,
    objective="binary:logistic",
    eval_metric="logloss",
    random_state=RANDOM_STATE,
    n_jobs=-1
)

print("XGBoost initialized successfully!")


# ============================================================
# STEP 5 - TRAIN MODEL
# ============================================================

print("\n[STEP 5] Training URL-only model...")

model.fit(X_train, y_train)

print("Model training completed!")


# ============================================================
# STEP 6 - SAVE MODEL
# ============================================================

print("\n[STEP 6] Saving trained model...")

joblib.dump(model, MODEL_PATH)

print("Model saved:", MODEL_PATH)


# ============================================================
# STEP 7 - PREDICTIONS
# ============================================================

print("\n[STEP 7] Generating predictions...")

y_pred = model.predict(X_test)

y_probability = model.predict_proba(X_test)[:, 1]


# ============================================================
# STEP 8 - EVALUATION METRICS
# ============================================================

print("\n[STEP 8] Evaluating model...")

metrics = {

    "model": "XGBoost URL-only",

    "feature_count": len(FEATURES),

    "training_records": len(X_train),

    "testing_records": len(X_test),

    "accuracy": float(
        accuracy_score(y_test, y_pred)
    ),

    "precision": float(
        precision_score(y_test, y_pred, zero_division=0)
    ),

    "phishing_recall": float(
        recall_score(y_test, y_pred, zero_division=0)
    ),

    "f1_score": float(
        f1_score(y_test, y_pred, zero_division=0)
    ),

    "roc_auc": float(
        roc_auc_score(y_test, y_probability)
    )
}


print("\nMODEL PERFORMANCE")
print("-" * 50)

for key, value in metrics.items():

    if isinstance(value, float):

        print(f"{key:25s}: {value:.4f}")

    else:

        print(f"{key:25s}: {value}")


# ============================================================
# STEP 9 - CLASSIFICATION REPORT
# ============================================================

print("\n[STEP 9] Classification report...")

report = classification_report(
    y_test,
    y_pred,
    target_names=[
        "Legitimate Website",
        "Phishing Website"
    ],
    output_dict=True,
    zero_division=0
)

print(
    classification_report(
        y_test,
        y_pred,
        target_names=[
            "Legitimate Website",
            "Phishing Website"
        ],
        zero_division=0
    )
)


# ============================================================
# STEP 10 - CONFUSION MATRIX
# ============================================================

print("\n[STEP 10] Generating confusion matrix...")

cm = confusion_matrix(y_test, y_pred)

disp = ConfusionMatrixDisplay(
    confusion_matrix=cm,
    display_labels=[
        "Legitimate",
        "Phishing"
    ]
)

fig, ax = plt.subplots(figsize=(8, 6))

disp.plot(
    cmap="Blues",
    values_format="d",
    ax=ax
)

plt.title("XGBoost URL-Only Confusion Matrix")
plt.tight_layout()

plt.savefig(
    FIGURE_DIR / "url_only_confusion_matrix.png",
    dpi=300
)

plt.close()


# ============================================================
# STEP 11 - ROC CURVE
# ============================================================

print("\n[STEP 11] Generating ROC curve...")

fpr, tpr, thresholds = roc_curve(
    y_test,
    y_probability
)

plt.figure(figsize=(8, 6))

plt.plot(
    fpr,
    tpr,
    label=f"XGBoost URL-only (AUC = {metrics['roc_auc']:.4f})"
)

plt.plot(
    [0, 1],
    [0, 1],
    linestyle="--",
    label="Random Classifier"
)

plt.xlabel("False Positive Rate")
plt.ylabel("True Positive Rate")

plt.title("URL-Only Model ROC Curve")

plt.legend()
plt.grid(alpha=0.3)
plt.tight_layout()

plt.savefig(
    FIGURE_DIR / "url_only_roc_curve.png",
    dpi=300
)

plt.close()


# ============================================================
# STEP 12 - FEATURE IMPORTANCE
# ============================================================

print("\n[STEP 12] Generating feature importance...")

importance_df = pd.DataFrame({

    "Feature": FEATURES,

    "Importance": model.feature_importances_

})

importance_df = importance_df.sort_values(
    by="Importance",
    ascending=False
)

importance_df.to_csv(
    RESULT_DIR / "url_only_feature_importance.csv",
    index=False
)


plt.figure(figsize=(10, 6))

plt.barh(
    importance_df["Feature"],
    importance_df["Importance"]
)

plt.gca().invert_yaxis()

plt.xlabel("Importance Score")

plt.title("URL-Only XGBoost Feature Importance")

plt.tight_layout()

plt.savefig(
    FIGURE_DIR / "url_only_feature_importance.png",
    dpi=300
)

plt.close()


# ============================================================
# STEP 13 - SAVE EVALUATION RESULTS
# ============================================================

print("\n[STEP 13] Saving evaluation results...")

with open(
    RESULT_DIR / "url_only_metrics.json",
    "w"
) as file:

    json.dump(
        metrics,
        file,
        indent=4
    )


with open(
    RESULT_DIR / "url_only_classification_report.json",
    "w"
) as file:

    json.dump(
        report,
        file,
        indent=4
    )


pd.DataFrame([metrics]).to_csv(
    RESULT_DIR / "url_only_metrics.csv",
    index=False
)


# ============================================================
# FINAL SUMMARY
# ============================================================

print("\n" + "=" * 65)
print("URL-ONLY MODEL TRAINING COMPLETED")
print("=" * 65)

print("\nModel:")
print(MODEL_PATH)

print("\nEvaluation results:")
print(RESULT_DIR)

print("\nGenerated documentation images:")

for image_path in FIGURE_DIR.glob("*.png"):

    print("-", image_path.name)

print("\nAll operations completed successfully!")