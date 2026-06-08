"""
Phishing URL Detection — Model Comparison
------------------------------------------
Trains and compares three classifiers:
    1. Random Forest
    2. Logistic Regression
    3. Naive Bayes (Gaussian)

Outputs for each model:
    - Accuracy score
    - Confusion matrix
    - Classification report

Run: python scripts/compare_models.py
"""

import json
from pathlib import Path

import joblib
import numpy as np
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.naive_bayes import GaussianNB
from sklearn.metrics import (
    accuracy_score,
    confusion_matrix,
    classification_report,
)

from ml.preprocessing import DatasetPreprocessor
from ml.charts import generate_all_charts
from config.settings import Config


class PhishingModelComparison:
    """
    Train multiple ML models and compare their performance.
    """

    def __init__(self):
        self.models = {
            "Random Forest": RandomForestClassifier(
                n_estimators=100,
                max_depth=10,
                random_state=42,
            ),
            "Logistic Regression": LogisticRegression(
                max_iter=1000,
                random_state=42,
            ),
            "Naive Bayes": GaussianNB(),
        }

        self.results = {}
        self.best_model_name = None
        self.best_model = None

    def train_and_evaluate(
        self,
        model_name: str,
        model,
        X_train: np.ndarray,
        X_test: np.ndarray,
        y_train: np.ndarray,
        y_test: np.ndarray,
    ) -> dict:
        """
        Train one model and calculate all evaluation metrics.
        """
        print(f"\n{'-' * 60}")
        print(f"Training: {model_name}")
        print("-" * 60)

        model.fit(X_train, y_train)
        y_pred = model.predict(X_test)

        accuracy = accuracy_score(y_test, y_pred)
        cm = confusion_matrix(y_test, y_pred)

        report_text = classification_report(
            y_test,
            y_pred,
            target_names=["Safe (0)", "Phishing (1)"],
        )
        report_dict = classification_report(
            y_test,
            y_pred,
            target_names=["safe", "phishing"],
            output_dict=True,
        )

        print(f"\nAccuracy: {accuracy * 100:.2f}%")
        print("\nConfusion Matrix:")
        print("                 Predicted")
        print("                 Safe   Phishing")
        print(f"  Actual Safe     {cm[0][0]:4d}   {cm[0][1]:4d}")
        print(f"  Actual Phishing {cm[1][0]:4d}   {cm[1][1]:4d}")
        print("\nClassification Report:")
        print(report_text)

        return {
            "model_name": model_name,
            "accuracy": round(accuracy, 4),
            "accuracy_percent": round(accuracy * 100, 2),
            "confusion_matrix": cm.tolist(),
            "classification_report": report_dict,
            "classification_report_text": report_text,
            "predictions": y_pred.tolist(),
        }

    def compare_all(self, prepared_data: dict) -> dict:
        """
        Train all three models and build a comparison table.
        Uses SCALED features (required for Logistic Regression & Naive Bayes).
        """
        X_train = prepared_data["X_train_scaled"]
        X_test = prepared_data["X_test_scaled"]
        y_train = prepared_data["y_train"]
        y_test = prepared_data["y_test"]

        print("\n" + "=" * 60)
        print("MODEL TRAINING & COMPARISON")
        print("=" * 60)

        for model_name, model in self.models.items():
            # Create a fresh copy of each model (avoid re-training same object)
            from sklearn.base import clone
            fresh_model = clone(model)

            result = self.train_and_evaluate(
                model_name, fresh_model, X_train, X_test, y_train, y_test
            )
            self.results[model_name] = result
            result["model_object"] = fresh_model  # keep trained model in memory

        return self.results

    def print_comparison_table(self):
        """
        Print a simple table comparing all models (good for viva).
        """
        print("\n" + "=" * 60)
        print("MODEL COMPARISON SUMMARY")
        print("=" * 60)
        print(f"{'Model':<25} {'Accuracy':>12} {'Best?':>8}")
        print("-" * 60)

        best_accuracy = -1
        for name, res in self.results.items():
            acc = res["accuracy_percent"]
            is_best = ""
            if res["accuracy"] > best_accuracy:
                best_accuracy = res["accuracy"]
                self.best_model_name = name
            print(f"{name:<25} {acc:>10.2f}%")

        print("-" * 60)
        print(f"WINNER (highest accuracy): {self.best_model_name}")
        print("=" * 60 + "\n")

    def select_best_model(self):
        """
        Pick the model with highest accuracy and store it for deployment.
        """
        if not self.results:
            raise ValueError("Run compare_all() first.")

        best_name = max(self.results, key=lambda k: self.results[k]["accuracy"])
        self.best_model_name = best_name
        self.best_model = self.results[best_name]["model_object"]
        return best_name, self.best_model

    def save_best_model(self, feature_names: list, scaler=None) -> str:
        """
        Save the winning model and metadata to data/models/
        """
        if self.best_model is None:
            self.select_best_model()

        model_dir = Path(Config.MODEL_PATH).parent
        model_dir.mkdir(parents=True, exist_ok=True)

        # Save model file
        joblib.dump(self.best_model, Config.MODEL_PATH)

        # Save scaler (used during training for Logistic Regression / Naive Bayes)
        if scaler is not None:
            joblib.dump(scaler, Config.SCALER_PATH)
            print(f"Feature scaler saved to: {Config.SCALER_PATH}")

        # Save comparison report as JSON (for report / viva)
        report = {
            "best_model": self.best_model_name,
            "feature_names": feature_names,
            "comparison": {
                name: {
                    "accuracy": res["accuracy"],
                    "accuracy_percent": res["accuracy_percent"],
                    "confusion_matrix": res["confusion_matrix"],
                    "classification_report": res["classification_report"],
                }
                for name, res in self.results.items()
            },
        }

        report_path = model_dir / "model_comparison_report.json"
        report_path.write_text(json.dumps(report, indent=2), encoding="utf-8")

        print(f"Best model ({self.best_model_name}) saved to: {Config.MODEL_PATH}")
        print(f"Comparison report saved to: {report_path}")

        return str(Config.MODEL_PATH)

    def run_full_pipeline(self, csv_path: str) -> dict:
        """
        Complete workflow: preprocess → train all models → compare → save best.
        """
        preprocessor = DatasetPreprocessor()
        prepared = preprocessor.prepare(csv_path)

        self.compare_all(prepared)
        self.print_comparison_table()

        # Generate matplotlib charts (saved to data/models/charts/)
        chart_paths = generate_all_charts(self.results)

        best_name, _ = self.select_best_model()
        model_path = self.save_best_model(
            prepared["feature_names"],
            scaler=preprocessor.scaler,
        )

        return {
            "best_model": best_name,
            "model_path": model_path,
            "chart_paths": chart_paths,
            "results": self.results,
            "prepared_data": prepared,
        }
