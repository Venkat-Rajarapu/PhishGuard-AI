import json
from pathlib import Path

import pandas as pd
from scipy.io import arff
from sklearn.model_selection import train_test_split


# ==========================================================
# PROJECT CONFIGURATION
# ==========================================================

PROJECT_ROOT = Path(__file__).resolve().parent.parent

RAW_DATA_PATH = PROJECT_ROOT / "data" / "raw" / "Training Dataset.arff"

PROCESSED_DIR = PROJECT_ROOT / "data" / "processed"

REPORT_DIR = PROJECT_ROOT / "results" / "v1"

TARGET_COLUMN = "Result"

TEST_SIZE = 0.20

RANDOM_STATE = 42


# ==========================================================
# CREATE REQUIRED DIRECTORIES
# ==========================================================

PROCESSED_DIR.mkdir(parents=True, exist_ok=True)

REPORT_DIR.mkdir(parents=True, exist_ok=True)


# ==========================================================
# STEP 1: LOAD ARFF DATASET
# ==========================================================

def load_dataset():

    print("\n[STEP 1] Loading ARFF Dataset...")

    if not RAW_DATA_PATH.exists():

        raise FileNotFoundError(
            f"Dataset not found: {RAW_DATA_PATH}"
        )

    data, metadata = arff.loadarff(str(RAW_DATA_PATH))

    df = pd.DataFrame(data)

    # Convert all columns into numeric integers
    for column in df.columns:

        df[column] = pd.to_numeric(
            df[column],
            errors="raise"
        ).astype("int64")

    print("Dataset loaded successfully!")

    return df


# ==========================================================
# STEP 2: DATASET INFORMATION
# ==========================================================

def analyze_dataset(df):

    print("\n[STEP 2] Dataset Information")

    print("-" * 60)

    print("Total Records:", df.shape[0])

    print("Total Columns:", df.shape[1])

    print("Input Features:", df.shape[1] - 1)

    print("\nColumn Names:")

    print(df.columns.tolist())

    print("\nData Types:")

    print(df.dtypes)

    print("\nFirst Five Records:")

    print(df.head())

    print("\nDataset Statistics:")

    print(df.describe())

    print("\nOriginal Target Distribution:")

    print(df[TARGET_COLUMN].value_counts())


# ==========================================================
# STEP 3: MISSING VALUE ANALYSIS
# ==========================================================

def analyze_missing_values(df):

    print("\n[STEP 3] Missing Value Analysis")

    missing_values = df.isnull().sum()

    print(missing_values)

    total_missing = int(missing_values.sum())

    print("\nTotal Missing Values:", total_missing)

    if total_missing > 0:

        raise ValueError(
            "Missing values detected. "
            "Please inspect the dataset."
        )

    print("No missing values detected!")

    return total_missing


# ==========================================================
# STEP 4: DUPLICATE ANALYSIS
# ==========================================================

def analyze_duplicates(df):

    print("\n[STEP 4] Duplicate Analysis")

    duplicate_count = int(df.duplicated().sum())

    print("Original Duplicate Records:", duplicate_count)

    original_count = len(df)

    # Remove exact duplicate records
    df = df.drop_duplicates().reset_index(drop=True)

    removed_count = original_count - len(df)

    print("Removed Duplicate Records:", removed_count)

    print("Records After Duplicate Removal:", len(df))

    print("Remaining Duplicates:", df.duplicated().sum())

    return df, duplicate_count


# ==========================================================
# STEP 5: CONFLICTING LABEL ANALYSIS
# ==========================================================

def remove_conflicting_records(df):

    print("\n[STEP 5] Conflicting Label Analysis")

    feature_columns = [
        column
        for column in df.columns
        if column != TARGET_COLUMN
    ]

    # Group identical feature combinations
    grouped = (
        df.groupby(feature_columns, sort=False)[TARGET_COLUMN]
        .agg(["count", "nunique"])
    )

    # Identify feature combinations having different labels
    conflicting_groups = grouped[
        grouped["nunique"] > 1
    ]

    conflicting_combinations = len(conflicting_groups)

    conflicting_records = int(
        conflicting_groups["count"].sum()
    )

    print(
        "Conflicting Feature Combinations:",
        conflicting_combinations
    )

    print(
        "Records Involved in Conflicts:",
        conflicting_records
    )

    if conflicting_records == 0:

        print("No conflicting records detected!")

        return df, 0, 0

    # Identify every row belonging to a conflicting group
    conflicting_index = (
        df.groupby(feature_columns, sort=False)[TARGET_COLUMN]
        .transform("nunique") > 1
    )

    # Remove all records belonging to conflicting groups
    clean_df = df.loc[
        ~conflicting_index
    ].copy().reset_index(drop=True)

    removed_records = len(df) - len(clean_df)

    print(
        "Ambiguous Records Removed:",
        removed_records
    )

    print(
        "Records After Conflict Removal:",
        len(clean_df)
    )

    print("\nClass Distribution After Conflict Removal:")

    print(clean_df[TARGET_COLUMN].value_counts())

    return (
        clean_df,
        conflicting_combinations,
        removed_records
    )


# ==========================================================
# STEP 6: TARGET LABEL PROCESSING
# ==========================================================

def process_target(df):

    print("\n[STEP 6] Target Label Processing")

    if TARGET_COLUMN not in df.columns:

        raise ValueError(
            f"Target column '{TARGET_COLUMN}' not found."
        )

    # Original UCI dataset:
    # -1 = Phishing
    #  1 = Legitimate

    original_labels = set(
        df[TARGET_COLUMN].unique()
    )

    if original_labels != {-1, 1}:

        raise ValueError(
            f"Unexpected target labels: {original_labels}"
        )

    # Correct target mapping:
    # 0 = Legitimate
    # 1 = Phishing

    df[TARGET_COLUMN] = (
        df[TARGET_COLUMN]
        .map({
            -1: 1,
            1: 0
        })
        .astype("int64")
    )

    print("\nTarget Label Mapping:")

    print("0 = Legitimate Website")

    print("1 = Phishing Website")

    print("\nUpdated Target Distribution:")

    print(df[TARGET_COLUMN].value_counts())

    return df


# ==========================================================
# STEP 7: FEATURE AND TARGET SEPARATION
# ==========================================================

def separate_features(df):

    print("\n[STEP 7] Separating Features and Target")

    X = df.drop(
        columns=[TARGET_COLUMN]
    )

    y = df[TARGET_COLUMN]

    print("Feature Shape:", X.shape)

    print("Target Shape:", y.shape)

    print("Feature Count:", X.shape[1])

    return X, y


# ==========================================================
# STEP 8: TRAIN-TEST SPLIT
# ==========================================================

def split_dataset(X, y):

    print("\n[STEP 8] Train-Test Splitting")

    X_train, X_test, y_train, y_test = train_test_split(
        X,
        y,
        test_size=TEST_SIZE,
        random_state=RANDOM_STATE,
        stratify=y
    )

    train_df = X_train.copy()

    train_df[TARGET_COLUMN] = y_train

    test_df = X_test.copy()

    test_df[TARGET_COLUMN] = y_test

    print("Training Records:", len(train_df))

    print("Testing Records:", len(test_df))

    print("\nTraining Class Distribution:")

    print(train_df[TARGET_COLUMN].value_counts())

    print("\nTesting Class Distribution:")

    print(test_df[TARGET_COLUMN].value_counts())

    return train_df, test_df


# ==========================================================
# STEP 9: SAVE PROCESSED DATASETS
# ==========================================================

def save_datasets(df, train_df, test_df):

    print("\n[STEP 9] Saving Processed Datasets")

    full_path = (
        PROCESSED_DIR / "phishing_clean.csv"
    )

    train_path = (
        PROCESSED_DIR / "train.csv"
    )

    test_path = (
        PROCESSED_DIR / "test.csv"
    )

    df.to_csv(
        full_path,
        index=False
    )

    train_df.to_csv(
        train_path,
        index=False
    )

    test_df.to_csv(
        test_path,
        index=False
    )

    print("Saved:", full_path)

    print("Saved:", train_path)

    print("Saved:", test_path)


# ==========================================================
# STEP 10: GENERATE DATASET REPORT
# ==========================================================

def generate_report(
    original_df,
    df,
    duplicate_count,
    missing_values,
    conflicting_combinations,
    conflicting_records,
    train_df,
    test_df
):

    print("\n[STEP 10] Generating Dataset Report")

    class_distribution = {
        str(key): int(value)
        for key, value in
        df[TARGET_COLUMN].value_counts().items()
    }

    report = {

        "dataset_name": "UCI Phishing Websites Dataset",

        "original_records": int(len(original_df)),

        "processed_records": int(len(df)),

        "total_features": int(df.shape[1] - 1),

        "total_columns": int(df.shape[1]),

        "missing_values": int(missing_values),

        "duplicate_records_removed": int(duplicate_count),

        "remaining_duplicates": int(
            df.duplicated().sum()
        ),

        "conflicting_feature_combinations": int(
            conflicting_combinations
        ),

        "ambiguous_records_removed": int(
            conflicting_records
        ),

        "target_column": TARGET_COLUMN,

        "target_mapping": {
            "0": "Legitimate",
            "1": "Phishing"
        },

        "class_distribution": class_distribution,

        "training_records": int(len(train_df)),

        "testing_records": int(len(test_df)),

        "train_test_ratio": {
            "training": 80,
            "testing": 20
        },

        "random_state": RANDOM_STATE

    }

    report_path = (
        REPORT_DIR / "dataset_report.json"
    )

    with open(
        report_path,
        "w",
        encoding="utf-8"
    ) as file:

        json.dump(
            report,
            file,
            indent=4
        )

    print("Report saved:", report_path)


# ==========================================================
# MAIN EXECUTION
# ==========================================================

def main():

    print("=" * 60)

    print("AI-BASED PHISHING WEBSITE DETECTION")

    print("DATA PREPROCESSING PIPELINE")

    print("=" * 60)

    # Step 1: Load dataset
    original_df = load_dataset()

    # Validate original dataset dimensions
    if original_df.shape != (11055, 31):

        raise ValueError(
            f"Unexpected dataset dimensions: {original_df.shape}"
        )

    # Step 2: Dataset analysis
    analyze_dataset(original_df)

    # Step 3: Missing value analysis
    missing_values = analyze_missing_values(
        original_df
    )

    # Step 4: Duplicate removal
    df, duplicate_count = analyze_duplicates(
        original_df
    )

    # Step 5: Conflicting label removal
    (
        df,
        conflicting_combinations,
        conflicting_records
    ) = remove_conflicting_records(df)

    # Step 6: Correct target mapping
    df = process_target(df)

    # Step 7: Feature and target separation
    X, y = separate_features(df)

    # Step 8: Train-test split
    train_df, test_df = split_dataset(X, y)

    # Step 9: Save processed datasets
    save_datasets(
        df,
        train_df,
        test_df
    )

    # Step 10: Generate dataset report
    generate_report(
        original_df,
        df,
        duplicate_count,
        missing_values,
        conflicting_combinations,
        conflicting_records,
        train_df,
        test_df
    )

    print("\n" + "=" * 60)

    print("DATA PREPROCESSING COMPLETED SUCCESSFULLY!")

    print("=" * 60)

    print("\nFinal Dataset Summary:")

    print("Original Records:", len(original_df))

    print("Duplicate Records Removed:", duplicate_count)

    print("Conflicting Combinations:", conflicting_combinations)

    print("Ambiguous Records Removed:", conflicting_records)

    print("Final Clean Records:", len(df))

    print("Training Records:", len(train_df))

    print("Testing Records:", len(test_df))

    print("\nAll preprocessing outputs generated successfully!")


# ==========================================================
# ENTRY POINT
# ==========================================================

if __name__ == "__main__":

    main()