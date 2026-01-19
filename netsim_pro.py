import tkinter as tk
from tkinter import ttk, simpledialog, messagebox, Menu
import math
import random
from collections import deque
import time

# --- MODERN DARK THEME ---
THEME = {
    "bg": "#1f1f1f",           # Main Dark Background (Modern)
    "sidebar": "#252526",      # Sidebar/Panel Background
    "canvas": "#121212",       # Very Dark Canvas - Icon backgrounds will blend into this.
    "grid": "#2d2d2d",         # Faint Grid Lines
    "text": "#cccccc",         # Light Text
    "accent": "#007acc",       # VS Code Blue Accent
    "link": "#777777",         # Light Gray Cables
    "highlight": "#f1c40f",    # Yellow Highlight
    "ping": "#e74c3c",         # Red Ping Packet
}

# --- DEVICE COLORS ---
DEVICE_COLORS = {
    "PC": "#3498db",           # Bright Blue
    "Switch": "#2ecc71",       # Emerald Green
    "Router": "#e67e22",       # Carrot Orange
}

# --- SIMULATION CONSTANTS ---
PACKET_SIZE_BITS = 8000 

class Link:
    """Represents a connection between two nodes with physical parameters."""
    def __init__(self, canvas, node1, node2, bandwidth=100, delay=5):
        self.canvas = canvas
        self.node1 = node1
        self.node2 = node2
        
        # DEFAULT LINK PROPERTIES
        self.bandwidth = bandwidth  # Mbps
        self.delay = delay          # ms (Propagation Delay)
        
        self.id = canvas.create_line(node1.x, node1.y, node2.x, node2.y, 
                                   fill=THEME["link"], width=3, capstyle=tk.ROUND, tags='link')
        
        node1.connections.append(node2)
        node2.connections.append(node1)
        
        node1.links.append(self)
        node2.links.append(self)
        
        self.canvas.tag_bind(self.id, "<Button-3>", self.show_context_menu)

    def update(self):
        """Redraws the line based on current node coordinates."""
        self.canvas.coords(self.id, self.node1.x, self.node1.y, self.node2.x, self.node2.y)
        
    def show_context_menu(self, event):
        """Right-click menu for link properties (Allows Editing)."""
        m = Menu(self.canvas, tearoff=0, bg=THEME["sidebar"], fg=THEME["text"])
        m.add_command(label=f"Current BW: {self.bandwidth} Mbps", state=tk.DISABLED)
        m.add_command(label=f"Current Delay: {self.delay} ms", state=tk.DISABLED)
        m.add_separator()
        m.add_command(label="Configure Link Properties (EDIT)", command=self.configure)
        m.add_command(label="Delete Link", command=lambda: self.node1.app.delete_link(self))
        m.post(event.x_root, event.y_root)

    def configure(self):
        """Prompts user to set Bandwidth and Delay."""
        try:
            new_bw = simpledialog.askinteger("Configure Bandwidth", "Enter Bandwidth (Mbps):", initialvalue=self.bandwidth, minvalue=1)
            if new_bw is None: return
            
            new_delay = simpledialog.askfloat("Configure Delay", "Enter Propagation Delay (ms):", initialvalue=self.delay, minvalue=0.1)
            if new_delay is None: return
            
            self.bandwidth = new_bw
            self.delay = new_delay
            self.node1.app.status_var.set(f"Link properties EDITED: BW={new_bw} Mbps, Delay={new_delay} ms")
            
        except Exception as e:
            messagebox.showerror("Error", "Invalid input. Please enter numbers.")

class Node:
    """Represents a graphical network device with custom vector icons."""
    def __init__(self, canvas, x, y, node_type, name, app_ref):
        self.canvas = canvas
        self.x = x
        self.y = y
        self.type = node_type
        self.name = name
        self.app = app_ref
        self.ip = f"192.168.1.{random.randint(2, 254)}"
        self.mac = "00:1A:2B:" + ":".join(["%02x" % random.randint(0, 255) for _ in range(3)])
        self.connections = [] 
        self.links = [] 
        self.ids = [] 
        self.draw_icon()
        
    def draw_icon(self):
        """Draws detailed icons and the fixed text label."""
        main_color = DEVICE_COLORS[self.type]
        outline_color = THEME["text"]
        
        # 1. Selection Halo (Hidden by default)
        self.halo = self.canvas.create_oval(self.x-35, self.y-35, self.x+35, self.y+35, 
                                          fill=THEME["highlight"], state="hidden", outline="")
        self.ids.append(self.halo)

        if self.type == "PC":
            monitor_body = self.canvas.create_rectangle(self.x-25, self.y-20, self.x+25, self.y+10, fill=main_color, outline=outline_color, width=2)
            monitor_screen = self.canvas.create_rectangle(self.x-22, self.y-17, self.x+22, self.y+7, fill="#1abc9c", outline="") 
            stand_neck = self.canvas.create_line(self.x, self.y+10, self.x, self.y+20, fill=outline_color, width=3)
            stand_base = self.canvas.create_line(self.x-10, self.y+20, self.x+10, self.y+20, fill=outline_color, width=3)
            globe = self.canvas.create_oval(self.x-10, self.y-30, self.x+30, self.y+10, fill="#1c7ed8", outline=outline_color, width=1)
            self.canvas.tag_lower(globe) 
            self.ids.extend([monitor_body, monitor_screen, stand_neck, stand_base, globe])
            
        elif self.type == "Switch":
            body = self.canvas.create_rectangle(self.x-25, self.y-10, self.x+25, self.y+10, fill=main_color, outline=outline_color, width=2)
            for i in range(-20, 25, 10):
                self.canvas.create_oval(self.x + i - 3, self.y + 4, self.x + i + 3, self.y + 8, fill="#f1c40f")
            self.ids.append(body)
            
        elif self.type == "Router":
            body = self.canvas.create_rectangle(self.x-25, self.y-10, self.x+25, self.y+10, fill=main_color, outline=outline_color, width=2)
            ant1 = self.canvas.create_line(self.x-15, self.y-10, self.x-15, self.y-30, fill=outline_color, width=2)
            ant2 = self.canvas.create_line(self.x+15, self.y-10, self.x+15, self.y-30, fill=outline_color, width=2)
            l1 = self.canvas.create_oval(self.x - 18, self.y - 6, self.x - 12, self.y - 2, fill="#2ecc71")
            l2 = self.canvas.create_oval(self.x - 6, self.y - 6, self.x - 0, self.y - 2, fill="#f1c40f") 
            l3 = self.canvas.create_oval(self.x + 6, self.y - 6, self.x + 12, self.y - 2, fill="#e74c3c")
            a1 = self.canvas.create_arc(self.x - 15, self.y - 35, self.x + 15, self.y - 15, style=tk.ARC, outline=DEVICE_COLORS["PC"], width=3, start=225, extent=90)
            a2 = self.canvas.create_arc(self.x - 10, self.y - 30, self.x + 10, self.y - 20, style=tk.ARC, outline=DEVICE_COLORS["PC"], width=3, start=225, extent=90)

            self.ids.extend([body, ant1, ant2, l1, l2, l3, a1, a2])

        # 2. Text Label is created and added to self.ids to ensure it's moved once by the loop
        self.text_id = self.canvas.create_text(self.x, self.y+40, text=self.name, 
                                             fill=THEME["text"], font=("Arial", 9, "bold"))
        self.ids.append(self.text_id) # Ensure text ID is in the list of items to move
        
        # 3. Bindings
        for item in self.ids:
            self.canvas.tag_bind(item, "<Button-1>", self.on_click)
            self.canvas.tag_bind(item, "<B1-Motion>", self.on_drag)
            self.canvas.tag_bind(item, "<Button-3>", self.on_right_click)

    def on_click(self, event):
        self._drag_data = {'x': event.x, 'y': event.y}
        self.app.handle_node_click(self)

    def on_drag(self, event):
        if self.app.mode == "Select":
            dx = event.x - self._drag_data['x']
            dy = event.y - self._drag_data['y']
            
            # Move all parts of the icon and the text label (since text_id is in self.ids)
            for item in self.ids: self.canvas.move(item, dx, dy)
            
            # FIX: REMOVED the redundant: self.canvas.move(self.text_id, dx, dy)
            
            self.x += dx
            self.y += dy
            self.app.update_links(self)
            
            self._drag_data['x'] = event.x
            self._drag_data['y'] = event.y

    def on_right_click(self, event):
        m = Menu(self.canvas, tearoff=0, bg=THEME["sidebar"], fg=THEME["text"])
        m.add_command(label="Rename Node", command=self.rename)
        m.add_command(label="Set IP Address", command=self.config_ip)
        m.add_separator()
        m.add_command(label="View Routing Table", command=self.show_routing)
        m.add_command(label="Delete Device", command=lambda: self.app.delete_node(self))
        m.post(event.x_root, event.y_root)

    def rename(self):
        new_name = simpledialog.askstring("Rename", "Enter new name:", initialvalue=self.name)
        if new_name:
            self.name = new_name
            self.canvas.itemconfig(self.text_id, text=new_name)
            self.app.show_properties(self)

    def config_ip(self):
        new_ip = simpledialog.askstring("IP Configuration", "Enter new IP address:", initialvalue=self.ip)
        if new_ip:
            self.ip = new_ip
            self.app.show_properties(self)

    def show_routing(self):
        routes = f"Routing Table for {self.name}\n" + "="*30 + "\n"
        routes += "Dest Network    | Interface\n"
        routes += f"192.168.1.0/24  | eth0 (Connected)\n"
        messagebox.showinfo("Routing Table (Simulated)", routes)

    def set_highlight(self, active):
        state = "normal" if active else "hidden"
        self.canvas.itemconfig(self.halo, state=state)

class NetSimPro(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("NetSim Pro - Advanced Network Simulator (v5.1 Fixed Drag)")
        self.geometry("1100x700")
        self.configure(bg=THEME["bg"])
        
        self.nodes = []
        self.links = [] 
        self.mode = "Select"
        self.conn_source = None 
        self.counters = {"PC": 1, "Switch": 1, "Router": 1}
        
        self.setup_ui()
        self.draw_grid()

    def setup_ui(self):
        # --- UI SETUP (Toolbar, Canvas, Info Panel, Status Bar) ---
        toolbar = tk.Frame(self, bg=THEME["sidebar"], height=60, pady=10)
        toolbar.pack(side=tk.TOP, fill=tk.X)
        
        def make_btn(text, color, cmd):
            return tk.Button(toolbar, text=text, bg=color, fg="white", font=("Arial", 10, "bold"),
                           relief="flat", padx=15, pady=5, cursor="hand2", command=cmd)

        tk.Label(toolbar, text="TOOLS:", bg=THEME["sidebar"], fg=THEME["text"], font=("Arial", 10, "bold")).pack(side=tk.LEFT, padx=10)
        
        make_btn("Cursor (Drag)", "#555", lambda: self.set_mode("Select")).pack(side=tk.LEFT, padx=5)
        make_btn("+ PC", DEVICE_COLORS["PC"], lambda: self.set_mode("Add PC")).pack(side=tk.LEFT, padx=5)
        make_btn("+ Switch", DEVICE_COLORS["Switch"], lambda: self.set_mode("Add Switch")).pack(side=tk.LEFT, padx=5)
        make_btn("+ Router", DEVICE_COLORS["Router"], lambda: self.set_mode("Add Router")).pack(side=tk.LEFT, padx=5)
        
        tk.Label(toolbar, text=" | ", bg=THEME["sidebar"], fg="#777").pack(side=tk.LEFT, padx=10)
        
        make_btn("🔗 Connect", THEME["accent"], lambda: self.set_mode("Connect")).pack(side=tk.LEFT, padx=5)
        make_btn("📡 Ping Test", THEME["ping"], lambda: self.set_mode("Ping")).pack(side=tk.LEFT, padx=5)
        
        container = tk.Frame(self, bg=THEME["bg"])
        container.pack(fill=tk.BOTH, expand=True)
        
        self.canvas = tk.Canvas(container, bg=THEME["canvas"], highlightthickness=0)
        self.canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=10, pady=10)
        self.canvas.bind("<Button-1>", self.on_canvas_bg_click)
        
        self.info_panel = tk.Frame(container, bg=THEME["sidebar"], width=250, padx=15, pady=15)
        self.info_panel.pack(side=tk.RIGHT, fill=tk.Y, padx=(0, 10), pady=10)
        self.info_panel.pack_propagate(False)
        
        tk.Label(self.info_panel, text="DEVICE PROPERTIES", bg=THEME["sidebar"], font=("Arial", 11, "bold"), fg=THEME["accent"]).pack(pady=10)
        self.prop_label = tk.Label(self.info_panel, text="Click a device to see its details.", bg=THEME["sidebar"], fg=THEME["text"], justify="left", anchor="w")
        self.prop_label.pack(fill=tk.X)

        self.status_var = tk.StringVar()
        self.status_var.set("Welcome! Build your network using the tools above.")
        status_bar = tk.Label(self, textvariable=self.status_var, bg=THEME["sidebar"], fg=THEME["text"], font=("Arial", 10), anchor="w", padx=10, pady=5)
        status_bar.pack(side=tk.BOTTOM, fill=tk.X)
    
    def draw_grid(self):
        w, h = 2000, 2000
        for i in range(0, w, 50):
            self.canvas.create_line([(i, 0), (i, h)], fill=THEME["grid"], tag='grid')
        for i in range(0, h, 50):
            self.canvas.create_line([(0, i), (w, i)], fill=THEME["grid"], tag='grid')
        self.canvas.tag_lower('grid')

    def set_mode(self, mode):
        self.mode = mode
        self.conn_source = None
        self.ping_source = None
        self.update_highlights()
        
        instructions = {
            "Select": "Drag devices to move them. Right-click for options.",
            "Add PC": "➡️ Click on the dark canvas to place the PC.",
            "Add Switch": "➡️ Click on the dark canvas to place the Switch.",
            "Add Router": "➡️ Click on the dark canvas to place the Router.",
            "Connect": "Step 1: Click the FIRST device to connect (it will highlight).",
            "Ping": "Step 1: Click the SOURCE device for the ping (it will highlight)."
        }
        self.status_var.set(f"MODE: {mode.upper()} | {instructions.get(mode, '')}")

    def on_canvas_bg_click(self, event):
        if self.mode.startswith("Add"):
            node_type = self.mode.split(" ")[1]
            name = f"{node_type}{self.counters[node_type]}"
            self.counters[node_type] += 1
            new_node = Node(self.canvas, event.x, event.y, node_type, name, self)
            self.nodes.append(new_node)
            self.set_mode("Select") 

    def handle_node_click(self, node):
        self.show_properties(node)
        
        if self.mode == "Connect":
            if self.conn_source is None:
                self.conn_source = node
                node.set_highlight(True)
                self.status_var.set(f"Connecting {node.name}... Now click the DESTINATION device.")
            elif self.conn_source != node:
                if node in self.conn_source.connections:
                    messagebox.showerror("Error", "Link already exists!")
                    self.conn_source.set_highlight(False)
                    self.conn_source = None
                    self.set_mode("Select")
                    return
                
                # Use default BW (100) and Delay (5)
                link = Link(self.canvas, self.conn_source, node, bandwidth=100, delay=5) 
                self.links.append(link) 
                
                self.conn_source.set_highlight(False)
                self.conn_source = None
                self.set_mode("Select")
                self.status_var.set(f"Connection successful! Default BW=100 Mbps, Delay=5 ms. Right-click the cable to edit.")
                
        elif self.mode == "Ping":
            if self.ping_source is None:
                self.ping_source = node
                node.set_highlight(True)
                self.status_var.set(f"Source: {node.name}. Now click the DESTINATION device.")
            elif self.ping_source != node:
                self.status_var.set(f"Pinging from {self.ping_source.name} to {node.name}...")
                self.run_ping(self.ping_source, node)
                self.ping_source.set_highlight(False)
                self.ping_source = None
                self.set_mode("Select")

    def update_links(self, moved_node):
        for link in self.links:
            if link.node1 == moved_node or link.node2 == moved_node:
                link.update()

    def update_highlights(self):
        for n in self.nodes:
            n.set_highlight(False)

    def show_properties(self, node):
        if node:
            info = (
                f"Name: {node.name}\n"
                f"Type: {node.type}\n\n"
                f"IP Address: {node.ip}\n"
                f"MAC Address: {node.mac}\n\n"
                f"Status: UP"
            )
        else:
            info = "No device selected."

        self.prop_label.config(text=info, fg=THEME["text"])

    def get_link_between(self, n1, n2):
        for link in self.links:
            if (link.node1 == n1 and link.node2 == n2) or (link.node1 == n2 and link.node2 == n1):
                return link
        return None

    def delete_node(self, node):
        if not messagebox.askyesno("Delete Device", f"Are you sure you want to delete {node.name}?"):
            return

        links_to_remove = [link for link in self.links if link.node1 == node or link.node2 == node]
        
        for link in links_to_remove:
            self.canvas.delete(link.id)
            self.links.remove(link)
            
            other_node = link.node2 if link.node1 == node else link.node1
            if node in other_node.connections:
                other_node.connections.remove(node)
                other_node.links.remove(link)
            
        for item in node.ids: self.canvas.delete(item)
        self.nodes.remove(node)
        
        self.show_properties(None) 
        self.status_var.set(f"Deleted {node.name} and all its connections.")

    def delete_link(self, link):
        self.canvas.delete(link.id)
        self.links.remove(link)
        
        link.node1.connections.remove(link.node2)
        link.node2.connections.remove(link.node1)
        link.node1.links.remove(link)
        link.node2.links.remove(link)
        
        self.status_var.set("Link deleted.")

    # --- PING SIMULATION WITH DELAY/BANDWIDTH CALCULATION ---
    def run_ping(self, start_node, end_node):
        queue = deque([[start_node]])
        visited = {start_node}
        path = None
        
        while queue:
            current_path = queue.popleft()
            node = current_path[-1]
            if node == end_node:
                path = current_path
                break
            for neighbor in node.connections:
                if neighbor not in visited:
                    visited.add(neighbor)
                    new_path = list(current_path)
                    new_path.append(neighbor)
                    queue.append(new_path)
        
        if path:
            self.animate_packet(path, 0)
        else:
            messagebox.showerror("Ping Failed", "Destination Host Unreachable (No Path Found)")

    def animate_packet(self, path, idx):
        if idx >= len(path) - 1:
            messagebox.showinfo("Ping Success", "Ping Reply Received!")
            self.status_var.set("Ping Complete. Select a new mode.")
            return
            
        n1 = path[idx]
        n2 = path[idx+1]
        link = self.get_link_between(n1, n2)
        
        if link is None: return

        # 1. Calculate Simulation Time (Total time for one hop)
        bw_bps = link.bandwidth * 1_000_000 
        trans_time_s = PACKET_SIZE_BITS / bw_bps 
        sim_factor = 100 
        total_time_ms = (link.delay + (trans_time_s * 1000)) * sim_factor
        
        # 2. Setup Animation Speed
        steps = 40
        delay_per_step_ms = int(total_time_ms / steps) 
        
        dx = (n2.x - n1.x) / steps
        dy = (n2.y - n1.y) / steps
        
        # Create the moving red packet dot (the "ball")
        pkt = self.canvas.create_oval(n1.x-5, n1.y-5, n1.x+5, n1.y+5, fill=THEME["ping"], outline="white")
        self.canvas.tag_raise(pkt)
        
        self.status_var.set(f"Transmitting via {link.bandwidth} Mbps link... Estimated time: {total_time_ms/1000:.2f} s (Simulated)")

        def step(i):
            if i < steps:
                self.canvas.move(pkt, dx, dy)
                self.after(delay_per_step_ms, lambda: step(i+1))
            else:
                self.canvas.delete(pkt)
                self.animate_packet(path, idx+1)
        step(0)

if __name__ == "__main__":
    try:
        app = NetSimPro()
        app.mainloop()
    except Exception as e:
        messagebox.showerror("Fatal Error", f"An unexpected error occurred: {e}")