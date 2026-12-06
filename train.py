r"""
train.py - teaches the computer to tell phishing websites from real ones.

Run once:  .venv\Scripts\python.exe train.py
Output:    models/cybershield_model.joblib   (the trained "brain")
           models/metrics.json               (how well it did on unseen data)

Dataset: PhiUSIIL Phishing URL Dataset (UCI, 2024), 235,795 real URLs.
In that file label 1 = legitimate, 0 = phishing. We flip it so 1 = phishing.
"""

import json
import sys
import time
from pathlib import Path
from urllib.parse import urlsplit

import joblib
import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (accuracy_score, confusion_matrix, f1_score,
                             precision_score, recall_score, roc_auc_score)
from sklearn.model_selection import GroupShuffleSplit

from url_tools import (FEATURE_LABELS, FEATURE_NAMES, add_scheme, clean_host,
                       host_features, registered_domain)

ROOT = Path(__file__).parent
DATA = ROOT / "data" / "raw" / "PhiUSIIL_Phishing_URL_Dataset.csv"
MODEL_DIR = ROOT / "models"


def get_host(url):
    try:
        return clean_host(urlsplit(add_scheme(str(url))).hostname or "")
    except ValueError:
        return ""


def scores(y_true, prob):
    pred = (prob >= 0.5).astype(int)
    tn, fp, fn, tp = confusion_matrix(y_true, pred).ravel()
    return {
        "accuracy": round(accuracy_score(y_true, pred), 4),
        "precision": round(precision_score(y_true, pred), 4),
        "recall": round(recall_score(y_true, pred), 4),
        "f1": round(f1_score(y_true, pred), 4),
        "roc_auc": round(roc_auc_score(y_true, prob), 4),
        "confusion": {"tn": int(tn), "fp": int(fp), "fn": int(fn), "tp": int(tp)},
    }


def main():
    if not DATA.exists():
        sys.exit(f"Dataset not found: {DATA}")
    t0 = time.time()
    print("1/6 Loading dataset ...")
    df = pd.read_csv(DATA, usecols=["URL", "label"], encoding_errors="replace")
    df["phishing"] = 1 - df["label"]
    total_rows = len(df)

    # Honesty check: the raw file has a shortcut. Every real site starts with
    # "https://www." and has no path. A model fed the full URL would just learn
    # that pattern and fail in real life. We measure it, then remove it.
    shortcut_pred = (~df["URL"].astype(str).str.startswith("https://www.")).astype(int)
    shortcut_acc = round(accuracy_score(df["phishing"], shortcut_pred), 4)

    print("2/6 Cleaning: keeping only the website name, removing duplicates ...")
    df["host"] = df["URL"].map(get_host)
    df = df[df["host"].str.len() > 0]
    conflict = df.groupby("host")["phishing"].nunique()
    df = df[~df["host"].isin(conflict[conflict > 1].index)]
    df = df.drop_duplicates("host").reset_index(drop=True)
    df["owner"] = df["host"].map(registered_domain)
    print(f"    {total_rows} rows -> {len(df)} unique website names")

    print("3/6 Splitting 80% train / 20% test (same owner never in both) ...")
    split = GroupShuffleSplit(n_splits=1, test_size=0.2, random_state=42)
    train_idx, test_idx = next(split.split(df, groups=df["owner"]))
    train, test = df.iloc[train_idx], df.iloc[test_idx]
    y_train, y_test = train["phishing"].values, test["phishing"].values

    # How often each ending (.com, .xyz ...) was phishing in TRAINING data only.
    prior = y_train.mean()
    tld = train["owner"].str.split(".").str[-1]
    stats = pd.DataFrame({"tld": tld, "y": y_train}).groupby("tld")["y"].agg(["sum", "count"])
    smooth = 20
    tld_rates = ((stats["sum"] + smooth * prior) / (stats["count"] + smooth)).round(4).to_dict()
    tld_rates["__default__"] = round(float(prior), 4)

    print("4/6 Turning website names into numbers ...")
    X_train = np.array([host_features(h, tld_rates) for h in train["host"]])
    X_test = np.array([host_features(h, tld_rates) for h in test["host"]])

    print("5/6 Training model A (Random Forest) and model B (Logistic Regression) ...")
    rf = RandomForestClassifier(n_estimators=120, min_samples_leaf=3,
                                n_jobs=-1, random_state=42)
    rf.fit(X_train, y_train)
    p_rf = rf.predict_proba(X_test)[:, 1]

    tfidf = TfidfVectorizer(analyzer="char_wb", ngram_range=(2, 5),
                            max_features=150_000, sublinear_tf=True)
    T_train = tfidf.fit_transform(train["host"])
    T_test = tfidf.transform(test["host"])
    lr = LogisticRegression(max_iter=3000, C=4.0)
    lr.fit(T_train, y_train)
    p_lr = lr.predict_proba(T_test)[:, 1]

    p_ens = (p_rf + p_lr) / 2

    print("6/6 Measuring on the 20% the models never saw ...")
    importances = sorted(
        ({"feature": n, "label": FEATURE_LABELS[n], "importance": round(float(v), 4)}
         for n, v in zip(FEATURE_NAMES, rf.feature_importances_)),
        key=lambda d: d["importance"], reverse=True)

    metrics = {
        "dataset": "PhiUSIIL Phishing URL Dataset (UCI, 2024)",
        "rows_in_file": int(total_rows),
        "unique_sites_used": int(len(df)),
        "train_size": int(len(train)),
        "test_size": int(len(test)),
        "phishing_share": round(float(df["phishing"].mean()), 4),
        "shortcut_rule_accuracy": shortcut_acc,
        "models": {
            "Random Forest (19 hand-made clues)": scores(y_test, p_rf),
            "Logistic Regression (letter patterns)": scores(y_test, p_lr),
            "CyberShield ensemble (average of both)": scores(y_test, p_ens),
        },
        "feature_importance": importances,
        "trained_at": time.strftime("%Y-%m-%d %H:%M"),
        "training_seconds": round(time.time() - t0, 1),
    }

    MODEL_DIR.mkdir(exist_ok=True)
    joblib.dump({"rf": rf, "tfidf": tfidf, "lr": lr, "tld_rates": tld_rates,
                 "feature_names": FEATURE_NAMES},
                MODEL_DIR / "cybershield_model.joblib", compress=3)
    (MODEL_DIR / "metrics.json").write_text(json.dumps(metrics, indent=2), encoding="utf-8")

    print()
    print(f"Shortcut trap (just checking 'https://www.'): {shortcut_acc:.2%} accuracy -> removed")
    for name, m in metrics["models"].items():
        print(f"{name:42s} accuracy {m['accuracy']:.2%}  precision {m['precision']:.2%}  "
              f"recall {m['recall']:.2%}  F1 {m['f1']:.2%}  AUC {m['roc_auc']:.3f}")
    print(f"Saved model to {MODEL_DIR}  ({metrics['training_seconds']} s)")


if __name__ == "__main__":
    main()
