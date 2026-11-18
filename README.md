# Bandwidth Meter and Traffic Analyzer

A UDP traffic measurement project using Mininet, Open vSwitch, OpenFlow 1.3 and an OS-Ken SDN controller.

## What it demonstrates
- UDP traffic generation with sequence numbers and a sender end marker.
- Application-side sent/received packet counts, packet loss and goodput.
- SDN flow counters collected at **s1 ingress** (counted once, not summed across switches).
- Comparison of application payload throughput with SDN flow throughput.
- A redundant two-path topology and controller-installed backup forwarding rules after the primary `s1-s2` link fails.

## Repository layout
- `app/udp_sender.py`, `app/udp_receiver.py`: measurement endpoints; CSV defaults are saved beside the scripts.
- `controller/controller.py`: OpenFlow 1.3 forwarding, flow polling and failover logic.
- `mininet/topology.py`: six-switch, three-host fault-tolerant topology.
- `tools/collect_sdn.py`: computes s1 flow-counter deltas from before/after snapshots.
- `analyze.py`: joins matching sender, receiver and SDN CSV rows and generates four plots.

