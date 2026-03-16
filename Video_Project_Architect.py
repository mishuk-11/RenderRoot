import os
import tkinter as tk
from tkinter import filedialog, messagebox
import webbrowser

class RenderRoot:
    def __init__(self, root):
        self.root = root
        self.root.title("RenderRoot v1.0.3")
        self.root.geometry("500x820")
        
        # Official Color Palette
        self.colors = {
            "bg": "#01161e",        # Ink Black
            "primary": "#124559",   # Dark Teal
            "secondary": "#598392", # Air Force Blue
            "accent": "#aec3b0",    # Ash Grey
            "text": "#eff6e0"       # Beige
        }

        self.root.configure(bg=self.colors["bg"])
        
        self.structure = {
            "Assets": ["Graphics", "Overlays", "Logos"],
            "Documents": ["Scripts", "Briefs", "Invoices"],
            "Edit Data": ["Project Files", "Proxies", "Cache"],
            "Audio": ["Music", "SFX", "VO"],
            "Raw Footage": ["Camera A", "Camera B", "B-Roll"],
            "Output": ["Drafts", "Final Render"]
        }

        self.folder_vars = {}
        self.subfolder_frames = {}
        self.selected_path = None
        
        self.setup_ui()

    def open_github(self, event):
        webbrowser.open_new("https://github.com/mishuk-11/")

    def setup_ui(self):
        # Header Section
        header_frame = tk.Frame(self.root, bg=self.colors["bg"])
        header_frame.pack(pady=(25, 10))

        header = tk.Label(header_frame, text="RenderRoot", font=("Segoe UI", 26, "bold"),
                         bg=self.colors["bg"], fg=self.colors["accent"])
        header.pack()
        
        tagline = tk.Label(header_frame, text="V I D E O   P R O J E C T   A R C H I T E C T", 
                                font=("Segoe UI", 7, "bold"),
                                bg=self.colors["bg"], fg=self.colors["secondary"])
        tagline.pack()

        # Input Section
        input_frame = tk.Frame(self.root, bg=self.colors["bg"])
        input_frame.pack(fill="x", padx=40)

        tk.Label(input_frame, text="PROJECT NAME", font=("Segoe UI", 9, "bold"), 
                 bg=self.colors["bg"], fg=self.colors["secondary"]).pack(anchor="w", pady=(10, 0))
        self.name_entry = tk.Entry(input_frame, bg=self.colors["primary"], fg=self.colors["text"], 
                                  insertbackground="white", borderwidth=0, font=("Segoe UI", 11))
        self.name_entry.pack(fill="x", pady=(5, 15), ipady=8)

        tk.Label(input_frame, text="BASE LOCATION", font=("Segoe UI", 9, "bold"), 
                 bg=self.colors["bg"], fg=self.colors["secondary"]).pack(anchor="w")
        path_frame = tk.Frame(input_frame, bg=self.colors["bg"])
        path_frame.pack(fill="x")
        
        self.path_label = tk.Label(path_frame, text="Select root directory...", bg=self.colors["primary"], 
                                  fg=self.colors["secondary"], anchor="w", font=("Segoe UI", 9, "italic"))
        self.path_label.pack(side="left", fill="x", expand=True, ipady=8, padx=(0, 5))
        
        btn_browse = tk.Button(path_frame, text="BROWSE", command=self.browse_path, 
                              bg=self.colors["secondary"], fg=self.colors["bg"], 
                              relief="flat", font=("Segoe UI", 8, "bold"), cursor="hand2")
        btn_browse.pack(side="right")

        # Selection Controls
        ctrl_frame = tk.Frame(self.root, bg=self.colors["bg"])
        ctrl_frame.pack(fill="x", padx=40, pady=15)
        
        tk.Button(ctrl_frame, text="SELECT ALL", command=lambda: self.toggle_all(True), 
                  bg=self.colors["bg"], fg=self.colors["accent"], relief="flat", 
                  font=("Segoe UI", 8, "bold"), cursor="hand2").pack(side="left")
        tk.Button(ctrl_frame, text="CLEAR SELECTION", command=lambda: self.toggle_all(False), 
                  bg=self.colors["bg"], fg=self.colors["accent"], relief="flat", 
                  font=("Segoe UI", 8, "bold"), cursor="hand2").pack(side="left", padx=15)

        # --- SCROLLABLE FOLDERS SECTION (BUG FIX AREA) ---
        container = tk.Frame(self.root, bg=self.colors["bg"])
        container.pack(fill="both", expand=True, padx=40)

        self.canvas = tk.Canvas(container, bg=self.colors["bg"], highlightthickness=0)
        self.scroll_frame = tk.Frame(self.canvas, bg=self.colors["bg"])
        self.scrollbar = tk.Scrollbar(container, orient="vertical", command=self.canvas.yview)
        
        self.canvas.configure(yscrollcommand=self.scrollbar.set)
        self.scrollbar.pack(side="right", fill="y")
        self.canvas.pack(side="left", fill="both", expand=True)
        self.canvas_window = self.canvas.create_window((0, 0), window=self.scroll_frame, anchor="nw")

        # Bind MouseWheel to both Canvas and the scroll_frame (v1.0.3 Fix)
        self.canvas.bind_all("<MouseWheel>", self._on_mousewheel)

        self.render_checkboxes()
        
        # Footer Action Button
        self.btn_create = tk.Button(self.root, text="BUILD PROJECT ROOT", command=self.create_folders,
                              bg=self.colors["accent"], fg=self.colors["bg"], font=("Segoe UI", 11, "bold"), 
                              pady=12, relief="flat", cursor="hand2")
        self.btn_create.pack(fill="x", padx=40, pady=20)

        # Credits & Version
        footer_frame = tk.Frame(self.root, bg=self.colors["bg"])
        footer_frame.pack(pady=(0, 20))
        
        tk.Label(footer_frame, text="Developer: ", bg=self.colors["bg"], 
                 fg=self.colors["secondary"], font=("Segoe UI", 9)).pack(side="left")
        
        link = tk.Label(footer_frame, text="Inzamam Islam", bg=self.colors["bg"], 
                       fg=self.colors["accent"], font=("Segoe UI", 9, "underline", "bold"), cursor="hand2")
        link.pack(side="left")
        link.bind("<Button-1>", self.open_github)
        
        tk.Label(self.root, text="v1.0.3", font=("Segoe UI", 7), bg=self.colors["bg"], 
                 fg=self.colors["primary"]).place(relx=0.98, rely=0.98, anchor="se")

        self.scroll_frame.bind("<Configure>", lambda e: self.canvas.configure(scrollregion=self.canvas.bbox("all")))
        self.canvas.bind("<Configure>", lambda e: self.canvas.itemconfig(self.canvas_window, width=e.width))

    # Scroll Logic (v1.0.3 Fix)
    def _on_mousewheel(self, event):
        # Windows handles units differently than Linux/macOS
        self.canvas.yview_scroll(int(-1*(event.delta/120)), "units")

    def render_checkboxes(self):
        for main_folder, subfolders in self.structure.items():
            group_frame = tk.Frame(self.scroll_frame, bg=self.colors["bg"])
            group_frame.pack(fill="x", anchor="w")
            
            var = tk.BooleanVar(value=False)
            self.folder_vars[main_folder] = {"var": var, "subs": {}}
            
            cb = tk.Checkbutton(group_frame, text=main_folder.upper(), variable=var, 
                               bg=self.colors["bg"], fg=self.colors["text"],
                               selectcolor=self.colors["primary"], activebackground=self.colors["bg"],
                               activeforeground=self.colors["accent"], font=("Segoe UI", 10, "bold"),
                               command=lambda m=main_folder: self.toggle_sub_visibility(m))
            cb.pack(anchor="w", pady=2)

            sub_f = tk.Frame(group_frame, bg=self.colors["bg"], padx=30)
            self.subfolder_frames[main_folder] = sub_f

            for sub in subfolders:
                sub_var = tk.BooleanVar(value=False)
                self.folder_vars[main_folder]["subs"][sub] = sub_var
                scb = tk.Checkbutton(sub_f, text=sub, variable=sub_var,
                                    bg=self.colors["bg"], fg=self.colors["secondary"],
                                    selectcolor=self.colors["primary"], activebackground=self.colors["bg"],
                                    font=("Segoe UI", 9))
                scb.pack(anchor="w", pady=1)

    def toggle_sub_visibility(self, main_folder):
        if self.folder_vars[main_folder]["var"].get():
            self.subfolder_frames[main_folder].pack(fill="x", anchor="w", pady=(0, 5))
        else:
            self.subfolder_frames[main_folder].pack_forget()
            for sub_var in self.folder_vars[main_folder]["subs"].values():
                sub_var.set(False)

    def browse_path(self):
        path = filedialog.askdirectory()
        if path:
            self.path_label.config(text=path, fg=self.colors["text"], font=("Segoe UI", 9))
            self.selected_path = path

    def toggle_all(self, state):
        for main_folder, data in self.folder_vars.items():
            data["var"].set(state)
            self.toggle_sub_visibility(main_folder)
            for sub_var in data["subs"].values():
                sub_var.set(state)

    def create_folders(self):
        proj_name = self.name_entry.get().strip()
        if not proj_name or not self.selected_path:
            messagebox.showwarning("Incomplete", "Please provide a Project Name and Location.")
            return

        full_path = os.path.join(self.selected_path, proj_name)
        try:
            os.makedirs(full_path, exist_ok=True)
            for main_folder, data in self.folder_vars.items():
                if data["var"].get():
                    os.makedirs(os.path.join(full_path, main_folder), exist_ok=True)
                    for sub, sub_var in data["subs"].items():
                        if sub_var.get():
                            os.makedirs(os.path.join(full_path, main_folder, sub), exist_ok=True)
            messagebox.showinfo("RenderRoot", f"Success! Project '{proj_name}' is ready.")
        except Exception as e:
            messagebox.showerror("Error", f"Failed to build root: {e}")

if __name__ == "__main__":
    root = tk.Tk()
    app = RenderRoot(root)
    root.mainloop()