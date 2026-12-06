"""
RobRun Pro — Standalone UI Recreation
A safe, self-contained desktop interface prototype. It does NOT attach to,
read from, modify, or automate RobRun or any other game process.
Python 3.9+; uses only the Python standard library (Tkinter).
Run: python robrun_pro_standalone.py
"""
import json
import math
import random
import tkinter as tk
from tkinter import ttk, filedialog, messagebox, colorchooser
from pathlib import Path

APP_TITLE = "ROBRUN PRO  |  STANDALONE"
PURPLE = "#9b5cff"
PURPLE_DARK = "#6e39bd"
BG = "#0b0a10"
PANEL = "#14121c"
PANEL_2 = "#1b1826"
BORDER = "#30283e"
TEXT = "#f1edf8"
MUTED = "#9990a8"
GREEN = "#8ce6b0"

DEFAULTS = {
    "visuals": {
        "show_boxes": True, "show_names": True, "show_distance": True,
        "show_health": True, "show_skeleton": False, "show_direction": False,
        "box_style": "Corner", "max_distance": 250, "accent": "#b78cff"
    },
    "radar": {"enabled": True, "show_names": False, "range": 180, "zoom": 1.0},
    "world": {
        "items": True, "vehicles": True, "objectives": False,
        "item_distance": 150, "vehicle_distance": 300
    },
    "interface": {"menu_key": "INSERT", "show_tooltips": True, "compact_mode": False},
    "profile_name": "Default"
}

class Toggle(tk.Frame):
    def __init__(self, master, label, variable, command=None, description=None):
        super().__init__(master, bg=PANEL)
        self.variable = variable
        self.command = command
        self.label = tk.Label(self, text=label, bg=PANEL, fg=TEXT,
                              font=("Segoe UI", 10, "bold"))
        self.label.pack(anchor="w")
        if description:
            tk.Label(self, text=description, bg=PANEL, fg=MUTED,
                     font=("Segoe UI", 8)).pack(anchor="w", pady=(2, 0))
        self.switch = tk.Checkbutton(
            self, text="ON", variable=variable, command=command,
            indicatoron=False, selectcolor=PURPLE_DARK, bg=PANEL_2,
            fg=TEXT, activebackground=PURPLE_DARK, activeforeground="white",
            font=("Segoe UI", 8, "bold"), bd=0, padx=12, pady=4,
            width=5, relief="flat"
        )
        self.switch.pack(anchor="e", pady=(5, 0))
        self.pack(fill="x", pady=8)

class App:
    def __init__(self, root):
        self.root = root
        self.root.title(APP_TITLE)
        self.root.geometry("1120x740")
        self.root.minsize(940, 640)
        self.root.configure(bg=BG)
        self.config = json.loads(json.dumps(DEFAULTS))
        self.vars = {}
        self.current_tab = "Dashboard"
        self.profile_path = Path.home() / "RobRunProStandalone.json"
        self._style()
        self._build_shell()
        self._build_tabs()
        self._show_tab("Dashboard")
        self.root.bind("<F1>", lambda e: self._show_tab("Dashboard"))
        self.root.bind("<F2>", lambda e: self._show_tab("Visuals"))
        self.root.bind("<F3>", lambda e: self._show_tab("Radar"))
        self.root.bind("<F4>", lambda e: self._show_tab("World"))
        self.root.bind("<Control-s>", lambda e: self.save_profile())
        self.root.bind("<Escape>", lambda e: self._status("Menu remains open — standalone preview"))
        self._status("Ready • Standalone preview mode")

    def _style(self):
        style = ttk.Style()
        style.theme_use("clam")
        style.configure("TCombobox", fieldbackground=PANEL_2, background=PANEL_2,
                        foreground=TEXT, arrowcolor=PURPLE, bordercolor=BORDER)
        style.map("TCombobox", fieldbackground=[("readonly", PANEL_2)],
                  foreground=[("readonly", TEXT)])
        style.configure("Horizontal.TScale", background=PANEL, troughcolor=PANEL_2)

    def _build_shell(self):
        top = tk.Frame(self.root, bg="#100d18", height=66)
        top.pack(fill="x")
        top.pack_propagate(False)
        tk.Label(top, text="◈", fg=PURPLE, bg="#100d18",
                 font=("Segoe UI Symbol", 25, "bold")).pack(side="left", padx=(22, 10))
        brand = tk.Frame(top, bg="#100d18")
        brand.pack(side="left", pady=12)
        tk.Label(brand, text="ROBRUN PRO", fg=TEXT, bg="#100d18",
                 font=("Segoe UI", 15, "bold")).pack(anchor="w")
        tk.Label(brand, text="STANDALONE CONTROL CENTER", fg=MUTED, bg="#100d18",
                 font=("Segoe UI", 7, "bold")).pack(anchor="w")
        tk.Label(top, text="●  LOCAL MODE", fg=GREEN, bg="#100d18",
                 font=("Segoe UI", 8, "bold")).pack(side="right", padx=24)
        self.body = tk.Frame(self.root, bg=BG)
        self.body.pack(fill="both", expand=True)
        self.sidebar = tk.Frame(self.body, bg="#100e16", width=205)
        self.sidebar.pack(side="left", fill="y")
        self.sidebar.pack_propagate(False)
        tk.Label(self.sidebar, text="CONTROL MENU", bg="#100e16", fg=MUTED,
                 font=("Segoe UI", 8, "bold")).pack(anchor="w", padx=19, pady=(23, 12))
        self.nav = {}
        for name, glyph in [
            ("Dashboard", "⌂"), ("Visuals", "◎"), ("Radar", "◉"),
            ("World", "◇"), ("Profiles", "▤"), ("Settings", "⚙")
        ]:
            b = tk.Button(self.sidebar, text=f"  {glyph}    {name}", anchor="w",
                          command=lambda n=name: self._show_tab(n),
                          bg="#100e16", fg=MUTED, activebackground=PANEL_2,
                          activeforeground=TEXT, bd=0, relief="flat",
                          font=("Segoe UI", 10), padx=14, pady=12, cursor="hand2")
            b.pack(fill="x", padx=10, pady=2)
            self.nav[name] = b
        tk.Frame(self.sidebar, bg=BORDER, height=1).pack(fill="x", padx=17, pady=18)
        tk.Label(self.sidebar, text="BUILD  1.0.0", bg="#100e16", fg="#6f667d",
                 font=("Segoe UI", 8)).pack(side="bottom", anchor="w", padx=20, pady=18)
        self.content = tk.Frame(self.body, bg=BG)
        self.content.pack(side="left", fill="both", expand=True)
        self.status = tk.Label(self.root, text="", anchor="w", bg="#100d18",
                               fg=MUTED, font=("Segoe UI", 8), padx=16, pady=7)
        self.status.pack(fill="x", side="bottom")

    def _build_tabs(self):
        self.pages = {}
        for name in ("Dashboard", "Visuals", "Radar", "World", "Profiles", "Settings"):
            self.pages[name] = tk.Frame(self.content, bg=BG)

    def _show_tab(self, name):
        self.current_tab = name
        for page in self.pages.values():
            page.pack_forget()
        self.pages[name].pack(fill="both", expand=True)
        for n, button in self.nav.items():
            button.configure(bg=PANEL_2 if n == name else "#100e16",
                             fg=TEXT if n == name else MUTED)
        if not self.pages[name].winfo_children():
            getattr(self, f"_page_{name.lower()}")(self.pages[name])

    def _heading(self, parent, title, subtitle):
        wrap = tk.Frame(parent, bg=BG)
        wrap.pack(fill="x", padx=28, pady=(25, 18))
        tk.Label(wrap, text=title, bg=BG, fg=TEXT,
                 font=("Segoe UI", 20, "bold")).pack(anchor="w")
        tk.Label(wrap, text=subtitle, bg=BG, fg=MUTED,
                 font=("Segoe UI", 9)).pack(anchor="w", pady=(4, 0))

    def _card(self, parent, title, subtitle=None):
        card = tk.Frame(parent, bg=PANEL, highlightbackground=BORDER, highlightthickness=1)
        tk.Label(card, text=title.upper(), bg=PANEL, fg=PURPLE,
                 font=("Segoe UI", 8, "bold")).pack(anchor="w", padx=16, pady=(14, 4))
        if subtitle:
            tk.Label(card, text=subtitle, bg=PANEL, fg=MUTED,
                     font=("Segoe UI", 8)).pack(anchor="w", padx=16, pady=(0, 8))
        inner = tk.Frame(card, bg=PANEL)
        inner.pack(fill="both", expand=True, padx=16, pady=(5, 15))
        return card, inner

    def _button(self, parent, text, command, primary=False):
        return tk.Button(parent, text=text, command=command,
                         bg=PURPLE_DARK if primary else PANEL_2, fg=TEXT,
                         activebackground=PURPLE, activeforeground="white",
                         bd=0, padx=14, pady=8, font=("Segoe UI", 9, "bold"),
                         cursor="hand2", relief="flat")

    def _var(self, key, default):
        if key not in self.vars:
            self.vars[key] = tk.BooleanVar(value=bool(default))
        return self.vars[key]

    def _page_dashboard(self, page):
        self._heading(page, "Dashboard", "A quick overview of your local standalone configuration.")
        row = tk.Frame(page, bg=BG)
        row.pack(fill="x", padx=28)
        for title, value, note in [
            ("APPLICATION", "RobRun Pro", "Standalone UI build"),
            ("PROFILE", self.config["profile_name"], "Local configuration"),
            ("STATUS", "READY", "No game process connected")
        ]:
            card, inner = self._card(row, title, note)
            tk.Label(inner, text=value, bg=PANEL, fg=TEXT,
                     font=("Segoe UI", 15, "bold")).pack(anchor="w")
            card.pack(side="left", fill="both", expand=True, padx=(0, 10))
        lower = tk.Frame(page, bg=BG)
        lower.pack(fill="both", expand=True, padx=28, pady=18)
        card, inner = self._card(lower, "Quick launch", "Open a feature panel or preview the sample scene.")
        card.pack(side="left", fill="both", expand=True, padx=(0, 10))
        for name in ("Visuals", "Radar", "World", "Profiles"):
            self._button(inner, f"Open {name}", lambda n=name: self._show_tab(n)).pack(fill="x", pady=4)
        card2, inner2 = self._card(lower, "Preview scene", "Synthetic sample data only — not connected to RobRun.")
        card2.pack(side="left", fill="both", expand=True)
        self.preview_canvas = tk.Canvas(inner2, bg="#0a0910", height=230,
                                        highlightthickness=1, highlightbackground=BORDER)
        self.preview_canvas.pack(fill="both", expand=True, pady=5)
        self._draw_preview(self.preview_canvas, radar=False)
        tk.Label(page, text="This build is an independent interface demo. It does not read game memory, inject code, or alter gameplay.",
                 bg=BG, fg=MUTED, font=("Segoe UI", 8)).pack(anchor="w", padx=29, pady=(8, 0))

    def _section_columns(self, page):
        frame = tk.Frame(page, bg=BG)
        frame.pack(fill="both", expand=True, padx=28, pady=(0, 22))
        left = tk.Frame(frame, bg=BG)
        left.pack(side="left", fill="both", expand=True, padx=(0, 10))
        right = tk.Frame(frame, bg=BG)
        right.pack(side="left", fill="both", expand=True, padx=(10, 0))
        return left, right

    def _add_toggle(self, parent, key, label, default, group, description=""):
        var = self._var(key, self.config[group].get(key, default))
        Toggle(parent, label, var, lambda: self._status(f"{label}: {'enabled' if var.get() else 'disabled'}"),
               description)

    def _add_slider(self, parent, label, key, default, minimum, maximum, suffix="", group=None):
        line = tk.Frame(parent, bg=PANEL)
        line.pack(fill="x", pady=9)
        tk.Label(line, text=label, bg=PANEL, fg=TEXT,
                 font=("Segoe UI", 9, "bold")).pack(anchor="w")
        value = tk.IntVar(value=int(self.config[group].get(key, default)) if group else default)
        readout = tk.Label(line, text=f"{value.get()}{suffix}", bg=PANEL, fg=PURPLE,
                           font=("Segoe UI", 9, "bold"))
        readout.pack(anchor="e")
        scale = tk.Scale(line, from_=minimum, to=maximum, orient="horizontal",
                         variable=value, showvalue=False, bg=PANEL, fg=TEXT,
                         troughcolor=PANEL_2, activebackground=PURPLE,
                         highlightthickness=0, bd=0,
                         command=lambda v: readout.configure(text=f"{int(float(v))}{suffix}"))
        scale.pack(fill="x")
        self.vars[f"slider_{key}"] = value
        return value

    def _page_visuals(self, page):
        self._heading(page, "Visual settings", "Configure the appearance of the synthetic preview.")
        left, right = self._section_columns(page)
        card, inner = self._card(left, "Player overlay", "Preview-only display switches.")
        card.pack(fill="x", pady=(0, 12))
        for key, label, default, desc in [
            ("show_boxes", "Bounding boxes", True, "Draw sample entity outlines"),
            ("show_names", "Player names", True, "Show labels in the preview"),
            ("show_distance", "Distance labels", True, "Display simulated distances"),
            ("show_health", "Health bars", True, "Display sample health indicators"),
            ("show_skeleton", "Skeleton lines", False, "Illustrative line overlay"),
            ("show_direction", "Direction markers", False, "Show simple heading arrows")
        ]:
            self._add_toggle(inner, key, label, default, "visuals", desc)
        card2, inner2 = self._card(left, "Range", "Controls affect the local preview only.")
        card2.pack(fill="x")
        self._add_slider(inner2, "Maximum display distance", "max_distance", 250, 25, 500, " m", "visuals")
        card3, inner3 = self._card(right, "Style", "Customize the preview overlay.")
        card3.pack(fill="x", pady=(0, 12))
        tk.Label(inner3, text="Box style", bg=PANEL, fg=TEXT).pack(anchor="w")
        self.box_style = tk.StringVar(value=self.config["visuals"]["box_style"])
        ttk.Combobox(inner3, textvariable=self.box_style, values=["Corner", "Full", "Outline"],
                     state="readonly").pack(fill="x", pady=(5, 15))
        self._button(inner3, "Choose accent color", self.choose_accent).pack(fill="x")
        card4, inner4 = self._card(right, "Live preview", "Synthetic entities; no game data.")
        card4.pack(fill="both", expand=True)
        canvas = tk.Canvas(inner4, bg="#09080e", height=290, highlightthickness=1,
                           highlightbackground=BORDER)
        canvas.pack(fill="both", expand=True)
        self._draw_preview(canvas, radar=False)

    def _page_radar(self, page):
        self._heading(page, "Radar", "An isolated radar mockup populated with generated sample markers.")
        left, right = self._section_columns(page)
        card, inner = self._card(left, "Radar controls")
        card.pack(fill="x")
        self._add_toggle(inner, "enabled", "Radar enabled", True, "radar", "Show the standalone radar panel.")
        self._add_toggle(inner, "show_names", "Marker labels", False, "radar", "Label synthetic sample markers.")
        self._add_slider(inner, "Radar range", "range", 180, 50, 500, " m", "radar")
        self._add_slider(inner, "Zoom", "zoom", 1, 1, 4, "x", "radar")
        card2, inner2 = self._card(right, "Radar preview", "Markers are randomly generated sample points.")
        card2.pack(fill="both", expand=True)
        self.radar_canvas = tk.Canvas(inner2, bg="#09080e", height=390,
                                      highlightthickness=1, highlightbackground=BORDER)
        self.radar_canvas.pack(fill="both", expand=True)
        self._draw_preview(self.radar_canvas, radar=True)
        self._button(inner2, "Regenerate sample markers", lambda: self._draw_preview(self.radar_canvas, radar=True)).pack(anchor="e", pady=8)

    def _page_world(self, page):
        self._heading(page, "World markers", "Configure illustrative item and vehicle markers in the sample scene.")
        left, right = self._section_columns(page)
        card, inner = self._card(left, "Marker categories")
        card.pack(fill="x", pady=(0, 12))
        self._add_toggle(inner, "items", "Item markers", True, "world", "Toggle sample collectible markers.")
        self._add_toggle(inner, "vehicles", "Vehicle markers", True, "world", "Toggle sample vehicle markers.")
        self._add_toggle(inner, "objectives", "Objective markers", False, "world", "Toggle sample objective markers.")
        card2, inner2 = self._card(left, "Marker distance")
        card2.pack(fill="x")
        self._add_slider(inner2, "Item range", "item_distance", 150, 25, 500, " m", "world")
        self._add_slider(inner2, "Vehicle range", "vehicle_distance", 300, 25, 800, " m", "world")
        card3, inner3 = self._card(right, "Sample world list", "Example data, not live game entities.")
        card3.pack(fill="both", expand=True)
        for name, kind, distance in [
            ("Supply crate", "ITEM", "42 m"), ("Medical kit", "ITEM", "86 m"),
            ("Utility vehicle", "VEHICLE", "132 m"), ("Objective marker", "OBJECTIVE", "210 m")
        ]:
            line = tk.Frame(inner3, bg=PANEL_2)
            line.pack(fill="x", pady=4)
            tk.Label(line, text=name, bg=PANEL_2, fg=TEXT, font=("Segoe UI", 9)).pack(side="left", padx=10, pady=9)
            tk.Label(line, text=f"{kind}  •  {distance}", bg=PANEL_2, fg=PURPLE,
                     font=("Segoe UI", 8, "bold")).pack(side="right", padx=10)

    def _page_profiles(self, page):
        self._heading(page, "Profiles", "Save, load, and export local interface settings.")
        left, right = self._section_columns(page)
        card, inner = self._card(left, "Current profile")
        card.pack(fill="x")
        tk.Label(inner, text="Profile name", bg=PANEL, fg=TEXT).pack(anchor="w")
        self.profile_name = tk.StringVar(value=self.config["profile_name"])
        tk.Entry(inner, textvariable=self.profile_name, bg=PANEL_2, fg=TEXT,
                 insertbackground=TEXT, relief="flat").pack(fill="x", pady=(5, 12), ipady=7)
        self._button(inner, "Save profile", self.save_profile, True).pack(fill="x", pady=4)
        self._button(inner, "Load profile", self.load_profile).pack(fill="x", pady=4)
        self._button(inner, "Export profile as…", self.export_profile).pack(fill="x", pady=4)
        self._button(inner, "Import profile…", self.import_profile).pack(fill="x", pady=4)
        card2, inner2 = self._card(right, "Profile notes", "Local JSON configuration.")
        card2.pack(fill="both", expand=True)
        tk.Label(inner2, text="Profiles store display toggles, slider values, selected styles, and interface preferences. They do not store or affect game data.",
                 bg=PANEL, fg=MUTED, wraplength=350, justify="left",
                 font=("Segoe UI", 9)).pack(anchor="w")
        tk.Label(inner2, text=f"Default save location:\n{self.profile_path}",
                 bg=PANEL, fg=TEXT, wraplength=350, justify="left",
                 font=("Segoe UI", 8)).pack(anchor="w", pady=18)

    def _page_settings(self, page):
        self._heading(page, "Settings", "Application preferences and keyboard shortcuts.")
        left, right = self._section_columns(page)
        card, inner = self._card(left, "Interface")
        card.pack(fill="x")
        self._add_toggle(inner, "show_tooltips", "Show tooltips", True, "interface",
                         "Display contextual help in the application.")
        self._add_toggle(inner, "compact_mode", "Compact mode", False, "interface",
                         "Reserved UI preference for a denser layout.")
        card2, inner2 = self._card(left, "Keyboard shortcuts", "Shortcuts work while this app is focused.")
        card2.pack(fill="x", pady=12)
        for key, action in [("F1", "Dashboard"), ("F2", "Visuals"), ("F3", "Radar"), ("F4", "World"), ("Ctrl+S", "Save profile")]:
            row = tk.Frame(inner2, bg=PANEL_2)
            row.pack(fill="x", pady=3)
            tk.Label(row, text=key, bg=PANEL_2, fg=PURPLE,
                     font=("Segoe UI", 9, "bold"), width=10).pack(side="left", padx=8, pady=7)
            tk.Label(row, text=action, bg=PANEL_2, fg=TEXT,
                     font=("Segoe UI", 9)).pack(side="left")
        card3, inner3 = self._card(right, "About and safety")
        card3.pack(fill="both", expand=True)
        tk.Label(inner3, text="RobRun Pro — Standalone UI Recreation\nVersion 1.0.0\n\nThis is an independent desktop UI prototype. It does not connect to RobRun, inspect process memory, inject into the game, automate gameplay, or bypass anti-cheat systems.\n\nAll radar, player, item, and vehicle data shown in this app is synthetic sample data.",
                 bg=PANEL, fg=MUTED, justify="left", wraplength=350,
                 font=("Segoe UI", 9)).pack(anchor="w")

    def _draw_preview(self, canvas, radar=False):
        canvas.delete("all")
        canvas.update_idletasks()
        w = max(canvas.winfo_width(), 260)
        h = max(canvas.winfo_height(), 210)
        if radar:
            cx, cy = w/2, h/2
            radius = min(w, h) * .39
            for r in (radius, radius*.66, radius*.33):
                canvas.create_oval(cx-r, cy-r, cx+r, cy+r, outline="#3b2d50")
            canvas.create_line(cx-radius, cy, cx+radius, cy, fill="#30243e")
            canvas.create_line(cx, cy-radius, cx, cy+radius, fill="#30243e")
            canvas.create_oval(cx-4, cy-4, cx+4, cy+4, fill=PURPLE, outline="")
            for i in range(9):
                angle = random.random()*math.tau
                dist = random.random()*radius*.88
                x, y = cx+math.cos(angle)*dist, cy+math.sin(angle)*dist
                canvas.create_oval(x-4, y-4, x+4, y+4, fill="#c9a8ff", outline="")
            canvas.create_text(12, 12, text="SYNTHETIC RADAR", anchor="nw",
                              fill=MUTED, font=("Segoe UI", 8, "bold"))
            return
        canvas.create_text(12, 12, text="SAMPLE SCENE  /  LOCAL PREVIEW", anchor="nw",
                           fill=MUTED, font=("Segoe UI", 8, "bold"))
        for i, (x, y, name, dist, health) in enumerate([
            (.30, .48, "Sample A", "42 m", 82), (.67, .57, "Sample B", "76 m", 56),
            (.52, .30, "Sample C", "118 m", 94)
        ]):
            px, py = w*x, h*y
            if self._current_flag("show_boxes", True):
                bw, bh = 48, 78
                color = self.config["visuals"].get("accent", "#b78cff")
                canvas.create_rectangle(px-bw/2, py-bh/2, px+bw/2, py+bh/2,
                                        outline=color, width=2)
            if self._current_flag("show_names", True):
                canvas.create_text(px, py-53, text=name, fill=TEXT,
                                   font=("Segoe UI", 8, "bold"))
            if self._current_flag("show_distance", True):
                canvas.create_text(px, py+49, text=dist, fill=MUTED,
                                   font=("Segoe UI", 8))
            if self._current_flag("show_health", True):
                canvas.create_rectangle(px-24, py+43, px+24, py+47, fill="#342a40", outline="")
                canvas.create_rectangle(px-24, py+43, px-24+48*health/100, py+47,
                                        fill=GREEN, outline="")
            if self._current_flag("show_skeleton", False):
                canvas.create_line(px, py-25, px, py+20, fill="#e5d5ff", width=2)
                canvas.create_line(px, py-10, px-15, py+7, fill="#e5d5ff", width=2)
                canvas.create_line(px, py-10, px+15, py+7, fill="#e5d5ff", width=2)
                canvas.create_line(px, py+20, px-12, py+38, fill="#e5d5ff", width=2)
                canvas.create_line(px, py+20, px+12, py+38, fill="#e5d5ff", width=2)

    def _current_flag(self, key, default):
        var = self.vars.get(key)
        return var.get() if isinstance(var, tk.BooleanVar) else default

    def choose_accent(self):
        chosen = colorchooser.askcolor(color=self.config["visuals"]["accent"], title="Choose preview accent")
        if chosen and chosen[1]:
            self.config["visuals"]["accent"] = chosen[1]
            self._status(f"Preview accent set to {chosen[1]}")
            self._show_tab("Visuals")
            self._show_tab("Dashboard")
            self._show_tab("Visuals")

    def _collect(self):
        data = json.loads(json.dumps(DEFAULTS))
        data["profile_name"] = self.profile_name.get() if hasattr(self, "profile_name") else self.config["profile_name"]
        for group, settings in DEFAULTS.items():
            if not isinstance(settings, dict):
                continue
            for key, default in settings.items():
                var = self.vars.get(key)
                if isinstance(var, tk.BooleanVar):
                    data[group][key] = bool(var.get())
                elif key == "box_style" and hasattr(self, "box_style"):
                    data[group][key] = self.box_style.get()
                elif key == "accent":
                    data[group][key] = self.config[group].get(key, default)
                elif f"slider_{key}" in self.vars:
                    data[group][key] = self.vars[f"slider_{key}"].get()
                elif key in self.config[group]:
                    data[group][key] = self.config[group][key]
        return data

    def save_profile(self):
        data = self._collect()
        self.config = data
        path = self.profile_path
        try:
            path.write_text(json.dumps(data, indent=2), encoding="utf-8")
            self._status(f"Profile saved: {path}")
            messagebox.showinfo("Profile saved", f"Saved local profile to:\n{path}")
        except OSError as exc:
            messagebox.showerror("Save failed", str(exc))

    def load_profile(self):
        path = self.profile_path
        if not path.exists():
            messagebox.showinfo("No profile found", "No default profile exists yet. Save one first or import a JSON profile.")
            return
        self._load_from_path(path)

    def export_profile(self):
        path = filedialog.asksaveasfilename(defaultextension=".json",
                    filetypes=[("JSON profile", "*.json")], initialfile="RobRunPro-profile.json")
        if path:
            Path(path).write_text(json.dumps(self._collect(), indent=2), encoding="utf-8")
            self._status(f"Exported profile: {path}")

    def import_profile(self):
        path = filedialog.askopenfilename(filetypes=[("JSON profile", "*.json")])
        if path:
            self._load_from_path(Path(path))

    def _load_from_path(self, path):
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
            for group in ("visuals", "radar", "world", "interface"):
                if group in data:
                    self.config[group].update(data[group])
            self.config["profile_name"] = data.get("profile_name", "Imported")
            self.vars.clear()
            for name in self.pages:
                for child in self.pages[name].winfo_children():
                    child.destroy()
            self._show_tab(self.current_tab)
            self._status(f"Loaded profile: {path}")
        except (OSError, ValueError, TypeError) as exc:
            messagebox.showerror("Load failed", f"Could not load profile:\n{exc}")

    def _status(self, message):
        self.status.configure(text=f"  {message}")

if __name__ == "__main__":
    root = tk.Tk()
    app = App(root)
    root.mainloop()
