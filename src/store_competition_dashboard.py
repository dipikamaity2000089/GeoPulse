import pandas as pd
import matplotlib.pyplot as plt
df = pd.read_csv("data/store_competition_analysis.csv")
fig, axes = plt.subplots(2, 2, figsize=(14, 10))
fig.suptitle(
    "GeoPulse: Store Competition Dashboard",
    fontsize=18,
    fontweight="bold"
)
competition_counts = df["Competition_Level"].value_counts()
axes[0, 0].pie(
    competition_counts,
    labels=competition_counts.index,
    autopct="%1.1f%%",
    startangle=90
)
axes[0, 0].set_title("Competition Level Distribution")
axes[0, 1].bar(
    df["StoreName"],
    df["Nearest_Competitor_Distance_KM"]
)
axes[0, 1].set_title("Nearest Competitor Distance")
axes[0, 1].set_ylabel("Distance (KM)")
axes[0, 1].tick_params(axis="x", rotation=45)
colors = []
for level in df["Competition_Level"]:
    if level == "High":
        colors.append("red")
    elif level == "Medium":
        colors.append("orange")
    else:
        colors.append("green")
axes[1, 0].bar(
    df["StoreName"],
    df["Nearest_Competitor_Distance_KM"],
    color=colors
)
axes[1, 0].set_title("Store Competition Comparison")
axes[1, 0].set_ylabel("Distance (KM)")
axes[1, 0].tick_params(axis="x", rotation=45)
total_stores = len(df)
high_competition = (df["Competition_Level"] == "High").sum()
medium_competition = (df["Competition_Level"] == "Medium").sum()
low_competition = (df["Competition_Level"] == "Low").sum()
summary = f"""
TOTAL STORES: {total_stores}
HIGH COMPETITION: {high_competition}
MEDIUM COMPETITION: {medium_competition}
LOW COMPETITION: {low_competition}
"""
axes[1, 1].axis("off")
axes[1, 1].text(
    0.1,
    0.7,
    summary,
    fontsize=16,
    verticalalignment="top"
)
plt.tight_layout()
plt.savefig(
    "data/store_competition_dashboard.png",
    dpi=300,
    bbox_inches="tight"
)
plt.show()
print("Store Competition Dashboard created successfully!")
print("Saved: data/store_competition_dashboard.png")