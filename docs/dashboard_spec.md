# Dashboard specification

Audience: the national sales head and four zonal managers.
Questions they need answered in under a minute:

1. Are we on track for the year, and where are we behind?
2. Which zones and reps need attention this month?
3. Are we growing profitably, or buying sales with discounts?

All three pages share the same filters: **financial year**, **zone**, **channel**. Background `#FFF8EC`, cards white with soft pink borders, colours from the pastel palette.

---

## Page 1 · Executive overview

```
┌───────────────┬───────────────┬───────────────┬───────────────┬───────────────┐
│ Net Sales     │ YoY Growth %  │ Target        │ Gross         │ Active        │
│ ₹ Cr          │ (same months) │ Attainment %  │ Margin %      │ Customers     │
├───────────────┴───────────────┴───────────────┼───────────────┴───────────────┤
│ Monthly net sales: this FY vs last FY          │ Net sales and attainment by   │
│ (line, fiscal months Apr → Mar)                │ zone (bar + target marker)    │
├────────────────────────────────────────────────┼───────────────────────────────┤
│ Product-line mix (100% stacked bar by month)   │ Map of states, coloured by    │
│                                                │ net sales                     │
└────────────────────────────────────────────────┴───────────────────────────────┘
```

**Story it should tell:** overall growth, the pre-summer and festive peaks, and which zone is pulling the number down.

## Page 2 · Team vs target

```
┌─────────────────────────────────────────┬──────────────────────────────────────┐
│ Rep leaderboard (table)                 │ Attainment % by month, per zone      │
│ rep · zone · net sales · target ·       │ (heatmap: zones × months, coloured   │
│ attainment % (colour band) · gap        │  on target / close / behind)         │
├─────────────────────────────────────────┼──────────────────────────────────────┤
│ Reps on target (card) · Gap to target   │ Quarter-end push: net sales per day  │
│ (card)                                  │ and discount %, last 10 days vs rest │
└─────────────────────────────────────────┴──────────────────────────────────────┘
```

**Story it should tell:** who is consistently on target, which territories are under-performing (look for reps in their first six months or territories that had a vacancy), and how much of each quarter depends on the last-10-day push.

## Page 3 · Product & channel

```
┌─────────────────────────────────────────┬──────────────────────────────────────┐
│ Product lines: gross margin % vs        │ Channel mix by FY (100% stacked bar) │
│ discount % (scatter, size = net sales)  │ with discount % and margin % table   │
├─────────────────────────────────────────┴──────────────────────────────────────┤
│ Customer Pareto: net sales by customer (bars) + running share (line), 80% line │
└────────────────────────────────────────────────────────────────────────────────┘
```

**Story it should tell:** TVs bring the most sales at the lowest margin; kitchen and audio are small but most profitable; modern trade and e-commerce need deeper discounts than general trade; a small group of large accounts carries half the business.

---

## Measures used

| KPI | Power BI measure | Tableau field |
|---|---|---|
| Net Sales | `Net Sales` | `SUM([net_sales])` |
| YoY Growth % | `YoY Growth %` | `YoY Growth % (FYTD)` |
| Target Attainment % | `Target Attainment %` | `Attainment %` |
| Gross Margin % | `Gross Margin %` | `Gross Margin %` |
| Discount % | `Discount %` | `Discount %` |
| Active Customers | `Active Customers` | `COUNTD([customer_key])` |
| Reps on Target | `Reps on Target` | count of reps with `Attainment Band` = On target |
| Running customer share | `Customer Cumulative Share` | `Running Share of Sales` |
