import math
import time
import tkinter as tk
import customtkinter as ctk
import networkx as nx

from config import C, FONT, MONO


# RESUMEN DE RUTAS
def show_route_summary(app, routes, show_start=True):
    win = tk.Toplevel(app)
    win.title("Resumen de rutas")
    win.configure(bg=C["bg"])
    win.resizable(True, True)
    app.update_idletasks()
    sw, sh = app.winfo_screenwidth(), app.winfo_screenheight()
    w, h = 520, min(600, 120 + len(routes) * 200)
    win.geometry(f"{w}x{h}+{(sw-w)//2}+{(sh-h)//2}")

    hdr = ctk.CTkFrame(win, fg_color=C["surface"], corner_radius=0,
                       border_color=C["border"], border_width=1)
    hdr.pack(fill="x")
    ctk.CTkLabel(hdr, text="Resumen de rutas calculadas",
                 font=ctk.CTkFont(family=FONT, size=14, weight="bold"),
                 text_color=C["text"]).pack(side="left", padx=20, pady=14)
    if show_start:
        ctk.CTkButton(hdr, text="Iniciar simulación →",
                      command=win.destroy,
                      fg_color=C["accent"], hover_color="#1d4ed8",
                      text_color="#fff",
                      font=ctk.CTkFont(family=FONT, size=12, weight="bold"),
                      corner_radius=6, height=32
                      ).pack(side="right", padx=14, pady=14)
    else:
        ctk.CTkButton(hdr, text="Cerrar",
                      command=win.destroy,
                      fg_color=C["surface"], hover_color=C["panel"],
                      text_color=C["text2"],
                      border_color=C["border2"], border_width=1,
                      font=ctk.CTkFont(family=FONT, size=12),
                      corner_radius=6, height=32
                      ).pack(side="right", padx=14, pady=14)

    scroll = ctk.CTkScrollableFrame(win, fg_color=C["bg"], corner_radius=0)
    scroll.pack(fill="both", expand=True)
    scroll.grid_columnconfigure(0, weight=1)

    for ri, route in enumerate(routes):
        v       = route["vehicle"]
        color   = v["color"]
        steps   = route.get("steps", [])
        dist_km = route["dist_m"] / 1000

        card = ctk.CTkFrame(scroll, fg_color=C["surface"], corner_radius=8,
                            border_color=C["border"], border_width=1)
        card.grid(row=ri, column=0, sticky="ew", padx=16, pady=(8, 0))
        card.grid_columnconfigure(0, weight=1)

        vh = ctk.CTkFrame(card, fg_color=C["panel"], corner_radius=0)
        vh.grid(row=0, column=0, sticky="ew")
        vh.grid_columnconfigure(0, weight=1)
        ctk.CTkLabel(vh, text=f"●  {v['name']}",
                     font=ctk.CTkFont(family=FONT, size=12, weight="bold"),
                     text_color=color
                     ).grid(row=0, column=0, sticky="w", padx=14, pady=8)
        ctk.CTkLabel(vh,
                     text=f"{dist_km:.1f} km  ·  {v.get('speed_kmh', 60)} km/h",
                     font=ctk.CTkFont(family=MONO, size=11),
                     text_color=C["text2"]
                     ).grid(row=0, column=1, sticky="e", padx=14, pady=8)

        action_steps = [s for s in steps if s["type"] != "depot"]
        depot_return = next(
            (s for s in reversed(steps) if s["type"] == "depot"), None)
        if depot_return:
            action_steps = action_steps + [
                {"type": "return", "node": depot_return["node"], "cargo": None}]

        if not action_steps:
            ctk.CTkLabel(card, text="Sin paradas asignadas.",
                         font=ctk.CTkFont(family=FONT, size=11),
                         text_color=C["text3"]
                         ).grid(row=1, column=0, sticky="w", padx=14, pady=8)
            continue

        for si, step in enumerate(action_steps):
            rf = ctk.CTkFrame(card, fg_color="transparent")
            rf.grid(row=si + 1, column=0, sticky="ew", padx=14,
                    pady=(6 if si == 0 else 2,
                          6 if si == len(action_steps) - 1 else 0))
            rf.grid_columnconfigure(1, weight=1)
            ctk.CTkLabel(rf, text=f"{si+1}.",
                         font=ctk.CTkFont(family=MONO, size=11),
                         text_color=C["text3"], width=24
                         ).grid(row=0, column=0, sticky="w")
            if step["type"] == "pickup":
                icon, verb, icolor = "↑", "Recoge",  C["pickup"]
            elif step["type"] == "delivery":
                icon, verb, icolor = "↓", "Entrega", C["delivery"]
            else:
                icon, verb, icolor = "⌂", "Vuelve al depósito", C["depot"]
            line = ctk.CTkFrame(rf, fg_color="transparent")
            line.grid(row=0, column=1, sticky="ew")
            ctk.CTkLabel(line, text=f"{icon} {verb}",
                         font=ctk.CTkFont(family=FONT, size=11, weight="bold"),
                         text_color=icolor).pack(side="left")
            if step["type"] == "return":
                ctk.CTkLabel(line, text=f"  en nodo  {step['node']}",
                             font=ctk.CTkFont(family=FONT, size=11),
                             text_color=C["text"]).pack(side="left")
            else:
                ctk.CTkLabel(line,
                             text=f"  {step['cargo']}  en nodo  {step['node']}",
                             font=ctk.CTkFont(family=FONT, size=11),
                             text_color=C["text"]).pack(side="left")

    ctk.CTkFrame(scroll, height=16, fg_color="transparent").grid(
        row=len(routes), column=0)
    win.grab_set()
    win.wait_window()


# PANEL DE SIMULACIÓN
def show_simulation_panel(app, routes):
    sidebar = app.sidebar
    p       = sidebar.step_scroll

    sidebar.btn_back.grid_remove()
    sidebar.btn_next.grid_remove()
    for w in p.winfo_children():
        w.destroy()

    ctk.CTkLabel(p, text="Simulación en curso",
                 font=ctk.CTkFont(family=FONT, size=14, weight="bold"),
                 text_color=C["text"]
                 ).grid(row=0, column=0, sticky="w", padx=20, pady=(16, 2))
    ctk.CTkLabel(p, text="Los vehículos están realizando sus rutas",
                 font=ctk.CTkFont(family=FONT, size=11),
                 text_color=C["text2"]
                 ).grid(row=1, column=0, sticky="w", padx=20, pady=(0, 8))
    ctk.CTkFrame(p, height=1, fg_color=C["border"]).grid(
        row=2, column=0, sticky="ew", padx=20, pady=4)

    s = ctk.CTkFrame(p, fg_color="transparent")
    s.grid(row=3, column=0, sticky="ew", padx=20, pady=(8, 4))
    s.grid_columnconfigure(0, weight=1)

    ctk.CTkLabel(s, text="Velocidad de simulación",
                 font=ctk.CTkFont(family=FONT, size=11, weight="bold"),
                 text_color=C["text2"]
                 ).grid(row=0, column=0, columnspan=2,
                         sticky="w", pady=(0, 4))
    speed_lbl = ctk.CTkLabel(s, text="1×",
                              font=ctk.CTkFont(family=MONO, size=13,
                                               weight="bold"),
                              text_color=C["accent"])
    speed_lbl.grid(row=1, column=1, sticky="e")
    sidebar._speed_lbl = speed_lbl

    def on_speed_change(val):
        mult = float(val)
        app._speed_multiplier = mult
        for truck in app._anim_trucks:
            truck["speed"] = truck["base_speed"] * mult
        speed_lbl.configure(
            text=f"{mult:.0f}×" if mult == int(mult) else f"{mult:.1f}×")

    ctk.CTkSlider(s, from_=1, to=20, number_of_steps=19,
                  command=on_speed_change,
                  fg_color=C["border2"], progress_color=C["accent"],
                  button_color=C["accent"], button_hover_color="#1d4ed8",
                  height=16
                  ).grid(row=1, column=0, sticky="ew", padx=(0, 8))

    ctk.CTkButton(s, text="Ver resumen de rutas",
                  command=lambda: show_route_summary(
                      app, app._current_routes, show_start=False),
                  fg_color=C["surface"], hover_color=C["panel"],
                  text_color=C["accent"], border_color=C["accent_md"],
                  border_width=1,
                  font=ctk.CTkFont(family=FONT, size=11),
                  corner_radius=6, height=30
                  ).grid(row=2, column=0, columnspan=2,
                          sticky="ew", pady=(8, 0))

    ctk.CTkFrame(p, height=1, fg_color=C["border"]).grid(
        row=4, column=0, sticky="ew", padx=20, pady=8)

    sim_status = ctk.CTkLabel(p, text="Simulación en progreso…",
                               font=ctk.CTkFont(family=FONT, size=10),
                               text_color=C["text3"])
    sim_status.grid(row=5, column=0, pady=(0, 4))
    sidebar._sim_status_lbl = sim_status

    end_frame = ctk.CTkFrame(p, fg_color="transparent")
    end_frame.grid(row=6, column=0, sticky="ew", padx=20, pady=(0, 8))
    end_frame.grid_columnconfigure((0, 1), weight=1)
    end_frame.grid_remove()
    sidebar._sim_end_frame = end_frame

    ctk.CTkButton(end_frame, text="↺  Reiniciar simulación",
                  command=lambda: _restart_simulation(app),
                  fg_color=C["surface"], hover_color=C["panel"],
                  text_color=C["text2"],
                  border_color=C["border2"], border_width=1,
                  font=ctk.CTkFont(family=FONT, size=11),
                  corner_radius=6, height=30
                  ).grid(row=0, column=0, sticky="ew", padx=(0, 4))

    ctk.CTkButton(end_frame, text="+ Nueva simulación",
                  command=lambda: _new_simulation(app),
                  fg_color=C["accent"], hover_color="#1d4ed8",
                  text_color="#fff",
                  font=ctk.CTkFont(family=FONT, size=11, weight="bold"),
                  corner_radius=6, height=30
                  ).grid(row=0, column=1, sticky="ew", padx=(4, 0))

    ctk.CTkFrame(p, height=1, fg_color=C["border"]).grid(
        row=7, column=0, sticky="ew", padx=20, pady=(0, 8))

    ctk.CTkLabel(p, text="Vehículos",
                 font=ctk.CTkFont(family=FONT, size=11, weight="bold"),
                 text_color=C["text2"]
                 ).grid(row=9, column=0, sticky="w", padx=20, pady=(0, 6))

    vf = ctk.CTkFrame(p, fg_color="transparent")
    vf.grid(row=10, column=0, sticky="ew", padx=20)
    vf.grid_columnconfigure(0, weight=1)
    for i, route in enumerate(routes):
        v  = route["vehicle"]
        rf = ctk.CTkFrame(vf, fg_color="transparent")
        rf.grid(row=i, column=0, sticky="ew", pady=2)
        rf.grid_columnconfigure(1, weight=1)
        ctk.CTkLabel(rf, text="●", text_color=v["color"],
                     font=ctk.CTkFont(size=10), width=18
                     ).grid(row=0, column=0)
        ctk.CTkLabel(rf, text=v["name"],
                     font=ctk.CTkFont(family=FONT, size=11),
                     text_color=C["text"]
                     ).grid(row=0, column=1, sticky="w", padx=4)
        n_stops = len([s for s in route.get("steps", [])
                       if s["type"] != "depot"])
        ctk.CTkLabel(rf,
                     text=f"{route['dist_m']/1000:.1f} km  ·  {n_stops} paradas",
                     font=ctk.CTkFont(family=FONT, size=10),
                     text_color=C["text3"]
                     ).grid(row=0, column=2, sticky="e")

    _start_animation(app, routes)


# MOTOR DE SIMULACIÓN
def _build_full_path(G, route_node_ids):
    full_path = []
    for a, b in zip(route_node_ids[:-1], route_node_ids[1:]):
        try:
            seg = nx.shortest_path(G, a, b, weight="length")
            if full_path and seg and full_path[-1] == seg[0]:
                full_path.extend(seg[1:])
            else:
                full_path.extend(seg)
        except Exception:
            if not full_path or full_path[-1] != a:
                full_path.append(a)
            full_path.append(b)
    return full_path


def _estimate_canvas_scale(app):
    G      = app.graph
    canvas = app.map_panel.canvas
    cw     = canvas.winfo_width()
    ch     = canvas.winfo_height()
    margin = 40
    lons = [float(d.get("x", 0)) for _, d in G.nodes(data=True) if d.get("x")]
    lats = [float(d.get("y", 0)) for _, d in G.nodes(data=True) if d.get("y")]
    if not lons or not lats:
        return 0.01
    al  = sum(lats) / len(lats)
    smx = (max(lons) - min(lons)) * 111000 * math.cos(math.radians(al))
    smy = (max(lats) - min(lats)) * 111000
    if smx > 0 and smy > 0:
        return ((cw - 2 * margin) / smx + (ch - 2 * margin) / smy) / 2
    return 0.01


def _start_animation(app, routes):
    if app._anim_after_id:
        app.after_cancel(app._anim_after_id)
        app._anim_after_id = None

    canvas = app.map_panel.canvas
    canvas.delete("truck_dot")
    scale = _estimate_canvas_scale(app)
    app._speed_multiplier = getattr(app, "_speed_multiplier", 1.0)
    app._anim_trucks      = []
    app._current_routes   = routes

    for route in routes:
        color     = route["vehicle"]["color"]
        spd       = route["vehicle"].get("speed_kmh", 60)
        base_ppms = max((spd * 1000 / 3600) * scale / 1000, 0.01) * 2
        fp = _build_full_path(app.graph, route["node_ids"])
        if len(fp) < 2:
            continue
        st = app.canvas_nodes.get(fp[0])
        if not st:
            continue
        dot = canvas.create_oval(
            st[0] - 6, st[1] - 6, st[0] + 6, st[1] + 6,
            fill=color, outline="#fff", width=2, tags="truck_dot")
        app._anim_trucks.append({
            "dot": dot, "color": color, "path": fp,
            "seg": 0, "progress": 0.0,
            "base_speed": base_ppms,
            "speed": base_ppms * app._speed_multiplier,
            "done": False,
            "name": route["vehicle"]["name"],
        })

    app._anim_last_time = None
    app._anim_after_id  = app.after(16, lambda: _anim_tick(app))


def _anim_tick(app):
    canvas = app.map_panel.canvas
    now    = time.monotonic() * 1000
    if app._anim_last_time is None:
        app._anim_last_time = now
    dt = min(now - app._anim_last_time, 100)
    app._anim_last_time = now

    all_done = True
    for truck in app._anim_trucks:
        if truck["done"]:
            continue
        all_done = False
        path = truck["path"]
        seg  = truck["seg"]
        if seg >= len(path) - 1:
            truck["done"] = True
            continue
        ap = app.canvas_nodes.get(path[seg])
        bp = app.canvas_nodes.get(path[seg + 1])
        if not ap or not bp:
            truck["seg"] += 1
            continue
        sl = math.hypot(bp[0] - ap[0], bp[1] - ap[1])
        if sl < 0.5:
            truck["seg"] += 1
            truck["progress"] = 0.0
            continue
        truck["progress"] += truck["speed"] * dt / sl
        while truck["progress"] >= 1.0:
            truck["progress"] -= 1.0
            truck["seg"]      += 1
            seg = truck["seg"]
            if seg >= len(path) - 1:
                truck["done"] = True
                break
            ap = app.canvas_nodes.get(path[seg])
            bp = app.canvas_nodes.get(path[seg + 1])
            if not ap or not bp:
                truck["seg"] += 1
                truck["progress"] = 0.0
                continue
            sl = math.hypot(bp[0] - ap[0], bp[1] - ap[1])
            if sl < 0.5:
                truck["seg"] += 1
                truck["progress"] = 0.0
        if truck["done"]:
            fn = app.canvas_nodes.get(path[-1])
            if fn:
                _move_dot(canvas, truck["dot"], fn[0], fn[1])
            continue
        seg = truck["seg"]
        ap  = app.canvas_nodes.get(path[seg])
        bp  = app.canvas_nodes.get(path[seg + 1])
        if ap and bp:
            t = truck["progress"]
            _move_dot(canvas, truck["dot"],
                      ap[0] + (bp[0] - ap[0]) * t,
                      ap[1] + (bp[1] - ap[1]) * t)

    if not all_done:
        app._anim_after_id = app.after(16, lambda: _anim_tick(app))
    else:
        app._anim_after_id = None
        app.after(0, lambda: _on_simulation_end(app))


def _move_dot(canvas, dot_id, cx, cy):
    r = 6
    canvas.coords(dot_id, cx - r, cy - r, cx + r, cy + r)


def _on_simulation_end(app):
    app.set_status("Simulación completada", C["success"])
    if hasattr(app.sidebar, "_sim_end_frame"):
        try:
            app.sidebar._sim_end_frame.grid()
        except Exception:
            pass


def _restart_simulation(app):
    if app._current_routes:
        app.map_panel.draw_routes(app, app._current_routes)
        _start_animation(app, app._current_routes)


def _new_simulation(app):
    if app._anim_after_id:
        app.after_cancel(app._anim_after_id)
        app._anim_after_id = None
    app.sidebar.btn_back.grid()
    app.sidebar.btn_next.grid()
    app.go_to_step(app.current_step.get())