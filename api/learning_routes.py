from flask import Blueprint, jsonify, request
import json, pathlib
from routing_sim.engine.controller import get_controller

learning_bp = Blueprint("learning", __name__)
DATA = pathlib.Path(__file__).parent.parent / "data"
ctl = get_controller()


@learning_bp.get("/lessons")
def lessons():
    files = sorted((DATA / "lessons").glob("*.json"))
    return jsonify([json.loads(f.read_text()) for f in files])


@learning_bp.get("/challenges")
def challenges():
    return jsonify(json.loads((DATA / "challenges.json").read_text()))


@learning_bp.post("/verify")
def verify():
    """Verify a challenge against current topology."""
    payload = request.json or {}
    tid = payload.get("topology")
    challenge_id = payload.get("challenge")

    if not tid or not challenge_id:
        return jsonify({"ok": False, "error": "Missing topology or challenge id"}), 400

    topo = ctl.topologies.get(tid)
    if not topo:
        return jsonify({"ok": False, "error": "Topology not found"}), 404

    checks = []

    def check(name, passed, detail=""):
        checks.append({"name": name, "passed": bool(passed), "detail": detail})

    if challenge_id == "c1":
        check("At least 3 routers", len(topo.routers) >= 3,
              f"{len(topo.routers)} routers found")
        rip_routes = sum(
            1 for r in topo.routers.values()
            for e in r.table.entries.values() if e.protocol == "RIP"
        )
        check("RIP ran", rip_routes > 0, f"{rip_routes} RIP routes installed")

    elif challenge_id == "c2":
        check("At least 4 routers", len(topo.routers) >= 4)
        ospf_routes = sum(
            1 for r in topo.routers.values()
            for e in r.table.entries.values() if e.protocol == "OSPF"
        )
        check("OSPF ran", ospf_routes > 0, f"{ospf_routes} OSPF routes")

    elif challenge_id == "c3":
        check("At least 2 alternative paths",
              len(topo.links) >= len(topo.routers))
        protocols = {e.protocol for r in topo.routers.values()
                     for e in r.table.entries.values() if e.protocol != "Connected"}
        check("A dynamic protocol is active", len(protocols) > 0,
              f"Protocols: {protocols}")

    elif challenge_id == "c4":
        down_links = [l.id for l in topo.links.values() if l.status == "down"]
        check("At least one link down", len(down_links) > 0)
        dynamic_routes = sum(
            1 for r in topo.routers.values()
            for e in r.table.entries.values() if e.protocol != "Connected"
        )
        check("Routes still learned after failure", dynamic_routes > 0)

    elif challenge_id == "c5":
        rip_present = any(
            e.protocol == "RIP" for r in topo.routers.values()
            for e in r.table.entries.values()
        )
        ospf_present = any(
            e.protocol == "OSPF" for r in topo.routers.values()
            for e in r.table.entries.values()
        )
        check("Both RIP and OSPF routes present",
              rip_present and ospf_present,
              f"RIP={rip_present} OSPF={ospf_present}")

    passed_all = all(c["passed"] for c in checks)
    return jsonify({"ok": True, "passed": passed_all, "checks": checks})