import tkinter as tk
import networkx as nx

from config import TRUCK_COLORS


# VALIDACIÓN DEL PROBLEMA
def validate_problem(app):
    e = []
    if app.graph is None:
        e.append("Carga un archivo .graphml primero")
    if not app.cargo_types:
        e.append("Define al menos un tipo de mercancía")
    if not app.delivery_nodes:
        e.append("Define al menos un punto de entrega")
    if not app.pickup_nodes:
        e.append("Define al menos un punto de recogida")
    if not app.depots:
        e.append("Define al menos un depósito")
    if not any(d.get("trucks") for d in app.depots):
        e.append("Define al menos un vehículo")
    dt   = {n["cargo_type"] for n in app.delivery_nodes}
    pt   = {n["cargo_type"] for n in app.pickup_nodes}
    miss = dt - pt
    if miss:
        e.append(f"Sin punto de recogida para: {', '.join(miss)}")
    return e


# CONSEGUIR PARÁMETROS
def collect_params(app):
    dep_ids = [d["node_id"] for d in app.depots]
    del_ids = [n["node_id"] for n in app.delivery_nodes]
    pck_ids = [n["node_id"] for n in app.pickup_nodes]
    seen, all_nodes = set(), []
    for nid in dep_ids + del_ids + pck_ids:
        if nid not in seen:
            seen.add(nid)
            all_nodes.append(nid)
    trucks = []
    for depot in app.depots:
        for truck in depot.get("trucks", []):
            trucks.append({
                "name":      truck.get("name_var",
                             tk.StringVar(value="?")).get(),
                "depot_id":  depot["node_id"],
                "speed_kmh": int(str(
                    truck.get("vel_var",
                              tk.StringVar(value="60")).get()
                ).strip() or "60"),
                "color": TRUCK_COLORS[len(trucks) % len(TRUCK_COLORS)],
            })
    return {
        "all_nodes":      all_nodes,
        "depots":         dep_ids,
        "delivery_nodes": app.delivery_nodes,
        "pickup_nodes":   app.pickup_nodes,
        "trucks":         trucks,
        "cargo_types":    app.cargo_types,
        "time_limit":     int(str(
            getattr(app, "timelimit_var",
                    tk.StringVar(value="10")).get()
        ).strip() or "10"),
    }


# MATRIZ DE DISTANCIAS
def build_distance_matrix(G, nodes):
    def gid(nid):
        if nid in G:
            return nid
        try:
            v = int(nid)
            if v in G:
                return v
        except:
            pass
        return nid

    gids = [gid(n) for n in nodes]
    n    = len(nodes)
    m    = [[0] * n for _ in range(n)]
    for i, src in enumerate(gids):
        try:
            lens = nx.single_source_dijkstra_path_length(
                G, src, weight="length")
            for j, dst in enumerate(gids):
                if i != j:
                    m[i][j] = int(lens.get(dst, 10_000_000))
        except:
            for j in range(n):
                if i != j:
                    m[i][j] = 10_000_000
    return m


# OR-TOOLS SOLVER
def run_ortools(params, nodes, node_idx, dm):
    from ortools.constraint_solver import pywrapcp, routing_enums_pb2

    trucks         = params["trucks"]
    delivery_nodes = params["delivery_nodes"]
    pickup_nodes   = params["pickup_nodes"]
    time_limit     = params["time_limit"]
    nv = len(trucks)
    if nv == 0:
        return [], list(range(len(delivery_nodes)))

    pbt = {}
    for pn in pickup_nodes:
        pbt.setdefault(pn["cargo_type"], []).append(pn["node_id"])

    depot_ids = list(dict.fromkeys(t["depot_id"] for t in trucks))
    base      = list(depot_ids)
    bidx      = {nid: i for i, nid in enumerate(base)}

    pairs, unserved = [], []
    for di, dn in enumerate(delivery_nodes):
        ct = dn["cargo_type"]
        po = pbt.get(ct, [])
        cv = list(range(nv))
        if not po:
            unserved.append(di)
            continue
        pairs.append((po[0], dn["node_id"], ct, di, cv))

    if not pairs:
        return [], unserved

    ext, pidx = list(base), []
    for (pick_id, del_id, ct, di, cv) in pairs:
        de = len(ext); ext.append(del_id)
        pe = len(ext); ext.append(pick_id)
        pidx.append((pe, de, cv))

    for nid in ext:
        if nid not in node_idx:
            node_idx[nid] = 0

    def e2o(i):
        return node_idx.get(ext[i], 0)

    starts = [bidx[t["depot_id"]] for t in trucks]
    ends   = [bidx[t["depot_id"]] for t in trucks]

    mgr = pywrapcp.RoutingIndexManager(len(ext), nv, starts, ends)
    rtg = pywrapcp.RoutingModel(mgr)

    def dcb(fi, ti):
        return dm[e2o(mgr.IndexToNode(fi))][e2o(mgr.IndexToNode(ti))]

    tc = rtg.RegisterTransitCallback(dcb)
    rtg.SetArcCostEvaluatorOfAllVehicles(tc)

    for pe, de, cv in pidx:
        pr = mgr.NodeToIndex(pe)
        dr = mgr.NodeToIndex(de)
        rtg.AddPickupAndDelivery(pr, dr)
        rtg.solver().Add(rtg.VehicleVar(pr) == rtg.VehicleVar(dr))
        rtg.VehicleVar(dr).SetValues(cv)
        rtg.VehicleVar(pr).SetValues(cv)
        rtg.AddDisjunction([dr], 100_000)

    def make_tcb(spd):
        def tcb(fi, ti):
            d = dm[e2o(mgr.IndexToNode(fi))][e2o(mgr.IndexToNode(ti))]
            return int(d / spd) if spd > 0 else 0
        return tcb

    tcs = []
    for t in trucks:
        spd = max(t.get("speed_kmh", 60) * 1000 / 3600, 0.1)
        tcs.append(rtg.RegisterTransitCallback(make_tcb(spd)))

    rtg.AddDimensionWithVehicleTransits(tcs, 0, 10 * 24 * 3600, True, "Time")
    td = rtg.GetDimensionOrDie("Time")
    td.SetGlobalSpanCostCoefficient(100)

    sp = pywrapcp.DefaultRoutingSearchParameters()
    sp.first_solution_strategy = (
        routing_enums_pb2.FirstSolutionStrategy.PARALLEL_CHEAPEST_INSERTION)
    sp.local_search_metaheuristic = (
        routing_enums_pb2.LocalSearchMetaheuristic.GUIDED_LOCAL_SEARCH)
    sp.time_limit.seconds = time_limit
    sp.log_search         = False

    sol = rtg.SolveWithParameters(sp)
    if not sol:
        return [], list(range(len(delivery_nodes)))

    pickup_map   = {p[0]: p[2] for p in pairs}
    delivery_map = {p[1]: p[2] for p in pairs}
    depot_set    = set(base)

    routes = []
    for vi in range(nv):
        idx, route = rtg.Start(vi), []
        while not rtg.IsEnd(idx):
            rid = ext[mgr.IndexToNode(idx)]
            if not route or route[-1] != rid:
                route.append(rid)
            idx = sol.Value(rtg.NextVar(idx))
        rid = ext[mgr.IndexToNode(idx)]
        if not route or route[-1] != rid:
            route.append(rid)
        if len(route) > 2:
            dist  = sum(
                dm[node_idx.get(a, 0)][node_idx.get(b, 0)]
                for a, b in zip(route[:-1], route[1:]))
            steps = []
            for nid in route:
                if nid in depot_set:
                    steps.append({"type": "depot",    "node": nid, "cargo": None})
                elif nid in pickup_map:
                    steps.append({"type": "pickup",   "node": nid, "cargo": pickup_map[nid]})
                elif nid in delivery_map:
                    steps.append({"type": "delivery", "node": nid, "cargo": delivery_map[nid]})
            routes.append({
                "vehicle":  trucks[vi],
                "node_ids": route,
                "dist_m":   dist,
                "steps":    steps,
            })
    return routes, unserved