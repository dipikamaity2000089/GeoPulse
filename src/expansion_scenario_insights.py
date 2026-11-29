import pandas as pd
df = pd.read_csv("data/expansion_scenario_comparison.csv")
print("=" * 60)
print("GeoPulse: Expansion Scenario Insights")
print("=" * 60)
for scenario in df["Scenario"].unique():
    scenario_df = df[df["Scenario"] == scenario]
    best_zone = scenario_df.loc[
        scenario_df["Monthly_Net_Profit"].idxmax()
    ]
    print(f"\nScenario: {scenario}")
    print(f"Best Candidate Zone: {best_zone['Candidate_Zone']}")
    print(f"Monthly Net Profit: ₹{best_zone['Monthly_Net_Profit']:.2f}")
    print(f"ROI: {best_zone['ROI_Percent']:.2f}%")
    print(f"Estimated Customers: {best_zone['Estimated_Customers']:.0f}")
best_overall = df.loc[
    df["Monthly_Net_Profit"].idxmax()
]
print("\n" + "=" * 60)
print("OVERALL BEST OPTION")
print("=" * 60)
print("Zone:", best_overall["Candidate_Zone"])
print("Scenario:", best_overall["Scenario"])
print(f"Monthly Net Profit: ₹{best_overall['Monthly_Net_Profit']:.2f}")
print(f"ROI: {best_overall['ROI_Percent']:.2f}%")
if best_overall["Monthly_Net_Profit"] > 0:
    print("\nRecommendation: Expansion may be financially viable.")
else:
    print("\nRecommendation: Expansion is currently not financially viable.")
    print("Consider reducing operational costs or increasing conversion rate.")
print("\nScenario Insights generated successfully!")