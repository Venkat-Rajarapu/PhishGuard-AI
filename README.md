# PhishGuard AI

### Machine Learning-Based Phishing Website Detection Platform

PhishGuard AI is a Flask-based web application that uses machine learning models to analyze website URLs and identify potential phishing websites. It provides URL scanning, prediction results, risk classification, scan history, and downloadable reports through a web-based dashboard.

The project explores the application of machine learning techniques to phishing website detection and provides an interactive interface for understanding prediction results.

---

## Key Features

- **URL Scanning:** Submit website URLs for phishing classification.
- **Machine Learning Predictions:** Uses trained classification models to identify potentially malicious URLs.
- **Multiple Models:** Includes Gradient Boosting, Random Forest, Support Vector Machine (SVM), and XGBoost.
- **URL-Only Detection:** Includes a separate XGBoost model using URL-derived features.
- **Risk Assessment:** Displays phishing probability, legitimate probability, and risk classification.
- **Prediction Explanations:** Provides explanations associated with scan results.
- **Dashboard:** Displays statistics based on recorded scans.
- **Scan History:** Stores and retrieves previous scanning results.
- **Report Generation:** Supports PDF reports and CSV exports.
- **SQLite Database:** Stores scan information locally.
- **Web Interface:** Flask, HTML, CSS, and JavaScript-based application interface.

---

## Technology Stack

| Category | Technologies |
|---|---|
| Programming Language | Python |
| Backend | Flask |
| Frontend | HTML, CSS, JavaScript |
| Machine Learning | Scikit-learn, XGBoost |
| Data Processing | NumPy, Pandas |
| Model Serialization | Joblib |
| Database | SQLite |
| PDF Reports | ReportLab |
| Deployment Server | Gunicorn |

---

## Machine Learning Models

The platform includes the following trained models:

1. Gradient Boosting Classifier
2. Random Forest Classifier
3. Support Vector Machine (SVM)
4. XGBoost Classifier
5. URL-Only XGBoost Classifier

The full-feature models use 30 website-related features, while the URL-only model uses 8 URL-derived features.

### Model Performance

The following metrics were obtained during the project's model evaluation.

| Metric | Full-Feature XGBoost | URL-Only XGBoost |
|---|---:|---:|
| Accuracy | 96.86% | 75.63% |
| Precision | 97.27% | 72.67% |
| Recall | 96.62% | 84.60% |
| F1-Score | 96.94% | 78.19% |
| ROC-AUC | 99.57% | 81.70% |

**Note:** These are results from the project's evaluation datasets. They should not be interpreted as guaranteed real-world detection performance.

### Model Performance Visualization

#### Model Accuracy Comparison

![Model Accuracy Comparison](results/v1/figures/model_accuracy_comparison.png)

#### Performance Metrics Comparison

![Performance Metrics Comparison](results/v1/figures/performance_metrics_comparison.png)

#### ROC Curve Comparison

![ROC Curve Comparison](results/v1/figures/roc_curve_comparison.png)

#### XGBoost Feature Importance

![XGBoost Feature Importance](results/v1/figures/xgboost_feature_importance.png)

---

## Project Structure

```text
phishing-detection-platform/
│
├── app/
│   ├── database/
│   ├── routes/
│   ├── services/
│   ├── templates/
│   └── static/
│
├── core/
│   ├── feature_schema.py
│   ├── model_loader.py
│   └── url_predictor.py
│
├── data/
│   ├── raw/
│   ├── processed/
│   └── external/
│
├── instance/
│
├── ml/
│
├── models/
│
├── results/
│   └── v1/
│       ├── figures/
│       └── url_only/
│
├── requirements.txt
├── requirements-dev.txt
├── .env.example
├── .gitignore
├── .python-version
└── run.py
```

---

## Installation and Setup

### Prerequisites

- Python 3.12
- Git
- pip

### 1. Clone the Repository

```bash
git clone https://github.com/Venkat-Rajarapu/PhishGuard-AI.git
```

```bash
cd PhishGuard-AI
```

### 2. Create a Virtual Environment

```bash
python -m venv .venv
```

### 3. Activate the Virtual Environment

**Windows PowerShell:**

```powershell
.\.venv\Scripts\Activate.ps1
```

**macOS / Linux:**

```bash
source .venv/bin/activate
```

### 4. Install Dependencies

```bash
python -m pip install --upgrade pip
```

```bash
pip install -r requirements.txt
```

### 5. Configure Environment Variables

Copy the example environment file:

**Windows PowerShell:**

```powershell
Copy-Item .env.example .env
```

Set a secure secret key in your environment before production deployment.

For local development, the application has a development-only fallback secret. Do not use that fallback in production.

### 6. Run the Application

```bash
python run.py
```

Open the local application address displayed in your terminal.

---

## Application Routes

| Route | Description |
|---|---|
| `/` | Dashboard |
| `/scanner` | URL scanning interface |
| `/history` | Scan history |
| `/about` | About page |
| `/api/health` | Application health endpoint |
| `/api/dashboard/stats` | Dashboard statistics |
| `/api/history/` | Retrieve scan history |
| `/api/history/<scan_id>` | Retrieve an individual scan |
| `/api/scan` | Submit a URL for scanning |
| `/api/reports/pdf/<scan_id>` | Generate a PDF report |
| `/api/reports/csv` | Export scan records as CSV |

---

## Database

PhishGuard AI uses SQLite to store scanning information.

The database records include:

- Scan ID
- Submitted URL
- Classification
- Prediction
- Phishing probability
- Legitimate probability
- Risk level
- Model name
- Prediction explanation
- Scan timestamp

The database is created locally when the application initializes.

Database files are excluded from the Git repository.

---

## Security Considerations

- Environment secrets are excluded from version control.
- SQLite database files are excluded from the repository.
- Development and production configurations are separated.
- Application responses include security-related HTTP headers.
- Input validation is applied during model prediction.

**Important:** This project is an educational and research-oriented phishing detection platform. It is not a replacement for browser security protections, antivirus software, or dedicated threat intelligence services.

---

## Limitations

- Prediction performance depends on the quality and characteristics of the training data.
- Model evaluation results may differ from real-world performance.
- The URL-only model has lower overall accuracy than the full-feature model.
- External phishing URL evaluation does not establish comprehensive detection performance across all website categories.
- The application should not be treated as a guarantee that a website is safe.

---

## Future Enhancements

- Integrate updated phishing URL datasets.
- Explore additional machine learning and deep learning approaches.
- Improve model generalization using more diverse datasets.
- Introduce additional explainability techniques.
- Enhance monitoring and visualization capabilities.
- Explore integration with external threat intelligence services.

---

## Author

**Venkat Rajarapu**

- GitHub: https://github.com/Venkat-Rajarapu
- LinkedIn: https://linkedin.com/in/rajarapuvenkateswarlu/
- Portfolio: https://venkat-rajarapu.github.io/Portfolio

---

## Disclaimer

PhishGuard AI is developed for educational, research, and demonstration purposes. Predictions are model-generated estimates and should not be considered definitive security assessments. Always exercise caution when visiting unfamiliar websites.