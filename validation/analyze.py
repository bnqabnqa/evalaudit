import json, math, csv, collections
J = {d["id"]: d for d in map(json.loads, open("validation/judge_terra.jsonl"))}
H = {r["instance_id"]: r for r in csv.DictReader(open("validation/sample_human_labels.csv"))}
def wilson(k, n, z=1.96):
    p = k / n; d = 1 + z * z / n; c = p + z * z / (2 * n); r = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)); return (c - r) / d, (c + r) / d
tp = fn = tn = fp = pe = 0; sev = collections.defaultdict(lambda: [0, 0])
for i, h in H.items():
    v = J[i]["verdict"]
    if v == "parse_error": pe += 1; continue
    flag = v == "underspecified"
    if h["human"] == "pos": tp += flag; fn += (not flag); s = max(float(h["underspecified"]), float(h["false_negative"])); sev[int(s)][0] += flag; sev[int(s)][1] += 1
    else: fp += flag; tn += (not flag)
n = tp + fn + tp * 0 + tn + fp; sens = tp / (tp + fn); spec = tn / (tn + fp)
po = (tp + tn) / n; pe_ = ((tp + fp) * (tp + fn) + (tn + fn) * (tn + fp)) / n ** 2; kappa = (po - pe_) / (1 - pe_)
print(f"parse errors: {pe}; n={n}"); print(f"confusion: flagged&human-pos {tp}, missed human-pos {fn}, flagged&human-neg {fp}, determined&human-neg {tn}")
print(f"sensitivity {sens:.2f} {tuple(round(x,2) for x in wilson(tp, tp+fn))}; specificity {spec:.2f} {tuple(round(x,2) for x in wilson(tn, tn+fp))}; accuracy {po:.2f}; kappa {kappa:.2f}")
print("sensitivity by human severity (max of the two labels):", {k: f"{v[0]}/{v[1]}" for k, v in sorted(sev.items())})
print("PASS" if sens >= .60 and spec >= .70 else "FAIL", "(rule: sensitivity>=0.60 and specificity>=0.70)")
print("overall flag rate of the judge on this balanced sample:", f"{(tp+fp)/n:.2f}")
