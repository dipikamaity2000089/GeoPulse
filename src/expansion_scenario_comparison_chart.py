import pandas as pd
import matplotlib.pyplot as plt
df = pd.read_csv("data/expansion_scenario_comparison.csv")
pivot_df = df.pivot(
    index="Candidate_Zone",
    columns="Scenario",
    values="Monthly_Net_Profit"
)
pivot_df.plot(
    kind="bar",
    figsize=(12, 7)
)
plt.title("GeoPulse: Expansion Scenario Comparison")
plt.xlabel("Candidate Zone")
plt.ylabel("Monthly Net Profit (₹)")
plt.xticks(rotation=0)
plt.legend(title="Scenario")
plt.axhline(y=0, linestyle="--")
plt.tight_layout()
plt.savefig(
    "data/expansion_scenario_comparison_chart.png",
    dpi=300
)
plt.show()
print("Scenario Comparison Chart created successfully!")
print("Chart saved at data/expansion_scenario_comparison_chart.png")