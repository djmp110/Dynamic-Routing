from dataclasses import dataclass, field
from typing import Tuple


@dataclass
class Network:
    """An end network (LAN) attached to a router interface."""
    id: str
    name: str
    ip: str
    mask: str
    attached_to: Tuple[str, str] = ("", "")   # (router_id, iface_name)