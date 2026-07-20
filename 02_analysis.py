import pandas as pd
import matplotlib.pyplot as plt

users = pd.read_csv("users.csv", parse_dates=["signup_ts"])
events = pd.read_csv("events.csv", parse_dates=["event_ts"])
sessions = pd.read_csv("sessions.csv", parse_dates=["session_ts"])
CHANNELS = ["Paid Search", "Organic Search", "Social", "Email", "Direct"]

print(users.shape)
print(events.shape)
print(sessions.shape)

FUNNEL_STAGES = ["view_item", "add_to_cart", "begin_checkout", "purchase"]

stage_counts = {}

for stage in FUNNEL_STAGES:
    users_at_stage = events[events["event_name"] == stage]["user_id"].nunique()
    stage_counts[stage] = users_at_stage

funnel = pd.Series(stage_counts)

print(funnel)

pct_of_start = (funnel / funnel["view_item"] * 100).round(1)

pct_of_prior_stage = (funnel / funnel.shift(1) * 100).round(1)

funnel_table = pd.DataFrame({
    "users": funnel,
    "% of all viewers": pct_of_start,
    "% converted from prior stage": pct_of_prior_stage,
})

print(funnel_table)

channel_funnel = events.merge(users[["user_id", "channel"]], on="user_id")

channel_stage_counts = channel_funnel.groupby(["channel", "event_name"])["user_id"].nunique()

channel_funnel_table = channel_stage_counts.unstack()

channel_funnel_table = channel_funnel_table[FUNNEL_STAGES]

print(channel_funnel_table)

channel_funnel_pct = (channel_funnel_table.T / channel_funnel_table["view_item"]).T * 100
channel_funnel_pct = channel_funnel_pct.round(1)

print(channel_funnel_pct)

from scipy import stats

contingency = pd.DataFrame({
    "purchased": channel_funnel_table["purchase"],
    "not_purchased": channel_funnel_table["view_item"] - channel_funnel_table["purchase"],
})

print(contingency)

chi2, p_value, dof, expected = stats.chi2_contingency(contingency)

print(f"chi2 = {chi2:.1f}")
print(f"p-value = {p_value:.2e}")

sessions_with_channel = sessions.merge(users[["user_id", "channel", "signup_ts"]], on="user_id")

sessions_with_channel["days_since_signup"] = (sessions_with_channel["session_ts"] - sessions_with_channel["signup_ts"]).dt.days

print(sessions_with_channel.head(10))

channel_sizes = users.groupby("channel")["user_id"].nunique()

retention_rows = []

for channel in CHANNELS:
    channel_sessions = sessions_with_channel[sessions_with_channel["channel"] == channel]
    total_users = channel_sizes[channel]

    d1_users = channel_sessions[channel_sessions["days_since_signup"] == 1]["user_id"].nunique()
    d7_users = channel_sessions[channel_sessions["days_since_signup"] == 7]["user_id"].nunique()
    d30_users = channel_sessions[channel_sessions["days_since_signup"] == 30]["user_id"].nunique()

    retention_rows.append({
        "channel": channel,
        "total_users": total_users,
        "day1_%": round(d1_users / total_users * 100, 1),
        "day7_%": round(d7_users / total_users * 100, 1),
        "day30_%": round(d30_users / total_users * 100, 1),
    })

retention_table = pd.DataFrame(retention_rows)

print(retention_table)

events_with_ab = events.merge(users[["user_id", "ab_group"]], on="user_id")

ab_events = events_with_ab[events_with_ab["ab_group"].isin(["control", "variant"])]

checkout_users = ab_events[ab_events["event_name"] == "begin_checkout"].groupby("ab_group")["user_id"].nunique()
purchase_users = ab_events[ab_events["event_name"] == "purchase"].groupby("ab_group")["user_id"].nunique()

print(checkout_users)
print(purchase_users)

import numpy as np

rate_control = purchase_users["control"] / checkout_users["control"]
rate_variant = purchase_users["variant"] / checkout_users["variant"]

print(f"Control rate: {rate_control*100:.1f}%")
print(f"Variant rate: {rate_variant*100:.1f}%")

pooled_rate = (purchase_users["control"] + purchase_users["variant"]) / (checkout_users["control"] + checkout_users["variant"])

se = np.sqrt(pooled_rate * (1 - pooled_rate) * (1/checkout_users["control"] + 1/checkout_users["variant"]))

z = (rate_variant - rate_control) / se

p_value = 2 * (1 - stats.norm.cdf(abs(z)))

print(f"z-score: {z:.2f}")
print(f"p-value: {p_value:.5f}")

fig, ax = plt.subplots(figsize=(7, 5))

ax.bar(funnel_table.index, funnel_table["users"])

ax.set_title("ShopFlow Purchase Funnel")
ax.set_ylabel("Unique Users")

plt.savefig("funnel_chart.png")
plt.show()

fig2, ax2 = plt.subplots(figsize=(5, 5))

groups = ["Control", "Variant"]
rates = [rate_control * 100, rate_variant * 100]

bars = ax2.bar(groups, rates, color=["gray", "steelblue"])

ax2.set_title(f"Checkout Redesign A/B Test\n(p = {p_value:.5f})")
ax2.set_ylabel("Purchase Rate (%)")

for bar, rate in zip(bars, rates):
    ax2.text(bar.get_x() + bar.get_width()/2, rate + 1, f"{rate:.1f}%", ha="center")

plt.savefig("ab_test_chart.png")
plt.show()