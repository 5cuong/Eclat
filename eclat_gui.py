import tkinter as tk
from tkinter import filedialog, messagebox, scrolledtext, ttk  
import io
import numpy as np
import pandas as pd
import math  
import eclat

# Function to read data from string
def Read_Data_From_String(data_str, delimiter=' '):
    data = {}
    trans = 0
    for row in data_str.strip().split('\n'):
        trans += 1
        split_row = row.strip().split(delimiter)
        if split_row and split_row[0].isdigit():
            items = split_row[1:]
        else:
            items = split_row
        for item in items:
            if item:
                if item not in data:
                    data[item] = set()
                data[item].add(trans)
    return data, trans

# Run Eclat from GUI
def run_eclat_gui(data_str, minsup_val, minsup_type, confidence_val, delimiter_val, output_FreqItems, output_Rules):
    try:
        confidence_val = float(confidence_val) if float(confidence_val) >= 1 else float(confidence_val) * 100
        print(f"Debug: confidence={confidence_val}, delimiter='{delimiter_val}'")
        print(f"Debug: Data_str length={len(data_str)}")
        
        eclat.FreqItems = {}
        dict_id = 0
        
        data, total_trans = Read_Data_From_String(data_str, delimiter_val)
        data.pop("\n", None)
        data.pop("", None)
        print(f"Debug: Total transactions={total_trans}, unique items={len(data)}")
        
        # Adjust minsup based on type
        minsup = float(minsup_val)
        if minsup_type == "Percentage":
            minsup = math.ceil((minsup / 100) * total_trans)
            print(f"Debug: Converted percentage minsup to absolute: {minsup}")
        else:
            minsup = int(minsup)
        if minsup < 1:
            minsup = 1  # Avoid zero or negative
        eclat.minsup = minsup
        print(f"Debug: Final minsup={minsup}")
        
        print('finished reading data..... \n Starting mining .....')
        eclat.eclat([], sorted(data.items(), key=lambda item: len(item[1]), reverse=True), dict_id)
        print(f"Debug: Found {len(eclat.FreqItems)} Frequent items")
        
        Rules = eclat.rules(eclat.FreqItems, confidence_val, total_trans)
        print('Writing Rules .....')
        
        eclat.print_Frequent_Itemsets(output_FreqItems, eclat.FreqItems)
        eclat.print_Rules(output_Rules, Rules)
        Antecendent = eclat.getantecendent(eclat.FreqItems, confidence_val, total_trans)
        eclat.print_Antecendent(Antecendent)
        
        all_items = [item for ante in Antecendent for item in ante] if Antecendent else []
        Ant1d = np.array(all_items)
        
        count = np.array(Ant1d)
        unique, counts = np.unique(count, return_counts=True)
        print(f"Debug: Unique items in antecedents={unique}")
        
        dict(zip(unique, counts))
        counted = np.stack((unique, counts), axis=1)
        with open('candidate.csv', 'w') as appendFile:
            for i in range(len(counted)):
                appendFile.write(str(unique[i]) + ";" + str(counts[i]) + "\n")
        
        df = pd.DataFrame(counted, columns=['word', 'counter'])
        df["counter"] = pd.to_numeric(df["counter"])
        sortcounted = df.sort_values(["counter"], axis=0, ascending=[False])
        elimcounted = sortcounted.drop(sortcounted[sortcounted['counter'] < 2].index)
        
        listfrequent = list(elimcounted.iloc[:, 0].values)
        
        output_str = f"Found {len(eclat.FreqItems)} Frequent items\n"
        for item, support in eclat.FreqItems.items():
            output_str += f" {list(item)} : {round(support, 4)} \n"
        
        output_str += f"\nFound {len(Rules)} Rules\n"
        for a, b, supp, conf, lift in sorted(Rules):
            output_str += f"{a} ==> {b} support: {round(supp, 4)} confidence: {round(conf, 4)} lift: {round(lift, 4)}\n"
        
        output_str += f"\nList Frequent: {listfrequent}\n"
        
        return output_str
    except Exception as e:
        print(f"Error in run_eclat_gui: {str(e)}")
        return f"Error: {str(e)}"

# GUI setup
root = tk.Tk()
root.title("Eclat GUI")
root.geometry("800x600")

# Tạo Canvas và Scrollbar để làm GUI scrollable
canvas = tk.Canvas(root)
scrollbar = ttk.Scrollbar(root, orient="vertical", command=canvas.yview)
scrollable_frame = tk.Frame(canvas)  # Frame nội bộ chứa tất cả widget

# Bind scroll
scrollable_frame.bind(
    "<Configure>",
    lambda e: canvas.configure(
        scrollregion=canvas.bbox("all")
    )
)

# Thêm frame vào canvas
canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
canvas.configure(yscrollcommand=scrollbar.set)

# Pack canvas và scrollbar
canvas.pack(side="left", fill="both", expand=True)
scrollbar.pack(side="right", fill="y")

# Params frame
param_frame = tk.Frame(scrollable_frame)
param_frame.pack(pady=10)

tk.Label(param_frame, text="Input File:").grid(row=0, column=0, padx=5)
input_file_entry = tk.Entry(param_frame, width=50)
input_file_entry.grid(row=0, column=1, padx=5)
input_file_entry.insert(0, "input.txt")

def browse_file():
    file_path = filedialog.askopenfilename(filetypes=[("Text files", "*.txt")])
    if file_path:
        input_file_entry.delete(0, tk.END)
        input_file_entry.insert(0, file_path)
        with open(file_path, 'r') as f:
            data_editor.delete(1.0, tk.END)
            data_editor.insert(tk.END, f.read())

browse_btn = tk.Button(param_frame, text="Browse", command=browse_file)
browse_btn.grid(row=0, column=2, padx=5)

tk.Label(param_frame, text="Minsup:").grid(row=1, column=0, padx=5)
minsup_entry = tk.Entry(param_frame, width=10)
minsup_entry.grid(row=1, column=1, sticky="w", padx=5)
minsup_entry.insert(0, "3")

# Thêm lựa chọn loại minsup (Absolute or Percentage)
tk.Label(param_frame, text="Minsup Type:").grid(row=1, column=2, padx=5)
minsup_type_var = tk.StringVar(value="Absolute")  # Default Absolute
tk.Radiobutton(param_frame, text="Absolute (count)", variable=minsup_type_var, value="Absolute").grid(row=1, column=3, sticky="w")
tk.Radiobutton(param_frame, text="Percentage (%)", variable=minsup_type_var, value="Percentage").grid(row=1, column=4, sticky="w")

tk.Label(param_frame, text="Confidence (%):").grid(row=2, column=0, padx=5)
confidence_entry = tk.Entry(param_frame, width=10)
confidence_entry.grid(row=2, column=1, sticky="w", padx=5)
confidence_entry.insert(0, "75")

tk.Label(param_frame, text="Delimiter:").grid(row=3, column=0, padx=5)
delimiter_entry = tk.Entry(param_frame, width=10)
delimiter_entry.grid(row=3, column=1, sticky="w", padx=5)
delimiter_entry.insert(0, " ")

# Data Editor
tk.Label(scrollable_frame, text="Data Editor (Chỉnh sửa dữ liệu trực tiếp):").pack()
data_editor = scrolledtext.ScrolledText(scrollable_frame, height=10, width=90)
data_editor.pack(pady=5)

# Button frame để đặt Save và Run cạnh nhau
button_frame = tk.Frame(scrollable_frame)
button_frame.pack(pady=5)

# Save button
def save_data():
    file_path = filedialog.asksaveasfilename(defaultextension=".txt", filetypes=[("Text files", "*.txt")])
    if file_path:
        with open(file_path, 'w') as f:
            f.write(data_editor.get(1.0, tk.END))
        messagebox.showinfo("Success", "Data saved to file.")

save_btn = tk.Button(button_frame, text="Save Data to File", command=save_data)
save_btn.pack(side="left", padx=10)  

# Run button
def run_btn_click():
    try:
        data_str = data_editor.get(1.0, tk.END).strip()
        if not data_str:
            messagebox.showerror("Error", "Vui lòng load hoặc nhập dữ liệu vào Data Editor.")
            return
        
        minsup_val = minsup_entry.get()
        minsup_type = minsup_type_var.get()  
        confidence_val = confidence_entry.get()
        delimiter_val = delimiter_entry.get() or ' '
        output_FreqItems = 'output_freqitems.csv'
        output_Rules = 'output_rule.csv'
        
        print("Debug: Starting run_eclat_gui")
        
        output_str = run_eclat_gui(data_str, minsup_val, minsup_type, confidence_val, delimiter_val, output_FreqItems, output_Rules)
        
        output_text.delete(1.0, tk.END)
        output_text.insert(tk.END, output_str)
    except Exception as e:
        messagebox.showerror("Error", f"Runtime error: {str(e)}")
        print(f"Debug error: {str(e)}")

run_btn = tk.Button(button_frame, text="Run Eclat", command=run_btn_click)
run_btn.pack(side="left", padx=10)  

# Output area
tk.Label(scrollable_frame, text="Output:").pack()
output_text = scrolledtext.ScrolledText(scrollable_frame, height=15, width=90)
output_text.pack(pady=5)

# Bind mouse wheel để scroll
def _on_mousewheel(event):
    canvas.yview_scroll(int(-1*(event.delta/120)), "units")

root.bind_all("<MouseWheel>", _on_mousewheel)  # Cho Windows/Mac

root.mainloop()