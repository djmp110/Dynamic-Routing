from ..models.topology import Topology
from ..models.routing_table import ip_in_subnet


def _connected_network(router, dst_ip):
    for iface in router.interfaces.values():
        if iface.status == "up" and ip_in_subnet(dst_ip, iface.network, iface.mask):
            return iface
    return None


def _neighbor_via(topo, rid, iface_name):
    for l in topo.links.values():
        if l.status != "up":
            continue
        if l.a == rid and l.a_iface == iface_name:
            return topo.routers.get(l.b)
        if l.b == rid and l.b_iface == iface_name:
            return topo.routers.get(l.a)
    return None


def forward_packet(topo: Topology, src_ip: str, dst_ip: str, max_hops: int = 30):
    src_router = None
    for r in topo.routers.values():
        if r.status != "up":
            continue
        for iface in r.interfaces.values():
            if iface.ip == src_ip:
                src_router = r
                break
        if src_router:
            break

    if src_router is None:
        for n in topo.networks.values():
            if ip_in_subnet(src_ip, n.ip, n.mask):
                src_router = topo.routers.get(n.attached_to[0])
                if src_router:
                    break

    if src_router is None:
        return {"success": False,
                "reason": "Source IP not attached to any router", "hops": []}

    hops = [{
        "router": src_router.id,
        "router_hostname": src_router.hostname,
        "next_hop": None,
        "out_interface": None,
        "protocol": "Connected" if _connected_network(src_router, dst_ip) else None,
        "metric": 0,
    }]

    current = src_router
    for _ in range(max_hops):
        if _connected_network(current, dst_ip):
            return {"success": True, "hops": hops}

        route = current.table.lookup(dst_ip)
        if route is None:
            return {"success": False,
                    "reason": f"No route to {dst_ip} on {current.hostname}",
                    "hops": hops}

        hops[-1]["next_hop"] = route.next_hop
        hops[-1]["out_interface"] = route.out_interface
        hops[-1]["protocol"] = route.protocol
        hops[-1]["metric"] = route.metric

        nbr = _neighbor_via(topo, current.id, route.out_interface)
        if nbr is None or nbr.status != "up":
            return {"success": False,
                    "reason": f"Interface {route.out_interface} on {current.hostname} unreachable",
                    "hops": hops}

        hops.append({
            "router": nbr.id,
            "router_hostname": nbr.hostname,
            "next_hop": None,
            "out_interface": None,
            "protocol": None,
            "metric": 0,
        })
        current = nbr

    return {"success": False, "reason": "Hop limit exceeded", "hops": hops}