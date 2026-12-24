from generate_data import build_dataset
data = build_dataset()

from collections import defaultdict

clusters = {x["cluster_id"]: x for x in data["clusters"]}
stores = {x["store_id"]: (x["store_name"], clusters[x["cluster_id"]]["cluster_name"], clusters[x["cluster_id"]]["city"]) for x in data["dark_stores"]}
categories = {x["category_id"]: x["category_name"] for x in data["categories"]}
orders = data["orders"]

def day_part(hour):
    if 6 <= hour <= 10:
        return "Morning"
    elif 11 <= hour <= 15:
        return "Afternoon"
    elif 16 <= hour <= 20:
        return "Evening"
    else:
        return "Late night"

print("TASK 1 — DAY PARTS")
for h in [6, 10, 11, 15, 16, 20, 21, 23]:
    print("hour {}: {}".format(h, day_part(h)))
print("stored day_part mismatches:", sum(1 for o in orders if o["day_part"] != day_part(o["order_hour"])))

print("\nTASK 2 — LOOKUPS AND STORE COVERAGE")
used_stores = set()
for o in orders:
    used_stores.add(o["store_id"])
for sid, details in stores.items():
    if sid not in used_stores:
        print("no-order store:", sid, details[0], details[1], details[2])
print("total orders:", len(orders))

def segment_stats(rows):
    n = len(rows)
    if n == 0:
        return (0, 0.0, 0.0, 0.0, None)
    vals = [r["delivery_minutes"] for r in rows]
    compliant = sum(1 for v in vals if v <= 10)
    mean = sum(vals) / n
    variance = sum((v - mean) ** 2 for v in vals) / n
    freq = {}
    for v in vals:
        freq[v] = freq.get(v, 0) + 1
    max_freq = max(freq.values())
    mode = min(v for v, count in freq.items() if count == max_freq)
    return (n, round(100.0 * compliant / n, 1), round(mean, 2), round(variance ** 0.5, 2), mode)

print("\nTASK 3 — ALL-ORDER STATISTICS")
print("all orders (n, compliance_pct, mean_delivery, std_dev, mode):", segment_stats(orders))
print("within_10_min disagreements:", sum(1 for o in orders if (1 if o["delivery_minutes"] <= 10 else 0) != o["within_10_min"]))

by_hour, by_cluster, by_category, by_daypart = defaultdict(list), defaultdict(list), defaultdict(list), defaultdict(list)
by_cell = defaultdict(list)
for o in orders:
    cluster = stores[o["store_id"]][1]
    by_hour[o["order_hour"]].append(o)
    by_cluster[cluster].append(o)
    by_category[categories[o["category_id"]]].append(o)
    by_daypart[o["day_part"]].append(o)
    by_cell[(cluster, o["day_part"])].append(o)

def print_table(title, groups):python analysis.py
    print("\n" + title)
    print("segment | orders | compliance_pct | mean_delivery | std_dev | mode")
    for key in sorted(groups, key=lambda x: str(x)):
        n, cp, mean, sd, mode = segment_stats(groups[key])
        print("{} | {} | {:.1f} | {:.2f} | {:.2f} | {}".format(key, n, cp, mean, sd, mode))

print_table("TASK 4A — BY HOUR", by_hour)
qualified_hours = [(h, segment_stats(rows)[1]) for h, rows in by_hour.items() if len(rows) >= 100]
print("lowest compliance hour (>=100 orders):", min(qualified_hours, key=lambda x: x[1]))
print("highest compliance hour (>=100 orders):", max(qualified_hours, key=lambda x: x[1]))
print_table("TASK 4B — BY CLUSTER", by_cluster)
print_table("TASK 4C — BY CATEGORY", by_category)
print_table("TASK 4D — BY DAY PART", by_daypart)

print("\nTASK 5 — ALL 32 CLUSTER/DAY-PART CELLS")
print("cluster | day_part | orders | compliance_pct | mean_delivery | std_dev | mode")
for key in sorted(by_cell):
    n, cp, mean, sd, mode = segment_stats(by_cell[key])
    print("{} | {} | {} | {:.1f} | {:.2f} | {:.2f} | {}".format(key[0], key[1], n, cp, mean, sd, mode))
qualifying = [(key, rows) for key, rows in by_cell.items() if len(rows) >= 100]
ranked = sorted(qualifying, key=lambda item: (segment_stats(item[1])[1], item[0]))[:3]
print("qualifying cells:", len(qualifying))
patterns = [key for key, rows in ranked]
for rank, (key, rows) in enumerate(ranked, 1):
    cp = segment_stats(rows)[1]
    late = sum(1 for o in rows if o["delivery_minutes"] > 10)
    print("BOTTLENECK {} | {} | orders={} | compliance_pct={:.1f} | late_orders={}".format(rank, key, len(rows), cp, late))
nonqual = [(key, rows) for key, rows in by_cell.items() if len(rows) < 100]
if nonqual:
    key, rows = min(nonqual, key=lambda item: (segment_stats(item[1])[1], item[0]))
    print("lowest non-qualifying cell:", key, "orders=", len(rows), "compliance_pct=", segment_stats(rows)[1])

print("\nTASK 7 — STAGE AND CATEGORY TESTS")
all_pick = sum(o["pick_minutes"] for o in orders) / len(orders)
all_ride = sum(o["ride_minutes"] for o in orders) / len(orders)
pattern_details = []
for rank, key in enumerate(patterns, 1):
    rows = by_cell[key]
    pick_mean = sum(o["pick_minutes"] for o in rows) / len(rows)
    ride_mean = sum(o["ride_minutes"] for o in rows) / len(rows)
    pick_excess, ride_excess = pick_mean - all_pick, ride_mean - all_ride
    if pick_excess >= 0.5 and pick_excess > ride_excess:
        stage = "picking"
    elif ride_excess >= 0.5 and ride_excess > pick_excess:
        stage = "riding"
    else:
        stage = "neither"
    cell_cp = segment_stats(rows)[1]
    print("PATTERN {} {} | mean_pick={:.2f} (excess {:+.2f}) | mean_ride={:.2f} (excess {:+.2f}) | slow_stage={}".format(rank, key, pick_mean, pick_excess, ride_mean, ride_excess, stage))
    cat_groups = defaultdict(list)
    for o in rows:
        cat_groups[categories[o["category_id"]]].append(o)
    driven = False
    responsible = None
    for cat, cat_rows in sorted(cat_groups.items()):
        if len(cat_rows) >= 20:
            cat_cp = segment_stats(cat_rows)[1]
            gap = cell_cp - cat_cp
            print("  category {} | orders={} | compliance={:.1f}% | gap={:.1f} pp".format(cat, len(cat_rows), cat_cp, gap))
            if gap >= 20:
                driven = True
                responsible = (cat, cat_rows)
    print("  category-driven:", "yes" if driven else "no")
    if responsible:
        cat, cat_rows = responsible
        other_rows = [o for o in rows if categories[o["category_id"]] != cat]
        print("  responsible category pick mean={:.2f}; other cell orders pick mean={:.2f}".format(sum(o["pick_minutes"] for o in cat_rows)/len(cat_rows), sum(o["pick_minutes"] for o in other_rows)/len(other_rows)))
    pattern_details.append({"rank":rank,"key":key,"rows":rows,"stage":stage,"category_driven":driven,"pick_excess":pick_excess,"ride_excess":ride_excess,"responsible":responsible})

print("\nTASK 8 — WEEKLY DECLINE BY CITY")
for city in sorted(set(v[2] for v in stores.values())):
    city_orders = [o for o in orders if stores[o["store_id"]][2] == city]
    outside = [o for o in city_orders if (stores[o["store_id"]][1], o["day_part"]) not in patterns]
    def period(rows, weeks):
        subset = [o for o in rows if o["order_week"] in weeks]
        return len(subset), segment_stats(subset)[1]
    a, b = period(city_orders, [1,2]), period(city_orders, [7,8])
    x, y = period(outside, [1,2]), period(outside, [7,8])
    print("{} all: weeks1-2={} orders, {:.1f}% | weeks7-8={} orders, {:.1f}% | fall={:.1f} pp".format(city,a[0],a[1],b[0],b[1],a[1]-b[1]))
    print("{} outside patterns: weeks1-2={} orders, {:.1f}% | weeks7-8={} orders, {:.1f}% | fall={:.1f} pp".format(city,x[0],x[1],y[0],y[1],x[1]-y[1]))

print("\nRECONCILIATION VALUES FOR SQL C5/C9")
for detail in pattern_details:
    rows=detail["rows"]
    print("{} | orders={} | compliance={:.1f}% | late_orders={}".format(detail["key"],len(rows),segment_stats(rows)[1],sum(1 for o in rows if o["delivery_minutes"]>10)))
