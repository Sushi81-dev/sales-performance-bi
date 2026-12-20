"""
Builds the sales dataset for this project: a consumer-appliance brand that
sells to retailers across India through a field sales team.

Period: April 2023 to December 2025 (Indian financial years FY24, FY25 and
FY26 to date; the financial year runs April to March).

The data is simulated, but it follows patterns seen in real B2B sales data:

- Seasonality by product: air conditioners and refrigerators peak before
  summer (March-May), TVs and kitchen appliances in the festive season
  (September-October), washing machines around the monsoon.
- Quarter-end push: reps close more deals in the last 10 days of a quarter,
  often at deeper discounts.
- People: reps differ a lot in skill; new reps take about six months to
  reach full speed; some reps leave and their accounts move to others.
- Targets: set per rep per month from last year's sales plus growth, so some
  reps beat them and others miss.
- Returns: some invoices are reversed by credit notes (negative rows).
- Customers: a few large modern-trade and e-commerce accounts bring a big
  share of sales; many small dealers bring the rest.

Run:  python data/generate_data.py
Output: data/*.csv (a star schema ready for Power BI or Tableau)
"""

from pathlib import Path

import numpy as np
import pandas as pd

SEED = 77
rng = np.random.default_rng(SEED)
OUT = Path(__file__).resolve().parent

START, END = pd.Timestamp("2023-04-01"), pd.Timestamp("2025-12-31")


def fy(d: pd.Timestamp) -> str:
    return f"FY{(d.year + 1 if d.month >= 4 else d.year) % 100:02d}"


# --------------------------------------------------------------------------
# dim_date
# --------------------------------------------------------------------------
dates = pd.date_range(START, pd.Timestamp("2026-03-31"), freq="D")
dim_date = pd.DataFrame({"date": dates})
dim_date["date_key"] = dim_date.date.dt.strftime("%Y%m%d").astype(int)
dim_date["fiscal_year"] = dim_date.date.map(fy)
fm = (dim_date.date.dt.month - 4) % 12 + 1
dim_date["fiscal_month_no"] = fm
dim_date["fiscal_quarter"] = "Q" + ((fm - 1) // 3 + 1).astype(str)
dim_date["month_name"] = dim_date.date.dt.strftime("%b")
dim_date["month_start"] = dim_date.date.dt.to_period("M").dt.start_time
dim_date["year_month"] = dim_date.date.dt.strftime("%Y-%m")
dim_date["weekday"] = dim_date.date.dt.strftime("%a")
dim_date["is_quarter_end_push"] = (dim_date.date.dt.is_quarter_end |
                                   ((dim_date.date + pd.offsets.QuarterEnd(0)) - dim_date.date).dt.days.lt(10)).astype(int)

# --------------------------------------------------------------------------
# dim_product
# --------------------------------------------------------------------------
LINES = {
    # line: (models, price range INR, gross margin, seasonality by calendar month 1-12)
    "Televisions":       (["32\" HD", "43\" FHD", "43\" 4K", "55\" 4K", "65\" 4K QLED"], (13990, 74990), 0.24,
                          [0.8, 0.8, 0.9, 0.8, 0.8, 0.8, 0.9, 1.0, 1.4, 1.6, 1.2, 1.0]),
    "Air Conditioners":  (["1 Ton 3-Star", "1.5 Ton 3-Star", "1.5 Ton 5-Star", "2 Ton 3-Star"], (29990, 52990), 0.27,
                          [0.4, 0.7, 1.6, 2.2, 2.3, 1.4, 0.7, 0.6, 0.6, 0.6, 0.4, 0.4]),
    "Refrigerators":     (["190L Single Door", "260L Double Door", "340L Double Door", "580L Side-by-Side"], (14990, 69990), 0.27,
                          [0.8, 0.9, 1.2, 1.4, 1.4, 1.1, 0.9, 0.9, 1.0, 1.2, 0.9, 0.8]),
    "Washing Machines":  (["7kg Semi-Auto", "7kg Top Load", "8kg Front Load", "9kg Front Load"], (11990, 38990), 0.28,
                          [0.8, 0.8, 0.9, 1.0, 1.0, 1.2, 1.2, 1.1, 1.2, 1.3, 1.0, 0.9]),
    "Kitchen Appliances": (["Microwave 25L", "Mixer Grinder", "Air Fryer", "Induction Cooktop", "Water Purifier"], (2490, 15990), 0.36,
                          [0.9, 0.9, 0.9, 0.9, 0.9, 0.9, 1.0, 1.0, 1.3, 1.5, 1.2, 1.0]),
    "Audio":             (["Soundbar 2.1", "Soundbar 5.1", "Party Speaker", "TWS Earbuds"], (1990, 24990), 0.40,
                          [0.9, 0.9, 0.9, 0.9, 0.9, 0.9, 1.0, 1.0, 1.2, 1.5, 1.2, 1.1]),
}
prods = []
for line, (models, (lo, hi), margin, _) in LINES.items():
    prices = np.linspace(lo, hi, len(models))
    for m, p in zip(models, prices):
        for variant in ["Classic", "Pro"]:
            lp = round(p * (1.0 if variant == "Classic" else 1.18) / 500) * 500 - 10
            prods.append({"product_key": f"SKU-{len(prods) + 101}", "product_line": line,
                          "model": f"{m} {variant}", "list_price": int(lp),
                          "unit_cost": int(lp * (1 - margin - rng.normal(0, 0.015)))})
dim_product = pd.DataFrame(prods)
SEASON = {line: v[3] for line, v in LINES.items()}

# --------------------------------------------------------------------------
# Geography, reps and customers
# --------------------------------------------------------------------------
ZONES = {
    "North": [("Delhi NCR", "Delhi"), ("Uttar Pradesh", "Lucknow"), ("Punjab", "Ludhiana"),
              ("Rajasthan", "Jaipur"), ("Haryana", "Gurugram")],
    "West":  [("Maharashtra", "Mumbai"), ("Maharashtra", "Pune"), ("Gujarat", "Ahmedabad"),
              ("Madhya Pradesh", "Indore"), ("Goa", "Panaji")],
    "South": [("Karnataka", "Bengaluru"), ("Tamil Nadu", "Chennai"), ("Telangana", "Hyderabad"),
              ("Kerala", "Kochi"), ("Andhra Pradesh", "Vijayawada")],
    "East":  [("West Bengal", "Kolkata"), ("Odisha", "Bhubaneswar"), ("Bihar", "Patna"),
              ("Assam", "Guwahati"), ("Jharkhand", "Ranchi")],
}
ZONE_SIZE = {"North": 1.15, "West": 1.25, "South": 1.10, "East": 0.70}

geo = []
for z, terrs in ZONES.items():
    for st, city in terrs:
        geo.append({"territory": f"{city}", "state": st, "zone": z})
dim_geography = pd.DataFrame(geo)
dim_geography.insert(0, "territory_key", [f"T{i + 1:02d}" for i in range(len(dim_geography))])

FIRST = ["Aarav", "Vivaan", "Ishaan", "Rohan", "Kabir", "Arjun", "Siddharth", "Nikhil", "Pranav", "Rahul",
         "Ananya", "Diya", "Meera", "Kavya", "Riya", "Sneha", "Pooja", "Nandini", "Tanvi", "Aditi",
         "Farhan", "Imran", "Zoya", "Sana", "Joseph", "Anil", "Deepak", "Suresh", "Lakshmi", "Harpreet",
         "Gurpreet", "Manoj", "Varun", "Neha", "Shreya", "Karthik", "Vikram", "Aisha", "Tarun", "Payal"]
LAST = ["Sharma", "Verma", "Iyer", "Nair", "Reddy", "Das", "Banerjee", "Patel", "Shah", "Joshi",
        "Khan", "Singh", "Gill", "Menon", "Rao", "Chatterjee", "Kulkarni", "Desai", "Mishra", "Pillai"]
names = set()
while len(names) < 60:
    names.add(f"{rng.choice(FIRST)} {rng.choice(LAST)}")
names = sorted(names)                      # sets have no fixed order; sort, then shuffle with the seed
rng.shuffle(names)

managers = {z: names.pop() for z in ZONES}
reps = []
for t in dim_geography.itertuples(index=False):
    # first rep on each territory from the start; some leave and are replaced
    hire = START - pd.Timedelta(days=int(rng.integers(120, 1500)))
    skill = float(np.clip(rng.normal(1.0, 0.18), 0.6, 1.45))
    while True:
        leaves = rng.random() < 0.28
        exit_ = hire + pd.Timedelta(days=int(rng.integers(300, 900))) if leaves else pd.NaT
        if pd.notna(exit_) and exit_ < START + pd.Timedelta(days=60):
            exit_ = START + pd.Timedelta(days=int(rng.integers(60, 400)))
        reps.append({"rep_name": names.pop(), "territory_key": t.territory_key, "zone": t.zone,
                     "zonal_manager": managers[t.zone], "hire_date": hire.date(),
                     "exit_date": exit_.date() if pd.notna(exit_) and exit_ <= END else pd.NaT, "skill_x": skill})
        if pd.isna(exit_) or exit_ > END:
            break
        hire = exit_ + pd.Timedelta(days=int(rng.integers(20, 60)))     # vacancy, then a new hire
        skill = float(np.clip(rng.normal(1.0, 0.18), 0.6, 1.45))
dim_sales_rep = pd.DataFrame(reps)
dim_sales_rep.insert(0, "rep_key", [f"R{i + 1:03d}" for i in range(len(dim_sales_rep))])

CHANNELS = {"Modern Trade": (0.10, 3.0), "General Trade": (0.70, 1.0),
            "E-commerce": (0.05, 3.5), "Institutional": (0.15, 1.5)}
SUFFIX = {"Modern Trade": ["Retail", "Mega Store", "Digital World", "Electronics Hub"],
          "General Trade": ["Electricals", "Home Appliances", "Traders", "Enterprises", "Agencies", "& Sons"],
          "E-commerce": ["Online Retail Pvt Ltd", "eStore LLP"],
          "Institutional": ["Hotels Ltd", "Builders", "Facilities Pvt Ltd", "Hospitals Trust", "Infra Projects"]}
PREFIX = ["Shree", "Balaji", "Sai", "Krishna", "Ganesh", "Laxmi", "New", "Royal", "City", "Star", "Om", "Metro",
          "Apex", "Unity", "Galaxy", "Sunrise", "Classic", "Prime", "Annapurna", "Kaveri", "Ganga", "Sagar"]
custs = []
for t in dim_geography.itertuples(index=False):
    n = int(rng.integers(22, 36) * ZONE_SIZE[t.zone])
    ch = rng.choice(list(CHANNELS), size=n, p=[v[0] for v in CHANNELS.values()])
    for c in ch:
        custs.append({"customer_name": f"{rng.choice(PREFIX)} {SUFFIX[c][rng.integers(len(SUFFIX[c]))]}, {t.territory}",
                      "channel": c, "territory_key": t.territory_key,
                      "credit_days": int(rng.choice([0, 15, 30, 45, 60], p=[0.1, 0.2, 0.4, 0.2, 0.1])),
                      "size_x": float(CHANNELS[c][1] * rng.lognormal(0, 0.6))})
dim_customer = pd.DataFrame(custs).drop_duplicates("customer_name").reset_index(drop=True)
dim_customer.insert(0, "customer_key", [f"CU{i + 1:04d}" for i in range(len(dim_customer))])

# --------------------------------------------------------------------------
# fact_sales: invoices, day by day
# --------------------------------------------------------------------------
def rep_on(territory_key: str, d: pd.Timestamp):
    r = dim_sales_rep[(dim_sales_rep.territory_key == territory_key)]
    for row in r.itertuples(index=False):
        h = pd.Timestamp(row.hire_date)
        e = pd.Timestamp(row.exit_date) if pd.notna(row.exit_date) else pd.Timestamp.max
        if h <= d <= e:
            ramp = min(1.0, 0.45 + 0.55 * (d - h).days / 180)        # new reps ramp up
            return row.rep_key, row.skill_x * ramp
    return r.iloc[-1].rep_key, 0.55                                  # vacancy: manager covers, weaker


line_names = list(LINES)
# overall demand by calendar month: pre-summer and festive peaks, slow monsoon and Jan-Feb
MONTH_FACTOR = {1: 0.85, 2: 0.88, 3: 1.12, 4: 1.18, 5: 1.15, 6: 0.98,
                7: 0.82, 8: 0.86, 9: 1.15, 10: 1.25, 11: 0.95, 12: 0.92}
lines = []
inv = 240000
pid_by_line = {l: dim_product[dim_product.product_line == l] for l in line_names}
cust_by_terr = {k: g for k, g in dim_customer.groupby("territory_key")}

for d in pd.date_range(START, END, freq="D"):
    if d.dayofweek == 6:                                             # no invoicing on Sundays
        continue
    growth = 1 + 0.16 * (d - START).days / 365                        # ~16% a year
    push = 1.6 if ((d + pd.offsets.QuarterEnd(0)) - d).days < 10 else 1.0
    month_factor = MONTH_FACTOR[d.month]
    for t in dim_geography.itertuples(index=False):
        rep_key, rep_power = rep_on(t.territory_key, d)
        cs = cust_by_terr[t.territory_key]
        expected = 1.9 * ZONE_SIZE[t.zone] * growth * push * month_factor * rep_power
        for _ in range(rng.poisson(expected)):
            c = cs.sample(1, weights=cs.size_x, random_state=int(rng.integers(1e9))).iloc[0]
            inv += 1
            n_lines = min(len(line_names), 1 + rng.poisson(1.2 if c.channel in ("Modern Trade", "E-commerce") else 0.5))
            w = np.array([SEASON[l][d.month - 1] for l in line_names]) * np.array([1.3, 1.0, 0.9, 0.8, 1.1, 0.7])
            for ln, line in enumerate(rng.choice(line_names, size=n_lines, replace=False, p=w / w.sum()), 1):
                p = pid_by_line[line].sample(1, random_state=int(rng.integers(1e9))).iloc[0]
                base_qty = {"Modern Trade": 8, "E-commerce": 10, "Institutional": 5, "General Trade": 4}[c.channel]
                qty = max(1, int(rng.poisson(base_qty * (2.5 if p.list_price < 8000 else 1))))
                disc = {"Modern Trade": 0.11, "E-commerce": 0.13, "Institutional": 0.09, "General Trade": 0.06}[c.channel]
                disc = float(np.clip(rng.normal(disc + (0.025 if push > 1 else 0), 0.02), 0, 0.3))
                net = round(qty * p.list_price * (1 - disc))
                lines.append({"invoice_no": f"INV{inv}", "line_no": ln, "date_key": int(d.strftime("%Y%m%d")),
                              "customer_key": c.customer_key, "rep_key": rep_key, "product_key": p.product_key,
                              "doc_type": "Invoice", "quantity": qty, "gross_amount": qty * p.list_price,
                              "discount_amount": qty * p.list_price - net, "net_sales": net,
                              "cost_amount": qty * p.unit_cost})

fact_sales = pd.DataFrame(lines)

# credit notes: about 2.5% of invoice lines are partly or fully returned 5-40 days later
ret = fact_sales.sample(frac=0.025, random_state=SEED).copy()
frac = rng.choice([1.0, 0.5, 0.25], size=len(ret), p=[0.5, 0.3, 0.2])
ret_days = pd.to_datetime(ret.date_key.astype(str)) + pd.to_timedelta(rng.integers(5, 41, len(ret)), unit="D")
ret = ret[ret_days <= END]
frac = frac[: len(ret)]
for col in ["quantity", "gross_amount", "discount_amount", "net_sales", "cost_amount"]:
    ret[col] = -(ret[col] * frac).round().astype(int)
ret["quantity"] = ret["quantity"].where(ret["quantity"] != 0, -1)
ret["date_key"] = ret_days[ret_days <= END].dt.strftime("%Y%m%d").astype(int).values
ret["doc_type"] = "Credit Note"
ret["invoice_no"] = "CN" + ret["invoice_no"].str[3:]
fact_sales = pd.concat([fact_sales, ret]).sort_values(["date_key", "invoice_no", "line_no"]).reset_index(drop=True)
fact_sales.insert(0, "sales_line_id", range(1, len(fact_sales) + 1))

# --------------------------------------------------------------------------
# fact_targets: monthly target per rep
# --------------------------------------------------------------------------
s = fact_sales.merge(dim_sales_rep[["rep_key", "territory_key"]], on="rep_key")
s["month"] = pd.to_datetime(s.date_key.astype(str)).dt.to_period("M").dt.start_time
terr_month = s.groupby(["territory_key", "month"]).net_sales.sum()
tgts = []
plan_bias = {(t, y): float(rng.normal(1.0, 0.07)) for t in dim_geography.territory_key for y in ("FY24", "FY25", "FY26")}
for t in dim_geography.territory_key:
    tm = terr_month.loc[t]
    fy24_avg = tm[tm.index < "2024-04-01"].mean()
    for m in pd.period_range("2023-04", "2026-03", freq="M").to_timestamp():
        cal = m.month
        seas = MONTH_FACTOR[cal]
        if m < pd.Timestamp("2024-04-01"):
            base = fy24_avg * 1.05                                     # first year: plan from history
        else:
            ly = tm.get(m - pd.DateOffset(years=1), fy24_avg)
            base = ly * (1.18 if m < pd.Timestamp("2025-04-01") else 1.15)
        target = base * (seas if m < pd.Timestamp("2024-04-01") else 1.0)
        q_end = m.month in (3, 6, 9, 12)
        target *= 1.12 if q_end else 0.96
        # planning is never exact: each territory's plan is a bit high or low for the year
        target *= plan_bias[(t, fy(m))] * rng.normal(1.0, 0.04)
        # owner of the territory on the 15th of the month
        rep_key, _ = rep_on(t, m + pd.Timedelta(days=14))
        tgts.append({"month_start": m.date(), "rep_key": rep_key, "territory_key": t,
                     "target_net_sales": int(round(target, -3))})
fact_targets = pd.DataFrame(tgts)

# --------------------------------------------------------------------------
# Save
# --------------------------------------------------------------------------
dim_sales_rep = dim_sales_rep.drop(columns="skill_x")
dim_customer = dim_customer.drop(columns="size_x")
dim_date = dim_date.drop(columns="date").assign(date=dates.date)[["date_key", "date"] + [c for c in dim_date.columns if c not in ("date_key", "date")]]
dim_date["month_start"] = dim_date["month_start"].dt.date

tables = {"dim_date": dim_date, "dim_product": dim_product, "dim_geography": dim_geography,
          "dim_sales_rep": dim_sales_rep, "dim_customer": dim_customer,
          "fact_sales": fact_sales, "fact_targets": fact_targets}
for name, df in tables.items():
    df.to_csv(OUT / f"{name}.csv", index=False)
    print(f"{name:<15} {len(df):>8,} rows")
