from dataclasses import dataclass

@dataclass
class Link:
    id: str
    a: str            # node id
    b: str            # node id
    a_iface: str      # interface name on a
    b_iface: str      # interface name on b
    cost: int = 1     # OSPF/static cost
    bandwidth: int = 100   # Mbps
    delay: int = 10        # ms (used by EIGRP)
    status: str = "up"     # "up" | "down"