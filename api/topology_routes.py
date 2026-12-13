from flask import Blueprint, request, jsonify
from routing_sim.engine.controller import get_controller

topology_bp = Blueprint("topology", __name__)
ctl = get_controller()

@topology_bp.post("/new")
def new_topology():
    tid = ctl.new_topology(request.json.get("name", "Untitled"))
    return jsonify({"id": tid})

@topology_bp.post("/<tid>/router")
def add_router(tid):
    d = request.json
    ctl.add_router(tid, d["id"], d["hostname"], d.get("router_id"))
    return jsonify({"ok": True})

@topology_bp.post("/<tid>/interface")
def add_interface(tid):
    d = request.json
    ctl.add_interface(tid, d["router"], d["name"], d["ip"], d["mask"], d.get("cost", 1))
    return jsonify({"ok": True})

@topology_bp.post("/<tid>/link")
def add_link(tid):
    d = request.json
    ctl.add_link(tid, d["id"], d["a"], d["b"], d["a_iface"], d["b_iface"],
                 d.get("cost", 1), d.get("delay", 10))
    return jsonify({"ok": True})

@topology_bp.post("/<tid>/network")
def add_network(tid):
    d = request.json
    ctl.add_network(tid, d["id"], d["name"], d["ip"], d["mask"],
                    d["router"], d["iface"])
    return jsonify({"ok": True})

@topology_bp.delete("/<tid>/router/<rid>")
def del_router(tid, rid):
    ctl.get(tid).remove_router(rid)
    return jsonify({"ok": True})

@topology_bp.get("/<tid>")
def snapshot(tid):
    return jsonify(ctl.snapshot(tid))