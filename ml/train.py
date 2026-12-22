import os
import json
import time
import joblib
import numpy as np
import pandas as pd

from datetime import datetime

from sklearn.ensemble import RandomForestClassifier, GradientBoostingClassifier
from sklearn.svm import SVC
from xgboost import XGBClassifier

from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    roc_auc_score,
    confusion_matrix,
    classification_report
)

# ============================================================
# AI-BASED PHISHING WEBSITE DETECTION
# MACHINE LEARNING MODEL TRAINING
# ============================================================

print("=" * 65)
print("AI-BASED PHISHING WEBSITE DETECTION")
print("MACHINE LEARNING MODEL TRAINING")
print("=" * 65)

# ------------------------------------------------------------
# STEP 1: CONFIGURATION
# ------------------------------------------------------------

TRAIN_PATH = "data/processed/train.csv"
TEST_PATH = "data/processed/test.csv"

MODEL_DIR = "models"
RESULT_DIR = "results/v1"

os.makedirs(MODEL_DIR, exist_ok=True)
os.makedirs(RESULT_DIR, exist_ok=True)

# ------------------------------------------------------------
# STEP 2: LOAD DATASET
# ------------------------------------------------------------

print("\n[STEP 1] Loading Training and Testing Datasets...")

train_df = pd.read_csv(TRAIN_PATH)
test_df = pd.read_csv(TEST_PATH)

X_train = train_df.drop("Result", axis=1)
y_train = train_df["Result"]

X_test = test_df.drop("Result", axis=1)
y_test = test_df["Result"]

print("\nDataset Information")
print("-" * 50)

print(f"Training Records: {len(X_train)}")
print(f"Testing Records : {len(X_test)}")
print(f"Input Features  : {X_train.shape[1]}")

print("\nTraining Class Distribution:")
print(y_train.value_counts().sort_index())

# ------------------------------------------------------------
# STEP 3: DEFINE MODELS
# ------------------------------------------------------------

print("\n[STEP 2] Initializing Machine Learning Models...")

models = {
    "Random Forest": RandomForestClassifier(
        n_estimators=200,
        max_depth=None,
        min_samples_split=2,
        min_samples_leaf=1,
        random_state=42,
        n_jobs=-1
    ),

    "XGBoost": XGBClassifier(
        n_estimators=200,
        max_depth=6,
        learning_rate=0.1,
        subsample=0.9,
        colsample_bytree=0.9,
        objective="binary:logistic",
        eval_metric="logloss",
        random_state=42,
        n_jobs=-1,
        verbosity=0
    ),

    "SVM": SVC(
        kernel="rbf",
        C=1.0,
        probability=True,
        random_state=42
    ),

    "Gradient Boosting": GradientBoostingClassifier(
        n_estimators=150,
        learning_rate=0.1,
        max_depth=3,
        random_state=42
    )
}

# ------------------------------------------------------------
# STEP 4: TRAIN AND EVALUATE MODELS
# ------------------------------------------------------------

print("\n[STEP 3] Training and Evaluating Models...")

results = []
saved_models = {}

for model_name, model in models.items():

    print("\n" + "=" * 65)
    print(f"TRAINING: {model_name}")
    print("=" * 65)

    # Training
    start_time = time.time()

    model.fit(X_train, y_train)

    training_time = time.time() - start_time

    print(f"Training completed in {training_time:.4f} seconds.")

    # Prediction
    prediction_start = time.time()

    y_pred = model.predict(X_test)
    y_probability = model.predict_proba(X_test)[:, 1]

    prediction_time = time.time() - prediction_start

    # Metrics
    accuracy = accuracy_score(y_test, y_pred)

    precision = precision_score(
        y_test, y_pred, zero_division=0
    )

    recall = recall_score(
        y_test, y_pred, zero_division=0
    )

    f1 = f1_score(
        y_test, y_pred, zero_division=0
    )

    roc_auc = roc_auc_score(
        y_test, y_probability
    )

    cm = confusion_matrix(y_test, y_pred)

    report = classification_report(
        y_test,
        y_pred,
        target_names=["Legitimate", "Phishing"],
        output_dict=True,
        zero_division=0
    )

    # Display metrics
    print("\nMODEL PERFORMANCE")
    print("-" * 50)

    print(f"Accuracy        : {accuracy:.4f}")
    print(f"Precision       : {precision:.4f}")
    print(f"Phishing Recall : {recall:.4f}")
    print(f"F1-Score        : {f1:.4f}")
    print(f"ROC-AUC         : {roc_auc:.4f}")
    print(f"Training Time   : {training_time:.4f} seconds")
    print(f"Prediction Time : {prediction_time:.4f} seconds")

    print("\nConfusion Matrix:")
    print(cm)

    print("\nClassification Report:")
    print(
        classification_report(
            y_test,
            y_pred,
            target_names=["Legitimate", "Phishing"],
            zero_division=0
        )
    )

    # Save trained model
    model_filename = (
        model_name.lower().replace(" ", "_") + ".joblib"
    )

    model_path = os.path.join(MODEL_DIR, model_filename)

    joblib.dump(model, model_path)

    print(f"Model saved: {model_path}")

    saved_models[model_name] = model_path

    # Save individual classification report
    report_filename = (
        model_name.lower().replace(" ", "_")
        + "_classification_report.json"
    )

    with open(
        os.path.join(RESULT_DIR, report_filename),
        "w"
    ) as file:

        json.dump(report, file, indent=4)

    # Store metrics
    results.append({
        "Model": model_name,
        "Accuracy": accuracy,
        "Precision": precision,
        "Recall": recall,
        "F1_Score": f1,
        "ROC_AUC": roc_auc,
        "Training_Time": training_time,
        "Prediction_Time": prediction_time
    })

# ------------------------------------------------------------
# STEP 5: MODEL COMPARISON
# ------------------------------------------------------------

print("\n" + "=" * 65)
print("MODEL COMPARISON")
print("=" * 65)

results_df = pd.DataFrame(results)

results_df = results_df.sort_values(
    by="F1_Score",
    ascending=False
)

print("\n")
print(results_df.to_string(index=False))

# Save comparison CSV
comparison_path = os.path.join(
    RESULT_DIR,
    "model_comparison.csv"
)

results_df.to_csv(
    comparison_path,
    index=False
)

# ------------------------------------------------------------
# STEP 6: SELECT BEST MODEL
# ------------------------------------------------------------

best_model_name = results_df.iloc[0]["Model"]
best_model_path = saved_models[best_model_name]

print("\nBEST MODEL")
print("-" * 50)

print(f"Selected Model: {best_model_name}")
print(f"Model Path    : {best_model_path}")

# Save best model information
best_model_info = {
    "best_model": best_model_name,
    "model_path": best_model_path,
    "selection_metric": "F1_Score",
    "selection_date": datetime.now().isoformat()
}

with open(
    os.path.join(RESULT_DIR, "best_model.json"),
    "w"
) as file:

    json.dump(best_model_info, file, indent=4)

# ------------------------------------------------------------
# STEP 7: SAVE TRAINING SUMMARY
# ------------------------------------------------------------

summary = {
    "project": "AI-Based Phishing Website Detection",
    "training_records": len(X_train),
    "testing_records": len(X_test),
    "features": X_train.shape[1],
    "models_trained": list(models.keys()),
    "best_model": best_model_name,
    "selection_metric": "F1_Score",
    "completed_at": datetime.now().isoformat()
}

with open(
    os.path.join(RESULT_DIR, "training_summary.json"),
    "w"
) as file:

    json.dump(summary, file, indent=4)

# ------------------------------------------------------------
# STEP 8: COMPLETION
# ------------------------------------------------------------

print("\n" + "=" * 65)
print("MACHINE LEARNING TRAINING COMPLETED SUCCESSFULLY!")
print("=" * 65)

print("\nGenerated Files:")
print("- models/random_forest.joblib")
print("- models/xgboost.joblib")
print("- models/svm.joblib")
print("- models/gradient_boosting.joblib")
print("- results/v1/model_comparison.csv")
print("- results/v1/best_model.json")
print("- results/v1/training_summary.json")

print("\nNext Phase: Model Evaluation and Visualization")
print("=" * 65)