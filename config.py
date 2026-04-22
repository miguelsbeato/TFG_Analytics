C = {
    "bg":        "#f5f6f8",
    "surface":   "#ffffff",
    "panel":     "#f9fafb",
    "card":      "#ffffff",
    "border":    "#e5e7eb",
    "border2":   "#d1d5db",
    "accent":    "#2563eb",
    "accent_lt": "#eff6ff",
    "accent_md": "#bfdbfe",
    "success":   "#16a34a",
    "success_lt":"#f0fdf4",
    "warning":   "#d97706",
    "warning_lt":"#fffbeb",
    "danger":    "#dc2626",
    "danger_lt": "#fef2f2",
    "text":      "#111827",
    "text2":     "#6b7280",
    "text3":     "#9ca3af",
    "delivery":  "#ea580c",
    "pickup":    "#0891b2",
    "depot":     "#7c3aed",
}

NODE_COLORS = {
    "default":  "#cbd5e1",
    "delivery": "#ea580c",
    "pickup":   "#0891b2",
    "depot":    "#7c3aed",
}

TRUCK_COLORS = [
    "#2563eb", "#ea580c", "#7c3aed", "#059669",
    "#dc2626", "#d97706", "#0891b2", "#db2777",
]

FONT = "Segoe UI"
MONO = "Consolas"

STEPS = [
    ("1", "Grafo",      "Carga el archivo de red viaria"),
    ("2", "Mercancías", "Define los tipos de carga"),
    ("3", "Entregas",   "Marca los puntos de entrega"),
    ("4", "Recogidas",  "Marca los puntos de recogida"),
    ("5", "Flota",      "Configura depósitos y vehículos"),
    ("6", "Resolver",   "Ejecuta la optimización"),
]