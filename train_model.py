
# ==============================
# 1. IMPORT LIBRARIES
# ==============================

import pandas as pd
import joblib

from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, classification_report, roc_auc_score


# ==============================
# 2. LOAD DATA
# ==============================

df = pd.read_csv("cleaned_data.csv")

# Clean column names (IMPORTANT FIX)
df.columns = df.columns.str.strip()

print("Initial Shape:", df.shape)
print("Columns:", df.columns)


# ==============================
# 3. ENCODE CATEGORICAL DATA
# ==============================

df["Payment Status"] = df["Payment Status"].map({
    "Paid": 1,
    "Pending": 0,
    "Overdue": -1
}).fillna(0)

df["Order Status"] = df["Order Status"].map({
    "Delivered": 0,
    "Shipped": 1,
    "In Transit": 1,
    "Delayed": 1
}).fillna(1)


# ==============================
# 4. CREATE RISK COLUMN
# ==============================

df["Risk"] = 0

df.loc[
    (df["Quantity Mismatch"] > 10) |
    (df["Time to Delivery"] > 7) |
    (df["Payment Status"] == -1),
    "Risk"
] = 1


# ==============================
# 5. SELECT FEATURES
# ==============================

X = df[[
    "Quantity Mismatch",
    "Time to Delivery",
    "Order Amount",
    "Quantity Shipped",
    "Payment Status",
    "Order Status"
]]

y = df["Risk"]


# ==============================
# 6. HANDLE MISSING VALUES (SAFE FIX)
# ==============================

print("\nMissing values before fix:\n", X.isnull().sum())

# Fill missing values instead of dropping
X = X.fillna(0)

print("\nMissing values after fix:\n", pd.DataFrame(X).isnull().sum())


# ==============================
# 7. TRAIN-TEST SPLIT
# ==============================

X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42
)


# ==============================
# 8. FEATURE SCALING
# ==============================

scaler = StandardScaler()
X_train_scaled = scaler.fit_transform(X_train)
X_test_scaled = scaler.transform(X_test)


# ==============================
# 9. TRAIN MODEL
# ==============================

model = LogisticRegression(max_iter=1000, solver='lbfgs')
model.fit(X_train_scaled, y_train)


# ==============================
# 10. MODEL EVALUATION
# ==============================

y_pred = model.predict(X_test_scaled)

print("\n=== MODEL PERFORMANCE ===")
print("Accuracy:", accuracy_score(y_test, y_pred))
print("\nClassification Report:\n", classification_report(y_test, y_pred))

probs = model.predict_proba(X_test_scaled)[:, 1]
print("ROC AUC:", roc_auc_score(y_test, probs))


# ==============================
# 11. SAVE MODEL & SCALER
# ==============================

joblib.dump(model, "model.pkl")
joblib.dump(scaler, "scaler.pkl")

print("\n✅ Model and Scaler saved successfully!")
