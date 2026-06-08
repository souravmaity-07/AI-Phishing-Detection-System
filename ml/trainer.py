"""
Train phishing detection model (uses model comparison pipeline).
Run via: python scripts/train_model.py
         python scripts/compare_models.py  (full comparison output)
"""

from ml.model_comparison import PhishingModelComparison


class ModelTrainer:
    """
    Wrapper class used by the Flask app training script.
    Delegates to PhishingModelComparison for training + saving best model.
    """

    def train(self, csv_path: str) -> dict:
        comparator = PhishingModelComparison()
        summary = comparator.run_full_pipeline(csv_path)

        best_name = summary["best_model"]
        best_result = summary["results"][best_name]

        return {
            "accuracy": best_result["accuracy"],
            "accuracy_percent": best_result["accuracy_percent"],
            "best_model": best_name,
            "model_path": summary["model_path"],
            "all_results": summary["results"],
        }
