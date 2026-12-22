import os
import json
import time
import joblib
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    roc_auc_score,
    confusion_matrix,
    classification_report,
    roc_curve
)

# ============================================================
# AI-BASED PHISHING WEBSITE DETECTION
# MODEL EVALUATION AND VISUALIZATION
# ============================================================

print("=" * 65)
print("AI-BASED PHISHING WEBSITE DETECTION")
print("MODEL EVALUATION AND VISUALIZATION")
print("=" * 65)

# ------------------------------------------------------------
# STEP 1: CONFIGURATION
# ------------------------------------------------------------

TEST_PATH = "data/processed/test.csv"
MODEL_DIR = "models"
RESULT_DIR = "results/v1"
FIGURE_DIR = os.path.join(RESULT_DIR, "figures")

os.makedirs(FIGURE_DIR, exist_ok=True)

sns.set_theme(style="whitegrid")

# ------------------------------------------------------------
# STEP 2: LOAD TEST DATA
# ------------------------------------------------------------

print("\n[STEP 1] Loading Test Dataset...")

test_df = pd.read_csv(TEST_PATH)

X_test = test_df.drop("Result", axis=1)
y_test = test_df["Result"]

print(f"Testing Records: {len(X_test)}")
print(f"Input Features : {X_test.shape[1]}")

# ------------------------------------------------------------
# STEP 3: LOAD TRAINED MODELS
# ------------------------------------------------------------

print("\n[STEP 2] Loading Trained Models...")

model_files = {
    "Random Forest": "random_forest.joblib",
    "XGBoost": "xgboost.joblib",
    "SVM": "svm.joblib",
    "Gradient Boosting": "gradient_boosting.joblib"
}

models = {}

for name, filename in model_files.items():

    path = os.path.join(MODEL_DIR, filename)

    models[name] = joblib.load(path)

    print(f"Loaded: {name}")

# ------------------------------------------------------------
# STEP 4: EVALUATE MODELS
# ------------------------------------------------------------

print("\n[STEP 3] Evaluating Models...")

results = []
predictions = {}
probabilities = {}
confusion_matrices = {}

for name, model in models.items():

    print(f"\nEvaluating {name}...")

    y_pred = model.predict(X_test)
    y_prob = model.predict_proba(X_test)[:, 1]

    predictions[name] = y_pred
    probabilities[name] = y_prob

    metrics = {
        "Model": name,
        "Accuracy": accuracy_score(y_test, y_pred),
        "Precision": precision_score(
            y_test, y_pred, zero_division=0
        ),
        "Recall": recall_score(
            y_test, y_pred, zero_division=0
        ),
        "F1_Score": f1_score(
            y_test, y_pred, zero_division=0
        ),
        "ROC_AUC": roc_auc_score(y_test, y_prob)
    }

    results.append(metrics)

    confusion_matrices[name] = confusion_matrix(
        y_test, y_pred
    )

    print(f"Accuracy : {metrics['Accuracy']:.4f}")
    print(f"Precision: {metrics['Precision']:.4f}")
    print(f"Recall   : {metrics['Recall']:.4f}")
    print(f"F1-Score : {metrics['F1_Score']:.4f}")
    print(f"ROC-AUC  : {metrics['ROC_AUC']:.4f}")

# Save evaluation metrics
results_df = pd.DataFrame(results)

results_df.to_csv(
    os.path.join(RESULT_DIR, "evaluation_metrics.csv"),
    index=False
)

# ------------------------------------------------------------
# STEP 5: ACCURACY COMPARISON
# ------------------------------------------------------------

print("\n[STEP 4] Generating Accuracy Comparison...")

plt.figure(figsize=(10, 6))

ax = sns.barplot(
    data=results_df,
    x="Model",
    y="Accuracy"
)

ax.bar_label(
    ax.containers[0],
    fmt="%.3f"
)

plt.title("Machine Learning Model Accuracy Comparison")
plt.ylabel("Accuracy")
plt.xlabel("Machine Learning Algorithms")
plt.ylim(0, 1.05)
plt.xticks(rotation=15)

plt.tight_layout()

plt.savefig(
    f"{FIGURE_DIR}/model_accuracy_comparison.png",
    dpi=300
)

plt.close()

# ------------------------------------------------------------
# STEP 6: PRECISION, RECALL AND F1 COMPARISON
# ------------------------------------------------------------

print("\n[STEP 5] Generating Performance Comparison...")

performance_df = results_df.melt(
    id_vars="Model",
    value_vars=["Precision", "Recall", "F1_Score"],
    var_name="Metric",
    value_name="Score"
)

plt.figure(figsize=(12, 6))

sns.barplot(
    data=performance_df,
    x="Model",
    y="Score",
    hue="Metric"
)

plt.title("Precision, Recall and F1-Score Comparison")
plt.ylabel("Score")
plt.ylim(0, 1.05)

plt.tight_layout()

plt.savefig(
    f"{FIGURE_DIR}/performance_metrics_comparison.png",
    dpi=300
)

plt.close()

# ------------------------------------------------------------
# STEP 7: ROC CURVE
# ------------------------------------------------------------

print("\n[STEP 6] Generating ROC Curves...")

plt.figure(figsize=(9, 7))

for name in models:

    fpr, tpr, _ = roc_curve(
        y_test,
        probabilities[name]
    )

    auc = roc_auc_score(
        y_test,
        probabilities[name]
    )

    plt.plot(
        fpr,
        tpr,
        label=f"{name} (AUC = {auc:.4f})"
    )

plt.plot(
    [0, 1],
    [0, 1],
    linestyle="--",
    label="Random Classifier"
)

plt.title("ROC Curve Comparison")
plt.xlabel("False Positive Rate")
plt.ylabel("True Positive Rate")

plt.legend()
plt.tight_layout()

plt.savefig(
    f"{FIGURE_DIR}/roc_curve_comparison.png",
    dpi=300
)

plt.close()

# ------------------------------------------------------------
# STEP 8: CONFUSION MATRICES
# ------------------------------------------------------------

print("\n[STEP 7] Generating Confusion Matrices...")

for name, matrix in confusion_matrices.items():

    plt.figure(figsize=(7, 6))

    sns.heatmap(
        matrix,
        annot=True,
        fmt="d",
        cmap="Blues",
        xticklabels=["Legitimate", "Phishing"],
        yticklabels=["Legitimate", "Phishing"]
    )

    plt.title(f"{name} Confusion Matrix")
    plt.xlabel("Predicted Label")
    plt.ylabel("Actual Label")

    plt.tight_layout()

    filename = (
        name.lower().replace(" ", "_")
        + "_confusion_matrix.png"
    )

    plt.savefig(
        f"{FIGURE_DIR}/{filename}",
        dpi=300
    )

    plt.close()

    print(f"Generated: {filename}")

# ------------------------------------------------------------
# STEP 9: XGBOOST FEATURE IMPORTANCE
# ------------------------------------------------------------

print("\n[STEP 8] Generating XGBoost Feature Importance...")

xgb_model = models["XGBoost"]

importance = pd.DataFrame({
    "Feature": X_test.columns,
    "Importance": xgb_model.feature_importances_
})

importance = importance.sort_values(
    by="Importance",
    ascending=False
)

importance.to_csv(
    os.path.join(RESULT_DIR, "feature_importance.csv"),
    index=False
)

plt.figure(figsize=(12, 10))

sns.barplot(
    data=importance.head(20),
    x="Importance",
    y="Feature"
)

plt.title("Top 20 XGBoost Feature Importances")
plt.xlabel("Importance")
plt.ylabel("Feature")

plt.tight_layout()

plt.savefig(
    f"{FIGURE_DIR}/xgboost_feature_importance.png",
    dpi=300
)

plt.close()

# ------------------------------------------------------------
# STEP 10: MODEL PERFORMANCE SUMMARY
# ------------------------------------------------------------

print("\n[STEP 9] Generating Final Evaluation Summary...")

best_row = results_df.loc[
    results_df["F1_Score"].idxmax()
]

summary = {
    "evaluation_records": len(X_test),
    "models_evaluated": list(models.keys()),
    "best_model": best_row["Model"],
    "best_accuracy": float(best_row["Accuracy"]),
    "best_precision": float(best_row["Precision"]),
    "best_recall": float(best_row["Recall"]),
    "best_f1_score": float(best_row["F1_Score"]),
    "best_roc_auc": float(best_row["ROC_AUC"])
}

with open(
    os.path.join(RESULT_DIR, "evaluation_summary.json"),
    "w"
) as file:

    json.dump(summary, file, indent=4)

print("\n" + "=" * 65)
print("FINAL MODEL COMPARISON")
print("=" * 65)

print(
    results_df.sort_values(
        by="F1_Score",
        ascending=False
    ).to_string(index=False)
)

print("\nBest Model:", best_row["Model"])

print("\nGenerated Visualizations:")

for filename in sorted(os.listdir(FIGURE_DIR)):
    if filename.endswith(".png"):
        print(" -", filename)

print("\nMODEL EVALUATION COMPLETED SUCCESSFULLY!")
print("=" * 65)