import os
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

# ============================================================
# AI-BASED PHISHING WEBSITE DETECTION
# EXPLORATORY DATA ANALYSIS
# ============================================================

print("=" * 65)
print("AI-BASED PHISHING WEBSITE DETECTION")
print("EXPLORATORY DATA ANALYSIS")
print("=" * 65)

# ------------------------------------------------------------
# STEP 1: CONFIGURATION
# ------------------------------------------------------------

DATA_PATH = "data/processed/phishing_clean.csv"
OUTPUT_DIR = "results/v1/figures"

os.makedirs(OUTPUT_DIR, exist_ok=True)

sns.set_theme(style="whitegrid")

# ------------------------------------------------------------
# STEP 2: LOAD DATASET
# ------------------------------------------------------------

print("\n[STEP 1] Loading Cleaned Dataset...")

df = pd.read_csv(DATA_PATH)

print("Dataset loaded successfully!")

# Separate features and target
X = df.drop("Result", axis=1)
y = df["Result"]

print("\nDataset Information")
print("-" * 50)

print(f"Total Records : {len(df)}")
print(f"Total Features: {X.shape[1]}")
print(f"Total Columns : {df.shape[1]}")

# ------------------------------------------------------------
# STEP 3: CLASS DISTRIBUTION
# ------------------------------------------------------------

print("\n[STEP 2] Analyzing Class Distribution...")

class_counts = y.value_counts().sort_index()

print("\nClass Distribution:")
print(f"Legitimate Websites: {class_counts.get(0, 0)}")
print(f"Phishing Websites  : {class_counts.get(1, 0)}")

plt.figure(figsize=(8, 6))

ax = sns.countplot(
    data=df,
    x="Result",
    hue="Result",
    order=[0, 1],
    hue_order=[0, 1],
    legend=False
)

ax.set_xticks([0, 1])
ax.set_xticklabels(["Legitimate", "Phishing"])

plt.title("Dataset Class Distribution", fontsize=16)
plt.xlabel("Website Category")
plt.ylabel("Number of Records")

for container in ax.containers:
    ax.bar_label(container)

plt.tight_layout()

plt.savefig(
    f"{OUTPUT_DIR}/class_distribution.png",
    dpi=300
)

plt.close()

print("Class distribution chart saved.")

# ------------------------------------------------------------
# STEP 4: CORRELATION HEATMAP
# ------------------------------------------------------------

print("\n[STEP 3] Generating Correlation Heatmap...")

correlation = df.corr(numeric_only=True)

plt.figure(figsize=(22, 18))

sns.heatmap(
    correlation,
    cmap="coolwarm",
    center=0,
    linewidths=0.2
)

plt.title("Feature Correlation Heatmap", fontsize=18)

plt.tight_layout()

plt.savefig(
    f"{OUTPUT_DIR}/correlation_heatmap.png",
    dpi=300
)

plt.close()

print("Correlation heatmap saved.")

# ------------------------------------------------------------
# STEP 5: SELECTED FEATURE DISTRIBUTIONS
# ------------------------------------------------------------

print("\n[STEP 4] Analyzing Important Features...")

selected_features = [
    "having_IP_Address",
    "URL_Length",
    "Shortining_Service",
    "Prefix_Suffix",
    "SSLfinal_State",
    "having_Sub_Domain",
    "HTTPS_token",
    "Google_Index"
]

for feature in selected_features:

    if feature not in df.columns:
        continue

    plt.figure(figsize=(8, 6))

    ax = sns.countplot(
        data=df,
        x=feature,
        hue="Result",
        hue_order=[0, 1]
    )

    ax.legend(
        title="Website Category",
        labels=["Legitimate", "Phishing"]
    )

    plt.title(
        f"{feature} Distribution by Website Category",
        fontsize=14
    )

    plt.xlabel(feature)
    plt.ylabel("Number of Records")

    plt.tight_layout()

    filename = f"{feature}_distribution.png"

    plt.savefig(
        f"{OUTPUT_DIR}/{filename}",
        dpi=300
    )

    plt.close()

    print(f"Generated: {filename}")

# ------------------------------------------------------------
# STEP 6: FEATURE-TARGET CORRELATION
# ------------------------------------------------------------

print("\n[STEP 5] Analyzing Feature-Target Correlation...")

target_corr = (
    correlation["Result"]
    .drop("Result")
    .sort_values()
)

plt.figure(figsize=(12, 10))

target_corr.plot(
    kind="barh",
    title="Feature Correlation with Target Variable"
)

plt.xlabel("Correlation Coefficient")
plt.ylabel("Features")

plt.tight_layout()

plt.savefig(
    f"{OUTPUT_DIR}/target_correlation.png",
    dpi=300
)

plt.close()

print("Feature-target correlation chart saved.")

# ------------------------------------------------------------
# STEP 7: FEATURE VARIANCE
# ------------------------------------------------------------

print("\n[STEP 6] Analyzing Feature Variance...")

feature_variance = X.var().sort_values()

plt.figure(figsize=(12, 10))

feature_variance.plot(
    kind="barh",
    title="Feature Variance Analysis"
)

plt.xlabel("Variance")
plt.ylabel("Features")

plt.tight_layout()

plt.savefig(
    f"{OUTPUT_DIR}/feature_variance.png",
    dpi=300
)

plt.close()

print("Feature variance chart saved.")

# ------------------------------------------------------------
# STEP 8: SUMMARY
# ------------------------------------------------------------

print("\n" + "=" * 65)
print("EDA SUMMARY")
print("=" * 65)

print(f"Total Records Analyzed : {len(df)}")
print(f"Total Features Analyzed: {X.shape[1]}")
print(f"Legitimate Websites    : {class_counts.get(0, 0)}")
print(f"Phishing Websites      : {class_counts.get(1, 0)}")

print("\nGenerated Visualizations:")
for file in sorted(os.listdir(OUTPUT_DIR)):
    if file.endswith(".png"):
        print(f" - {file}")

print("\nAll EDA visualizations saved successfully!")
print(f"Output Directory: {OUTPUT_DIR}")

print("\n" + "=" * 65)
print("EXPLORATORY DATA ANALYSIS COMPLETED")
print("=" * 65)
