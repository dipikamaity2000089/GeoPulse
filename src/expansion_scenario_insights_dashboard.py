import pandas as pd
import matplotlib.pyplot as plt
df = pd.read_csv("data/expansion_scenario_comparison.csv")
best = df.loc[df["Monthly_Net_Profit"].idxmax()]
fig, axes = plt.subplots(2, 2, figsize=(14, 10))
axes[0, 0].bar(
    df["Candidate_Zone"] + " - " + df["Scenario"],
    df["Monthly_Net_Profit"]
)
axes[0, 0].set_title("Monthly Net Profit Comparison")
axes[0, 0].set_ylabel("Profit (₹)")
axes[0, 0].tick_params(axis="x", rotation=90)
axes[0, 0].axhline(0, linestyle="--")

# 2. ROI
axes[0, 1].bar(
    df["Candidate_Zone"] + " - " + df["Scenario"],
    df["ROI_Percent"]
)
axes[0, 1].set_title("ROI Comparison")
axes[0, 1].set_ylabel("ROI (%)")
axes[0, 1].tick_params(axis="x", rotation=90)
axes[0, 1].axhline(0, linestyle="--")
axes[1, 0].bar(
    df["Candidate_Zone"] + " - " + df["Scenario"],
    df["Estimated_Customers"]
)
axes[1, 0].set_title("Estimated Customer Comparison")
axes[1, 0].set_ylabel("Customers")
axes[1, 0].tick_params(axis="x", rotation=90)
axes[1, 1].axis("off")
summary = (
    f"BEST EXPANSION OPTION\n\n"
    f"Zone: {best['Candidate_Zone']}\n"
    f"Scenario: {best['Scenario']}\n\n"
    f"Monthly Net Profit: ₹{best['Monthly_Net_Profit']:.2f}\n"
    f"ROI: {best['ROI_Percent']:.2f}%\n"
    f"Estimated Customers: {best['Estimated_Customers']:.0f}\n\n"
    f"Recommendation:\n"
    f"Expansion is currently not financially viable."
)
axes[1, 1].text(
    0.1, 0.5, summary,
    fontsize=12,
    verticalalignment="center"
)
plt.suptitle(
    "GeoPulse: Expansion Scenario Insights Dashboard",
    fontsize=16
)
plt.tight_layout()
plt.savefig(
    "data/expansion_scenario_insights_dashboard.png",
    dpi=300
)
plt.show()
print("Expansion Scenario Insights Dashboard created successfully!")