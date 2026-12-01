import pandas as pd
import matplotlib.pyplot as plt
df = pd.read_csv("data/customer_mobility_segmentation.csv")
segment_counts = df["Mobility_Segment"].value_counts()
segment_distance = df.groupby("Mobility_Segment")[
    "Total_Distance_KM"
].mean().sort_values(ascending=False)
fig, axes = plt.subplots(1, 2, figsize=(14, 6))
axes[0].pie(
    segment_counts,
    labels=segment_counts.index,
    autopct="%1.1f%%",
    startangle=90
)
axes[0].set_title("Customer Mobility Segment Distribution")
axes[1].bar(
    segment_distance.index,
    segment_distance.values
)
axes[1].set_title("Average Distance by Mobility Segment")
axes[1].set_xlabel("Mobility Segment")
axes[1].set_ylabel("Average Distance (KM)")
axes[1].tick_params(axis="x", rotation=25)
plt.suptitle(
    "GeoPulse: Customer Mobility Analysis",
    fontsize=16
)
plt.tight_layout()
plt.savefig(
    "data/customer_mobility_visualization.png",
    dpi=300
)
plt.show()
print("Customer Mobility Visualization created successfully!")
print("Chart saved: data/customer_mobility_visualization.png")