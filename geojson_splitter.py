import json
import os
import tkinter as tk
from tkinter import ttk, filedialog, messagebox
from collections import defaultdict


class GeoJSONSplitter:
    def __init__(self, root):
        self.root = root
        self.root.title("GeoJSON Splitter - Indonesia")
        self.root.geometry("600x500")
        self.root.resizable(True, True)
        self.data = None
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
        frame_in.columnconfigure(1, weight=1)

        # Split levels
        frame_levels = ttk.LabelFrame(self.root, text="Split Levels")
        frame_levels.pack(fill="x", **pad)
        self.vars = {}
        levels = [
            ("province", "Province (Provinsi)"),
            ("district", "Regency/City (Kabupaten/Kota)"),
            ("sub_district", "District (Kecamatan)"),
            ("village", "Village (Desa/Kelurahan)"),
        ]
        for i, (key, label) in enumerate(levels):
            var = tk.BooleanVar(value=True)
            self.vars[key] = var
            ttk.Checkbutton(frame_levels, text=label, variable=var).grid(row=i // 2, column=i % 2, sticky="w")

        # Output folder
        frame_out = ttk.LabelFrame(self.root, text="Output")
        frame_out.pack(fill="x", **pad)
        ttk.Label(frame_out, text="Folder:").grid(row=0, column=0, sticky="w")
        self.output_var = tk.StringVar(value=os.path.join(os.path.dirname(__file__), "output"))
        ttk.Entry(frame_out, textvariable=self.output_var, width=70).grid(row=0, column=1, sticky="we")
        ttk.Button(frame_out, text="Browse...", command=self.browse_output).grid(row=0, column=2, **pad)
        frame_out.columnconfigure(1, weight=1)

        # Progress
        frame_prog = ttk.LabelFrame(self.root, text="Progress")
        frame_prog.pack(fill="x", **pad)
        self.progress = ttk.Progressbar(frame_prog, mode="indeterminate")
        self.progress.pack(fill="x", **pad)
        self.status_var = tk.StringVar(value="Siap")
        ttk.Label(frame_prog, textvariable=self.status_var).pack(anchor="w", **pad)

        # Log
        frame_log = ttk.LabelFrame(self.root, text="Log")
        frame_log.pack(fill="both", expand=True, **pad)
        self.log_text = tk.Text(frame_log, height=8, state="disabled", bg="#fafafa")
        scrollbar = ttk.Scrollbar(frame_log, orient="vertical", command=self.log_text.yview)
        self.log_text.configure(yscrollcommand=scrollbar.set)
        scrollbar.pack(side="right", fill="y")
        self.log_text.pack(fill="both", expand=True)

        # Buttons
        frame_btn = ttk.Frame(self.root)
        frame_btn.pack(fill="x", **pad)
        ttk.Button(frame_btn, text="Split", command=self.start_split).pack(side="left", **pad)
        ttk.Button(frame_btn, text="Clear Log", command=self.clear_log).pack(side="left", **pad)

    def log(self, msg):
        self.log_text.configure(state="normal")
        self.log_text.insert("end", msg + "\n")
        self.log_text.see("end")
        self.log_text.configure(state="disabled")

    def clear_log(self):
        self.log_text.configure(state="normal")
        self.log_text.delete("1.0", "end")
        self.log_text.configure(state="disabled")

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

    def start_split(self):
        if not self.input_var.get():
            messagebox.showwarning("Peringatan", "Pilih file input terlebih dahulu.")
            return
        if not os.path.isfile(self.input_var.get()):
            messagebox.showerror("Error", "File tidak ditemukan.")
            return
        try:
            self.root.attributes("-wait", True)
            self.progress.start(10)
            self.status_var.set("Loading file...")
            self.root.update_idletasks()
            self.data = self.load_data()
            self.root.after(100, self.do_split)
        except Exception as e:
            messagebox.showerror("Error", str(e))
            self.progress.stop()

    def load_data(self):
        with open(self.input_var.get(), "r", encoding="utf-8") as f:
            d = json.load(f)
        return d

    def do_split(self):
        total = len(self.data)
        picked = [k for k, v in self.vars.items() if v.get()]
        if not picked:
            messagebox.showwarning("Peringatan", "Pilih minimal satu level split.")
            self.progress.stop()
            self.status_var.set("Siap")
            return

        output_dir = self.output_var.get()
        os.makedirs(output_dir, exist_ok=True)
        self.log(f"Total features: {total}")
        self.log(f"Split levels: {', '.join(picked)}")
        self.log("-" * 40)

        by = {}
        for key in picked:
            by[key] = defaultdict(list)

        for feat in self.data:
            for key in picked:
                name = self.sanitize(feat.get(key, "unknown"))
                if key == "sub_district":
                    parent_keys = (feat.get("province", ""), feat.get("district", ""))
                    by[key][(parent_keys, name)].append(feat)
                elif key == "village":
                    parent_keys = (feat.get("province", ""), feat.get("district", ""), feat.get("sub_district", ""))
                    by[key][(parent_keys, name)].append(feat)
                elif key == "district":
                    parent_key = feat.get("province", "")
                    by[key][(parent_key, name)].append(feat)
                elif key == "province":
                    by[key][name].append(feat)

        counts = {k: len(v) for k, v in by.items()}
        total_features = 0

        for key in picked:
            self.status_var.set(f"Writing {key}...")
            self.root.update_idletasks()
            level_dir = os.path.join(output_dir, key)
            os.makedirs(level_dir, exist_ok=True)
            for lookup, feats in by[key].items():
                if key == "province":
                    name = lookup
                    rel_dir = level_dir
                    fname = f"province_{name}.geojson"
                elif key == "district":
                    prov, name = lookup
                    rel_dir = os.path.join(level_dir, prov)
                    fname = f"district_{name}.geojson"
                elif key == "sub_district":
                    (prov, dist), name = lookup
                    rel_dir = os.path.join(level_dir, prov, dist)
                    fname = f"subdistrict_{name}.geojson"
                elif key == "village":
                    (prov, dist, subd), name = lookup
                    rel_dir = os.path.join(level_dir, prov, dist, subd)
                    fname = f"village_{name}.geojson"
                else:
                    continue
                os.makedirs(rel_dir, exist_ok=True)
                path = os.path.join(rel_dir, fname)
                self._write_geojson(feats, path)
                total_features += len(feats)
            self.log(f"  {key}: {counts[key]} files")
            self.progress["value"] = (picked.index(key) + 1) / len(picked) * 100

        self.progress.stop()
        self.status_var.set("Selesai")
        self.log("-" * 40)
        self.log(f"Total files written: {total_features}")
        self.log("Done!")
        messagebox.showinfo("Selesai", f"{total_features} file GeoJSON berhasil dibuat.")

    def _write_geojson(self, features, path):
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