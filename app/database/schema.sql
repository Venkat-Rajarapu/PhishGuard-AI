CREATE TABLE IF NOT EXISTS scans (

    id INTEGER PRIMARY KEY AUTOINCREMENT,

    url TEXT NOT NULL,

    classification TEXT NOT NULL,

    prediction INTEGER NOT NULL,

    phishing_probability REAL NOT NULL,

    legitimate_probability REAL NOT NULL,

    risk_level TEXT NOT NULL,

    model_name TEXT NOT NULL,

    explanation TEXT,

    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP

);


CREATE INDEX IF NOT EXISTS idx_scans_created_at
ON scans(created_at);


CREATE INDEX IF NOT EXISTS idx_scans_classification
ON scans(classification);