import tkinter as tk
import customtkinter as ctk

from config import C, FONT, MONO


class MapCanvas(ctk.CTkFrame):
    def __init__(self, app):
        super().__init__(app, fg_color=C["bg"], corner_radius=0)
        self.app = app
        self.grid_rowconfigure(1, weight=1)
        self.grid_columnconfigure(0, weight=1)
        self._build()

    def _build(self):
        self._build_topbar()
        self._build_canvas()
        self._build_metrics()

    # BARRA SUPERIOR
    def _build_topbar(self):
        top = ctk.CTkFrame(self, fg_color=C["surface"], corner_radius=8,
                           border_color=C["border"], border_width=1, height=44)
        top.grid(row=0, column=0, sticky="ew", padx=14, pady=(14, 6))
        top.grid_propagate(False)
        top.grid_columnconfigure(1, weight=1)

        self.mode_lbl = ctk.CTkLabel(
            top, text="Carga un grafo para comenzar",
            font=ctk.CTkFont(family=FONT, size=11),
            text_color=C["text2"])
        self.mode_lbl.grid(row=0, column=0, padx=14, sticky="w")

        legend = ctk.CTkFrame(top, fg_color="transparent")
        legend.grid(row=0, column=1, sticky="e", padx=14)
        for label, clr in [("Entrega",  C["delivery"]),
                            ("Recogida", C["pickup"]),
                            ("Depósito", C["depot"])]:
            df = ctk.CTkFrame(legend, fg_color="transparent")
            df.pack(side="left", padx=10)
            ctk.CTkFrame(df, width=8, height=8,
                         fg_color=clr, corner_radius=4).pack(
                side="left", padx=(0, 4))
            ctk.CTkLabel(df, text=label,
                         font=ctk.CTkFont(family=FONT, size=11),
                         text_color=C["text2"]).pack(side="left")

    # CANVAS
    def _build_canvas(self):
        mf = ctk.CTkFrame(self, fg_color=C["surface"],
                          border_color=C["border"], border_width=1,
                          corner_radius=8)
        mf.grid(row=1, column=0, sticky="nsew", padx=14, pady=(0, 6))
        mf.grid_rowconfigure(0, weight=1)
        mf.grid_columnconfigure(0, weight=1)

        self.canvas = tk.Canvas(mf, bg=C["surface"], bd=0,
                                highlightthickness=0, cursor="crosshair")
        self.canvas.grid(row=0, column=0, sticky="nsew", padx=2, pady=2)
        self.canvas.bind("<Configure>", self._on_resize)
        self.canvas.bind("<Button-1>", self.app.on_canvas_click)

    # METRICAS
    def _build_metrics(self):
        met = ctk.CTkFrame(self, fg_color=C["surface"],
                           border_color=C["border"], border_width=1,
                           corner_radius=8, height=72)
        met.grid(row=2, column=0, sticky="ew", padx=14, pady=(0, 14))
        met.grid_propagate(False)
        met.grid_columnconfigure((0, 1, 2, 3), weight=1)

        self._metric_vars = {}
        for col, (key, label) in enumerate([
            ("dist_total",    "Distancia total"),
            ("vehicles_used", "Vehículos usados"),
            ("deliveries",    "Entregas realizadas"),
            ("solver_time",   "Estado"),
        ]):
            cell = ctk.CTkFrame(met, fg_color="transparent")
            cell.grid(row=0, column=col, sticky="nsew", padx=16, pady=10)
            ctk.CTkLabel(cell, text=label,
                         font=ctk.CTkFont(family=FONT, size=10),
                         text_color=C["text2"]).pack(anchor="w")
            v = tk.StringVar(value="—")
            self._metric_vars[key] = v
            ctk.CTkLabel(cell, textvariable=v,
                         font=ctk.CTkFont(family=MONO, size=16, weight="bold"),
                         text_color=C["text"]).pack(anchor="w")
            if col < 3:
                ctk.CTkFrame(met, width=1, fg_color=C["border"]).grid(
                    row=0, column=col, sticky="nse", pady=12)

    # AUX
    def set_mode_label(self, text, color=None):
        self.mode_lbl.configure(text=text, text_color=color or C["text2"])

    def set_metric(self, key, value):
        if key in self._metric_vars:
            self._metric_vars[key].set(value)

    # DIBUJAR
    def _on_resize(self, event=None):
        if self.app.graph is not None:
            self.draw_graph(self.app)
        else:
            self.canvas.delete("placeholder")
            w  = self.canvas.winfo_width()
            h  = self.canvas.winfo_height()
            cx, cy = w // 2, h // 2
            for dy, text, size in [
                (-18, "Selecciona un archivo .graphml para comenzar", 12),
                (8,   "El grafo de calles aparecerá aquí", 11),
            ]:
                self.canvas.create_text(
                    cx, cy + dy, text=text,
                    fill=C["text3"], font=(FONT, size), tags="placeholder")

    def draw_graph(self, app):
        G = app.graph
        if G is None:
            return
        cw = self.canvas.winfo_width()
        ch = self.canvas.winfo_height()
        if cw < 10 or ch < 10:
            return
        self.canvas.delete("all")

        positions = {}
        for nid, data in G.nodes(data=True):
            try:
                x = float(data.get("x", data.get("lon", 0)))
                y = float(data.get("y", data.get("lat", 0)))
                positions[nid] = (x, y)
            except:
                pass
        if not positions:
            self.canvas.create_text(cw // 2, ch // 2,
                                    text="El grafo no tiene coordenadas x/y",
                                    fill=C["text2"], font=(FONT, 12))
            return

        margin = 40
        xs = [p[0] for p in positions.values()]
        ys = [p[1] for p in positions.values()]
        min_x, max_x = min(xs), max(xs)
        min_y, max_y = min(ys), max(ys)
        rx = max_x - min_x or 1
        ry = max_y - min_y or 1

        def proj(x, y):
            return (margin + (x - min_x) / rx * (cw - 2 * margin),
                    margin + (1 - (y - min_y) / ry) * (ch - 2 * margin))

        app.canvas_nodes.clear()
        app.canvas_nodes.update(
            {nid: proj(x, y) for nid, (x, y) in positions.items()})

        edges = list(G.edges())
        step  = max(1, len(edges) // 8000)
        for u, v, *_ in edges[::step]:
            if u in app.canvas_nodes and v in app.canvas_nodes:
                x1, y1 = app.canvas_nodes[u]
                x2, y2 = app.canvas_nodes[v]
                self.canvas.create_line(x1, y1, x2, y2,
                                        fill="#cbd5e1", width=1, tags="edge")

        del_ids   = {n["node_id"] for n in app.delivery_nodes}
        pick_ids  = {n["node_id"] for n in app.pickup_nodes}
        depot_ids = {d["node_id"] for d in app.depots}

        nids = list(app.canvas_nodes.keys())
        sn   = max(1, len(nids) // 4000)
        for nid in nids[::sn]:
            if nid in del_ids or nid in pick_ids or nid in depot_ids:
                continue
            cx, cy = app.canvas_nodes[nid]
            self.canvas.create_oval(cx - 2, cy - 2, cx + 2, cy + 2,
                                    fill="#94a3b8", outline="", tags="node")

        for nid in del_ids:
            if nid in app.canvas_nodes:
                cx, cy = app.canvas_nodes[nid]
                self.canvas.create_oval(cx - 7, cy - 7, cx + 7, cy + 7,
                                        fill=C["delivery"], outline="#fff",
                                        width=2, tags="ns")
        for nid in pick_ids:
            if nid in app.canvas_nodes:
                cx, cy = app.canvas_nodes[nid]
                self.canvas.create_oval(cx - 7, cy - 7, cx + 7, cy + 7,
                                        fill=C["pickup"], outline="#fff",
                                        width=2, tags="ns")
        for nid in depot_ids:
            if nid in app.canvas_nodes:
                cx, cy = app.canvas_nodes[nid]
                self.canvas.create_rectangle(cx - 8, cy - 8, cx + 8, cy + 8,
                                             fill=C["depot"], outline="#fff",
                                             width=2, tags="ns")
        self.canvas.create_text(
            cw - 10, ch - 10,
            text=f"{G.number_of_nodes():,} nodos  ·  {G.number_of_edges():,} aristas",
            fill=C["text3"], font=(FONT, 9), anchor="se")

    def draw_routes(self, app, routes):
        self.draw_graph(app)
        for route in routes:
            color = route["vehicle"]["color"]
            nids  = route["node_ids"]
            for a, b in zip(nids[:-1], nids[1:]):
                if a in app.canvas_nodes and b in app.canvas_nodes:
                    x1, y1 = app.canvas_nodes[a]
                    x2, y2 = app.canvas_nodes[b]
                    self.canvas.create_line(x1, y1, x2, y2,
                                            fill=color, width=2,
                                            dash=(5, 3), tags="route_line")
            for nid in nids[1:-1]:
                if nid in app.canvas_nodes:
                    cx, cy = app.canvas_nodes[nid]
                    self.canvas.create_oval(cx - 5, cy - 5, cx + 5, cy + 5,
                                            fill=color, outline="#fff",
                                            width=1.5, tags="route_line")