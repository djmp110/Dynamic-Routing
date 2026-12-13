"""Failure injection helpers."""
from ..models.topology import Topology


def set_link_status(topo: Topology, link_id: str, status: str) -> bool:
    if link_id not in topo.links:
        return False
    topo.links[link_id].status = status
    return True


def set_router_status(topo: Topology, router_id: str, status: str) -> bool:
    if router_id not in topo.routers:
        return False
    topo.routers[router_id].status = status
    return True


def set_interface_status(topo: Topology, router_id: str, iface_name: str, status: str) -> bool:
    r = topo.routers.get(router_id)
    if not r or iface_name not in r.interfaces:
        return False
    r.interfaces[iface_name].status = status
    return True


def bump_link_cost(topo: Topology, link_id: str, cost: int) -> bool:
    if link_id not in topo.links:
        return False
    topo.links[link_id].cost = cost
    return True