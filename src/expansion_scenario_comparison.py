import pandas as pd
df = pd.read_csv("data/what_if_expansion_simulation.csv")
INITIAL_INVESTMENT = 500000
MONTHLY_OPERATIONAL_COST = 60000
AVERAGE_CUSTOMER_SPEND = 300
GROSS_MARGIN = 0.35
MONTHLY_ACTIVITY_FACTOR = 10
scenarios = {
    "Conservative": 0.05,
    "Moderate": 0.15,
    "Optimistic": 0.25
}
results = []
for scenario, conversion_rate in scenarios.items():
    for _, row in df.iterrows():
        monthly_visitors = (
            row["GPS_Activity"] * MONTHLY_ACTIVITY_FACTOR
        )
        customers = monthly_visitors * conversion_rate
        revenue = customers * AVERAGE_CUSTOMER_SPEND
        gross_profit = revenue * GROSS_MARGIN
        net_profit = gross_profit - MONTHLY_OPERATIONAL_COST
        roi = (net_profit / INITIAL_INVESTMENT) * 100
        if net_profit > 0:
            payback = INITIAL_INVESTMENT / net_profit
        else:
            payback = None
        results.append({
            "Scenario": scenario,
            "Candidate_Zone": row["Candidate_Zone"],
            "GPS_Activity": row["GPS_Activity"],
            "Conversion_Rate": conversion_rate * 100,
            "Estimated_Customers": customers,
            "Monthly_Revenue": revenue,
            "Monthly_Net_Profit": net_profit,
            "ROI_Percent": roi,
            "Payback_Period_Months": payback
        })
result_df = pd.DataFrame(results)
result_df["Scenario_Rank"] = (
    result_df.groupby("Scenario")["Monthly_Net_Profit"]
    .rank(ascending=False, method="dense")
    .astype(int)
)
result_df.to_csv(
    "data/expansion_scenario_comparison.csv",
    index=False
)
print("\nGeoPulse: Expansion Scenario Comparison\n")
print(
    result_df[[
        "Scenario",
        "Candidate_Zone",
        "Estimated_Customers",
        "Monthly_Revenue",
        "Monthly_Net_Profit",
        "ROI_Percent",
        "Scenario_Rank"
    ]].round(2).to_string(index=False)
)
print("\nScenario Comparison Completed Successfully!")
print("Results saved to data/expansion_scenario_comparison.csv")