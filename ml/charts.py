"""
Matplotlib Charts for ML Model Comparison
-------------------------------------------
Generates and saves comparison charts for:
    - Random Forest
    - Logistic Regression
    - Naive Bayes

Charts are saved automatically to: data/models/charts/

Run standalone:
    python scripts/generate_charts.py

Or automatically when running:
    python scripts/compare_models.py
"""

from pathlib import Path

import matplotlib

# Use non-interactive backend (no popup window — saves file only)
matplotlib.use("Agg")

import matplotlib.pyplot as plt
import numpy as np
import seaborn as sns

from config.settings import Config

# Confusion matrix axis labels (0=Safe, 1=Phishing)
CM_LABELS = ["Safe", "Phishing"]


# Output folder for all chart images
CHARTS_DIR = Path(Config.MODEL_PATH).parent / "charts"


def _ensure_charts_dir() -> Path:
    """Create charts folder if it does not exist."""
    CHARTS_DIR.mkdir(parents=True, exist_ok=True)
    return CHARTS_DIR


def plot_accuracy_comparison(results: dict, save: bool = True) -> str:
    """
    Bar chart comparing accuracy (%) of all three models.

    Args:
        results: dict from PhishingModelComparison.results
                 e.g. {"Random Forest": {"accuracy_percent": 95.0, ...}, ...}
        save: if True, save PNG file automatically

    Returns:
        Path to saved image file
    """
    _ensure_charts_dir()

    # Extract model names and accuracy values
    model_names = list(results.keys())
    accuracies = [results[name]["accuracy_percent"] for name in model_names]

    # Find best model (highlight in chart)
    best_idx = int(np.argmax(accuracies))
    best_name = model_names[best_idx]

    # Colors: cyan/green for bars, gold for winner
    colors = ["#00d4ff", "#7c3aed", "#10b981"]
    if len(colors) < len(model_names):
        colors = ["#00d4ff", "#7c3aed", "#10b981"] * len(model_names)

    # Highlight best model bar
    bar_colors = colors[: len(model_names)]
    bar_colors[best_idx] = "#f59e0b"

    # --- Create figure (dark cybersecurity style) ---
    fig, ax = plt.subplots(figsize=(10, 6), facecolor="#0a0e17")
    ax.set_facecolor("#151d2e")

    bars = ax.bar(model_names, accuracies, color=bar_colors, edgecolor="white", linewidth=0.8)

    # Add accuracy % label on top of each bar
    for bar, acc in zip(bars, accuracies):
        ax.text(
            bar.get_x() + bar.get_width() / 2,
            bar.get_height() + 1.5,
            f"{acc:.1f}%",
            ha="center",
            va="bottom",
            fontsize=12,
            fontweight="bold",
            color="white",
        )

    # Chart labels and title
    ax.set_ylabel("Accuracy (%)", fontsize=12, color="#94a3b8")
    ax.set_xlabel("Machine Learning Model", fontsize=12, color="#94a3b8")
    ax.set_title(
        "Phishing URL Detection — Model Accuracy Comparison",
        fontsize=14,
        fontweight="bold",
        color="#00d4ff",
        pad=15,
    )

    ax.set_ylim(0, 105)
    ax.tick_params(colors="#94a3b8")
    ax.spines["bottom"].set_color("#1e2a42")
    ax.spines["left"].set_color("#1e2a42")
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.grid(axis="y", alpha=0.2, color="#94a3b8")

    # Note which model won
    ax.text(
        0.98,
        0.02,
        f"Best: {best_name}",
        transform=ax.transAxes,
        ha="right",
        fontsize=10,
        color="#f59e0b",
    )

    plt.tight_layout()

    # --- Save image automatically ---
    output_path = CHARTS_DIR / "accuracy_comparison.png"
    if save:
        fig.savefig(output_path, dpi=150, bbox_inches="tight", facecolor=fig.get_facecolor())
        print(f"[Charts] Saved: {output_path}")

    plt.close(fig)
    return str(output_path)


def plot_precision_comparison(results: dict, save: bool = True) -> str:
    """
    Bar chart comparing precision (%) of all three models.
    """
    _ensure_charts_dir()

    model_names = list(results.keys())
    precisions = []

    for name in model_names:
        if "precision_percent" in results[name]:
            precisions.append(results[name]["precision_percent"])
        else:
            report = results[name].get("classification_report", {})
            phishing = report.get("phishing", report.get("1", {}))
            if isinstance(phishing, dict):
                precisions.append(phishing.get("precision", 0) * 100)
            else:
                precisions.append(0)

    best_idx = int(np.argmax(precisions))
    best_name = model_names[best_idx]

    colors = ["#00d4ff", "#7c3aed", "#10b981"]
    bar_colors = colors[: len(model_names)]
    bar_colors[best_idx] = "#f59e0b"

    fig, ax = plt.subplots(figsize=(10, 6), facecolor="#0a0e17")
    ax.set_facecolor("#151d2e")

    bars = ax.bar(model_names, precisions, color=bar_colors, edgecolor="white", linewidth=0.8)

    for bar, prec in zip(bars, precisions):
        ax.text(
            bar.get_x() + bar.get_width() / 2,
            bar.get_height() + 1.5,
            f"{prec:.1f}%",
            ha="center",
            va="bottom",
            fontsize=12,
            fontweight="bold",
            color="white",
        )

    ax.set_ylabel("Precision (%)", fontsize=12, color="#94a3b8")
    ax.set_xlabel("Machine Learning Model", fontsize=12, color="#94a3b8")
    ax.set_title(
        "Phishing URL Detection — Model Precision Comparison",
        fontsize=14,
        fontweight="bold",
        color="#00d4ff",
        pad=15,
    )

    ax.set_ylim(0, 105)
    ax.tick_params(colors="#94a3b8")
    ax.spines["bottom"].set_color("#1e2a42")
    ax.spines["left"].set_color("#1e2a42")
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.grid(axis="y", alpha=0.2, color="#94a3b8")

    ax.text(
        0.98,
        0.02,
        f"Best: {best_name}",
        transform=ax.transAxes,
        ha="right",
        fontsize=10,
        color="#f59e0b",
    )

    plt.tight_layout()

    output_path = CHARTS_DIR / "precision_comparison.png"
    if save:
        fig.savefig(output_path, dpi=150, bbox_inches="tight", facecolor=fig.get_facecolor())
        print(f"[Charts] Saved: {output_path}")

    plt.close(fig)
    return str(output_path)


def plot_recall_comparison(results: dict, save: bool = True) -> str:
    """
    Bar chart comparing recall (%) of all three models.
    """
    _ensure_charts_dir()

    model_names = list(results.keys())
    recalls = []

    for name in model_names:
        if "recall_percent" in results[name]:
            recalls.append(results[name]["recall_percent"])
        else:
            report = results[name].get("classification_report", {})
            phishing = report.get("phishing", report.get("1", {}))
            if isinstance(phishing, dict):
                recalls.append(phishing.get("recall", 0) * 100)
            else:
                recalls.append(0)

    best_idx = int(np.argmax(recalls))
    best_name = model_names[best_idx]

    colors = ["#00d4ff", "#7c3aed", "#10b981"]
    bar_colors = colors[: len(model_names)]
    bar_colors[best_idx] = "#f59e0b"

    fig, ax = plt.subplots(figsize=(10, 6), facecolor="#0a0e17")
    ax.set_facecolor("#151d2e")

    bars = ax.bar(model_names, recalls, color=bar_colors, edgecolor="white", linewidth=0.8)

    for bar, rec in zip(bars, recalls):
        ax.text(
            bar.get_x() + bar.get_width() / 2,
            bar.get_height() + 1.5,
            f"{rec:.1f}%",
            ha="center",
            va="bottom",
            fontsize=12,
            fontweight="bold",
            color="white",
        )

    ax.set_ylabel("Recall (%)", fontsize=12, color="#94a3b8")
    ax.set_xlabel("Machine Learning Model", fontsize=12, color="#94a3b8")
    ax.set_title(
        "Phishing URL Detection — Model Recall Comparison",
        fontsize=14,
        fontweight="bold",
        color="#00d4ff",
        pad=15,
    )

    ax.set_ylim(0, 105)
    ax.tick_params(colors="#94a3b8")
    ax.spines["bottom"].set_color("#1e2a42")
    ax.spines["left"].set_color("#1e2a42")
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.grid(axis="y", alpha=0.2, color="#94a3b8")

    ax.text(
        0.98,
        0.02,
        f"Best: {best_name}",
        transform=ax.transAxes,
        ha="right",
        fontsize=10,
        color="#f59e0b",
    )

    plt.tight_layout()

    output_path = CHARTS_DIR / "recall_comparison.png"
    if save:
        fig.savefig(output_path, dpi=150, bbox_inches="tight", facecolor=fig.get_facecolor())
        print(f"[Charts] Saved: {output_path}")

    plt.close(fig)
    return str(output_path)


def plot_f1_comparison(results: dict, save: bool = True) -> str:
    """
    Bar chart comparing F1-score (%) of all three models.
    """
    _ensure_charts_dir()

    model_names = list(results.keys())
    f1_scores = []

    for name in model_names:
        if "f1_percent" in results[name]:
            f1_scores.append(results[name]["f1_percent"])
        else:
            report = results[name].get("classification_report", {})
            phishing = report.get("phishing", report.get("1", {}))
            if isinstance(phishing, dict):
                f1_scores.append(phishing.get("f1-score", 0) * 100)
            else:
                f1_scores.append(0)

    best_idx = int(np.argmax(f1_scores))
    best_name = model_names[best_idx]

    colors = ["#00d4ff", "#7c3aed", "#10b981"]
    bar_colors = colors[: len(model_names)]
    bar_colors[best_idx] = "#f59e0b"

    fig, ax = plt.subplots(figsize=(10, 6), facecolor="#0a0e17")
    ax.set_facecolor("#151d2e")

    bars = ax.bar(model_names, f1_scores, color=bar_colors, edgecolor="white", linewidth=0.8)

    for bar, f1 in zip(bars, f1_scores):
        ax.text(
            bar.get_x() + bar.get_width() / 2,
            bar.get_height() + 1.5,
            f"{f1:.1f}%",
            ha="center",
            va="bottom",
            fontsize=12,
            fontweight="bold",
            color="white",
        )

    ax.set_ylabel("F1-Score (%)", fontsize=12, color="#94a3b8")
    ax.set_xlabel("Machine Learning Model", fontsize=12, color="#94a3b8")
    ax.set_title(
        "Phishing URL Detection — Model F1-Score Comparison",
        fontsize=14,
        fontweight="bold",
        color="#00d4ff",
        pad=15,
    )

    ax.set_ylim(0, 105)
    ax.tick_params(colors="#94a3b8")
    ax.spines["bottom"].set_color("#1e2a42")
    ax.spines["left"].set_color("#1e2a42")
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.grid(axis="y", alpha=0.2, color="#94a3b8")

    ax.text(
        0.98,
        0.02,
        f"Best: {best_name}",
        transform=ax.transAxes,
        ha="right",
        fontsize=10,
        color="#f59e0b",
    )

    plt.tight_layout()

    output_path = CHARTS_DIR / "f1_comparison.png"
    if save:
        fig.savefig(output_path, dpi=150, bbox_inches="tight", facecolor=fig.get_facecolor())
        print(f"[Charts] Saved: {output_path}")

    plt.close(fig)
    return str(output_path)


def plot_metrics_comparison(results: dict, save: bool = True) -> str:
    """
    Grouped bar chart: Precision, Recall, F1-Score (phishing class) per model.
    """
    _ensure_charts_dir()

    model_names = list(results.keys())
    precision_vals = []
    recall_vals = []
    f1_vals = []

    for name in model_names:
        report = results[name].get("classification_report", {})
        phishing = report.get("phishing", report.get("1", {}))
        if isinstance(phishing, dict):
            precision_vals.append(phishing.get("precision", 0) * 100)
            recall_vals.append(phishing.get("recall", 0) * 100)
            f1_vals.append(phishing.get("f1-score", 0) * 100)
        else:
            precision_vals.append(0)
            recall_vals.append(0)
            f1_vals.append(0)

    x = np.arange(len(model_names))
    width = 0.25

    fig, ax = plt.subplots(figsize=(11, 6), facecolor="#0a0e17")
    ax.set_facecolor("#151d2e")

    ax.bar(x - width, precision_vals, width, label="Precision", color="#00d4ff")
    ax.bar(x, recall_vals, width, label="Recall", color="#7c3aed")
    ax.bar(x + width, f1_vals, width, label="F1-Score", color="#10b981")

    ax.set_ylabel("Score (%)", color="#94a3b8")
    ax.set_xlabel("Model", color="#94a3b8")
    ax.set_title(
        "Precision / Recall / F1-Score (Phishing Class)",
        fontsize=14,
        fontweight="bold",
        color="#00d4ff",
        pad=15,
    )
    ax.set_xticks(x)
    ax.set_xticklabels(model_names, color="#94a3b8")
    ax.set_ylim(0, 105)
    ax.legend(facecolor="#151d2e", edgecolor="#1e2a42", labelcolor="white")
    ax.tick_params(colors="#94a3b8")
    ax.grid(axis="y", alpha=0.2)
    for spine in ["top", "right"]:
        ax.spines[spine].set_visible(False)

    plt.tight_layout()

    output_path = CHARTS_DIR / "metrics_comparison.png"
    if save:
        fig.savefig(output_path, dpi=150, bbox_inches="tight", facecolor=fig.get_facecolor())
        print(f"[Charts] Saved: {output_path}")

    plt.close(fig)
    return str(output_path)


def _draw_seaborn_heatmap(ax, cm: np.ndarray, title: str, normalize: bool = False):
    """
    Draw one confusion matrix heatmap with seaborn on a matplotlib axes.

    Matrix layout (sklearn):
        rows = actual, cols = predicted
        cm[0,0]=TN (safe correct), cm[0,1]=FP, cm[1,0]=FN, cm[1,1]=TP
    """
    if normalize and cm.sum() > 0:
        data = cm.astype(float) / cm.sum() * 100
        fmt = ".1f"
    else:
        data = cm.astype(int)
        fmt = "d"

    sns.heatmap(
        data,
        annot=True,
        fmt=fmt,
        cmap="YlOrRd" if normalize else "Blues",
        xticklabels=CM_LABELS,
        yticklabels=CM_LABELS,
        linewidths=0.8,
        linecolor="#1e2a42",
        cbar_kws={"label": "%" if normalize else "Count"},
        ax=ax,
        annot_kws={"size": 14, "weight": "bold"},
    )

    ax.set_title(title, color="#00d4ff", fontsize=12, fontweight="bold", pad=10)
    ax.set_xlabel("Predicted Label", color="#94a3b8", fontsize=10)
    ax.set_ylabel("Actual Label", color="#94a3b8", fontsize=10)
    ax.tick_params(colors="#94a3b8")


def plot_confusion_matrices_seaborn(results: dict, save: bool = True) -> str:
    """
    Seaborn heatmaps — all three models side by side (count values).
    Saved as: confusion_matrices_seaborn.png
    """
    _ensure_charts_dir()
    sns.set_theme(style="darkgrid", font_scale=0.95)

    model_names = list(results.keys())
    n_models = len(model_names)

    fig, axes = plt.subplots(
        1, n_models,
        figsize=(5 * n_models, 4.5),
        facecolor="#0a0e17",
    )
    if n_models == 1:
        axes = [axes]

    for ax, name in zip(axes, model_names):
        ax.set_facecolor("#151d2e")
        cm = np.array(results[name]["confusion_matrix"])
        acc = results[name].get("accuracy_percent", 0)
        _draw_seaborn_heatmap(ax, cm, f"{name}\n(Accuracy: {acc}%)", normalize=False)

    fig.suptitle(
        "Confusion Matrix — Phishing URL Detection Models",
        color="#00d4ff",
        fontsize=14,
        fontweight="bold",
        y=1.05,
    )
    plt.tight_layout()

    output_path = CHARTS_DIR / "confusion_matrices_seaborn.png"
    if save:
        fig.savefig(output_path, dpi=150, bbox_inches="tight", facecolor=fig.get_facecolor())
        print(f"[Charts] Saved: {output_path}")

    plt.close(fig)
    return str(output_path)


def plot_confusion_matrices_normalized(results: dict, save: bool = True) -> str:
    """
    Normalized confusion matrices (percentages) using seaborn.
    Saved as: confusion_matrices_normalized.png
    """
    _ensure_charts_dir()

    model_names = list(results.keys())
    n_models = len(model_names)

    fig, axes = plt.subplots(
        1, n_models,
        figsize=(5 * n_models, 4.5),
        facecolor="#0a0e17",
    )
    if n_models == 1:
        axes = [axes]

    for ax, name in zip(axes, model_names):
        ax.set_facecolor("#151d2e")
        cm = np.array(results[name]["confusion_matrix"])
        _draw_seaborn_heatmap(ax, cm, name, normalize=True)

    fig.suptitle(
        "Normalized Confusion Matrix (%)",
        color="#00d4ff",
        fontsize=14,
        fontweight="bold",
        y=1.05,
    )
    plt.tight_layout()

    output_path = CHARTS_DIR / "confusion_matrices_normalized.png"
    if save:
        fig.savefig(output_path, dpi=150, bbox_inches="tight", facecolor=fig.get_facecolor())
        print(f"[Charts] Saved: {output_path}")

    plt.close(fig)
    return str(output_path)


def plot_confusion_matrix_per_model(results: dict, save: bool = True) -> dict:
    """
    Individual high-resolution seaborn heatmap per model.
    Saved as: confusion_matrix_<model_name>.png
    """
    _ensure_charts_dir()
    paths = {}

    for name, res in results.items():
        cm = np.array(res["confusion_matrix"])
        acc = res.get("accuracy_percent", 0)

        fig, ax = plt.subplots(figsize=(6, 5), facecolor="#0a0e17")
        ax.set_facecolor("#151d2e")

        _draw_seaborn_heatmap(
            ax, cm,
            f"Confusion Matrix — {name}\nAccuracy: {acc}%",
            normalize=False,
        )

        # Cell meaning guide (beginner-friendly)
        fig.text(
            0.5, 0.02,
            "TN=Safe correct | FP=Safe called Phishing | FN=Phishing missed | TP=Phishing caught",
            ha="center",
            fontsize=8,
            color="#94a3b8",
        )

        plt.tight_layout(rect=[0, 0.04, 1, 1])

        safe_name = name.lower().replace(" ", "_")
        output_path = CHARTS_DIR / f"confusion_matrix_{safe_name}.png"

        if save:
            fig.savefig(output_path, dpi=150, bbox_inches="tight", facecolor=fig.get_facecolor())
            print(f"[Charts] Saved: {output_path}")

        plt.close(fig)
        paths[name] = str(output_path)

    return paths


def plot_confusion_matrices(results: dict, save: bool = True) -> str:
    """
    Legacy matplotlib version (kept for backward compatibility).
    Prefer seaborn versions for project reports.
    """
    return plot_confusion_matrices_seaborn(results, save=save)


def generate_all_charts(results: dict) -> dict:
    """
    Generate and save all comparison charts.

    Returns:
        dict of chart name -> file path
    """
    print("\n" + "=" * 60)
    print("GENERATING MATPLOTLIB / SEABORN CHARTS")
    print("=" * 60)

    per_model_cm = plot_confusion_matrix_per_model(results)

    paths = {
        "accuracy_comparison": plot_accuracy_comparison(results),
        "precision_comparison": plot_precision_comparison(results),
        "recall_comparison": plot_recall_comparison(results),
        "f1_comparison": plot_f1_comparison(results),
        "metrics_comparison": plot_metrics_comparison(results),
        "confusion_matrices_seaborn": plot_confusion_matrices_seaborn(results),
        "confusion_matrices_normalized": plot_confusion_matrices_normalized(results),
        **{f"confusion_matrix_{k.replace(' ', '_').lower()}": v for k, v in per_model_cm.items()},
    }

    print("=" * 60)
    print(f"All charts saved in: {CHARTS_DIR}")
    print("=" * 60 + "\n")

    return paths
