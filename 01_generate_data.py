import numpy as np
import pandas as pd
from datetime import datetime, timedelta

np.random.seed(42)

N_USERS = 42000

print(f"Generating {N_USERS} users...")

CHANNELS = ["Paid Search", "Organic Search", "Social", "Email", "Direct"]
CHANNEL_WEIGHTS = [0.34, 0.27, 0.20, 0.09, 0.10]

channels = np.random.choice(CHANNELS, size=N_USERS, p=CHANNEL_WEIGHTS)

print(channels[:10])

DEVICES = ["Mobile", "Desktop", "Tablet"]
DEVICE_WEIGHTS = [0.58, 0.34, 0.08]

devices = np.random.choice(DEVICES, size=N_USERS, p=DEVICE_WEIGHTS)

print(devices[:10])

START_DATE = datetime(2026, 1, 1)
STUDY_DAYS = 90

day_offsets = np.random.randint(0, STUDY_DAYS, size=N_USERS)
signup_dates = [START_DATE + timedelta(days=int(offset)) for offset in day_offsets]

print(signup_dates[:5])

user_ids = np.arange(1, N_USERS + 1)

users = pd.DataFrame({
    "user_id": user_ids,
    "signup_ts": signup_dates,
    "channel": channels,
    "device": devices,
})

print(users.head())

AB_LAUNCH_DAY = 45

ab_group = []
for date in signup_dates:
    days_since_start = (date - START_DATE).days
    if days_since_start >= AB_LAUNCH_DAY:
        group = np.random.choice(["control", "variant"])
    else:
        group = "not_enrolled"
    ab_group.append(group)

users["ab_group"] = ab_group

print(users["ab_group"].value_counts())

users.to_csv("users.csv", index=False)
print("Saved users.csv")

CHANNEL_FUNNEL = {
    "Paid Search":    {"cart": 0.34, "checkout": 0.50, "purchase_base": 0.58},
    "Organic Search": {"cart": 0.44, "checkout": 0.57, "purchase_base": 0.63},
    "Social":         {"cart": 0.29, "checkout": 0.46, "purchase_base": 0.55},
    "Email":          {"cart": 0.51, "checkout": 0.63, "purchase_base": 0.68},
    "Direct":         {"cart": 0.47, "checkout": 0.60, "purchase_base": 0.66},
}

TRUE_LIFT = 0.09  # variant checkout adds +9 percentage points to purchase rate

event_rows = []

for i in range(len(users)):
    user_id = users.loc[i, "user_id"]
    channel = users.loc[i, "channel"]
    signup_ts = users.loc[i, "signup_ts"]
    ab = users.loc[i, "ab_group"]

    funnel_rates = CHANNEL_FUNNEL[channel]

    t = signup_ts + timedelta(minutes=int(np.random.randint(1, 30)))
    event_rows.append((user_id, "view_item", t))

    if np.random.random() < funnel_rates["cart"]:
        t = t + timedelta(minutes=int(np.random.randint(1, 20)))
        event_rows.append((user_id, "add_to_cart", t))

        if np.random.random() < funnel_rates["checkout"]:
            t = t + timedelta(minutes=int(np.random.randint(1, 15)))
            event_rows.append((user_id, "begin_checkout", t))

            purchase_prob = funnel_rates["purchase_base"]
            if ab == "variant":
                purchase_prob = purchase_prob + TRUE_LIFT

            if np.random.random() < purchase_prob:
                t = t + timedelta(minutes=int(np.random.randint(1, 10)))
                event_rows.append((user_id, "purchase", t))

events = pd.DataFrame(event_rows, columns=["user_id", "event_name", "event_ts"])

print(events.head(10))
print(f"Total events: {len(events)}")

events.to_csv("events.csv", index=False)
print("Saved events.csv")

CHANNEL_RETENTION = {
    "Paid Search":    {"d1": 0.30, "d7": 0.14, "d30": 0.06},
    "Organic Search": {"d1": 0.38, "d7": 0.20, "d30": 0.10},
    "Social":         {"d1": 0.26, "d7": 0.11, "d30": 0.04},
    "Email":          {"d1": 0.46, "d7": 0.27, "d30": 0.14},
    "Direct":         {"d1": 0.41, "d7": 0.23, "d30": 0.11},
}

session_rows = []

for i in range(len(users)):
    user_id = users.loc[i, "user_id"]
    channel = users.loc[i, "channel"]
    signup_ts = users.loc[i, "signup_ts"]

    rates = CHANNEL_RETENTION[channel]

    if np.random.random() < rates["d1"]:
        session_rows.append((user_id, signup_ts + timedelta(days=1, hours=int(np.random.randint(0, 20)))))

    if np.random.random() < rates["d7"]:
        session_rows.append((user_id, signup_ts + timedelta(days=7, hours=int(np.random.randint(0, 20)))))

    if np.random.random() < rates["d30"]:
        session_rows.append((user_id, signup_ts + timedelta(days=30, hours=int(np.random.randint(0, 20)))))

sessions = pd.DataFrame(session_rows, columns=["user_id", "session_ts"])

print(sessions.head(10))
print(f"Total return sessions: {len(sessions)}")

sessions.to_csv("sessions.csv", index=False)
print("Saved sessions.csv")