import tkinter as tk
from tkinter import filedialog, messagebox
import xml.etree.ElementTree as ET
from pathlib import Path
from datetime import datetime
import os
import platform

def browse_input():
    file = filedialog.askopenfilename(filetypes=[("XML files", "*.xml")])
    if file:
        input_path.set(file)

def browse_output():
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    default_name = f"inflation_{timestamp}.txt"
    file = filedialog.asksaveasfilename(
        defaultextension=".txt",
        filetypes=[("Text files", "*.txt")],
        initialfile=default_name
    )
    if file:
        output_path.set(file)
def process_file():
    try:
        tree = ET.parse(input_path.get())
        root_el = tree.getroot()
        exported_points = root_el.find('.//ExportedPoints')

        a_val = float(a.get())
        b_val = float(b.get())

        points = []
        for pt in exported_points.findall('pt'):
            x = float(pt.find('X').text) + a_val
            y = float(pt.find('Y').text) + b_val
            x_formatted = f"{x:.6f}"
            y_formatted = f"{y:.6f}"
            points.append(f"{x_formatted} {y_formatted}")

        with open(output_path.get(), 'w') as f:
            # Header
            f.write("tms 2506181716 ver 2201058810 ori 0 0 h_rto 40 h_size 100 100\n")
            f.write("h_dt\n")

            # Block of 0s: width = 14529 lines, each with 10019 values
            width = 100
            height = 100
            block_line = "0 " * (height - 1) + "0\n"
            for _ in range(width):
                f.write(block_line)

            # Point data
# Point data
            f.write(f"rf_num 0\nr_dt\ns_rto 0 s_size 0 0\ns_dt\n\noccupied_cell {len(points)}\n")
            f.write(" ".join(points))
            f.write("\nreflector 0\nglo_constraint 0\nproperty 0\nline_feat 0")



        result_label.config(text=f"✅ Conversion successful. {len(points)} points written.")

        # Open the output file
        if platform.system() == "Windows":
            os.startfile(output_path.get())
        elif platform.system() == "Darwin":
            os.system(f"open '{output_path.get()}'")
        else:
            os.system(f"xdg-open '{output_path.get()}'")

    except Exception as e:
        messagebox.showerror("Error", f"An error occurred:\n{e}")

# GUI setup
root = tk.Tk()
root.title("XML Point Exporter")
root.geometry("600x380")
root.resizable(False, False)

# Variables
input_path = tk.StringVar()
a = tk.StringVar(value="-1")
b = tk.StringVar(value="-1")

# Default output path
documents_folder = Path.home() / "Documents"
timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
default_output_path = documents_folder / f"inflation_{timestamp}.txt"
output_path = tk.StringVar(value=str(default_output_path))

# Input Frame
frame_input = tk.LabelFrame(root, text="Input XML File", padx=10, pady=10)
frame_input.pack(padx=10, pady=10, fill="x")

tk.Entry(frame_input, textvariable=input_path, width=70).pack(side="left", padx=(0, 10))
tk.Button(frame_input, text="Browse", command=browse_input).pack(side="right")

# Output Frame
frame_output = tk.LabelFrame(root, text="Output TXT File", padx=10, pady=10)
frame_output.pack(padx=10, pady=10, fill="x")

tk.Entry(frame_output, textvariable=output_path, width=70).pack(side="left", padx=(0, 10))
tk.Button(frame_output, text="Browse", command=browse_output).pack(side="right")

# Parameters Frame
frame_params = tk.LabelFrame(root, text="Corrections (X, Y)", padx=10, pady=10)
frame_params.pack(padx=10, pady=10, fill="x")

tk.Label(frame_params, text="X:").grid(row=0, column=0, sticky="e", padx=5)
tk.Entry(frame_params, textvariable=a, width=10).grid(row=0, column=1, padx=5)

tk.Label(frame_params, text="Y:").grid(row=0, column=2, sticky="e", padx=5)
tk.Entry(frame_params, textvariable=b, width=10).grid(row=0, column=3, padx=5)

# Convert Button
tk.Button(root, text="Process XML → TXT", command=process_file, height=2, bg="#4CAF50", fg="white").pack(pady=10, ipadx=10)

# Result Label
result_label = tk.Label(root, text="", fg="blue")
result_label.pack(pady=(0, 10))

# Run GUI
root.mainloop()
