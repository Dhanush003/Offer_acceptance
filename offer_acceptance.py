"""Offer acceptance analysis on SYNTHETIC data (not real company data)."""
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import streamlit as st

st.title("Talent Acquisition - Offer Acceptance")
st.write("Analysis on SYNTHETIC data (not real company data)")

# 1. Create sample data
rng = np.random.default_rng(42)
n = 500
df = pd.DataFrame({
    "salary_hike_pct": rng.uniform(5, 50, n).round(1),
    "notice_period_days": rng.choice([0, 15, 30, 60, 90], n),
    "interview_delay_days": rng.integers(1, 31, n),
})

# Assumed relationship: higher hike helps; long notice and delays hurt
score = (0.5
         + 0.08 * df["salary_hike_pct"]
         - 0.02 * df["notice_period_days"]
         - 0.08 * df["interview_delay_days"])
df["accepted"] = rng.binomial(1, 1 / (1 + np.exp(-score)))
df.to_csv("offers.csv", index=False)

# 2. Analyse
df["hike_band"] = pd.cut(df["salary_hike_pct"], [0, 15, 25, 35, 50],
                         labels=["5-15%", "15-25%", "25-35%", "35-50%"])
df["delay_band"] = pd.cut(df["interview_delay_days"], [0, 7, 14, 21, 30],
                          labels=["1-7", "8-14", "15-21", "22-30"])

def acceptance_rate(column):
    return df.groupby(column, observed=True)["accepted"].mean() * 100

rates = {
    "Salary hike": acceptance_rate("hike_band"),
    "Notice period (days)": acceptance_rate("notice_period_days"),
    "Interview delay (days)": acceptance_rate("delay_band"),
}

# CHANGED: print -> st.write (so it shows in Streamlit)
st.subheader(f"Overall acceptance rate: {df['accepted'].mean():.1%}")
for name, values in rates.items():
    st.write(f"Acceptance % by {name}:")
    st.write(values.round(1))

# 3. Charts
fig, axes = plt.subplots(2, 2, figsize=(12, 9))

for ax, (name, values) in zip(axes.flat, rates.items()):
    ax.plot(values.index.astype(str), values.values, marker="o")
    ax.set(title=f"Acceptance by {name}", xlabel=name,
           ylabel="Acceptance %", ylim=(0, 100))
    ax.grid(alpha=0.3)

ax = axes[1, 1]
for status, label, color in [(1, "Accepted", "green"), (0, "Declined", "red")]:
    group = df[df["accepted"] == status]
    ax.scatter(group["interview_delay_days"], group["salary_hike_pct"],
               label=label, color=color, alpha=0.5, s=20)
ax.set(title="Salary hike vs interview delay",
       xlabel="Interview delay (days)", ylabel="Salary hike %")
ax.legend()

plt.tight_layout()
plt.savefig("offer_acceptance.png", dpi=150)

# CHANGED: plt.show() -> st.pyplot(fig) (this fixes blank grey screen)
st.pyplot(fig)