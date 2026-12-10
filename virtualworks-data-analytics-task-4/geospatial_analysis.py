
# ============================================================
# VIRTUALWORKS INTERNSHIP - TASK 4
# GEOSPATIAL DATA ANALYSIS
# ============================================================

import pandas as pd
import matplotlib.pyplot as plt
import plotly.express as px
import os

# STEP 1: CREATE OUTPUT FOLDER
os.makedirs("outputs", exist_ok=True)

# STEP 2: LOAD DATASETS
print("\nLOADING DATASETS...")

df = pd.read_csv("store_sales_india.csv")
coordinates = pd.read_csv("city_coordinates.csv")

# Convert order date into datetime format
df["order_date"] = pd.to_datetime(df["order_date"])

print("Sales dataset loaded successfully!")
print("Coordinate dataset loaded successfully!")

# STEP 3: BASIC DATA INFORMATION
print("\nDATASET INFORMATION")
print("=" * 60)
print("Total order lines:", len(df))
print("Total states:", df["state"].nunique())
print("Total cities:", df["city"].nunique())
print("Date range:", df["order_date"].min().date(),
      "to", df["order_date"].max().date())

# STEP 4: STATE-WISE SALES ANALYSIS
state_summary = df.groupby("state").agg(
    Total_Sales=("sales_inr", "sum"),
    Total_Profit=("profit_inr", "sum"),
    Total_Orders=("order_id", "nunique"),
    Total_Customers=("customer_id", "nunique")
).reset_index()

# Calculate sales per customer
state_summary["Sales_Per_Customer"] = (
    state_summary["Total_Sales"] /
    state_summary["Total_Customers"]
)

# Calculate profit margin
state_summary["Profit_Margin_Percent"] = (
    state_summary["Total_Profit"] /
    state_summary["Total_Sales"] * 100
)

state_summary = state_summary.sort_values(
    "Total_Sales", ascending=False
)

state_summary.to_csv(
    "outputs/state_summary.csv", index=False
)

print("\nSTATE-WISE SALES SUMMARY")
print("=" * 80)
print(state_summary.round(2).to_string(index=False))

# STEP 5: DEFINE DEMAND AND PRESENCE
# Demand = Sales per customer
# Presence = Number of unique customers

median_demand = state_summary[
    "Sales_Per_Customer"
].median()

median_presence = state_summary[
    "Total_Customers"
].median()

state_summary["Opportunity"] = (
    (state_summary["Sales_Per_Customer"] >= median_demand) &
    (state_summary["Total_Customers"] < median_presence)
)

state_summary.to_csv(
    "outputs/state_summary.csv", index=False
)

print("\nDEMAND AND PRESENCE DEFINITIONS")
print("=" * 60)
print("Demand: Total sales divided by unique customers.")
print("Presence: Number of unique customers in each state.")
print(f"Median demand: Rs. {median_demand:,.2f}")
print(f"Median presence: {median_presence:.0f} customers")

# STEP 6: IDENTIFY EXPANSION OPPORTUNITIES
# Select high-demand, low-presence states with positive profit

expansion_states = state_summary[
    (state_summary["Opportunity"]) &
    (state_summary["Total_Profit"] > 0)
].sort_values(
    "Sales_Per_Customer", ascending=False
).head(3)

expansion_states.to_csv(
    "outputs/expansion_recommendations.csv",
    index=False
)

print("\nTOP 3 RECOMMENDED EXPANSION STATES")
print("=" * 80)

if len(expansion_states) > 0:
    print(expansion_states[
        ["state", "Total_Sales", "Total_Profit",
         "Total_Customers", "Sales_Per_Customer"]
    ].round(2).to_string(index=False))
else:
    print("No states matched the expansion criteria.")

# STEP 7: IDENTIFY STATES TO AVOID
# Select the two states with the lowest total profit

avoid_states = state_summary.sort_values(
    "Total_Profit", ascending=True
).head(2)

avoid_states.to_csv(
    "outputs/states_to_avoid.csv", index=False
)

print("\n2 STATES TO AVOID FOR NOW")
print("=" * 80)
print(avoid_states[
    ["state", "Total_Sales", "Total_Profit",
     "Total_Customers", "Profit_Margin_Percent"]
].round(2).to_string(index=False))

# STEP 8: YEAR-WISE SALES GROWTH
df["Year"] = df["order_date"].dt.year

yearly_sales = df.groupby(
    ["state", "Year"]
)["sales_inr"].sum().unstack(fill_value=0)

if 2024 in yearly_sales.columns and 2025 in yearly_sales.columns:
    yearly_sales["Growth_Percent"] = (
        (yearly_sales[2025] - yearly_sales[2024]) /
        yearly_sales[2024].replace(0, float("nan")) * 100
    )

    yearly_sales = yearly_sales.reset_index()

    yearly_sales.to_csv(
        "outputs/state_yearly_growth.csv", index=False
    )

    print("\nSTATE-WISE SALES GROWTH: 2024 TO 2025")
    print("=" * 80)
    print(yearly_sales.round(2).to_string(index=False))

# STEP 9: TOP 10 STATES BY SALES CHART
top_states = state_summary.head(10)

plt.figure(figsize=(12, 7))

plt.barh(
    top_states["state"],
    top_states["Total_Sales"]
)

plt.xlabel("Total Sales (INR)")
plt.ylabel("State")
plt.title("Top 10 States by Sales - India (2024-2025)")
plt.gca().invert_yaxis()
plt.tight_layout()

plt.savefig("outputs/top_10_states_sales.png")
plt.close()

# STEP 10: PROFIT BY STATE CHART
profit_data = state_summary.sort_values(
    "Total_Profit", ascending=False
)

plt.figure(figsize=(12, 7))

plt.barh(
    profit_data["state"],
    profit_data["Total_Profit"]
)

plt.xlabel("Total Profit (INR)")
plt.ylabel("State")
plt.title("Profit by State - India (2024-2025)")
plt.axvline(x=0, linewidth=0.8)
plt.tight_layout()

plt.savefig("outputs/profit_by_state.png")
plt.close()

# STEP 11: DEMAND VS PRESENCE CHART
plt.figure(figsize=(11, 7))

plt.scatter(
    state_summary["Total_Customers"],
    state_summary["Sales_Per_Customer"]
)

for _, row in state_summary.iterrows():
    plt.annotate(
        row["state"],
        (row["Total_Customers"], row["Sales_Per_Customer"]),
        fontsize=7
    )

plt.axvline(median_presence, linestyle="--")
plt.axhline(median_demand, linestyle="--")

plt.xlabel("Presence - Number of Customers")
plt.ylabel("Demand - Sales per Customer (INR)")
plt.title("Demand vs Presence by State")
plt.tight_layout()

plt.savefig("outputs/demand_vs_presence.png")
plt.close()

# STEP 12: CITY-WISE GEOGRAPHICAL MAP
city_sales = df.groupby("city").agg(
    Total_Sales=("sales_inr", "sum"),
    Total_Profit=("profit_inr", "sum"),
    Total_Orders=("order_id", "nunique"),
    Total_Customers=("customer_id", "nunique")
).reset_index()

city_sales = city_sales.merge(
    coordinates[["city", "latitude", "longitude"]],
    on="city",
    how="left"
)

city_sales = city_sales.dropna(
    subset=["latitude", "longitude"]
)

fig = px.scatter_geo(
    city_sales,
    lat="latitude",
    lon="longitude",
    size="Total_Sales",
    color="Total_Sales",
    hover_name="city",
    hover_data={
        "Total_Sales": ":,.2f",
        "Total_Profit": ":,.2f",
        "Total_Orders": True,
        "Total_Customers": True,
        "latitude": False,
        "longitude": False
    },
    scope="asia",
    title="Geographical Sales Distribution Across Indian Cities (2024-2025)",
    color_continuous_scale="Viridis"
)

fig.update_geos(
    fitbounds="locations",
    visible=True
)

fig.update_layout(
    coloraxis_colorbar_title="Sales (INR)"
)

fig.write_html("outputs/india_sales_map.html")

# Save city summary
city_sales.to_csv(
    "outputs/city_sales_summary.csv", index=False
)

# STEP 13: SAVE RECOMMENDATION REPORT
with open(
    "outputs/recommendations.txt",
    "w",
    encoding="utf-8"
) as file:

    file.write("GEOSPATIAL DATA ANALYSIS - RECOMMENDATIONS\n")
    file.write("VirtualWorks Data Analytics Internship\n\n")

    file.write("DATA PERIOD: 2024-2025\n\n")

    file.write("DEFINITIONS\n")
    file.write("Demand = Sales per unique customer.\n")
    file.write("Presence = Number of unique customers.\n\n")

    file.write("THREE EXPANSION RECOMMENDATIONS\n")

    for _, row in expansion_states.iterrows():
        file.write(
            f"\nState: {row['state']}\n"
            f"Sales: Rs. {row['Total_Sales']:,.2f}\n"
            f"Profit: Rs. {row['Total_Profit']:,.2f}\n"
            f"Customers: {row['Total_Customers']}\n"
            f"Sales per customer: Rs. "
            f"{row['Sales_Per_Customer']:,.2f}\n"
        )

    file.write("\nTWO STATES TO AVOID FOR NOW\n")

    for _, row in avoid_states.iterrows():
        file.write(
            f"\nState: {row['state']}\n"
            f"Sales: Rs. {row['Total_Sales']:,.2f}\n"
            f"Profit: Rs. {row['Total_Profit']:,.2f}\n"
            f"Customers: {row['Total_Customers']}\n"
        )

    file.write(
        "\nDATA LIMITATION\n"
        "The dataset is synthetic practice data generated by "
        "VirtualWorks. It does not represent actual customer "
        "behaviour or real market demand. Therefore, expansion "
        "recommendations should be validated with real-world data.\n"
    )

# STEP 14: FINAL OUTPUT
print("\n" + "=" * 60)
print("GEOSPATIAL DATA ANALYSIS COMPLETED!")
print("=" * 60)

print("\nFiles created inside the outputs folder:")
print("1. state_summary.csv")
print("2. expansion_recommendations.csv")
print("3. states_to_avoid.csv")
print("4. state_yearly_growth.csv (if both years exist)")
print("5. city_sales_summary.csv")
print("6. top_10_states_sales.png")
print("7. profit_by_state.png")
print("8. demand_vs_presence.png")
print("9. india_sales_map.html")
print("10. recommendations.txt")

print("\nOpen india_sales_map.html in your browser to view the map.")
print("\nALL ANALYSIS COMPLETED SUCCESSFULLY!")
