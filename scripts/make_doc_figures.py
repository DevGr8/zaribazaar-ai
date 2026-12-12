"""Generate publication-style figures for ZariBazaar Case Study 63 Documentation PDF."""

import json
from pathlib import Path
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parent.parent
FIG_DIR = ROOT / "docs" / "figures"
FIG_DIR.mkdir(parents=True, exist_ok=True)


def main() -> None:
    val = json.loads((ROOT / "data" / "phase5_validation_results.json").read_text(encoding="utf-8"))
    gem = json.loads((ROOT / "data" / "gemini_benchmark_results.json").read_text(encoding="utf-8"))

    plt.rcParams.update({
        "font.family": "DejaVu Sans",
        "font.size": 9,
        "axes.edgecolor": "#475569",
        "axes.linewidth": 0.7,
    })

    # Figure 1: Top Quality Complaints per Artisan Group (55-review live mercury-3 run)
    rankings = val["artisan_rankings"]
    groups = [r["artisan_group"].replace(" ", "\n") for r in rankings]
    top_counts = [r["top_complaint_count"] for r in rankings]
    other_counts = [max(0, r["total_complaints"] - r["top_complaint_count"]) for r in rankings]
    top_labels = [f"{r['top_complaint'].replace(' ', chr(10))}\n({r['top_complaint_count']})" for r in rankings]

    fig, ax = plt.subplots(figsize=(7.6, 3.3), dpi=200)
    x = range(len(groups))
    bars1 = ax.bar(x, top_counts, width=0.58, color="#2B5B84", label="Top Quality Complaint")
    ax.bar(x, other_counts, width=0.58, bottom=top_counts, color="#A9C4DD", label="Other Complaints")
    ax.set_xticks(list(x))
    ax.set_xticklabels(groups, fontsize=8.5)
    ax.set_ylabel("Complaint Count (55-Review Live Run)")
    ax.set_title("Top Quality Complaint vs. Total Complaints by Artisan Group", fontsize=10, fontweight="bold")
    ax.grid(axis="y", linestyle="--", alpha=0.45)
    ax.set_ylim(0, max(r["total_complaints"] for r in rankings) + 4)

    for bar, total, lbl in zip(bars1, [r["total_complaints"] for r in rankings], top_labels):
        ax.text(
            bar.get_x() + bar.get_width() / 2,
            total + 0.35,
            lbl.replace("\n", " ", 1),
            ha="center",
            va="bottom",
            color="#1E293B",
            fontsize=6.8,
            fontweight="bold",
        )

    ax.legend(loc="upper right", frameon=True, fontsize=8)
    fig.tight_layout()
    fig.savefig(FIG_DIR / "fig1_artisan_complaints.png")
    plt.close(fig)

    # Figure 2: 2-Panel Tool Accuracy & 30-Review Triage Time (categorization only)
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(8.2, 3.1), dpi=200)

    # Panel A: Accuracy (%)
    tools_acc = ["Gemini 3.5\nFlash Lite\n(Easy REV)", "NotebookLM\nWeb UI\n(Easy REV)", "Gemini 3.5\nFlash Lite\n(Unseen)", "Inception\nMercury-3\n(Unseen)"]
    acc_vals = [
        round(gem["tool_comparison_30"]["score_summary"]["Correct"] / 30 * 100, 1),
        100.0,
        round(gem["unseen_30"]["score_summary"]["Correct"] / 30 * 100, 1),
        round(val["audit_summary"]["Correct"] / 30 * 100, 1),
    ]
    colors_a = ["#2B5B84", "#4E84B4", "#3B7A57", "#B85D19"]
    bars_a = ax1.bar(range(len(tools_acc)), acc_vals, width=0.52, color=colors_a)
    ax1.set_xticks(range(len(tools_acc)))
    ax1.set_xticklabels(tools_acc, fontsize=7.5)
    ax1.set_ylim(75, 106)
    ax1.set_ylabel("Full Correct Accuracy (%)")
    ax1.set_title("Accuracy: Easy Template vs. Harder Unseen", fontsize=9, fontweight="bold")
    ax1.grid(axis="y", linestyle="--", alpha=0.45)
    for b, v in zip(bars_a, acc_vals):
        ax1.text(b.get_x() + b.get_width() / 2, v + 0.8, f"{v:.1f}%", ha="center", va="bottom", fontsize=7.5)

    # Panel B: 30-Review Time (s) (categorization only)
    tools_time = ["Manual\n(Extrap.)", "NotebookLM\n(~28s UI)", "Inception\nMercury-3", "Gemini 3.5\nFlash Lite"]
    time_vals = [180.0, 28.0, val["audit_runtime_seconds"], gem["tool_comparison_30"]["elapsed_seconds"]]
    colors_b = ["#64748B", "#4E84B4", "#B85D19", "#2B5B84"]
    bars_b = ax2.bar(range(len(tools_time)), time_vals, width=0.52, color=colors_b)
    ax2.set_xticks(range(len(tools_time)))
    ax2.set_xticklabels(tools_time, fontsize=7.5)
    ax2.set_ylim(0, 210)
    ax2.set_ylabel("Time for 30 Reviews (seconds)")
    ax2.set_title("30-Row Triage Time (Categorization Only)", fontsize=9, fontweight="bold")
    ax2.grid(axis="y", linestyle="--", alpha=0.45)
    for b, v in zip(bars_b, time_vals):
        ax2.text(b.get_x() + b.get_width() / 2, v + 3, f"{v:.1f}s", ha="center", va="bottom", fontsize=7.5)

    fig.tight_layout()
    fig.savefig(FIG_DIR / "fig2_tool_comparison.png")
    plt.close(fig)
    print("Generated figures in", FIG_DIR)


if __name__ == "__main__":
    main()
