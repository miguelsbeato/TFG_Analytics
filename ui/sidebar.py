import tkinter as tk
import customtkinter as ctk

from config import C, STEPS, FONT


class Sidebar(ctk.CTkFrame):
    def __init__(self, app):
        super().__init__(app, width=320, fg_color=C["surface"],
                         corner_radius=0,
                         border_color=C["border"], border_width=1)
        self.app = app
        self.grid_propagate(False)
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(2, weight=1)
        self._build()

    def _build(self):
        self._build_header()
        self._build_step_bar()
        self._build_scroll()
        self._build_nav()
        self.render_step()

    # TITULO
    def _build_header(self):
        hdr = ctk.CTkFrame(self, fg_color=C["surface"],
                           corner_radius=0, height=64)
        hdr.grid(row=0, column=0, sticky="ew")
        hdr.grid_propagate(False)
        ctk.CTkLabel(hdr, text="VRP Fleet Optimizer",
                     font=ctk.CTkFont(family=FONT, size=15, weight="bold"),
                     text_color=C["text"]).place(x=20, y=14)
        ctk.CTkLabel(hdr, text="Optimización de rutas de reparto",
                     font=ctk.CTkFont(family=FONT, size=11),
                     text_color=C["text2"]).place(x=20, y=36)
        ctk.CTkFrame(self, height=1, fg_color=C["border"]).grid(
            row=0, column=0, sticky="sew")

    # BARRA DE PASOS
    def _build_step_bar(self):
        wrap = ctk.CTkFrame(self, fg_color=C["panel"], corner_radius=0)
        wrap.grid(row=1, column=0, sticky="ew")
        wrap.grid_columnconfigure(0, weight=1)

        bar = ctk.CTkFrame(wrap, fg_color=C["panel"],
                           corner_radius=0, height=36)
        bar.grid(row=0, column=0, sticky="ew")
        bar.grid_propagate(False)
        bar.grid_columnconfigure(tuple(range(len(STEPS))), weight=1)

        self._step_btns = []
        for i, (num, _, __) in enumerate(STEPS):
            btn = ctk.CTkButton(
                bar, text=num,
                command=lambda i=i: self.app.go_to_step(i),
                fg_color="transparent", hover_color=C["accent_lt"],
                text_color=C["text2"],
                font=ctk.CTkFont(family=FONT, size=13, weight="bold"),
                corner_radius=0, height=36)
            btn.grid(row=0, column=i, sticky="nsew")
            if i < len(STEPS) - 1:
                ctk.CTkFrame(bar, width=1, fg_color=C["border"]).grid(
                    row=0, column=i, sticky="nse", pady=6)
            self._step_btns.append(btn)

        ctk.CTkFrame(wrap, height=1, fg_color=C["border"]).grid(
            row=1, column=0, sticky="ew")
        self._step_name_lbl = ctk.CTkLabel(
            wrap, text="",
            font=ctk.CTkFont(family=FONT, size=10),
            text_color=C["accent"], height=20)
        self._step_name_lbl.grid(row=2, column=0, sticky="w", padx=14)
        ctk.CTkFrame(wrap, height=1, fg_color=C["border"]).grid(
            row=3, column=0, sticky="ew")
        self.update_step_bar()

    def update_step_bar(self):
        cur = self.app.current_step.get()
        for i, btn in enumerate(self._step_btns):
            if i == cur:
                btn.configure(text_color=C["accent"], fg_color=C["accent_lt"])
            elif i < cur:
                btn.configure(text_color=C["success"], fg_color="transparent")
            else:
                btn.configure(text_color=C["text3"], fg_color="transparent")
        _, name, _ = STEPS[cur]
        self._step_name_lbl.configure(text=f"Paso {cur+1} — {name}")

    # DESLIZAMIENTO
    def _build_scroll(self):
        self.step_scroll = ctk.CTkScrollableFrame(
            self, fg_color=C["surface"],
            scrollbar_button_color=C["border2"],
            scrollbar_button_hover_color=C["text3"],
            corner_radius=0)
        self.step_scroll.grid(row=2, column=0, sticky="nsew")
        self.step_scroll.grid_columnconfigure(0, weight=1)

    # NAVEGACIÓN
    def _build_nav(self):
        ctk.CTkFrame(self, height=1, fg_color=C["border"]).grid(
            row=3, column=0, sticky="new")
        nav = ctk.CTkFrame(self, fg_color=C["surface"],
                           corner_radius=0, height=60)
        nav.grid(row=3, column=0, sticky="ew")
        nav.grid_propagate(False)
        nav.grid_columnconfigure((0, 1), weight=1)

        self.btn_back = ctk.CTkButton(
            nav, text="← Atrás",
            command=self.app.step_back,
            fg_color="transparent", hover_color=C["panel"],
            text_color=C["text2"],
            border_color=C["border2"], border_width=1,
            font=ctk.CTkFont(family=FONT, size=12),
            corner_radius=6, height=34)
        self.btn_back.grid(row=0, column=0, sticky="ew",
                           padx=(14, 6), pady=13)

        self.btn_next = ctk.CTkButton(
            nav, text="Siguiente →",
            command=self.app.step_next,
            fg_color=C["accent"], hover_color="#1d4ed8",
            text_color="#ffffff",
            font=ctk.CTkFont(family=FONT, size=12, weight="bold"),
            corner_radius=6, height=34)
        self.btn_next.grid(row=0, column=1, sticky="ew",
                           padx=(6, 14), pady=13)
        self.update_nav()

    def update_nav(self):
        cur = self.app.current_step.get()
        self.btn_back.configure(state="normal" if cur > 0 else "disabled")
        if cur == len(STEPS) - 1:
            self.btn_next.configure(text="Calcular rutas →")
        else:
            self.btn_next.configure(text="Siguiente →")

    # RENDERIZADO
    def render_step(self):
        for w in self.step_scroll.winfo_children():
            try:
                self._unlink_vars(w)
            except:
                pass
            w.destroy()
        from ui.steps import render_step
        render_step(self.step_scroll, self.app, self)

    def _unlink_vars(self, w):
        try:
            if hasattr(w, "_textvariable") and w._textvariable is not None:
                w.configure(textvariable=tk.StringVar())
        except:
            pass
        try:
            for c in w.winfo_children():
                self._unlink_vars(c)
        except:
            pass

    def update_canvas_mode(self):
        modes = [
            ("Grafo cargado",               C["text2"]),
            ("Grafo cargado",               C["text2"]),
            ("Marcando puntos de entrega",  C["delivery"]),
            ("Marcando puntos de recogida", C["pickup"]),
            ("Marcando depósitos",          C["depot"]),
            ("Listo para calcular rutas",   C["accent"]),
        ]
        text, color = modes[self.app.current_step.get()]
        self.app.map_panel.set_mode_label(text, color)

    # AUX 2
    def refresh_node_list(self, kind):
        from ui.steps import refresh_node_list
        if kind == "delivery" and hasattr(self, "_delivery_list_frame"):
            refresh_node_list(self._delivery_list_frame,
                              self.app.delivery_nodes,
                              C["delivery"], "Entrega", self.app, self)
        elif kind == "pickup" and hasattr(self, "_pickup_list_frame"):
            refresh_node_list(self._pickup_list_frame,
                              self.app.pickup_nodes,
                              C["pickup"], "Recogida", self.app, self)

    def refresh_depot_list(self):
        if hasattr(self, "_depot_list_frame"):
            from ui.steps import refresh_depot_list
            refresh_depot_list(self._depot_list_frame, self.app, self)