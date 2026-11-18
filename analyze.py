#!/usr/bin/env python3
"""Build plots from measured sender, receiver and s1 flow-counter CSV files.

No fallback/example measurements are silently inserted. Rows are joined by run_id.
"""
import argparse, csv, os, math
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

def read_csv(path):
    with open(path, newline="") as f:
        return list(csv.DictReader(f))

def as_float(row, *keys, default=None):
    for k in keys:
        v = row.get(k)
        if v not in (None, ""):
            return float(v)
    return default

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--app-dir", default="app")
    ap.add_argument("--sdn-csv", default="results/sdn_measurements.csv")
    ap.add_argument("--outdir", default="graphs")
    args=ap.parse_args()
    send=read_csv(os.path.join(args.app_dir,"sender.csv"))
    recv=read_csv(os.path.join(args.app_dir,"receiver.csv"))
    sdn=read_csv(args.sdn_csv)
    sm={r["experiment_id"]:r for r in send}
    rm={r["experiment_id"]:r for r in recv}
    dm={r["run_id"]:r for r in sdn}
    common=sorted(set(sm)&set(rm)&set(dm), key=lambda x: as_float(sm[x],"target_rate_mbps",default=0))
    if not common:
        raise SystemExit("No matching run IDs found across sender.csv, receiver.csv and SDN CSV.")
    rows=[]
    for rid in common:
        s,r,d=sm[rid],rm[rid],dm[rid]
        sent=as_float(s,"packets_sent",default=0)
        received=as_float(r,"packets_received",default=0)
        duration=as_float(s,"duration_seconds","duration_sec",default=0)
        app_bytes=as_float(r,"bytes_received",default=0)
        sdn_bytes=as_float(d,"sdn_bytes",default=0)
        sdn_packets=as_float(d,"sdn_packets",default=0)
        sdn_duration=as_float(d,"duration_seconds",default=duration)
        if duration<=0 or sdn_duration<=0: continue
        rate=as_float(s,"target_rate_mbps",default=0)
        rows.append(dict(run_id=rid, rate=rate, sent=sent, received=received,
            loss=max(0,(sent-received)/sent*100) if sent else 0,
            app_mbps=app_bytes*8/duration/1e6,
            sdn_mbps=sdn_bytes*8/sdn_duration/1e6,
            sdn_packets=sdn_packets, sdn_bytes=sdn_bytes))
    if not rows: raise SystemExit("Matching runs have invalid durations.")
    os.makedirs(args.outdir,exist_ok=True)
    with open(os.path.join(args.outdir,"combined_results.csv"),"w",newline="") as f:
        w=csv.DictWriter(f,fieldnames=rows[0].keys()); w.writeheader(); w.writerows(rows)
    rates=[x["rate"] for x in rows]
    def save(name,title,ylabel,series):
        fig,ax=plt.subplots(figsize=(8,5),dpi=180)
        for label,vals,style in series: ax.plot(rates,vals,marker="o",linewidth=2,label=label,linestyle=style)
        ax.set_xlabel("Offered UDP rate (Mbps)"); ax.set_ylabel(ylabel); ax.set_title(title)
        ax.grid(True,alpha=.3); ax.legend(); fig.tight_layout()
        fig.savefig(os.path.join(args.outdir,name)); plt.close(fig)
    save("graph1_traffic_vs_packet_loss.png","Traffic load vs application packet loss","Packet loss (%)",
         [("Application loss",[x["loss"] for x in rows],"-")])
    save("graph2_traffic_vs_app_throughput.png","Traffic load vs application goodput","Application goodput (Mbps)",
         [("Application goodput",[x["app_mbps"] for x in rows],"-"),("Offered rate",rates,":")])
    save("graph3_traffic_vs_sdn_throughput.png","Traffic load vs SDN ingress throughput","SDN throughput at s1 (Mbps)",
         [("SDN s1 throughput",[x["sdn_mbps"] for x in rows],"-"),("Offered rate",rates,":")])
    save("graph4_app_vs_sdn_throughput.png","Application goodput vs SDN ingress throughput","Throughput (Mbps)",
         [("Application payload goodput",[x["app_mbps"] for x in rows],"-"),("SDN s1 flow bytes",[x["sdn_mbps"] for x in rows],"--")])
    print("Measured run summary")
    print("Run ID | Offered Mbps | Sent | Received | Loss % | App Mbps | SDN packets | SDN Mbps")
    for x in rows:
        print(f'{x["run_id"]} | {x["rate"]:.2f} | {int(x["sent"])} | {int(x["received"])} | {x["loss"]:.2f} | {x["app_mbps"]:.3f} | {int(x["sdn_packets"])} | {x["sdn_mbps"]:.3f}')
    print(f"\nWrote combined_results.csv and 4 graphs to {args.outdir}/")
    print("Note: SDN flow byte counters include packet headers; application goodput counts received UDP datagram bytes.")
if __name__=="__main__": main()
