import tkinter as tk
from tkinter import ttk, messagebox
import random

# Hotel Management Network Simulator - GUI Edition
# Built with Python's standard Tkinter library.

DEPARTMENTS = {
    "Reception": "192.168.10",
    "Billing": "192.168.20",
    "Restaurant": "192.168.30",
    "Housekeeping": "192.168.40",
    "Management": "192.168.50",
}


class HotelNetworkApp:
    def __init__(self, root):
        self.root = root
        root.title("Hotel Management Network")
        root.geometry("1050x700")
        root.minsize(900, 600)
        root.configure(bg="#101827")

        self.dhcp_done = False
        self.devices = []
        self.build_devices()
        self.setup_style()
        self.build_ui()
        self.refresh_table()
        self.log("Application started. Click 'Configure DHCP' to assign IP addresses.")

    def build_devices(self):
        self.devices = []
        for dept, base in DEPARTMENTS.items():
            for n in (1, 2):
                self.devices.append({
                    "name": f"{dept} PC-{n}", "department": dept,
                    "type": "Computer", "ip": "Not assigned",
                    "gateway": f"{base}.1", "dns": "192.168.50.10"
                })
            self.devices.append({
                "name": f"{dept} Printer", "department": dept,
                "type": "Printer", "ip": "Not assigned",
                "gateway": f"{base}.1", "dns": "192.168.50.10"
            })
        self.devices.append({
            "name": "Hotel Management Server", "department": "Server Room",
            "type": "Server", "ip": "192.168.50.10",
            "gateway": "192.168.50.1", "dns": "192.168.50.10"
        })

    def setup_style(self):
        style = ttk.Style()
        try:
            style.theme_use("clam")
        except tk.TclError:
            pass
        style.configure("Treeview", background="#172337", foreground="#e8eef8",
                        fieldbackground="#172337", rowheight=28, borderwidth=0)
        style.configure("Treeview.Heading", background="#243650",
                        foreground="#ffffff", font=("Segoe UI", 10, "bold"))
        style.map("Treeview", background=[("selected", "#2563eb")])
        style.configure("TButton", font=("Segoe UI", 10), padding=8)

    def build_ui(self):
        # Header
        header = tk.Frame(self.root, bg="#101827")
        header.pack(fill="x", padx=22, pady=(18, 10))
        tk.Label(header, text="HOTEL MANAGEMENT NETWORK",
                 font=("Segoe UI", 22, "bold"), fg="#f1f5f9",
                 bg="#101827").pack(anchor="w")
        tk.Label(header, text="Network simulation dashboard  |  DHCP • DNS • Connectivity",
                 font=("Segoe UI", 10), fg="#9fb2ca", bg="#101827").pack(anchor="w", pady=(4, 0))

        # Status cards
        cards = tk.Frame(self.root, bg="#101827")
        cards.pack(fill="x", padx=22, pady=8)
        self.status_vars = {}
        for title, initial in [("DEPARTMENTS", "5"), ("CLIENT DEVICES", "15"),
                               ("SERVER", "OFFLINE"), ("DHCP", "NOT CONFIGURED")]:
            card = tk.Frame(cards, bg="#1c2a3e", padx=14, pady=12,
                            highlightbackground="#2d405b", highlightthickness=1)
            card.pack(side="left", fill="x", expand=True, padx=(0, 10))
            tk.Label(card, text=title, bg="#1c2a3e", fg="#9fb2ca",
                     font=("Segoe UI", 9, "bold")).pack(anchor="w")
            var = tk.StringVar(value=initial)
            self.status_vars[title] = var
            tk.Label(card, textvariable=var, bg="#1c2a3e", fg="#f8fafc",
                     font=("Segoe UI", 15, "bold")).pack(anchor="w", pady=(5, 0))

        # Main content split
        body = tk.Frame(self.root, bg="#101827")
        body.pack(fill="both", expand=True, padx=22, pady=10)

        left = tk.Frame(body, bg="#1c2a3e", padx=14, pady=14)
        left.pack(side="left", fill="y", padx=(0, 12))
        tk.Label(left, text="NETWORK ACTIONS", bg="#1c2a3e", fg="#f1f5f9",
                 font=("Segoe UI", 11, "bold")).pack(anchor="w", pady=(0, 10))

        actions = [
            ("Configure DHCP", self.configure_dhcp),
            ("DNS Lookup", self.dns_lookup),
            ("Ping a Device", self.ping_dialog),
            ("Test Departments", self.test_departments),
            ("Test Printers", self.test_printers),
            ("Show Topology", self.show_topology),
            ("Reset Network", self.reset_network),
        ]
        for label, command in actions:
            ttk.Button(left, text=label, command=command, width=22).pack(fill="x", pady=4)

        tk.Label(left, text="SERVER DNS NAME", bg="#1c2a3e", fg="#9fb2ca",
                 font=("Segoe UI", 9, "bold")).pack(anchor="w", pady=(18, 4))
        tk.Label(left, text="hotelserver.local", bg="#1c2a3e", fg="#7dd3fc",
                 font=("Consolas", 10)).pack(anchor="w")

        right = tk.Frame(body, bg="#1c2a3e", padx=12, pady=12)
        right.pack(side="left", fill="both", expand=True)
        tk.Label(right, text="DEVICE INVENTORY", bg="#1c2a3e", fg="#f1f5f9",
                 font=("Segoe UI", 11, "bold")).pack(anchor="w", pady=(0, 8))

        columns = ("device", "department", "type", "ip", "gateway")
        self.table = ttk.Treeview(right, columns=columns, show="headings")
        headings = {"device": "Device", "department": "Department",
                    "type": "Type", "ip": "IP Address", "gateway": "Gateway"}
        widths = {"device": 190, "department": 120, "type": 90, "ip": 130, "gateway": 130}
        for col in columns:
            self.table.heading(col, text=headings[col])
            self.table.column(col, width=widths[col], anchor="w")
        self.table.pack(fill="both", expand=True)

        # Activity log
        log_frame = tk.Frame(self.root, bg="#1c2a3e", padx=14, pady=10)
        log_frame.pack(fill="x", padx=22, pady=(0, 18))
        tk.Label(log_frame, text="ACTIVITY LOG", bg="#1c2a3e", fg="#f1f5f9",
                 font=("Segoe UI", 10, "bold")).pack(anchor="w")
        self.log_text = tk.Text(log_frame, height=5, bg="#0d1420", fg="#cbd5e1",
                                insertbackground="white", font=("Consolas", 9),
                                relief="flat", wrap="word")
        self.log_text.pack(fill="x", pady=(6, 0))
        self.log_text.configure(state="disabled")

    def log(self, message):
        self.log_text.configure(state="normal")
        self.log_text.insert("end", message + "\n")
        self.log_text.see("end")
        self.log_text.configure(state="disabled")

    def refresh_table(self):
        for item in self.table.get_children():
            self.table.delete(item)
        for d in self.devices:
            self.table.insert("", "end", values=(d["name"], d["department"],
                                                  d["type"], d["ip"], d["gateway"]))

    def configure_dhcp(self):
        for d in self.devices:
            if d["type"] == "Server":
                continue
            if d["ip"] == "Not assigned":
                base = DEPARTMENTS[d["department"]]
                dept_devices = [x for x in self.devices
                                if x["department"] == d["department"] and x["type"] != "Server"]
                address_index = dept_devices.index(d)
                d["ip"] = f"{base}.{100 + address_index}"
        self.dhcp_done = True
        self.status_vars["DHCP"].set("CONFIGURED")
        self.status_vars["SERVER"].set("ONLINE")
        self.log("DHCP configured. Client devices received automatic IP addresses.")
        self.refresh_table()
        messagebox.showinfo("DHCP Complete", "Automatic IP allocation completed for all 15 client devices.")

    def dns_lookup(self):
        hostname = simple_input(self.root, "DNS Lookup", "Enter hostname:", "hotelserver.local")
        if hostname is None:
            return
        if hostname.strip().lower() == "hotelserver.local":
            self.log(f"DNS: {hostname} -> 192.168.50.10 (successful)")
            messagebox.showinfo("DNS Result", f"{hostname}\nResolved IP: 192.168.50.10")
        else:
            self.log(f"DNS failed: hostname '{hostname}' not found.")
            messagebox.showerror("DNS Result", "Hostname not found in DNS records.")

    def ping_dialog(self):
        if not self.dhcp_done:
            messagebox.showwarning("DHCP Required", "First click Configure DHCP.")
            return
        names = [d["name"] for d in self.devices]
        source = simple_choice(self.root, "Ping Device", "Select source device:", names)
        if not source:
            return
        destination = simple_choice(self.root, "Ping Device", "Select destination device:", names)
        if not destination:
            return
        src = next(d for d in self.devices if d["name"] == source)
        dst = next(d for d in self.devices if d["name"] == destination)
        if source == destination:
            messagebox.showwarning("Ping", "Choose two different devices.")
            return
        self.run_ping(src, dst)

    def run_ping(self, src, dst):
        self.log(f"PING: {src['name']} ({src['ip']}) -> {dst['name']} ({dst['ip']})")
        for _ in range(4):
            ms = random.randint(2, 12)
            self.log(f"Reply from {dst['ip']}: bytes=32 time={ms}ms TTL=64")
        self.log("Result: 4 sent, 4 received, 0% packet loss (simulated)")
        messagebox.showinfo("Ping Successful",
            f"{src['name']} -> {dst['name']}\n\n"
            f"Destination IP: {dst['ip']}\n"
            "4 packets sent, 4 received\n"
            "0% packet loss\n\n(Simulation)")

    def test_departments(self):
        if not self.dhcp_done:
            messagebox.showwarning("DHCP Required", "First click Configure DHCP.")
            return
        reception = next(d for d in self.devices if d["name"] == "Reception PC-1")
        targets = ["Billing PC-1", "Restaurant PC-1", "Housekeeping PC-1",
                   "Management PC-1", "Hotel Management Server"]
        self.log("Starting inter-department connectivity tests...")
        for target_name in targets:
            target = next(d for d in self.devices if d["name"] == target_name)
            self.log(f"SUCCESS: {reception['name']} -> {target['name']} ({target['ip']})")
        messagebox.showinfo("Connectivity Tests",
            "All tests passed!\nReception connected successfully to Billing, Restaurant,\n"
            "Housekeeping, Management and the central server.\n\n(Simulation)")

    def test_printers(self):
        if not self.dhcp_done:
            messagebox.showwarning("DHCP Required", "First click Configure DHCP.")
            return
        self.log("Printer connectivity test started.")
        for dept in DEPARTMENTS:
            pc = next(d for d in self.devices if d["name"] == f"{dept} PC-1")
            printer = next(d for d in self.devices if d["name"] == f"{dept} Printer")
            self.log(f"SUCCESS: {pc['name']} -> {printer['name']} ({printer['ip']})")
        messagebox.showinfo("Printer Test", "All five departmental printers are reachable. (Simulation)")

    def show_topology(self):
        win = tk.Toplevel(self.root)
        win.title("Cisco Packet Tracer - Logical Workspace [Hotel_Network.pkt]")
        screen_w = self.root.winfo_screenwidth()
        screen_h = self.root.winfo_screenheight()
        win_w = min(1410, screen_w - 40)
        win_h = min(840, screen_h - 60)
        win.geometry(f"{win_w}x{win_h}")
        win.minsize(1000, 620)
        win.configure(bg="#e2e8f0")

        # Packet Tracer style top workspace toolbar
        top_bar = tk.Frame(win, bg="#cbd5e1", height=34, highlightbackground="#94a3b8", highlightthickness=1)
        top_bar.pack(fill="x")
        tk.Label(top_bar, text="  Logical  ", bg="#ffffff", fg="#0f172a",
                 font=("Segoe UI", 9, "bold"), relief="solid", bd=1).pack(side="left", padx=(10, 4), pady=4)
        tk.Label(top_bar, text="  Physical  ", bg="#e2e8f0", fg="#475569",
                 font=("Segoe UI", 9), relief="groove", bd=1).pack(side="left", padx=2, pady=4)
        tk.Label(top_bar, text="Root > Hotel_Network.pkt (Cisco 2911 ISR + Catalyst 2960-24TT)",
                 bg="#cbd5e1", fg="#1e293b", font=("Segoe UI", 9)).pack(side="left", padx=12)

        mode_color = "#15803d" if self.dhcp_done else "#b45309"
        mode_text = "Realtime  |  Link State: UP (DHCP Active)" if self.dhcp_done else "Realtime  |  Link State: STANDBY (Run DHCP)"
        tk.Label(top_bar, text=mode_text, bg="#cbd5e1", fg=mode_color,
                 font=("Segoe UI", 9, "bold")).pack(side="right", padx=14)

        # Scrollable Canvas Container
        canvas_frame = tk.Frame(win, bg="#ffffff")
        canvas_frame.pack(fill="both", expand=True)

        x_scroll = ttk.Scrollbar(canvas_frame, orient="horizontal")
        y_scroll = ttk.Scrollbar(canvas_frame, orient="vertical")
        canvas = tk.Canvas(
            canvas_frame, bg="#ffffff", highlightthickness=0,
            scrollregion=(0, 0, 1380, 765),
            xscrollcommand=x_scroll.set, yscrollcommand=y_scroll.set
        )
        x_scroll.config(command=canvas.xview)
        y_scroll.config(command=canvas.yview)
        x_scroll.pack(side="bottom", fill="x")
        y_scroll.pack(side="right", fill="y")
        canvas.pack(side="left", fill="both", expand=True)

        # Bottom Live Device Inspector Bar
        status_var = tk.StringVar(value="Hover over any network device to inspect its IP, Gateway, VLAN, and DNS settings.")
        status_bar = tk.Label(win, textvariable=status_var, bg="#1e293b", fg="#e2e8f0",
                              font=("Consolas", 9), anchor="w", padx=14, pady=6)
        status_bar.pack(fill="x", side="bottom")

        def bind_hover(tag, info_text):
            canvas.tag_bind(tag, "<Enter>", lambda _e: status_var.set(info_text))
            canvas.tag_bind(tag, "<Leave>", lambda _e: status_var.set(
                "Hover over any network device to inspect its IP, Gateway, VLAN, and DNS settings."))

        # Subtle Packet Tracer workspace grid dots
        for gx in range(25, 1370, 40):
            for gy in range(25, 755, 40):
                canvas.create_oval(gx, gy, gx + 1, gy + 1, fill="#cbd5e1", outline="")

        link_color = "#22c55e" if self.dhcp_done else "#f59e0b"
        link_outline = "#14532d" if self.dhcp_done else "#78350f"

        def draw_port_badge(x, y, text):
            if not text:
                return
            w = max(24, len(text) * 6 + 6)
            canvas.create_rectangle(x - w // 2, y - 7, x + w // 2, y + 7,
                                    fill="#ffffff", outline="#cbd5e1", width=1)
            canvas.create_text(x, y, text=text, fill="#334155", font=("Consolas", 7, "bold"))

        def pt_cable(x1, y1, x2, y2, src_port="", dst_port="", src_lbl_dist=38, dst_lbl_dist=32):
            canvas.create_line(x1, y1, x2, y2, fill="#1e293b", width=2)
            dx, dy = x2 - x1, y2 - y1
            length = max((dx ** 2 + dy ** 2) ** 0.5, 1.0)
            ux, uy = dx / length, dy / length
            px, py = -uy, ux

            # Source inward-pointing link status triangle
            sx, sy = x1 + ux * 16, y1 + uy * 16
            canvas.create_polygon(
                sx + ux * 5, sy + uy * 5,
                sx - ux * 4 + px * 4, sy - uy * 4 + py * 4,
                sx - ux * 4 - px * 4, sy - uy * 4 - py * 4,
                fill=link_color, outline=link_outline, width=1
            )

            # Destination inward-pointing link status triangle
            ex, ey = x2 - ux * 16, y2 - uy * 16
            canvas.create_polygon(
                ex - ux * 5, ey - uy * 5,
                ex + ux * 4 + px * 4, ey + uy * 4 + py * 4,
                ex + ux * 4 - px * 4, ey + uy * 4 - py * 4,
                fill=link_color, outline=link_outline, width=1
            )

            if src_port and length > src_lbl_dist + 20:
                draw_port_badge(x1 + ux * src_lbl_dist, y1 + uy * src_lbl_dist, src_port)
            if dst_port and length > dst_lbl_dist + 20:
                draw_port_badge(x2 - ux * dst_lbl_dist, y2 - uy * dst_lbl_dist, dst_port)

        def cisco_router(x, y, tag):
            # Cisco 2911 blue cylindrical puck
            canvas.create_oval(x - 36, y - 6, x + 36, y + 22, fill="#1d4ed8", outline="#1e3a8a", width=2, tags=tag)
            canvas.create_rectangle(x - 36, y - 6, x + 36, y + 8, fill="#2563eb", outline="", tags=tag)
            canvas.create_line(x - 36, y - 6, x - 36, y + 8, fill="#1e3a8a", width=2, tags=tag)
            canvas.create_line(x + 36, y - 6, x + 36, y + 8, fill="#1e3a8a", width=2, tags=tag)
            canvas.create_oval(x - 36, y - 20, x + 36, y + 8, fill="#3b82f6", outline="#1e3a8a", width=2, tags=tag)
            # Four-way routing arrows
            canvas.create_line(x - 18, y - 6, x + 18, y - 6, fill="#ffffff", width=2,
                               arrow="both", arrowshape=(6, 7, 3), tags=tag)
            canvas.create_line(x, y - 16, x, y + 4, fill="#ffffff", width=2,
                               arrow="both", arrowshape=(6, 7, 3), tags=tag)
            # Label cleanly to the RIGHT so bottom trunk cable never crosses text
            canvas.create_text(x + 48, y - 10, text="Hotel-Router0", anchor="w",
                               fill="#0f172a", font=("Segoe UI", 10, "bold"), tags=tag)
            canvas.create_text(x + 48, y + 6, text="Cisco 2911 ISR (Inter-VLAN Routing)", anchor="w",
                               fill="#475569", font=("Segoe UI", 8), tags=tag)
            canvas.create_text(x + 48, y + 20, text="Subinterfaces: .10.1 / .20.1 / .30.1 / .40.1 / .50.1", anchor="w",
                               fill="#2563eb", font=("Consolas", 8), tags=tag)
            bind_hover(tag, "Hotel-Router0 (Cisco 2911)  |  Gi0/0 Trunk (802.1Q)  |  Gateways: 192.168.10.1 - 50.1")

        def cisco_switch(x, y, name, model, tag, w=82, label_side="right", info=""):
            h, d = 22, 9
            # Top 3D face
            canvas.create_polygon(
                x - w // 2, y - h // 2,
                x - w // 2 + d, y - h // 2 - d,
                x + w // 2 + d, y - h // 2 - d,
                x + w // 2, y - h // 2,
                fill="#60a5fa", outline="#1e3a8a", width=2, tags=tag
            )
            # Right 3D face
            canvas.create_polygon(
                x + w // 2, y - h // 2,
                x + w // 2 + d, y - h // 2 - d,
                x + w // 2 + d, y + h // 2 - d,
                x + w // 2, y + h // 2,
                fill="#1d4ed8", outline="#1e3a8a", width=2, tags=tag
            )
            # Front face
            canvas.create_rectangle(x - w // 2, y - h // 2, x + w // 2, y + h // 2,
                                    fill="#2563eb", outline="#1e3a8a", width=2, tags=tag)
            # Opposing switching arrows on top
            canvas.create_line(x - 14, y - h // 2 - 3, x + 20, y - h // 2 - 3,
                               fill="#ffffff", width=1, arrow="last", arrowshape=(5, 6, 2), tags=tag)
            canvas.create_line(x + 20, y - h // 2 - 6, x - 14, y - h // 2 - 6,
                               fill="#ffffff", width=1, arrow="last", arrowshape=(5, 6, 2), tags=tag)
            # Front port LEDs
            for px in range(x - w // 2 + 8, x + w // 2 - 6, 8):
                canvas.create_rectangle(px, y - 2, px + 4, y + 3, fill="#93c5fd", outline="", tags=tag)

            # Side-mounted labels prevent cables from EVER overlapping text
            if label_side == "left":
                lx = x - w // 2 - 10
                canvas.create_text(lx, y - 6, text=name, anchor="e",
                                   fill="#0f172a", font=("Segoe UI", 9, "bold"), tags=tag)
                canvas.create_text(lx, y + 8, text=model, anchor="e",
                                   fill="#475569", font=("Segoe UI", 8), tags=tag)
            else:
                lx = x + w // 2 + d + 8
                canvas.create_text(lx, y - 6, text=name, anchor="w",
                                   fill="#0f172a", font=("Segoe UI", 9, "bold"), tags=tag)
                canvas.create_text(lx, y + 8, text=model, anchor="w",
                                   fill="#475569", font=("Segoe UI", 8), tags=tag)

            if info:
                bind_hover(tag, info)

        def cisco_server(x, y, tag):
            # Cisco 3D Server Tower
            canvas.create_polygon(x - 18, y - 28, x - 8, y - 36, x + 22, y - 36, x + 12, y - 28,
                                  fill="#93c5fd", outline="#1e3a8a", width=2, tags=tag)
            canvas.create_polygon(x + 12, y - 28, x + 22, y - 36, x + 22, y + 20, x + 12, y + 28,
                                  fill="#1d4ed8", outline="#1e3a8a", width=2, tags=tag)
            canvas.create_rectangle(x - 18, y - 28, x + 12, y + 28,
                                    fill="#3b82f6", outline="#1e3a8a", width=2, tags=tag)
            for by in (-18, -8, 2):
                canvas.create_rectangle(x - 12, y + by, x + 6, y + by + 5,
                                        fill="#dbeafe", outline="#1e40af", width=1, tags=tag)
            canvas.create_oval(x - 11, y + 15, x - 5, y + 21, fill=link_color, outline="", tags=tag)

            # Label cleanly to the RIGHT of the server
            canvas.create_text(x + 32, y - 16, text="Hotel-Server0", anchor="w",
                               fill="#0f172a", font=("Segoe UI", 10, "bold"), tags=tag)
            canvas.create_text(x + 32, y, text="IP: 192.168.50.10", anchor="w",
                               fill="#2563eb", font=("Consolas", 9, "bold"), tags=tag)
            canvas.create_text(x + 32, y + 15, text="Services: DHCP & DNS", anchor="w",
                               fill="#475569", font=("Segoe UI", 8), tags=tag)
            canvas.create_text(x + 32, y + 29, text="hotelserver.local", anchor="w",
                               fill="#0f766e", font=("Consolas", 8), tags=tag)
            bind_hover(tag, "Hotel-Server0  |  IP: 192.168.50.10  |  GW: 192.168.50.1  |  DNS: hotelserver.local  |  DHCP Active")

        def cisco_pc(x, y, label, dev, tag):
            # Cisco Packet Tracer Desktop PC
            canvas.create_rectangle(x - 16, y - 20, x + 16, y + 2, fill="#3b82f6", outline="#1e3a8a", width=2, tags=tag)
            canvas.create_rectangle(x - 12, y - 16, x + 12, y - 2, fill="#dbeafe", outline="#1d4ed8", width=1, tags=tag)
            canvas.create_rectangle(x - 20, y + 4, x + 20, y + 12, fill="#60a5fa", outline="#1e3a8a", width=2, tags=tag)
            canvas.create_line(x + 5, y + 8, x + 14, y + 8, fill="#1e3a8a", width=2, tags=tag)
            canvas.create_text(x, y + 23, text=label, fill="#0f172a", font=("Segoe UI", 8, "bold"), tags=tag)
            ip_col = "#1d4ed8" if self.dhcp_done else "#64748b"
            canvas.create_text(x, y + 36, text=dev["ip"], fill=ip_col, font=("Consolas", 8), tags=tag)
            bind_hover(tag, f"{dev['name']}  |  IP: {dev['ip']}  |  Mask: 255.255.255.0  |  GW: {dev['gateway']}  |  DNS: {dev['dns']}")

        def cisco_printer(x, y, label, dev, tag):
            # Cisco Packet Tracer Network Printer
            canvas.create_rectangle(x - 12, y - 20, x + 12, y - 8, fill="#f8fafc", outline="#475569", width=1, tags=tag)
            canvas.create_rectangle(x - 19, y - 10, x + 19, y + 6, fill="#60a5fa", outline="#1e3a8a", width=2, tags=tag)
            canvas.create_rectangle(x - 12, y + 3, x + 12, y + 12, fill="#e2e8f0", outline="#475569", width=1, tags=tag)
            canvas.create_text(x, y + 23, text=label, fill="#0f172a", font=("Segoe UI", 8, "bold"), tags=tag)
            ip_col = "#1d4ed8" if self.dhcp_done else "#64748b"
            canvas.create_text(x, y + 36, text=dev["ip"], fill=ip_col, font=("Consolas", 8), tags=tag)
            bind_hover(tag, f"{dev['name']}  |  IP: {dev['ip']}  |  Mask: 255.255.255.0  |  GW: {dev['gateway']}  |  DNS: {dev['dns']}")

        # Title Banner
        canvas.create_text(690, 24, text="HOTEL MANAGEMENT NETWORK — CISCO PACKET TRACER LOGICAL TOPOLOGY",
                           fill="#0f172a", font=("Segoe UI", 13, "bold"))

        # Core Coordinates
        router_x, router_y = 690, 88
        core_x, core_y = 690, 206
        server_x, server_y = 1130, 206

        centers = [148, 419, 690, 961, 1232]
        cluster_fills = ["#eff6ff", "#f5f3ff", "#fff7ed", "#ecfdf5", "#fdf2f8"]
        cluster_borders = ["#93c5fd", "#c4b5fd", "#fdba74", "#6ee7b7", "#f9a8d4"]
        cluster_accents = ["#1d4ed8", "#6d28d9", "#c2410c", "#047857", "#be185d"]
        dept_items = list(DEPARTMENTS.items())

        # Draw Department Cluster Containers First (background layer)
        for idx, ((dept, subnet), cx, bg_col, bd_col, acc_col) in enumerate(
            zip(dept_items, centers, cluster_fills, cluster_borders, cluster_accents)
        ):
            # Cluster rounded-feel container box
            canvas.create_rectangle(cx - 127, 342, cx + 127, 676, fill=bg_col, outline=bd_col, width=2)
            # Clean bottom info strip inside each cluster (zero cable overlap!)
            canvas.create_rectangle(cx - 127, 616, cx + 127, 676, fill="#ffffff", outline=bd_col, width=1)
            canvas.create_text(cx, 629, text=f"{dept.upper()}  •  VLAN {(idx + 1) * 10}",
                               fill=acc_col, font=("Segoe UI", 9, "bold"))
            canvas.create_text(cx, 646, text=f"Subnet: {subnet}.0/24  |  GW: {subnet}.1",
                               fill="#334155", font=("Segoe UI", 8))
            canvas.create_text(cx, 662, text=f"DHCP Pool: {subnet}.100 - .102",
                               fill="#64748b", font=("Consolas", 8))

        # Draw Core Backbone Cables (middle layer)
        # 1. Router -> Core Switch
        pt_cable(router_x, router_y + 22, core_x, core_y - 20, "Gi0/0", "Gi0/1", src_lbl_dist=26, dst_lbl_dist=26)

        # 2. Core Switch -> Hotel Server (reaches completely from switch right edge to server left edge)
        pt_cable(core_x + 54, core_y, server_x - 18, server_y, "Gi0/2", "Fa0", src_lbl_dist=44, dst_lbl_dist=38)

        # 3. Core Switch -> 5 Access Switches & Endpoints
        for idx, ((dept, subnet), cx) in enumerate(zip(dept_items, centers)):
            acc_y = 392
            core_port_x = core_x + (idx - 2) * 20
            # Trunk cable from Core Switch to Department Access Switch
            pt_cable(core_port_x, core_y + 11, cx, acc_y - 20,
                     f"Fa0/{idx + 1}", "Gi0/1", src_lbl_dist=60, dst_lbl_dist=34)

            # Endpoints staggered slightly so full IP strings never collide
            ep_coords = [
                (cx - 80, 514),  # PC-1
                (cx, 554),       # PC-2 (lowered slightly for crisp spacing)
                (cx + 80, 514),  # Printer
            ]
            for p_idx, (ex, ey) in enumerate(ep_coords):
                pt_cable(cx + (p_idx - 1) * 20, acc_y + 11, ex, ey - 20,
                         f"Fa0/{p_idx + 1}", "", src_lbl_dist=42, dst_lbl_dist=24)

            # Draw Access Switch (label on opposite side of incoming cable!)
            lbl_side = "left" if idx < 2 else "right"
            sw_name = f"{dept[:4]}-SW{idx + 1}"
            cisco_switch(
                cx, acc_y, sw_name, "2960-24TT", f"sw_{idx}", w=72, label_side=lbl_side,
                info=f"{sw_name} (Catalyst 2960-24TT)  |  VLAN {(idx + 1) * 10} ({dept})  |  Uplink: Gi0/1 -> Core-Switch0"
            )

            # Draw Department PCs and Printer
            dept_devs = [d for d in self.devices if d["department"] == dept]
            cisco_pc(ep_coords[0][0], ep_coords[0][1], "PC-1", dept_devs[0], f"dev_{idx}_0")
            cisco_pc(ep_coords[1][0], ep_coords[1][1], "PC-2", dept_devs[1], f"dev_{idx}_1")
            cisco_printer(ep_coords[2][0], ep_coords[2][1], "Printer", dept_devs[2], f"dev_{idx}_2")

        # Draw Core Devices on top of cable endpoints
        cisco_router(router_x, router_y, "core_router")
        cisco_switch(
            core_x, core_y, "Core-Switch0", "Catalyst 2960-24TT", "core_switch", w=90, label_side="left",
            info="Core-Switch0 (Catalyst 2960-24TT)  |  Gi0/1: Router Trunk  |  Gi0/2: Hotel-Server0  |  Fa0/1-5: Dept Switches"
        )
        cisco_server(server_x, server_y, "hotel_server")

        # Bottom Cisco Packet Tracer Legend
        canvas.create_rectangle(21, 694, 1359, 750, fill="#f8fafc", outline="#cbd5e1", width=2)
        canvas.create_text(38, 722, text="LEGEND:", anchor="w", fill="#0f172a", font=("Segoe UI", 9, "bold"))

        # Straight-through UP cable sample
        canvas.create_line(110, 722, 165, 722, fill="#1e293b", width=2)
        canvas.create_polygon(123, 722, 115, 718, 115, 726, fill="#22c55e", outline="#14532d")
        canvas.create_polygon(152, 722, 160, 718, 160, 726, fill="#22c55e", outline="#14532d")
        canvas.create_text(175, 722, text="Copper Straight-Through (Link UP)", anchor="w",
                           fill="#334155", font=("Segoe UI", 9))

        # Standby port sample
        canvas.create_polygon(432, 722, 424, 718, 424, 726, fill="#f59e0b", outline="#78350f")
        canvas.create_text(442, 722, text="Standby / Pre-DHCP", anchor="w",
                           fill="#334155", font=("Segoe UI", 9))

        canvas.create_text(615, 722,
                           text="Routing: Router-on-a-Stick (802.1Q)   •   DNS: hotelserver.local -> 192.168.50.10   •   5 VLANs / 15 Endpoints",
                           anchor="w", fill="#475569", font=("Segoe UI", 9))

    def reset_network(self):
        self.build_devices()
        self.dhcp_done = False
        self.status_vars["DHCP"].set("NOT CONFIGURED")
        self.status_vars["SERVER"].set("OFFLINE")
        self.refresh_table()
        self.log("Network reset. All client IP addresses cleared.")
        messagebox.showinfo("Reset", "Network has been reset. Configure DHCP to begin again.")


def simple_input(parent, title, prompt, default=""):
    dialog = tk.Toplevel(parent)
    dialog.title(title)
    dialog.geometry("350x145")
    dialog.transient(parent)
    dialog.grab_set()
    ttk.Label(dialog, text=prompt).pack(padx=15, pady=(15, 5), anchor="w")
    entry = ttk.Entry(dialog, width=38)
    entry.insert(0, default)
    entry.pack(padx=15, pady=5)
    result = {"value": None}

    def accept():
        result["value"] = entry.get()
        dialog.destroy()

    ttk.Button(dialog, text="OK", command=accept).pack(pady=10)
    entry.focus_set()
    dialog.wait_window()
    return result["value"]


def simple_choice(parent, title, prompt, choices):
    dialog = tk.Toplevel(parent)
    dialog.title(title)
    dialog.geometry("370x160")
    dialog.transient(parent)
    dialog.grab_set()
    ttk.Label(dialog, text=prompt).pack(padx=15, pady=(15, 5), anchor="w")
    combo = ttk.Combobox(dialog, values=choices, state="readonly", width=42)
    combo.pack(padx=15, pady=5)
    combo.current(0)
    result = {"value": None}

    def accept():
        result["value"] = combo.get()
        dialog.destroy()

    ttk.Button(dialog, text="Select", command=accept).pack(pady=10)
    dialog.wait_window()
    return result["value"]


if __name__ == "__main__":
    root = tk.Tk()
    app = HotelNetworkApp(root)
    root.mainloop()