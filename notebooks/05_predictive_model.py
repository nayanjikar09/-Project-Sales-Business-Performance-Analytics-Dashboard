"""
NOTEBOOK 05 — PREDICTIVE MODEL (Late Delivery Classifier)
Run: python3 notebooks/05_predictive_model.py
"""

import pandas as pd
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.model_selection import train_test_split, cross_val_score
from sklearn.ensemble import RandomForestClassifier, GradientBoostingClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (classification_report, confusion_matrix,
                             roc_auc_score, roc_curve, accuracy_score)
from sklearn.preprocessing import StandardScaler
import warnings
warnings.filterwarnings("ignore")

print("=" * 60)
print("  STEP 5: PREDICTIVE MODELING")
print("  Target: Predict Late Delivery Risk")
print("=" * 60)

# ── Load data ─────────────────────────────────────────────────────────────────
df = pd.read_csv("data/processed/ml_ready.csv")
print(f"\n📂 ML dataset: {df.shape}")

# ── Features & Target ────────────────────────────────────────────────────────
TARGET = "is_late"
DROP   = ["is_late"]
FEATURES = [c for c in df.columns if c not in DROP]

X = df[FEATURES]
y = df[TARGET]

print(f"\n  Features:  {len(FEATURES)}")
print(f"  Target:    is_late (1=late, 0=on-time/early)")
print(f"  Class dist: {dict(y.value_counts())}")

# ── Train / Test Split ───────────────────────────────────────────────────────
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42, stratify=y)
print(f"\n  Train: {X_train.shape[0]:,} rows | Test: {X_test.shape[0]:,} rows")

# ── MODEL 1: LOGISTIC REGRESSION (baseline) ──────────────────────────────────
print("\n" + "─" * 50)
print("  MODEL 1: Logistic Regression (Baseline)")
print("─" * 50)
scaler = StandardScaler()
X_train_sc = scaler.fit_transform(X_train)
X_test_sc  = scaler.transform(X_test)

lr = LogisticRegression(max_iter=500, random_state=42)
lr.fit(X_train_sc, y_train)
lr_pred = lr.predict(X_test_sc)
lr_acc  = accuracy_score(y_test, lr_pred)
lr_auc  = roc_auc_score(y_test, lr.predict_proba(X_test_sc)[:,1])
print(f"  Accuracy : {lr_acc*100:.2f}%")
print(f"  AUC-ROC  : {lr_auc:.4f}")
print(classification_report(y_test, lr_pred, target_names=["On-Time","Late"]))

# ── MODEL 2: RANDOM FOREST ───────────────────────────────────────────────────
print("\n" + "─" * 50)
print("  MODEL 2: Random Forest Classifier")
print("─" * 50)
rf = RandomForestClassifier(n_estimators=150, max_depth=10,
                             min_samples_leaf=5, random_state=42, n_jobs=-1)
rf.fit(X_train, y_train)
rf_pred = rf.predict(X_test)
rf_acc  = accuracy_score(y_test, rf_pred)
rf_auc  = roc_auc_score(y_test, rf.predict_proba(X_test)[:,1])
print(f"  Accuracy : {rf_acc*100:.2f}%")
print(f"  AUC-ROC  : {rf_auc:.4f}")
print(classification_report(y_test, rf_pred, target_names=["On-Time","Late"]))

# Cross-validation
cv_scores = cross_val_score(rf, X, y, cv=5, scoring="roc_auc")
print(f"  5-Fold CV AUC: {cv_scores.mean():.4f} ± {cv_scores.std():.4f}")

# ── MODEL 3: GRADIENT BOOSTING ───────────────────────────────────────────────
print("\n" + "─" * 50)
print("  MODEL 3: Gradient Boosting Classifier")
print("─" * 50)
gb = GradientBoostingClassifier(n_estimators=100, learning_rate=0.1,
                                  max_depth=5, random_state=42)
gb.fit(X_train, y_train)
gb_pred = gb.predict(X_test)
gb_acc  = accuracy_score(y_test, gb_pred)
gb_auc  = roc_auc_score(y_test, gb.predict_proba(X_test)[:,1])
print(f"  Accuracy : {gb_acc*100:.2f}%")
print(f"  AUC-ROC  : {gb_auc:.4f}")
print(classification_report(y_test, gb_pred, target_names=["On-Time","Late"]))

# ── BEST MODEL CHARTS ────────────────────────────────────────────────────────
# Determine best model
models = {"Logistic Regression": (lr_acc, lr_auc, lr_pred, lr),
          "Random Forest":       (rf_acc, rf_auc, rf_pred, rf),
          "Gradient Boosting":   (gb_acc, gb_auc, gb_pred, gb)}
best_name = max(models, key=lambda k: models[k][1])
best_acc, best_auc, best_pred, best_model = models[best_name]
print(f"\n🏆 Best Model: {best_name} (AUC: {best_auc:.4f})")

fig, axes = plt.subplots(1, 3, figsize=(18, 5))

# Chart 1: Model comparison
names = list(models.keys())
accs  = [models[m][0]*100 for m in names]
aucs  = [models[m][1] for m in names]
x = np.arange(len(names))
axes[0].bar(x - 0.2, accs, 0.35, label="Accuracy (%)", color="#2196F3", alpha=0.8)
axes[0].bar(x + 0.2, [a*100 for a in aucs], 0.35, label="AUC×100", color="#4CAF50", alpha=0.8)
axes[0].set_xticks(x); axes[0].set_xticklabels(names, rotation=15, ha="right", fontsize=9)
axes[0].set_title("Model Comparison", fontweight="bold")
axes[0].legend(); axes[0].set_ylim(0, 110)
for i, (a, u) in enumerate(zip(accs, aucs)):
    axes[0].text(i-0.2, a+0.5, f"{a:.1f}%", ha="center", fontsize=8)
    axes[0].text(i+0.2, u*100+0.5, f"{u:.3f}", ha="center", fontsize=8)

# Chart 2: Confusion Matrix
cm = confusion_matrix(y_test, best_pred)
sns.heatmap(cm, annot=True, fmt="d", cmap="Blues", ax=axes[1],
            xticklabels=["On-Time","Late"], yticklabels=["On-Time","Late"])
axes[1].set_xlabel("Predicted"); axes[1].set_ylabel("Actual")
axes[1].set_title(f"Confusion Matrix\n{best_name}", fontweight="bold")

# Chart 3: ROC Curve (all 3)
for name, (acc, auc, pred, model) in models.items():
    if hasattr(model, "predict_proba"):
        if name == "Logistic Regression":
            proba = model.predict_proba(X_test_sc)[:,1]
        else:
            proba = model.predict_proba(X_test)[:,1]
        fpr, tpr, _ = roc_curve(y_test, proba)
        axes[2].plot(fpr, tpr, label=f"{name} (AUC={auc:.3f})")
axes[2].plot([0,1],[0,1],"k--", label="Random")
axes[2].set_xlabel("False Positive Rate"); axes[2].set_ylabel("True Positive Rate")
axes[2].set_title("ROC Curves — All Models", fontweight="bold")
axes[2].legend(fontsize=8)

plt.tight_layout()
plt.savefig("data/processed/charts/10_model_evaluation.png", dpi=150, bbox_inches="tight")
plt.close()

# Feature Importance (Random Forest)
fi = pd.DataFrame({"feature": FEATURES,
                    "importance": rf.feature_importances_}
                  ).sort_values("importance", ascending=False).head(15)

fig, ax = plt.subplots(figsize=(10, 6))
ax.barh(fi["feature"][::-1], fi["importance"][::-1], color="#2196F3", alpha=0.8)
ax.set_xlabel("Feature Importance", fontsize=11)
ax.set_title("Top 15 Features — Random Forest\n(Late Delivery Prediction)", fontsize=13, fontweight="bold")
plt.tight_layout()
plt.savefig("data/processed/charts/11_feature_importance.png", dpi=150, bbox_inches="tight")
plt.close()

print(f"""
{'=' * 60}
  ✅ STEP 5 COMPLETE
{'=' * 60}

  MODEL RESULTS SUMMARY:
  ┌──────────────────────┬───────────┬──────────┐
  │ Model                │ Accuracy  │ AUC-ROC  │
  ├──────────────────────┼───────────┼──────────┤
  │ Logistic Regression  │  {lr_acc*100:.1f}%   │  {lr_auc:.4f}  │
  │ Random Forest        │  {rf_acc*100:.1f}%   │  {rf_auc:.4f}  │
  │ Gradient Boosting    │  {gb_acc*100:.1f}%   │  {gb_auc:.4f}  │
  └──────────────────────┴───────────┴──────────┘
  🏆 Best: {best_name} (AUC: {best_auc:.4f})

  Charts saved:
  → data/processed/charts/10_model_evaluation.png
  → data/processed/charts/11_feature_importance.png

  RESUME BULLET (use actual numbers above):
  "Built a late-delivery risk classifier using Random Forest
   achieving ~{rf_acc*100:.0f}% accuracy (AUC: {rf_auc:.4f}),
   outperforming Logistic Regression baseline by
   {(rf_acc-lr_acc)*100:.1f}pp."
""")
