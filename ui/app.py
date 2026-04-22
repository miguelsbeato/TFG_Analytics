import tkinter as tk
import threading
from tkinter import filedialog, messagebox

import networkx as nx
import customtkinter as ctk

from config import C, STEPS, FONT
from ui.sidebar import Sidebar
from ui.map_canvas import MapCanvas

ctk.set_appearance_mode("light")
ctk.set_default_color_theme("blue")


class VRPApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("VRP Fleet Optimizer")
        self.update_idletasks()
        sw, sh = self.winfo_screenwidth(), self.winfo_screenheight()
        w, h = int(sw * 0.88), int(sh * 0.88)
        self.geometry(f"{w}x{h}+{(sw-w)//2}+{(sh-h)//2}")
        self.minsize(1000, 640)
        self.configure(fg_color=C["bg"])

        # Estado global
        self.graphml_path    = tk.StringVar(value="")
        self.current_step    = tk.IntVar(value=0)
        self.cargo_types:    list[str]  = []
        self.delivery_nodes: list[dict] = []
        self.pickup_nodes:   list[dict] = []
        self.depots:         list[dict] = []
        self.canvas_nodes:   dict       = {}
        self.graph                      = None

        self._anim_after_id   = None
        self._anim_trucks     = []
        self._speed_multiplier = 1.0
        self._current_routes  = []

        self._build_layout()

    # CONSTRUIR UI
    def _build_layout(self):
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)
        self.sidebar   = Sidebar(self)
        self.sidebar.grid(row=0, column=0, sticky="nsew")
        self.map_panel = MapCanvas(self)
        self.map_panel.grid(row=0, column=1, sticky="nsew")

    # CARGAR GRAFO
    def browse_graphml(self):
        path = filedialog.askopenfilename(
            title="Selecciona archivo .graphml",
            filetypes=[("GraphML", "*.graphml"), ("Todos", "*.*")])
        if not path:
            return
        self.graphml_path.set(path)
        self.map_panel.set_mode_label("Cargando grafo…", C["warning"])
        threading.Thread(target=self._load_graph_thread,
                         args=(path,), daemon=True).start()

    def _load_graph_thread(self, path):
        try:
            G = nx.read_graphml(path)
            self.after(0, lambda: self._on_graph_loaded(G))
        except Exception as e:
            self.after(0, lambda: messagebox.showerror("Error al cargar", str(e)))
            self.after(0, lambda: self.map_panel.set_mode_label(
                "Error al cargar el grafo", C["danger"]))

    def _on_graph_loaded(self, G):
        for u, v, data in G.edges(data=True):
            for attr in ("length", "speed_kph", "maxspeed"):
                if attr in data:
                    try:
                        data[attr] = float(data[attr])
                    except:
                        data[attr] = 1.0
        self.graph = G
        self.sidebar.update_canvas_mode()
        self.map_panel.draw_graph(self)

    # NAVEGACIÓN WIZARD
    def go_to_step(self, i):
        self.current_step.set(i)
        self.sidebar.update_step_bar()
        self.sidebar.update_nav()
        self.sidebar.render_step()
        self.sidebar.update_canvas_mode()

    def step_next(self):
        cur = self.current_step.get()
        if cur == len(STEPS) - 1:
            self.on_solve()
        else:
            self.go_to_step(cur + 1)

    def step_back(self):
        if self.current_step.get() > 0:
            self.go_to_step(self.current_step.get() - 1)

    # CLICK EN EL MAPA
    def on_canvas_click(self, event):
        if not self.canvas_nodes:
            return
        step = self.current_step.get()
        if step not in (2, 3, 4):
            return
        min_d, nearest = float("inf"), None
        for nid, (cx, cy) in self.canvas_nodes.items():
            d = (event.x - cx) ** 2 + (event.y - cy) ** 2
            if d < min_d:
                min_d, nearest = d, nid
        if min_d > 400 or nearest is None:
            return
        if step == 2:
            cargo = getattr(self.sidebar, "_active_cargo_var", None)
            ct = cargo.get() if cargo else "—"
            if any(n["node_id"] == nearest for n in self.delivery_nodes):
                return
            self.delivery_nodes.append({"node_id": nearest, "cargo_type": ct})
            self.sidebar.refresh_node_list("delivery")
        elif step == 3:
            cargo = getattr(self.sidebar, "_active_cargo_var", None)
            ct = cargo.get() if cargo else "—"
            if any(n["node_id"] == nearest for n in self.pickup_nodes):
                return
            self.pickup_nodes.append({"node_id": nearest, "cargo_type": ct})
            self.sidebar.refresh_node_list("pickup")
        elif step == 4:
            if any(d["node_id"] == nearest for d in self.depots):
                return
            self.depots.append({"node_id": nearest, "trucks": []})
            self.sidebar.refresh_depot_list()
        self.map_panel.draw_graph(self)

    # RESOLVER VRP
    def on_solve(self):
        from solver.solver import validate_problem
        errs = validate_problem(self)
        if errs:
            self.set_status(errs[0], C["danger"])
            return
        self.set_status("Calculando distancias…", C["warning"])
        self.sidebar.btn_next.configure(state="disabled")
        threading.Thread(target=self._solve_thread, daemon=True).start()

    def _solve_thread(self):
        try:
            from solver.solver import collect_params, build_distance_matrix, run_ortools
            params   = collect_params(self)
            nodes    = params["all_nodes"]
            node_idx = {n: i for i, n in enumerate(nodes)}
            self.after(0, lambda: self.set_status(
                f"Calculando distancias entre {len(nodes)} nodos…", C["warning"]))
            dm = build_distance_matrix(self.graph, nodes)
            self.after(0, lambda: self.set_status("Resolviendo…", C["accent"]))
            routes, unserved = run_ortools(params, nodes, node_idx, dm)
            self.after(0, lambda: self._on_solution(routes, unserved))
        except Exception as ex:
            import traceback
            tb = traceback.format_exc()
            self.after(0, lambda: self.set_status(f"Error: {ex}", C["danger"]))
            self.after(0, lambda: messagebox.showerror("Error", tb))
            self.after(0, lambda: self.sidebar.btn_next.configure(state="normal"))

    def _on_solution(self, routes, unserved):
        self.sidebar.btn_next.configure(state="normal")
        if not routes:
            self.set_status("No se encontró solución", C["danger"])
            return
        td  = sum(r["dist_m"] for r in routes)
        nt  = len(self.delivery_nodes)
        ns  = nt - len(unserved)
        ntr = sum(len(d.get("trucks", [])) for d in self.depots)
        self.map_panel.set_metric("dist_total",    f"{td/1000:.1f} km")
        self.map_panel.set_metric("vehicles_used", f"{len(routes)} / {ntr}")
        self.map_panel.set_metric("deliveries",    f"{ns} / {nt}")
        self.map_panel.set_metric("solver_time",   "Completado")
        if unserved:
            self.set_status(f"{len(unserved)} entrega(s) sin servir", C["warning"])
        else:
            self.set_status("Todas las entregas han sido asignadas", C["success"])
        from ui.animation import show_route_summary, show_simulation_panel
        show_route_summary(self, routes, show_start=True)
        self.map_panel.draw_routes(self, routes)
        show_simulation_panel(self, routes)

    # ESTADO
    def set_status(self, msg, color=None):
        if hasattr(self.sidebar, "_sim_status_lbl"):
            try:
                self.sidebar._sim_status_lbl.configure(
                    text=msg, text_color=color or C["text3"])
                return
            except Exception:
                del self.sidebar._sim_status_lbl
        if hasattr(self.sidebar, "status_lbl"):
            try:
                self.sidebar.status_lbl.configure(
                    text=msg, text_color=color or C["text3"])
            except Exception:
                pass