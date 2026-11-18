#!/usr/bin/env python3
"""Convert before/after `ovs-ofctl dump-flows s1` snapshots into an SDN CSV row."""
import argparse,csv,os,re
def counters(path):
    total_p=total_b=0
    with open(path,errors="replace") as f:
        for line in f:
            if "udp" not in line or "tp_dst=5001" not in line: continue
            pm=re.search(r"n_packets=(\d+)",line)
            bm=re.search(r"n_bytes=(\d+)",line)
            if pm and bm:
                total_p+=int(pm.group(1)); total_b+=int(bm.group(1))
    return total_p,total_b
def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--run-id",required=True)
    ap.add_argument("--before",required=True)
    ap.add_argument("--after",required=True)
    ap.add_argument("--duration",type=float,required=True,help="sender duration in seconds")
    ap.add_argument("--out",default="results/sdn_measurements.csv")
    a=ap.parse_args()
    p0,b0=counters(a.before); p1,b1=counters(a.after)
    packets=max(0,p1-p0); byte_count=max(0,b1-b0)
    if packets==0 and byte_count==0:
        raise SystemExit("No matching UDP flow counters found. Check OpenFlow13 dump and tp_dst=5001.")
    os.makedirs(os.path.dirname(os.path.abspath(a.out)),exist_ok=True)
    exists=os.path.exists(a.out) and os.path.getsize(a.out)>0
    with open(a.out,"a",newline="") as f:
        fields=["run_id","sdn_packets","sdn_bytes","duration_seconds","sdn_throughput_mbps"]
        w=csv.DictWriter(f,fieldnames=fields)
        if not exists:w.writeheader()
        w.writerow(dict(run_id=a.run_id,sdn_packets=packets,sdn_bytes=byte_count,
            duration_seconds=round(a.duration,3),
            sdn_throughput_mbps=round(byte_count*8/a.duration/1e6,4)))
    print(f"{a.run_id}: s1 delta packets={packets}, bytes={byte_count}, throughput={byte_count*8/a.duration/1e6:.3f} Mbps")
if __name__=="__main__":main()
