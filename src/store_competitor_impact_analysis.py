import pandas as pd
import matplotlib.pyplot as plt
df = pd.read_csv("data/store_competition_analysis.csv")
df["Competitor_Impact_Score"] = (
    100 / (df["Nearest_Competitor_Distance_KM"] + 0.1)
).round(2)
def classify_impact(score):
    if score >= 50:
        return "High"
    elif score >= 20:
        return "Medium"
    else:
        return "Low"
df["Competitor_Impact_Level"] = (
    df["Competitor_Impact_Score"].apply(classify_impact)
)
df.to_csv(
    "data/store_competitor_impact.csv",
    index=False
)
plt.figure(figsize=(10, 6))
plt.bar(
    df["StoreName"],
    df["Competitor_Impact_Score"]
)
plt.title("GeoPulse: Store Competitor Impact Analysis")
plt.xlabel("Store Name")
plt.ylabel("Competitor Impact Score")
plt.xticks(rotation=45, ha="right")
plt.tight_layout()
plt.savefig(
    "data/store_competitor_impact_chart.png",
    dpi=300
)
plt.show()
print("Store Competitor Impact Analysis completed!")
print(df[[
    "StoreName",
    "Nearest_Competitor_Distance_KM",
    "Competitor_Impact_Score",
    "Competitor_Impact_Level"
]])
print("CSV and chart saved successfully!")