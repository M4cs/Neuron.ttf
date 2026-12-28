"""Regenerate compact, full per-part CSV and Markdown tables from one result file."""
from pathlib import Path
import json, csv

out=Path(__file__).resolve().parents[1]/"out"/"pose"
data=json.loads((out/"results.json").read_text(encoding="utf8"))
summary,parts=[],[]
methods=["authored","train_mean","float","int8"]
for key,study in data["tests"].items():
    for split,m in study["eval"].items():
        for method,r in m["methods"].items():
            summary.append({"study":key,"split":split,"method":method,"rows":m["n"],
                "all_px":r["all"]["mean"],"p95_px":r["all"]["p95"],"pck_2":r["all"]["pck2"],
                "body_px":r["body"]["mean"],"relative_body_px":r["relative_body"]["mean"],
                "gear_px":r["gear"]["mean"],"contacts_px":r["contacts"]["mean"],
                "paired_2":r["both_pck2"],"both_hands_near_visible_gear":r["both_near_gear"]})
            for name,s in r["parts"].items():
                parts.append({"study":key,"split":split,"method":method,"landmark":name,**s})
for filename,rows in [("summary.csv",summary),("parts.csv",parts)]:
    with (out/filename).open("w",encoding="utf8",newline="") as f:
        writer=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
text=["# Landmark errors","",
      "Values are mean Euclidean distance in native pixels. Paired accuracy requires both contact points within two pixels in the same scene. Flight uses wing roots. A dash means that the relevant action is absent.", ""]
for key,study in data["tests"].items():
    text += ["## "+key,"",f"The fit uses {study['train']:,} examples and stores {study['model']['bytes']:,} bytes including the calibration and means.","",
             "| Split | Rows | Authored | Train means | Float | Int8 | Int8 contacts | Paired accuracy |",
             "|---|---:|---:|---:|---:|---:|---:|---:|"]
    for split,m in study["eval"].items():
        values=[f"{m['methods'][k]['all']['mean']:.3f}" for k in methods]
        int8=m["methods"]["int8"]
        text.append("| "+" | ".join([split,f"{m['n']:,}",*values,f"{int8['contacts']['mean']:.3f}",f"{int8['both_pck2']:.1%}"])+" |")
    text += ["", "Each part below reports authored / train means / int8 error in that order.", "",
             "| Part | "+" | ".join(study["eval"])+" |", "|---|"+"---:|"*len(study["eval"])]
    for part in data["protocol"]["common"]+[p for pair in data["protocol"]["specific"] for p in pair if p]:
        entries=[]
        for split,m in study["eval"].items():
            if part not in m["methods"]["int8"]["parts"]:
                entries.append("—")
            else:
                entries.append(" / ".join(f"{m['methods'][name]['parts'][part]['mean']:.2f}" for name in ["authored","train_mean","int8"]))
        text.append("| "+" | ".join([part,*entries])+" |")
    text += [""]
(out/"results.md").write_text("\n".join(text)+"\n",encoding="utf8",newline="\n")
print("Saved",len(summary),"split metrics and",len(parts),"part metrics")
