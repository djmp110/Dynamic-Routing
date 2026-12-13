from dataclasses import dataclass, field

@dataclass
class Interface:
    name: str
    ip: str                       # e.g. "10.0.0.1"
    mask: str                     # e.g. "255.255.255.0"
    network: str = ""             # computed "10.0.0.0"
    cost: int = 1                 # OSPF cost / interface metric
    bandwidth: int = 100          # Mbps
    status: str = "up"            # "up" | "down"
    connected_to: str | None = None   # node id (router or network)

    def __post_init__(self):
        if not self.network:
            self.network = compute_network(self.ip, self.mask)

def compute_network(ip: str, mask: str) -> str:
    try:
        i = list(map(int, ip.split('.')))
        m = list(map(int, mask.split('.')))
        n = [str(a & b) for a, b in zip(i, m)]
        return ".".join(n)
    except Exception:
        return ""