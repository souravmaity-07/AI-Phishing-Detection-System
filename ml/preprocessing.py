"""
Dataset Preprocessing for Phishing URL Detection
-------------------------------------------------
This module loads a CSV file, cleans the data, extracts features,
and prepares train/test sets for machine learning.

Expected CSV format:
    url,label
    https://google.com,0        (0 = safe, 1 = phishing)
"""

import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler

from ml.feature_extractor import URLFeatureExtractor


class DatasetPreprocessor:
    """
    Handles all data preparation steps before training models.
    """

    def __init__(self, test_size: float = 0.2, random_state: int = 42):
        """
        Args:
            test_size: Fraction of data used for testing (e.g. 0.2 = 20%)
            random_state: Fixed seed for reproducible train/test split
        """
        self.test_size = test_size
        self.random_state = random_state
        self.extractor = URLFeatureExtractor()
        self.scaler = StandardScaler()
        self.feature_names = None  # set after first extraction

    def load_csv(self, csv_path: str) -> pd.DataFrame:
        """Load dataset from CSV file."""
        df = pd.read_csv(csv_path)
        print(f"Loaded dataset: {len(df)} rows, columns = {list(df.columns)}")
        return df

    def clean_data(self, df: pd.DataFrame) -> pd.DataFrame:
        """Clean and validate the dataset."""
        original_count = len(df)

        if "url" not in df.columns or "label" not in df.columns:
            raise ValueError("CSV must have 'url' and 'label' columns.")

        df = df.dropna(subset=["url", "label"])
        df = df.drop_duplicates(subset=["url"], keep="first")
        df["label"] = df["label"].astype(int)
        df = df[df["label"].isin([0, 1])]
        df["url"] = df["url"].astype(str).str.strip()
        df = df[df["url"].str.len() > 5]

        removed = original_count - len(df)
        print(f"Cleaned dataset: {len(df)} rows ({removed} removed)")
        safe_count = (df["label"] == 0).sum()
        phishing_count = (df["label"] == 1).sum()
        print(f"Class balance -> Safe: {safe_count}, Phishing: {phishing_count}")

        return df.reset_index(drop=True)

    def extract_features(self, df: pd.DataFrame) -> tuple[np.ndarray, np.ndarray]:
        """Convert each URL into a list of numerical features."""
        feature_rows = []
        labels = []

        for _, row in df.iterrows():
            url = str(row["url"])
            label = int(row["label"])
            features_dict = self.extractor.extract(url)
            feature_vector = self.extractor.to_feature_vector(features_dict)
            feature_rows.append(feature_vector)
            labels.append(label)

        self.feature_names = sorted(
            self.extractor.extract("https://example.com").keys()
        )

        X = np.array(feature_rows)
        y = np.array(labels)

        print(f"Feature extraction done: {X.shape[1]} features per URL")
        return X, y

    def split_data(
        self, X: np.ndarray, y: np.ndarray
    ) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
        """Split into training set (80%) and test set (20%)."""
        X_train, X_test, y_train, y_test = train_test_split(
            X,
            y,
            test_size=self.test_size,
            random_state=self.random_state,
            stratify=y,
        )

        print(f"Train/Test split:")
        print(f"  Training samples: {len(X_train)}")
        print(f"  Testing samples: {len(X_test)}")

        return X_train, X_test, y_train, y_test

    def scale_features(
        self, X_train: np.ndarray, X_test: np.ndarray
    ) -> tuple[np.ndarray, np.ndarray]:
        """Scale features to mean=0, std=1."""
        X_train_scaled = self.scaler.fit_transform(X_train)
        X_test_scaled = self.scaler.transform(X_test)
        print("Features scaled using StandardScaler")
        return X_train_scaled, X_test_scaled

    def prepare(self, csv_path: str) -> dict:
        """
        Run the full preprocessing pipeline and return all prepared data.
        """
        print("\n" + "=" * 60)
        print("DATASET PREPROCESSING PIPELINE")
        print("=" * 60)

        df = self.load_csv(csv_path)
        df = self.clean_data(df)
        X, y = self.extract_features(df)
        X_train, X_test, y_train, y_test = self.split_data(X, y)
        X_train_scaled, X_test_scaled = self.scale_features(X_train, X_test)

        print("=" * 60 + "\n")

        return {
            "df": df,
            "X_train": X_train,
            "X_test": X_test,
            "X_train_scaled": X_train_scaled,
            "X_test_scaled": X_test_scaled,
            "y_train": y_train,
            "y_test": y_test,
            "feature_names": self.feature_names,
        }
