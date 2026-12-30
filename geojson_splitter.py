import json
import os
import sys
import tkinter as tk
from tkinter import ttk, filedialog, messagebox
from collections import defaultdict


class GeoJSONSplitter:
    def __init__(self, root):
        self.root = root
        self.root.title("GeoJSON Splitter - Indonesia")
        self.root.geometry("640x620")
        self.root.resizable(True, True)
        self.data = None
        self.by_province = {}
        self.by_district = defaultdict(list)
        self.by_subdistrict = defaultdict(list)
        self.by_village = defaultdict(list)
        self.build_ui()

    def build_ui(self):
        pad = {"padx": 8, "pady": 4}

        # Input file
        frame_in = ttk.LabelFrame(self.root, text="Input File")
        frame_in.pack(fill="x", **pad)
        ttk.Label(frame_in, text="File:").grid(row=0, column=0, sticky="w")
        self.input_var = tk.StringVar()
        ttk.Entry(frame_in, textvariable=self.input_var, width=70).grid(row=0, column=1, sticky="we")
        ttk.Button(frame_in, text="Browse...", command=self.browse_input).grid(row=0, column=2, **pad)
        ttk.Button(frame_in, text="Load", command=self.load_input).grid(row=0, column=3, **pad)
        frame_in.columnconfigure(1, weight=1)

        # Filter area
        frame_filter = ttk.LabelFrame(self.root, text="Filter (kosongkan = semua)")
        frame_filter.pack(fill="x", **pad)

        labels = ["Provinsi", "Kabupaten/Kota", "Kecamatan", "Desa/Kelurahan"]
        self.filter_vars = {}
        self.filter_combos = {}
        for i, label in enumerate(labels):
            ttk.Label(frame_filter, text=label).grid(row=i, column=0, sticky="w", padx=4, pady=2)
            var = tk.StringVar()
            self.filter_vars[label] = var
            combo = ttk.Combobox(frame_filter, textvariable=var, width=50, state="disabled")
            combo.grid(row=i, column=1, sticky="we", padx=4, pady=2)
            # Enable typing search
            combo.bind("<KeyRelease>", lambda e, c=combo: self.on_combo_type(e, c))
            self.filter_combos[label] = combo
        frame_filter.columnconfigure(1, weight=1)

        # Output folder
        frame_out = ttk.LabelFrame(self.root, text="Output")
        frame_out.pack(fill="x", **pad)
        ttk.Label(frame_out, text="Folder:").grid(row=0, column=0, sticky="w")
        app_path = sys.executable if getattr(sys, "frozen", False) else os.path.abspath(__file__)
        self.output_var = tk.StringVar(value=os.path.join(os.path.dirname(app_path), "output"))
        ttk.Entry(frame_out, textvariable=self.output_var, width=70).grid(row=0, column=1, sticky="we")
        ttk.Button(frame_out, text="Browse...", command=self.browse_output).grid(row=0, column=2, **pad)
        frame_out.columnconfigure(1, weight=1)

        # Progress
        frame_prog = ttk.LabelFrame(self.root, text="Progress")
        frame_prog.pack(fill="x", **pad)
        self.progress = ttk.Progressbar(frame_prog, mode="determinate")
        self.progress.pack(fill="x", **pad)
        self.status_var = tk.StringVar(value="Siap")
        ttk.Label(frame_prog, textvariable=self.status_var).pack(anchor="w", **pad)

        # Log
        frame_log = ttk.LabelFrame(self.root, text="Log")
        frame_log.pack(fill="both", expand=True, **pad)
        self.log_text = tk.Text(frame_log, height=6, state="disabled", bg="#fafafa")
        scrollbar = ttk.Scrollbar(frame_log, orient="vertical", command=self.log_text.yview)
        self.log_text.configure(yscrollcommand=scrollbar.set)
        scrollbar.pack(side="right", fill="y")
        self.log_text.pack(fill="both", expand=True)

        # Buttons
        frame_btn = ttk.Frame(self.root)
        frame_btn.pack(fill="x", **pad)
        ttk.Button(frame_btn, text="Split", command=self.start_split).pack(side="left", **pad)
        ttk.Button(frame_btn, text="Clear Log", command=self.clear_log).pack(side="left", **pad)

        # Combobox bindings
        for name, combo in self.filter_combos.items():
            combo.bind("<<ComboboxSelected>>", lambda e, c=combo: self.on_combo_select(e, c))
        
        self.filter_combos["Provinsi"].bind("<<ComboboxSelected>>", lambda e: self.on_province_change())
        self.filter_combos["Kabupaten/Kota"].bind("<<ComboboxSelected>>", lambda e: self.on_district_change())
        self.filter_combos["Kecamatan"].bind("<<ComboboxSelected>>", lambda e: self.on_subdistrict_change())

    def log(self, msg):
        self.log_text.configure(state="normal")
        self.log_text.insert("end", msg + "\n")
        self.log_text.see("end")
        self.log_text.configure(state="disabled")

    def clear_log(self):
        self.log_text.configure(state="normal")
        self.log_text.delete("1.0", "end")
        self.log_text.configure(state="disabled")

    def on_combo_type(self, event, combo):
        """Filter dropdown values based on typed text"""
        if event.keysym in ("Up", "Down", "Return", "Escape", "Tab"):
            return
        typed = combo.get().strip().lower()
        if not typed:
            combo["values"] = combo.original_values
        else:
            combo["values"] = [v for v in combo.original_values if typed in v.lower()]

    def on_combo_select(self, event, combo):
        """Store selected value and clear filter"""
        val = combo.get()
        combo["values"] = combo.original_values

    def browse_input(self):
        path = filedialog.askopenfilename(
            title="Pilih File GeoJSON",
            filetypes=[("GeoJSON", "*.geojson"), ("JSON", "*.json"), ("All Files", "*.*")],
        )
        if path:
            self.input_var.set(path)

    def browse_output(self):
        path = filedialog.askdirectory(title="Pilih Folder Output")
        if path:
            self.output_var.set(path)

    def load_input(self):
        if not self.input_var.get():
            messagebox.showwarning("Peringatan", "Pilih file input terlebih dahulu.")
            return
        if not os.path.isfile(self.input_var.get()):
            messagebox.showerror("Error", "File tidak ditemukan.")
            return
        try:
            self.status_var.set("Loading file...")
            self.root.update_idletasks()
            with open(self.input_var.get(), "r", encoding="utf-8") as f:
                self.data = json.load(f)

            self.by_province = {}
            self.by_district = defaultdict(list)
            self.by_subdistrict = defaultdict(list)
            self.by_village = defaultdict(list)

            for feat in self.data:
                prov = feat.get("province", "")
                dist = feat.get("district", "")
                subd = feat.get("sub_district", "")
                vill = feat.get("village", "")
                self.by_province.setdefault(prov, 0)
                self.by_province[prov] += 1
                self.by_district[(prov, dist)].append(feat)
                self.by_subdistrict[(prov, dist, subd)].append(feat)
                self.by_village[(prov, dist, subd, vill)].append(feat)

            provinces = sorted(self.by_province.keys())
            self.filter_combos["Provinsi"]["values"] = provinces
            self.filter_combos["Provinsi"].original_values = provinces
            self.filter_combos["Provinsi"].config(state="normal")
            self.filter_combos["Kabupaten/Kota"].config(state="normal")
            self.filter_combos["Kecamatan"].config(state="normal")
            self.filter_combos["Desa/Kelurahan"].config(state="normal")
            self.status_var.set(f"Loaded {len(self.data)} features, {len(provinces)} provinces")
            self.log(f"Loaded {len(self.data)} features from {self.input_var.get()}")
        except Exception as e:
            messagebox.showerror("Error", str(e))
            self.status_var.set("Siap")

    def on_province_change(self, event=None):
        prov = self.filter_vars["Provinsi"].get()
        self.filter_vars["Kabupaten/Kota"].set("")
        self.filter_vars["Kecamatan"].set("")
        self.filter_vars["Desa/Kelurahan"].set("")
        self.filter_combos["Kabupaten/Kota"]["values"] = []
        self.filter_combos["Kecamatan"]["values"] = []
        self.filter_combos["Desa/Kelurahan"]["values"] = []
        if not prov:
            return
        districts = sorted({k[1] for k in self.by_district.keys() if k[0] == prov})
        self.filter_combos["Kabupaten/Kota"]["values"] = districts
        self.filter_combos["Kabupaten/Kota"].original_values = districts

    def on_district_change(self, event=None):
        prov = self.filter_vars["Provinsi"].get()
        dist = self.filter_vars["Kabupaten/Kota"].get()
        self.filter_vars["Kecamatan"].set("")
        self.filter_vars["Desa/Kelurahan"].set("")
        self.filter_combos["Kecamatan"]["values"] = []
        self.filter_combos["Desa/Kelurahan"]["values"] = []
        if not dist:
            return
        subds = sorted({k[2] for k in self.by_subdistrict.keys() if k[0] == prov and k[1] == dist})
        self.filter_combos["Kecamatan"]["values"] = subds
        self.filter_combos["Kecamatan"].original_values = subds

    def on_subdistrict_change(self, event=None):
        prov = self.filter_vars["Provinsi"].get()
        dist = self.filter_vars["Kabupaten/Kota"].get()
        subd = self.filter_vars["Kecamatan"].get()
        self.filter_vars["Desa/Kelurahan"].set("")
        self.filter_combos["Desa/Kelurahan"]["values"] = []
        if not subd:
            return
        villages = sorted({k[3] for k in self.by_village.keys() if k[0] == prov and k[1] == dist and k[2] == subd})
        self.filter_combos["Desa/Kelurahan"]["values"] = villages
        self.filter_combos["Desa/Kelurahan"].original_values = villages

    def get_filtered_data(self):
        if self.data is None:
            return []
        prov = self.filter_vars["Provinsi"].get()
        dist = self.filter_vars["Kabupaten/Kota"].get()
        subd = self.filter_vars["Kecamatan"].get()
        vill = self.filter_vars["Desa/Kelurahan"].get()

        result = []
        for feat in self.data:
            if prov and feat.get("province") != prov:
                continue
            if dist and feat.get("district") != dist:
                continue
            if subd and feat.get("sub_district") != subd:
                continue
            if vill and feat.get("village") != vill:
                continue
            result.append(feat)
        return result

    def start_split(self):
        if self.data is None:
            messagebox.showwarning("Peringatan", "Load file terlebih dahulu.")
            return
        try:
            self.progress["value"] = 0
            self.status_var.set("Filtering...")
            self.root.update_idletasks()
            self.root.after(50, self.do_split)
        except Exception as e:
            messagebox.showerror("Error", str(e))

    def do_split(self):
        filtered = self.get_filtered_data()
        if not filtered:
            messagebox.showwarning("Peringatan", "Tidak ada data yang sesuai filter.")
            self.status_var.set("Siap")
            return

        output_dir = self.output_var.get()
        os.makedirs(output_dir, exist_ok=True)
        self.log(f"Filtered features: {len(filtered)}")
        self.log("-" * 40)

        prov = self.filter_vars["Provinsi"].get()
        dist = self.filter_vars["Kabupaten/Kota"].get()
        subd = self.filter_vars["Kecamatan"].get()
        vill = self.filter_vars["Desa/Kelurahan"].get()

        files_written = 0

        if not prov and not dist and not subd and not vill:
            by_province = defaultdict(list)
            for f in filtered:
                by_province[f.get("province", "unknown")].append(f)
            total = len(by_province)
            for i, (name, feats) in enumerate(sorted(by_province.items())):
                path = os.path.join(output_dir, self.sanitize(f"province_{name}.geojson"))
                self._write_geojson(feats, path)
                files_written += 1
                self.progress["value"] = (i + 1) / total * 100
                self.status_var.set(f"Writing provinces ({i+1}/{total})")
                self.root.update_idletasks()
            self.log(f"  provinces: {files_written} files")
        elif prov and not dist:
            target_districts = sorted({f.get("district") for f in filtered})
            total = len(target_districts)
            for i, d in enumerate(target_districts):
                feats = [f for f in filtered if f.get("district") == d]
                path = os.path.join(output_dir, self.sanitize(prov), self.sanitize(f"district_{d}.geojson"))
                self._write_geojson(feats, path)
                files_written += 1
                self.progress["value"] = (i + 1) / total * 100
                self.status_var.set(f"Writing districts ({i+1}/{total})")
                self.root.update_idletasks()
            self.log(f"  districts: {files_written} files")
        elif prov and dist and not subd:
            target_subds = sorted({f.get("sub_district") for f in filtered})
            total = len(target_subds)
            for i, s in enumerate(target_subds):
                feats = [f for f in filtered if f.get("sub_district") == s]
                path = os.path.join(output_dir, self.sanitize(prov), self.sanitize(dist), self.sanitize(f"subdistrict_{s}.geojson"))
                self._write_geojson(feats, path)
                files_written += 1
                self.progress["value"] = (i + 1) / total * 100
                self.status_var.set(f"Writing sub-districts ({i+1}/{total})")
                self.root.update_idletasks()
            self.log(f"  sub-districts: {files_written} files")
        else:
            total = len(filtered)
            for i, f in enumerate(filtered):
                p = f.get("province", "unknown")
                d = f.get("district", "unknown")
                s = f.get("sub_district", "unknown")
                v = f.get("village", "unknown")
                path = os.path.join(output_dir, self.sanitize(p), self.sanitize(d), self.sanitize(s), self.sanitize(f"village_{v}.geojson"))
                self._write_geojson([f], path)
                files_written += 1
                self.progress["value"] = (i + 1) / total * 100
                self.status_var.set(f"Writing villages ({i+1}/{total})")
                self.root.update_idletasks()
            self.log(f"  villages: {files_written} files")

        self.status_var.set("Selesai")
        self.log("-" * 40)
        self.log(f"Total files written: {files_written}")
        self.log("Done!")
        messagebox.showinfo("Selesai", f"{files_written} file GeoJSON berhasil dibuat.")

    def _write_geojson(self, features, path):
        os.makedirs(os.path.dirname(path), exist_ok=True)
        collection = {
            "type": "FeatureCollection",
            "features": [
                {
                    "type": "Feature",
                    "properties": {k: v for k, v in f.items() if k != "border"},
                    "geometry": {"type": "Polygon", "coordinates": [f["border"]]},
                }
                for f in features
            ],
        }
        with open(path, "w", encoding="utf-8") as fp:
            json.dump(collection, fp, ensure_ascii=False, separators=(",", ":"))

    def sanitize(self, name):
        out = str(name)
        for ch in '/\\:*?"<>|':
            out = out.replace(ch, "_")
        return out.strip() or "unknown"


def main():
    root = tk.Tk()
    app = GeoJSONSplitter(root)
    root.mainloop()


if __name__ == "__main__":
    main()
