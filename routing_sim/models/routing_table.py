from dataclasses import dataclass, field, asdict
from typing import Optional

PROTOCOL_AD = {"Connected": 0, "Static": 1, "EIGRP": 90, "OSPF": 110, "RIP": 120}

@dataclass
class RouteEntry:
    destination: str
    mask: str
    next_hop: str            # "0.0.0.0" for connected
    out_interface: str
    metric: int
    protocol: str            # "Connected" | "Static" | "RIP" | "OSPF" | "EIGRP"
    status: str = "active"   # "active" | "holddown" | "poisoned"
    ad: Optional[int] = None

    def code(self) -> str:
        return {"Connected":"C","Static":"S","RIP":"R","OSPF":"O","EIGRP":"D"}.get(self.protocol, "?")

    def to_dict(self):
        d = asdict(self)
        d["code"] = self.code()
        return d

class RoutingTable:
    def __init__(self, router_id: str):
        self.router_id = router_id
        self.entries: dict[tuple, RouteEntry] = {}   # (dest, mask) -> best entry

    def add(self, entry: RouteEntry):
        key = (entry.destination, entry.mask)
        existing = self.entries.get(key)
        if existing is None:
            self.entries[key] = entry
            return True
        # Prefer: lower AD, then lower metric
        new_ad = entry.ad if entry.ad is not None else PROTOCOL_AD.get(entry.protocol, 255)
        old_ad = existing.ad if existing.ad is not None else PROTOCOL_AD.get(existing.protocol, 255)
        if new_ad < old_ad or (new_ad == old_ad and entry.metric < existing.metric):
            entry.ad = new_ad
            self.entries[key] = entry
            return True
        return False

    def remove(self, dest: str, mask: str, protocol: str):
        key = (dest, mask)
        if key in self.entries and self.entries[key].protocol == protocol:
            del self.entries[key]

    def lookup(self, dest_ip: str) -> RouteEntry | None:
        """Longest-prefix match."""
        best, best_len = None, -1
        for (dest, mask), entry in self.entries.items():
            if entry.status != "active":
                continue
            if ip_in_subnet(dest_ip, dest, mask):
                plen = mask_to_len(mask)
                if plen > best_len:
                    best, best_len = entry, plen
        return best

    def to_list(self):
        return [e.to_dict() for e in self.entries.values()]


def mask_to_len(mask: str) -> int:
    try:
        return sum(bin(int(x)).count('1') for x in mask.split('.'))
    except Exception:
        return 0

def ip_in_subnet(ip: str, network: str, mask: str) -> bool:
    try:
        i = list(map(int, ip.split('.')))
        n = list(map(int, network.split('.')))
        m = list(map(int, mask.split('.')))
        return all((a & b) == (c & b) for a, b, c in zip(i, m, n))
    except Exception:
        return False