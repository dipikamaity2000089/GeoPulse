import pandas as pd
import matplotlib.pyplot as plt
df = pd.read_csv("data/ai_customer_behaviour_analysis.csv")
category_counts = df["Behaviour_Category"].value_counts()
total_devices = len(df)
insights = pd.DataFrame({
    "Behaviour_Category": category_counts.index,
    "Device_Count": category_counts.values
})
insights["Percentage"] = (
    insights["Device_Count"] / total_devices * 100
).round(2)
def generate_recommendation(category):
    recommendations = {
        "High Mobility":
            "Target users with location-based promotions.",
        "Frequent Activity":
            "Provide loyalty rewards and repeat-visit offers.",
        "Exploratory Mobility":
            "Promote nearby stores and new shopping locations.",
        "Low Mobility":
            "Use attractive offers to encourage store visits."
    }
    return recommendations.get(
        category, "Analyse customer activity further."
    )
insights["Business_Recommendation"] = (
    insights["Behaviour_Category"].apply(generate_recommendation)
)
insights.to_csv(
    "data/customer_behaviour_insights.csv",
    index=False
)
plt.figure(figsize=(10, 6))
plt.bar(
    insights["Behaviour_Category"],
    insights["Device_Count"]
)
plt.title("GeoPulse - Customer Behaviour Insights")
plt.xlabel("Behaviour Category")
plt.ylabel("Number of Devices")
plt.xticks(rotation=25, ha="right")
plt.tight_layout()
plt.savefig(
    "data/customer_behaviour_insights_chart.png",
    dpi=300
)
plt.show()
print("Customer Behaviour Insights Completed!")
print(insights)
print("\nTotal Devices:", total_devices)
print("Insights report and chart saved successfully!")