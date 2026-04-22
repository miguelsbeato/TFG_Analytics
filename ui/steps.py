import tkinter as tk
import customtkinter as ctk

from config import C, STEPS, FONT, MONO, TRUCK_COLORS


# RENDER
def render_step(p, app, sidebar):
    [
        lambda: _render_grafo(p, app),
        lambda: _render_mercancias(p, app, sidebar),
        lambda: _render_entregas(p, app, sidebar),
        lambda: _render_recogidas(p, app, sidebar),
        lambda: _render_depositos(p, app, sidebar),
        lambda: _render_resolver(p, app, sidebar),
    ][app.current_step.get()]()


# CABECERA Y COMPONENTES COMUNES
def _header(p, num, title, sub, row=0):
    f = ctk.CTkFrame(p, fg_color="transparent")
    f.grid(row=row, column=0, sticky="ew", padx=20, pady=(12, 2))
    ctk.CTkLabel(f, text=f"Paso {num} de {len(STEPS)}",
                 font=ctk.CTkFont(family=FONT, size=11),
                 text_color=C["accent"]).pack(anchor="w")
    ctk.CTkLabel(f, text=title,
                 font=ctk.CTkFont(family=FONT, size=16, weight="bold"),
                 text_color=C["text"]).pack(anchor="w")
    ctk.CTkLabel(f, text=sub,
                 font=ctk.CTkFont(family=FONT, size=12),
                 text_color=C["text2"]).pack(anchor="w")


def _divider(p, row):
    ctk.CTkFrame(p, height=1, fg_color=C["border"]).grid(
        row=row, column=0, sticky="ew", padx=20, pady=5)


def _sf(parent, row, padx=20, pady=(0, 4)):
    f = ctk.CTkFrame(parent, fg_color="transparent")
    f.grid(row=row, column=0, sticky="ew", padx=padx, pady=pady)
    f.grid_columnconfigure(0, weight=1)
    return f


def _lbl(parent, text, row, col=0):
    ctk.CTkLabel(parent, text=text,
                 font=ctk.CTkFont(family=FONT, size=11, weight="bold"),
                 text_color=C["text2"]
                 ).grid(row=row, column=col, sticky="w", pady=(8, 3))


def _entry(parent, var, row, col=0, w=None, ph="", state="normal", colspan=1):
    kw = {"width": w} if w else {}
    e = ctk.CTkEntry(parent, textvariable=var, placeholder_text=ph,
                     fg_color=C["surface"], border_color=C["border2"],
                     text_color=C["text"],
                     placeholder_text_color=C["text3"],
                     font=ctk.CTkFont(family=FONT, size=12),
                     height=30, state=state, **kw)
    e.grid(row=row, column=col, columnspan=colspan,
           sticky="ew" if not w else "w", pady=(0, 4))
    return e


def _notice(p, text, row, style="info"):
    colors = {
        "info":    (C["accent_lt"], C["accent"],  C["accent_md"]),
        "warning": (C["warning_lt"], C["warning"], "#fde68a"),
    }
    bg, fg, border = colors.get(style, colors["info"])
    f = ctk.CTkFrame(p, fg_color=bg, corner_radius=6,
                     border_color=border, border_width=1)
    f.grid(row=row, column=0, sticky="ew", padx=20, pady=(0, 10))
    ctk.CTkLabel(f, text=text,
                 font=ctk.CTkFont(family=FONT, size=11),
                 text_color=fg, justify="left", wraplength=240
                 ).pack(padx=10, pady=6, anchor="w")


# PASO 1
def _render_grafo(p, app):
    _header(p, STEPS[0][0], "Red viaria", STEPS[0][2], row=0)
    _divider(p, 1)
    _notice(p, "Selecciona un archivo .graphml generado con osmnx. "
               "El grafo aparecerá en el panel derecho.", row=2)
    s = _sf(p, 3)
    s.grid_columnconfigure(0, weight=1)
    _lbl(s, "Archivo .graphml", 0)
    _entry(s, app.graphml_path, 1,
           ph="Sin archivo seleccionado…", state="readonly")
    ctk.CTkButton(s, text="Examinar archivo…",
                  command=app.browse_graphml,
                  fg_color=C["surface"], hover_color=C["panel"],
                  text_color=C["accent"], border_color=C["accent_md"],
                  border_width=1,
                  font=ctk.CTkFont(family=FONT, size=12),
                  corner_radius=6, height=30
                  ).grid(row=2, column=0, sticky="ew", pady=(2, 0))


# PASO 2
def _render_mercancias(p, app, sidebar):
    _header(p, STEPS[1][0], "Tipos de mercancía", STEPS[1][2], row=0)
    _divider(p, 1)
    s = _sf(p, 2)
    s.grid_columnconfigure(0, weight=1)
    _lbl(s, "Nombre del tipo", 0)
    sidebar._new_cargo_var = tk.StringVar()
    _entry(s, sidebar._new_cargo_var, 1,
           ph="ej: Refrigerado, Frágil, Estándar…")
    ctk.CTkButton(s, text="Añadir tipo",
                  command=lambda: _add_cargo_type(app, sidebar),
                  fg_color=C["accent"], hover_color="#1d4ed8",
                  text_color="#fff",
                  font=ctk.CTkFont(family=FONT, size=12),
                  corner_radius=6, height=30
                  ).grid(row=2, column=0, sticky="ew", pady=(2, 0))
    _divider(p, 3)
    sidebar._cargo_list_frame = _sf(p, 4)
    sidebar._cargo_list_frame.grid_columnconfigure(0, weight=1)
    _refresh_cargo_list(app, sidebar)


def _add_cargo_type(app, sidebar):
    name = sidebar._new_cargo_var.get().strip()
    if not name or name in app.cargo_types:
        return
    app.cargo_types.append(name)
    sidebar._new_cargo_var.set("")
    _refresh_cargo_list(app, sidebar)


def _refresh_cargo_list(app, sidebar):
    for w in sidebar._cargo_list_frame.winfo_children():
        w.destroy()
    if not app.cargo_types:
        ctk.CTkLabel(sidebar._cargo_list_frame,
                     text="No hay tipos definidos todavía.",
                     font=ctk.CTkFont(family=FONT, size=11),
                     text_color=C["text3"]
                     ).grid(row=0, column=0, pady=12)
        return
    for i, name in enumerate(app.cargo_types):
        rf = ctk.CTkFrame(sidebar._cargo_list_frame, fg_color="transparent")
        rf.grid(row=i, column=0, sticky="ew", pady=1)
        rf.grid_columnconfigure(0, weight=1)
        ctk.CTkLabel(rf, text=f"◆  {name}",
                     font=ctk.CTkFont(family=FONT, size=11),
                     text_color=C["text"]
                     ).grid(row=0, column=0, sticky="w", padx=2)
        ctk.CTkButton(rf, text="✕", width=20, height=20,
                      fg_color="transparent", hover_color=C["danger_lt"],
                      text_color=C["text3"],
                      font=ctk.CTkFont(family=FONT, size=10),
                      command=lambda n=name: _remove_cargo_type(n, app, sidebar),
                      corner_radius=4
                      ).grid(row=0, column=1, padx=(0, 2))


def _remove_cargo_type(name, app, sidebar):
    if name in app.cargo_types:
        app.cargo_types.remove(name)
    _refresh_cargo_list(app, sidebar)


# PASOS 3 Y 4
def _render_entregas(p, app, sidebar):
    _render_node_step(p, app, sidebar, 2, "Puntos de entrega",
                      "Haz clic en un nodo del mapa para marcarlo",
                      app.delivery_nodes, "_delivery_list_frame",
                      C["delivery"], "Entrega")


def _render_recogidas(p, app, sidebar):
    _render_node_step(p, app, sidebar, 3, "Puntos de recogida",
                      "Haz clic en un nodo del mapa para marcarlo",
                      app.pickup_nodes, "_pickup_list_frame",
                      C["pickup"], "Recogida")


def _render_node_step(p, app, sidebar, step_i, title, sub,
                      nodes_list, list_attr, color, kind):
    _header(p, STEPS[step_i][0], title, sub, row=0)
    _divider(p, 1)
    if app.cargo_types:
        s = _sf(p, 2)
        s.grid_columnconfigure(1, weight=1)
        ctk.CTkLabel(s, text="Tipo de mercancía activo",
                     font=ctk.CTkFont(family=FONT, size=11, weight="bold"),
                     text_color=C["text2"]
                     ).grid(row=0, column=0, columnspan=2,
                             sticky="w", pady=(0, 4))
        sidebar._active_cargo_var = tk.StringVar(value=app.cargo_types[0])
        ctk.CTkOptionMenu(s, values=app.cargo_types,
                          variable=sidebar._active_cargo_var,
                          fg_color=C["surface"],
                          button_color=C["border2"],
                          button_hover_color=C["accent"],
                          dropdown_fg_color=C["surface"],
                          text_color=C["text"],
                          font=ctk.CTkFont(family=FONT, size=12),
                          height=30
                          ).grid(row=1, column=0, columnspan=2, sticky="ew")
    else:
        _notice(p, "Primero define los tipos de mercancía en el paso 2.",
                row=2, style="warning")
    _divider(p, 3)
    lf = _sf(p, 4)
    lf.grid_columnconfigure(0, weight=1)
    setattr(sidebar, list_attr, lf)
    refresh_node_list(lf, nodes_list, color, kind, app, sidebar)


def refresh_node_list(frame, nodes, color, kind, app, sidebar):
    for w in frame.winfo_children():
        w.destroy()
    if not nodes:
        ctk.CTkLabel(frame, text="No hay nodos marcados todavía.",
                     font=ctk.CTkFont(family=FONT, size=11),
                     text_color=C["text3"]
                     ).grid(row=0, column=0, pady=8)
        return
    for i, n in enumerate(nodes):
        rf = ctk.CTkFrame(frame, fg_color="transparent")
        rf.grid(row=i, column=0, sticky="ew", pady=1)
        rf.grid_columnconfigure(1, weight=1)
        ctk.CTkLabel(rf, text="●", text_color=color,
                     font=ctk.CTkFont(size=10), width=20
                     ).grid(row=0, column=0, padx=(2, 0))
        ctk.CTkLabel(rf, text=str(n["node_id"]),
                     font=ctk.CTkFont(family=MONO, size=11),
                     text_color=C["text"]
                     ).grid(row=0, column=1, sticky="w", padx=4)
        ctk.CTkLabel(rf, text=n["cargo_type"],
                     font=ctk.CTkFont(family=FONT, size=10),
                     text_color=C["text2"]
                     ).grid(row=0, column=2, padx=4)
        ctk.CTkButton(rf, text="✕", width=20, height=20,
                      fg_color="transparent", hover_color=C["danger_lt"],
                      text_color=C["text3"],
                      font=ctk.CTkFont(family=FONT, size=10),
                      command=lambda i=i, ns=nodes, fr=frame, c=color, k=kind:
                          _remove_node(i, ns, fr, c, k, app, sidebar),
                      corner_radius=4
                      ).grid(row=0, column=3, padx=(0, 2))


def _remove_node(i, nodes, frame, color, kind, app, sidebar):
    nodes.pop(i)
    refresh_node_list(frame, nodes, color, kind, app, sidebar)


# PASO 5
def _render_depositos(p, app, sidebar):
    _header(p, STEPS[4][0], "Flota y depósitos",
            "Haz clic en el mapa para añadir un depósito", row=0)
    _divider(p, 1)
    sidebar._depot_list_frame = _sf(p, 2)
    sidebar._depot_list_frame.grid_columnconfigure(0, weight=1)
    refresh_depot_list(sidebar._depot_list_frame, app, sidebar)


def refresh_depot_list(frame, app, sidebar):
    for w in frame.winfo_children():
        w.destroy()
    if not app.depots:
        ctk.CTkLabel(frame, text="No hay depósitos definidos todavía.",
                     font=ctk.CTkFont(family=FONT, size=11),
                     text_color=C["text3"]
                     ).grid(row=0, column=0, pady=12)
        return
    for i, depot in enumerate(app.depots):
        card = ctk.CTkFrame(frame, fg_color=C["surface"], corner_radius=8,
                            border_color=C["border"], border_width=1)
        card.grid(row=i, column=0, sticky="ew", pady=3)
        card.grid_columnconfigure(0, weight=1)

        hdr = ctk.CTkFrame(card, fg_color=C["panel"],
                           corner_radius=0, height=36)
        hdr.grid(row=0, column=0, sticky="ew")
        hdr.grid_columnconfigure(0, weight=1)
        ctk.CTkLabel(hdr,
                     text=f"Depósito {i+1}  —  nodo {depot['node_id']}",
                     font=ctk.CTkFont(family=FONT, size=12, weight="bold"),
                     text_color=C["text"]
                     ).grid(row=0, column=0, sticky="w", padx=12, pady=4)
        ctk.CTkButton(hdr, text="Eliminar", width=70, height=24,
                      fg_color="transparent", hover_color=C["danger_lt"],
                      text_color=C["danger"],
                      font=ctk.CTkFont(family=FONT, size=10),
                      border_color=C["border"], border_width=1,
                      command=lambda i=i: _remove_depot(i, frame, app, sidebar),
                      corner_radius=5
                      ).grid(row=0, column=1, padx=8, pady=4)

        tr = ctk.CTkFrame(card, fg_color="transparent")
        tr.grid(row=1, column=0, sticky="ew", padx=12, pady=5)
        ctk.CTkLabel(tr, text="Nº de vehículos:",
                     font=ctk.CTkFont(family=FONT, size=11),
                     text_color=C["text2"]).pack(side="left", padx=(0, 8))
        num_var = tk.StringVar(value=str(len(depot.get("trucks", []))))
        spin = ctk.CTkEntry(tr, textvariable=num_var, width=52, height=30,
                            fg_color=C["surface"], border_color=C["border2"],
                            text_color=C["text"],
                            font=ctk.CTkFont(family=FONT, size=12))
        spin.pack(side="left")
        spin.bind("<FocusOut>",
                  lambda e, i=i, v=num_var: _set_truck_count(
                      i, v, frame, app, sidebar))
        spin.bind("<Return>",
                  lambda e, i=i, v=num_var: _set_truck_count(
                      i, v, frame, app, sidebar))

        for j, truck in enumerate(depot.get("trucks", [])):
            _truck_card(card, j, truck, row=j + 2)


def _truck_card(parent, truck_i, truck, row):
    color = TRUCK_COLORS[truck_i % len(TRUCK_COLORS)]
    tf = ctk.CTkFrame(parent, fg_color="transparent")
    tf.grid(row=row, column=0, sticky="ew", padx=10, pady=1)
    tf.grid_columnconfigure(1, weight=1)

    ctk.CTkLabel(tf, text="●", text_color=color,
                 font=ctk.CTkFont(size=10), width=18
                 ).grid(row=0, column=0, padx=(2, 0))

    if "name_var" not in truck:
        truck["name_var"] = tk.StringVar(value=f"Vehículo {truck_i+1}")
    ctk.CTkEntry(tf, textvariable=truck["name_var"],
                 fg_color=C["surface"], border_color=C["border2"],
                 text_color=C["text"],
                 font=ctk.CTkFont(family=FONT, size=11), height=26
                 ).grid(row=0, column=1, sticky="ew", padx=4)

    if "vel_var" not in truck:
        truck["vel_var"] = tk.StringVar(value="60")
    vf = ctk.CTkFrame(tf, fg_color="transparent")
    vf.grid(row=0, column=2, sticky="e", padx=(0, 2))
    ctk.CTkEntry(vf, textvariable=truck["vel_var"],
                 width=42, height=26,
                 fg_color=C["surface"], border_color=C["border2"],
                 text_color=C["text"],
                 font=ctk.CTkFont(family=MONO, size=11)
                 ).pack(side="left")
    ctk.CTkLabel(vf, text="km/h",
                 font=ctk.CTkFont(family=FONT, size=10),
                 text_color=C["text3"]).pack(side="left", padx=(3, 0))


def _set_truck_count(depot_i, num_var, frame, app, sidebar):
    try:
        n = max(1, int(str(num_var.get()).strip() or "1"))
    except:
        return
    trucks = app.depots[depot_i].setdefault("trucks", [])
    while len(trucks) < n:
        trucks.append({})
    while len(trucks) > n:
        trucks.pop()
    refresh_depot_list(frame, app, sidebar)


def _remove_depot(i, frame, app, sidebar):
    app.depots.pop(i)
    refresh_depot_list(frame, app, sidebar)


# PASO 6
def _render_resolver(p, app, sidebar):
    _header(p, STEPS[5][0], "Configuración del solver", STEPS[5][2], row=0)
    _divider(p, 1)

    s = _sf(p, 2)
    s.grid_columnconfigure(0, weight=1)
    ctk.CTkLabel(s, text="Resumen del problema",
                 font=ctk.CTkFont(family=FONT, size=11, weight="bold"),
                 text_color=C["text2"]
                 ).grid(row=0, column=0, sticky="w", pady=(0, 4))

    resumen = [
        ("Tipos de mercancía", str(len(app.cargo_types))),
        ("Puntos de entrega",  str(len(app.delivery_nodes))),
        ("Puntos de recogida", str(len(app.pickup_nodes))),
        ("Depósitos",          str(len(app.depots))),
        ("Vehículos totales",
         str(sum(len(d.get("trucks", [])) for d in app.depots))),
    ]
    for i, (label, value) in enumerate(resumen):
        rf = ctk.CTkFrame(s, fg_color="transparent")
        rf.grid(row=i + 1, column=0, sticky="ew", pady=1)
        rf.grid_columnconfigure(0, weight=1)
        ctk.CTkLabel(rf, text=label,
                     font=ctk.CTkFont(family=FONT, size=11),
                     text_color=C["text2"]
                     ).grid(row=0, column=0, sticky="w")
        ctk.CTkLabel(rf, text=value,
                     font=ctk.CTkFont(family=MONO, size=11, weight="bold"),
                     text_color=C["text"]
                     ).grid(row=0, column=1, sticky="e")

    _divider(p, 3)
    s3 = _sf(p, 4)
    s3.grid_columnconfigure(0, weight=1)
    ctk.CTkLabel(s3, text="Tiempo límite del solver (segundos)",
                 font=ctk.CTkFont(family=FONT, size=11, weight="bold"),
                 text_color=C["text2"]
                 ).grid(row=0, column=0, sticky="w", pady=(0, 4))
    app.timelimit_var = tk.StringVar(value="10")
    _entry(s3, app.timelimit_var, 1, w=80)

    _divider(p, 5)
    sidebar.status_lbl = ctk.CTkLabel(
        p, text="En espera",
        font=ctk.CTkFont(family=FONT, size=11),
        text_color=C["text3"])
    sidebar.status_lbl.grid(row=6, column=0, pady=(4, 8))