# Blinkit Quick-Commerce Delivery Bottleneck Diagnosis

## Setup and reproduction

- Python: 3.13.5 (meets the required Python 3.9+).
- MySQL: install Community Server 8.0 or later and MySQL Workbench. Record your actual server version using `SELECT VERSION();`.
- Run `python generate_data.py` from this folder. It creates `load_data.sql` and prints: tex
{'clusters': 8, 'dark_stores': 17, 'categories': 6, 'orders': 4947}

- In Workbench, execute `schema.sql`, then execute `load_data.sql` with `blinkit_ops` selected. Then run `queries.sql`.
- Run `python analysis.py` from this folder. Paste its complete output under Part B below.

--Dataset self-check
| Check | Expected value |
|---|---:|
| clusters rows | 8 |
| dark_stores rows | 17 |
| categories rows | 6 |
| orders rows | 4947 |
| SUM(delivery_minutes) | 45822 |
| SUM(order_value_inr) | 1826582 |

## Part A

### A1–A3 — Schema, load and totals
The schema has four tables, AUTO_INCREMENT primary keys, and three table-level foreign keys. Each foreign key uses `ON UPDATE CASCADE ON DELETE SET NULL`; the referenced columns are nullable as required. The generated dataset totals are the self-check values above.

### A4a — Missing store references
--text
missing_store_orders = 0


### A4b — Orders per store
| Store ID | Store | Orders |
|---:|---|---:|
| 1 | Andheri West DS-1 | 339 |
| 2 | Bandra West DS-2 | 413 |
| 3 | Colaba DS-3 | 284 |
| 4 | Worli DS-4 | 331 |
| 5 | Vashi DS-5 | 322 |
| 6 | Nerul DS-6 | 267 |
| 7 | Thane West DS-7 | 241 |
| 8 | Mulund DS-8 | 206 |
| 9 | Koramangala DS-9 | 421 |
| 10 | HSR Layout DS-10 | 352 |
| 11 | Whitefield DS-11 | 337 |
| 12 | Marathahalli DS-12 | 309 |
| 13 | Indiranagar DS-13 | 378 |
| 14 | MG Road DS-14 | 308 |
| 15 | Electronic City DS-15 | 242 |
| 16 | Bannerghatta DS-16 | 197 |
| 17 | Thane East Pilot DS-17 | 0 |
Zero-order store: **Thane East Pilot DS-17 (store_id 17)**.

### A4c — COUNT(*) versus COUNT(order_id)
For the zero-order store, a `LEFT JOIN` still produces one preserved store row, so `COUNT(*)` returns 1. `COUNT(o.order_id)` ignores the NULL order_id on that unmatched row and correctly returns 0 actual orders.

### A5 — Transaction and rollback
-sql
START TRANSACTION;
SELECT COUNT(*) FROM orders WHERE store_id=16 AND order_week=8; -- 33
DELETE FROM orders WHERE store_id=16 AND order_week=8;
SELECT COUNT(*) FROM orders; -- 4914
ROLLBACK;
SELECT COUNT(*) FROM orders; -- 4947

The transaction removes exactly 33 matching rows temporarily. `ROLLBACK` restores the original total of 4,947.

## Part B output

The following is the complete unedited output from `python analysis.py`.
 -text
TASK 1 — DAY PARTS
hour 6: Morning
hour 10: Morning
hour 11: Afternoon
hour 15: Afternoon
hour 16: Evening
hour 20: Evening
hour 21: Late night
hour 23: Late night
stored day_part mismatches: 0

TASK 2 — LOOKUPS AND STORE COVERAGE
no-order store: 17 Thane East Pilot DS-17 Thane-Mulund Mumbai
total orders: 4947

TASK 3 — ALL-ORDER STATISTICS
all orders (n, compliance_pct, mean_delivery, std_dev, mode): (4947, 76.7, 9.26, 2.08, 9)
within_10_min disagreements: 0

TASK 4A — BY HOUR
segment | orders | compliance_pct | mean_delivery | std_dev | mode
10 | 222 | 76.6 | 9.35 | 2.04 | 9
11 | 239 | 80.3 | 9.03 | 1.88 | 9
12 | 320 | 79.7 | 9.09 | 1.91 | 8
13 | 363 | 77.7 | 9.08 | 2.02 | 9
14 | 226 | 84.1 | 9.05 | 1.88 | 9
15 | 190 | 81.6 | 9.14 | 1.65 | 9
16 | 255 | 75.3 | 9.45 | 2.37 | 10
17 | 273 | 74.7 | 9.49 | 2.35 | 8
18 | 428 | 72.9 | 9.41 | 2.23 | 9
19 | 559 | 73.2 | 9.43 | 2.25 | 9
20 | 446 | 74.7 | 9.39 | 2.22 | 8
21 | 306 | 75.8 | 9.23 | 1.84 | 9
22 | 170 | 82.9 | 8.99 | 1.77 | 9
23 | 91 | 71.4 | 9.30 | 1.95 | 9
6 | 61 | 77.0 | 8.95 | 1.79 | 9
7 | 116 | 86.2 | 8.84 | 1.60 | 10
8 | 291 | 77.0 | 9.27 | 2.02 | 9
9 | 391 | 73.9 | 9.32 | 2.19 | 9
lowest compliance hour (>=100 orders): (18, 72.9)
highest compliance hour (>=100 orders): (7, 86.2)

TASK 4B — BY CLUSTER
segment | orders | compliance_pct | mean_delivery | std_dev | mode
Andheri-Bandra West | 752 | 52.5 | 10.63 | 2.62 | 10
Electronic City-Bannerghatta | 439 | 80.0 | 9.21 | 1.59 | 9
Indiranagar-CBD | 686 | 89.9 | 8.46 | 1.64 | 9
Koramangala-HSR | 773 | 78.3 | 9.13 | 2.01 | 8
Navi Mumbai | 589 | 82.9 | 9.01 | 1.60 | 9
South Mumbai | 615 | 92.0 | 8.27 | 1.62 | 8
Thane-Mulund | 447 | 75.2 | 9.32 | 1.90 | 9
Whitefield-Marathahalli | 646 | 67.2 | 9.85 | 2.08 | 9

TASK 4C — BY CATEGORY
segment | orders | compliance_pct | mean_delivery | std_dev | mode
Dairy and Eggs | 923 | 77.4 | 9.24 | 2.03 | 9
Fresh Produce | 1158 | 73.1 | 9.41 | 2.21 | 9
Home and Cleaning | 552 | 77.0 | 9.36 | 2.08 | 9
Personal Care | 523 | 80.7 | 9.10 | 2.01 | 9
Snacks and Beverages | 1012 | 78.3 | 9.11 | 2.09 | 9
Staples and Grains | 779 | 76.0 | 9.31 | 1.96 | 9

TASK 4D — BY DAY PART
segment | orders | compliance_pct | mean_delivery | std_dev | mode
Afternoon | 1338 | 80.3 | 9.08 | 1.90 | 9
Evening | 1961 | 73.9 | 9.43 | 2.27 | 9
Late night | 567 | 77.2 | 9.17 | 1.84 | 9
Morning | 1081 | 76.8 | 9.24 | 2.04 | 9

TASK 5 — ALL 32 CLUSTER/DAY-PART CELLS
cluster | day_part | orders | compliance_pct | mean_delivery | std_dev | mode
Andheri-Bandra West | Afternoon | 205 | 82.0 | 9.12 | 1.68 | 10
Andheri-Bandra West | Evening | 294 | 9.2 | 13.04 | 1.83 | 13
Andheri-Bandra West | Late night | 87 | 79.3 | 9.14 | 1.72 | 9
Andheri-Bandra West | Morning | 166 | 78.9 | 9.00 | 1.77 | 9
Electronic City-Bannerghatta | Afternoon | 125 | 76.0 | 9.34 | 1.63 | 9
Electronic City-Bannerghatta | Evening | 181 | 81.8 | 9.10 | 1.58 | 9
Electronic City-Bannerghatta | Late night | 54 | 79.6 | 9.24 | 1.43 | 9
Electronic City-Bannerghatta | Morning | 79 | 82.3 | 9.22 | 1.65 | 9
Indiranagar-CBD | Afternoon | 177 | 91.0 | 8.55 | 1.62 | 9
Indiranagar-CBD | Evening | 271 | 89.7 | 8.45 | 1.66 | 8
Indiranagar-CBD | Late night | 82 | 84.1 | 8.61 | 1.77 | 8
Indiranagar-CBD | Morning | 156 | 92.3 | 8.29 | 1.54 | 8
Koramangala-HSR | Afternoon | 214 | 59.8 | 9.99 | 2.58 | 8
Koramangala-HSR | Evening | 293 | 83.6 | 8.78 | 1.73 | 8
Koramangala-HSR | Late night | 94 | 85.1 | 8.94 | 1.43 | 8
Koramangala-HSR | Morning | 172 | 88.4 | 8.79 | 1.53 | 9
Navi Mumbai | Afternoon | 158 | 80.4 | 9.17 | 1.61 | 8
Navi Mumbai | Evening | 238 | 82.8 | 8.96 | 1.60 | 9
Navi Mumbai | Late night | 71 | 85.9 | 8.72 | 1.65 | 9
Navi Mumbai | Morning | 122 | 84.4 | 9.07 | 1.50 | 9
South Mumbai | Afternoon | 174 | 94.8 | 8.10 | 1.60 | 8
South Mumbai | Evening | 260 | 91.9 | 8.26 | 1.59 | 8
South Mumbai | Late night | 56 | 91.1 | 8.45 | 1.55 | 9
South Mumbai | Morning | 125 | 88.8 | 8.46 | 1.71 | 9
Thane-Mulund | Afternoon | 111 | 82.9 | 8.98 | 1.67 | 9
Thane-Mulund | Evening | 177 | 85.3 | 8.90 | 1.61 | 9
Thane-Mulund | Late night | 49 | 10.2 | 12.08 | 1.64 | 11
Thane-Mulund | Morning | 110 | 80.0 | 9.11 | 1.60 | 9
Whitefield-Marathahalli | Afternoon | 174 | 79.3 | 9.22 | 1.63 | 9
Whitefield-Marathahalli | Evening | 247 | 81.0 | 9.26 | 1.57 | 10
Whitefield-Marathahalli | Late night | 74 | 81.1 | 9.09 | 1.47 | 9
Whitefield-Marathahalli | Morning | 151 | 23.8 | 11.90 | 2.22 | 12
qualifying cells: 23
BOTTLENECK 1 | ('Andheri-Bandra West', 'Evening') | orders=294 | compliance_pct=9.2 | late_orders=267
BOTTLENECK 2 | ('Whitefield-Marathahalli', 'Morning') | orders=151 | compliance_pct=23.8 | late_orders=115
BOTTLENECK 3 | ('Koramangala-HSR', 'Afternoon') | orders=214 | compliance_pct=59.8 | late_orders=86
lowest non-qualifying cell: ('Thane-Mulund', 'Late night') orders= 49 compliance_pct= 10.2

TASK 7 — STAGE AND CATEGORY TESTS
PATTERN 1 ('Andheri-Bandra West', 'Evening') | mean_pick=7.59 (excess +3.73) | mean_ride=5.45 (excess +0.05) | slow_stage=picking
  category Dairy and Eggs | orders=46 | compliance=6.5% | gap=2.7 pp
  category Fresh Produce | orders=71 | compliance=9.9% | gap=-0.7 pp
  category Home and Cleaning | orders=36 | compliance=13.9% | gap=-4.7 pp
  category Personal Care | orders=36 | compliance=11.1% | gap=-1.9 pp
  category Snacks and Beverages | orders=61 | compliance=6.6% | gap=2.6 pp
  category Staples and Grains | orders=44 | compliance=9.1% | gap=0.1 pp
  category-driven: no
PATTERN 2 ('Whitefield-Marathahalli', 'Morning') | mean_pick=3.58 (excess -0.28) | mean_ride=8.32 (excess +2.92) | slow_stage=riding
  category Dairy and Eggs | orders=34 | compliance=20.6% | gap=3.2 pp
  category Fresh Produce | orders=37 | compliance=29.7% | gap=-5.9 pp
  category Snacks and Beverages | orders=34 | compliance=20.6% | gap=3.2 pp
  category-driven: no
PATTERN 3 ('Koramangala-HSR', 'Afternoon') | mean_pick=4.83 (excess +0.97) | mean_ride=5.16 (excess -0.25) | slow_stage=picking
  category Dairy and Eggs | orders=32 | compliance=90.6% | gap=-30.8 pp
  category Fresh Produce | orders=71 | compliance=8.5% | gap=51.3 pp
  category Home and Cleaning | orders=25 | compliance=76.0% | gap=-16.2 pp
  category Personal Care | orders=20 | compliance=95.0% | gap=-35.2 pp
  category Snacks and Beverages | orders=42 | compliance=88.1% | gap=-28.3 pp
  category Staples and Grains | orders=24 | compliance=75.0% | gap=-15.2 pp
  category-driven: yes
  responsible category pick mean=7.52; other cell orders pick mean=3.49

TASK 8 — WEEKLY DECLINE BY CITY
Bengaluru all: weeks1-2=562 orders, 84.9% | weeks7-8=698 orders, 72.6% | fall=12.3 pp
Bengaluru outside patterns: weeks1-2=475 orders, 89.1% | weeks7-8=590 orders, 78.0% | fall=11.1 pp
Mumbai all: weeks1-2=574 orders, 80.8% | weeks7-8=639 orders, 66.7% | fall=14.1 pp
Mumbai outside patterns: weeks1-2=512 orders, 87.7% | weeks7-8=547 orders, 77.5% | fall=10.2 pp

RECONCILIATION VALUES FOR SQL C5/C9
('Andheri-Bandra West', 'Evening') | orders=294 | compliance=9.2% | late_orders=267
('Whitefield-Marathahalli', 'Morning') | orders=151 | compliance=23.8% | late_orders=115
('Koramangala-HSR', 'Afternoon') | orders=214 | compliance=59.8% | late_orders=86

## Part C

**Reference output note:** the tables below are computed from the deterministic generator data, not copied from a live MySQL result grid. Execute each labelled query in `queries.sql` and verify exact agreement in Workbench.

### -- C1 — By city

| Segment | Orders | Compliance % | Avg delivery minutes |
|---|---:|---:|---:|
| Bengaluru | 2544 | 78.9 | 9.15 |
| Mumbai | 2403 | 74.3 | 9.39 |

### -- C2 — By hour

| Segment | Orders | Compliance % | Avg delivery minutes |
|---|---:|---:|---:|
| 6 | 61 | 77.0 | 8.95 |
| 7 | 116 | 86.2 | 8.84 |
| 8 | 291 | 77.0 | 9.27 |
| 9 | 391 | 73.9 | 9.32 |
| 10 | 222 | 76.6 | 9.35 |
| 11 | 239 | 80.3 | 9.03 |
| 12 | 320 | 79.7 | 9.09 |
| 13 | 363 | 77.7 | 9.08 |
| 14 | 226 | 84.1 | 9.05 |
| 15 | 190 | 81.6 | 9.14 |
| 16 | 255 | 75.3 | 9.45 |
| 17 | 273 | 74.7 | 9.49 |
| 18 | 428 | 72.9 | 9.41 |
| 19 | 559 | 73.2 | 9.43 |
| 20 | 446 | 74.7 | 9.39 |
| 21 | 306 | 75.8 | 9.23 |
| 22 | 170 | 82.9 | 8.99 |
| 23 | 91 | 71.4 | 9.30 |

### -- C3 — By cluster

| Segment | Orders | Compliance % | Avg delivery minutes |
|---|---:|---:|---:|
| Andheri-Bandra West | 752 | 52.5 | 10.63 |
| Whitefield-Marathahalli | 646 | 67.2 | 9.85 |
| Thane-Mulund | 447 | 75.2 | 9.32 |
| Koramangala-HSR | 773 | 78.3 | 9.13 |
| Electronic City-Bannerghatta | 439 | 80.0 | 9.21 |
| Navi Mumbai | 589 | 82.9 | 9.01 |
| Indiranagar-CBD | 686 | 89.9 | 8.46 |
| South Mumbai | 615 | 92.0 | 8.27 |

### -- C4 — By category

| Segment | Orders | Compliance % | Avg delivery minutes |
|---|---:|---:|---:|
| Fresh Produce | 1158 | 73.1 | 9.41 |
| Staples and Grains | 779 | 76.0 | 9.31 |
| Home and Cleaning | 552 | 77.0 | 9.36 |
| Dairy and Eggs | 923 | 77.4 | 9.24 |
| Snacks and Beverages | 1012 | 78.3 | 9.11 |
| Personal Care | 523 | 80.7 | 9.10 |

### -- C5 — Three bottleneck patterns

| Rank | Cluster | Day part | Orders | Compliance % |
|---:|---|---|---:|---:|
| 1 | Andheri-Bandra West | Evening | 294 | 9.2 |
| 2 | Whitefield-Marathahalli | Morning | 151 | 23.8 |
| 3 | Koramangala-HSR | Afternoon | 214 | 59.8 |

### -- C6 — Worst cluster in each city

| City | Cluster | Orders | Compliance % |
|---|---|---:|---:|
| Bengaluru | Whitefield-Marathahalli | 646 | 67.2 |
| Mumbai | Andheri-Bandra West | 752 | 52.5 |

### -- C7 — Stores more than 20 percentage points below network

| Store ID | Store | Orders | Compliance % |
|---:|---|---:|---:|
| 1 | Andheri West DS-1 | 339 | 52.2 |
| 2 | Bandra West DS-2 | 413 | 52.8 |

### C8 — Weekly trend

| City | Week | Orders | Compliance % |
|---|---:|---:|---:|
| Bengaluru | 1 | 273 | 85.0 |
| Bengaluru | 2 | 289 | 84.8 |
| Bengaluru | 3 | 296 | 83.1 |
| Bengaluru | 4 | 302 | 78.5 |
| Bengaluru | 5 | 339 | 80.2 |
| Bengaluru | 6 | 347 | 77.2 |
| Bengaluru | 7 | 343 | 72.6 |
| Bengaluru | 8 | 355 | 72.7 |
| Mumbai | 1 | 287 | 83.6 |
| Mumbai | 2 | 287 | 78.0 |
| Mumbai | 3 | 297 | 75.8 |
| Mumbai | 4 | 308 | 75.6 |
| Mumbai | 5 | 288 | 74.7 |
| Mumbai | 6 | 297 | 74.7 |
| Mumbai | 7 | 317 | 62.8 |
| Mumbai | 8 | 322 | 70.5 |

### C9 — Top three sources of late orders

| Cluster | Day part | Late orders | Late order value (INR) |
|---|---|---:|---:|
| Andheri-Bandra West | Evening | 267 | 100062 |
| Whitefield-Marathahalli | Morning | 115 | 39178 |
| Koramangala-HSR | Afternoon | 86 | 28377 |

C9b total late orders: **1155**.

### C10 — Selectivity and composite index

| Column | Distinct values | Selectivity (distinct / 4,947) |
|---|---:|---:|
| order_id | 4947 | 1.0000 |
| store_id | 16 | 0.0032 |
| category_id | 6 | 0.0012 |
| order_hour | 18 | 0.0036 |
| day_part | 4 | 0.0008 |

Lowest selectivity among the requested filter columns is `day_part` (0.0008), so it is a poor stand-alone index because it matches a large share of rows per value. `store_id` (0.0032) and `order_hour` (0.0036) also have low individual selectivity. The composite `(store_id, order_hour)` index is justified by common combined filtering and leftmost-prefix use, not by either column alone.

| Key_name | Seq_in_index | Column_name |
|---|---:|---|
| idx_orders_store_hour | 1 | store_id |
| idx_orders_store_hour | 2 | order_hour |

- `WHERE store_id = 5`: **Yes** — uses the leftmost index prefix.
- `WHERE store_id = 5 AND order_hour = 19`: **Yes** — can use both index columns.
- `WHERE order_hour = 19`: **No** — skips the leftmost `store_id` column.

## D1 — Diagnosis

### Bottleneck pattern table

| Rank | Cluster | City | Day part | Orders | Compliance % | Late orders | Share of all late orders | Slow stage | Category-driven |
|---:|---|---|---|---:|---:|---:|---:|---|---|
| 1 | Andheri-Bandra West | Mumbai | Evening | 294 | 9.2% | 267 | 23.1% | picking | no |
| 2 | Whitefield-Marathahalli | Bengaluru | Morning | 151 | 23.8% | 115 | 10.0% | riding | no |
| 3 | Koramangala-HSR | Bengaluru | Afternoon | 214 | 59.8% | 86 | 7.4% | picking | yes |

### H1 — One slow stage only

- **Hypothesis:** In each of the three bottleneck patterns the delay comes from one stage only.
- **Test:** Part B task 7.
- **Numbers:** Andheri-Bandra West Evening: pick excess +3.73 min, ride excess +0.05 min; Whitefield-Marathahalli Morning: pick excess −0.28 min, ride excess +2.92 min; Koramangala-HSR Afternoon: pick excess +0.97 min, ride excess −0.25 min.
- **Verdict:** Confirmed for all three patterns because exactly one stage excess reaches 0.5 minute in each.
Interpretation: the first and third cells point to in-store picking; the second points to the rider journey.

### H2 — Fresh Produce slow in every cluster

- **Hypothesis:** Fresh Produce orders are slow in every cluster, not in one place only.
- **Test:** `-- D1-H2` in `queries.sql`; excludes Koramangala-HSR Afternoon from both comparison groups.
- **Numbers:**
| Product group | Orders | Compliance % |
|---|---:|---:|
| Fresh Produce | 1,087 | 77.4 |
| All other categories | 3,646 | 77.4 |
- Verdict: Rejected — the difference is 0.0 percentage points, below the 2-point rejection threshold.
Interpretation: the dataset does not support a network-wide Fresh Produce issue once the Koramangala-HSR Afternoon cell is removed.

### H3 — Bottleneck patterns explain the decline

- Hypothesis: The three bottleneck patterns explain the fall in compliance between weeks 1–2 and weeks 7–8 in both cities.
- Test: Part B task 8.
- Numbers: Bengaluru all-orders fall = 12.3 pp; outside-pattern fall = 11.1 pp (1.2 pp disappears). Mumbai all-orders fall = 14.1 pp; outside-pattern fall = 10.2 pp (3.9 pp disappears).
- Verdict: Rejected for both cities because the outside-pattern fall is at least 5 percentage points.
Interpretation: a substantial decline remains outside these three cells, so the three fixes will not address the full city-level trend.

### Diagnosis summary

The three qualifying bottlenecks are Andheri-Bandra West Evening (9.2% compliance; picking), Whitefield-Marathahalli Morning (23.8%; riding), and Koramangala-HSR Afternoon (59.8%; picking, Fresh Produce-driven). Together they contain 659 orders, or 13.3% of all orders, and 468 late orders, or 40.5% of all late orders. The first pattern has a +3.73-minute picking excess, the second a +2.92-minute riding excess, and the third a +0.97-minute picking excess. Fresh Produce in Koramangala-HSR Afternoon has 8.5% compliance versus 59.8% for the cell overall, a 51.3-point gap; its mean pick time is 7.52 minutes versus 3.49 minutes for the other orders in that cell. The H2 network-wide comparison outside that cell does not show a Fresh Produce disadvantage. Both cities also retain a material compliance decline outside the three patterns.

## D2 — Dashboard specification

Dashboard title: **Regional Ops Review**. Exactly four sheets are specified below; this is a text-only specification, as required.

### 1. Weekly compliance by city

Line chart. Dimensions: `order_week` (horizontal axis) and `city` (colour/series). Measure: compliance % (vertical axis). Source: C8.

| City | Week | Orders | Compliance % |
|---|---:|---:|---:|
| Bengaluru | 1 | 273 | 85.0 |
| Bengaluru | 2 | 289 | 84.8 |
| Bengaluru | 3 | 296 | 83.1 |
| Bengaluru | 4 | 302 | 78.5 |
| Bengaluru | 5 | 339 | 80.2 |
| Bengaluru | 6 | 347 | 77.2 |
| Bengaluru | 7 | 343 | 72.6 |
| Bengaluru | 8 | 355 | 72.7 |
| Mumbai | 1 | 287 | 83.6 |
| Mumbai | 2 | 287 | 78.0 |
| Mumbai | 3 | 297 | 75.8 |
| Mumbai | 4 | 308 | 75.6 |
| Mumbai | 5 | 288 | 74.7 |
| Mumbai | 6 | 297 | 74.7 |
| Mumbai | 7 | 317 | 62.8 |
| Mumbai | 8 | 322 | 70.5 |
Conclusion: compliance trends downward across the eight weeks, with the later-week deterioration especially visible in Mumbai.

### 2. Compliance by hour

Bar chart. Dimension: `order_hour` (horizontal axis). Measure: compliance % (vertical axis). Source: C2.

| Hour | Orders | Compliance % |
|---:|---:|---:|
| 6 | 61 | 77.0 |
| 7 | 116 | 86.2 |
| 8 | 291 | 77.0 |
| 9 | 391 | 73.9 |
| 10 | 222 | 76.6 |
| 11 | 239 | 80.3 |
| 12 | 320 | 79.7 |
| 13 | 363 | 77.7 |
| 14 | 226 | 84.1 |
| 15 | 190 | 81.6 |
| 16 | 255 | 75.3 |
| 17 | 273 | 74.7 |
| 18 | 428 | 72.9 |
| 19 | 559 | 73.2 |
| 20 | 446 | 74.7 |
| 21 | 306 | 75.8 |
| 22 | 170 | 82.9 |
| 23 | 91 | 71.4 |
Conclusion: the weakest high-volume hours are 18:00 and 19:00, while hour 7 has the highest compliance among hours with at least 100 orders.

### 3. Cluster by day-part heat map

Heat map. Dimensions: `cluster_name` (rows) and `day_part` (columns). Measure: compliance % (colour intensity); order count is the cell label. Mark cells with fewer than 100 orders. Source: Part B task 5.

| Cluster | Day part | Orders | Compliance % | Mark |


| Andheri-Bandra West | Afternoon | 205 | 82.0 |  |
| Andheri-Bandra West | Evening | 294 | 9.2 |  |
| Andheri-Bandra West | Late night | 87 | 79.3 | LOW N (<100) |
| Andheri-Bandra West | Morning | 166 | 78.9 |  |
| Electronic City-Bannerghatta | Afternoon | 125 | 76.0 |  |
| Electronic City-Bannerghatta | Evening | 181 | 81.8 |  |
| Electronic City-Bannerghatta | Late night | 54 | 79.6 | LOW N (<100) |
| Electronic City-Bannerghatta | Morning | 79 | 82.3 | LOW N (<100) |
| Indiranagar-CBD | Afternoon | 177 | 91.0 |  |
| Indiranagar-CBD | Evening | 271 | 89.7 |  |
| Indiranagar-CBD | Late night | 82 | 84.1 | LOW N (<100) |
| Indiranagar-CBD | Morning | 156 | 92.3 |  |
| Koramangala-HSR | Afternoon | 214 | 59.8 |  |
| Koramangala-HSR | Evening | 293 | 83.6 |  |
| Koramangala-HSR | Late night | 94 | 85.1 | LOW N (<100) |
| Koramangala-HSR | Morning | 172 | 88.4 |  |
| Navi Mumbai | Afternoon | 158 | 80.4 |  |
| Navi Mumbai | Evening | 238 | 82.8 |  |
| Navi Mumbai | Late night | 71 | 85.9 | LOW N (<100) |
| Navi Mumbai | Morning | 122 | 84.4 |  |
| South Mumbai | Afternoon | 174 | 94.8 |  |
| South Mumbai | Evening | 260 | 91.9 |  |
| South Mumbai | Late night | 56 | 91.1 | LOW N (<100) |
| South Mumbai | Morning | 125 | 88.8 |  |
| Thane-Mulund | Afternoon | 111 | 82.9 |  |
| Thane-Mulund | Evening | 177 | 85.3 |  |
| Thane-Mulund | Late night | 49 | 10.2 | LOW N (<100) |
| Thane-Mulund | Morning | 110 | 80.0 |  |
| Whitefield-Marathahalli | Afternoon | 174 | 79.3 |  |
| Whitefield-Marathahalli | Evening | 247 | 81.0 |  |
| Whitefield-Marathahalli | Late night | 74 | 81.1 | LOW N (<100) |
| Whitefield-Marathahalli | Morning | 151 | 23.8 |  |
Conclusion: Andheri-Bandra West Evening and Whitefield-Marathahalli Morning are severe low-compliance cells; Koramangala-HSR Afternoon is another qualifying bottleneck.

### 4. Where the late orders come from

Pie chart. Dimension: bottleneck pattern versus all other cells (segments). Measure: late-order count (slice size) and share of all late orders (label). Source: C9 and C9b.

| Segment | Late orders | Share of all late orders |


| Andheri-Bandra West — Evening | 267 | 23.1% |
| Whitefield-Marathahalli — Morning | 115 | 10.0% |
| Koramangala-HSR — Afternoon | 86 | 7.4% |
| All other cells | 687 | 59.5% |
Conclusion: the three selected cells contribute 40.5% of all late orders despite representing only 13.3% of all orders.

## D3 — Prioritised fixes

Baseline B = compliance outside the three bottleneck patterns = 84.0% (unrounded calculation: 83.978545%). Expected gain = cell orders × (B − cell compliance) ÷ 100, using unrounded values before rounding to whole orders.

| Priority | Target cell | Evidence | Concrete action | Target and expected gain | Effort | Risk | Verification |

| 1 | Andheri-Bandra West — Evening | Picking excess +3.73 min; category-driven: no; compliance 9.2%. | Add a dedicated evening picking/packing lane and rebalance picker staffing to the 16:00–20:00 surge; monitor queue time by store. | Target 84.0%; 294 × (83.9785 − 9.1837) ÷ 100 = **220 orders**. | Medium — staffing and layout changes need a shift pilot. | Extra staffing cost may exceed recovered order value if evening volume falls. | Re-run Part B task 7 and C5; watch cell compliance and mean pick minutes. |
| 2 | Whitefield-Marathahalli — Morning | Riding excess +2.92 min; category-driven: no; compliance 23.8%. | Stage more riders near Whitefield/Marathahalli before the morning peak and review dispatch/radius allocation for 08:00–10:00. | Target 84.0%; 151 × (83.9785 − 23.8411) ÷ 100 = **91 orders**. | Medium — requires rider scheduling and dispatch coordination. | Moving riders may reduce availability in nearby zones. | Re-run Part B task 7 and C5; watch mean ride minutes and cell compliance. |
| 3 | Koramangala-HSR — Afternoon | Picking excess +0.97 min; Fresh Produce compliance 8.5% vs 59.8% cell overall (51.3 pp gap); category-driven: yes. | Create a dedicated Fresh Produce pick path, pre-stage high-turnover produce, and add a quality/availability check before the 11:00–15:00 peak. | Target 84.0%; 214 × (83.9785 − 59.8131) ÷ 100 = **52 orders**. | High — category-specific staging and process changes need coordination. | Pre-staging may increase spoilage or waste if demand forecasts are wrong. | Re-run Part B task 7 and `-- D1-H2`; watch Fresh Produce pick minutes and cell compliance. |

