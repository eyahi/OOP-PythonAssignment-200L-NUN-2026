import os
import subprocess
import json
import psutil
from google import genai
import tkinter as tk
from tkinter import scrolledtext 
import threading

def laptop_model():
    try:
        
        cmd_vendor = 'powershell "Get-CimInstance Win32_ComputerSystemProduct | Select-Object -ExpandProperty Vendor"'
        cmd_name = 'powershell "Get-CimInstance Win32_ComputerSystemProduct | Select-Object -ExpandProperty Name"'
        
        vendor = subprocess.check_output(cmd_vendor, shell=True).decode().strip()
        name = subprocess.check_output(cmd_name, shell=True).decode().strip()
        return f"{vendor} {name}"
    except Exception:
        return "Unknown Windows Laptop"

    
def _cpu():
    try:
        cmd = 'powershell "Get-CimInstance Win32_Processor | Select-Object -ExpandProperty Name"'
        return subprocess.check_output(cmd, shell=True).decode().strip()
    except Exception:
        return os.environ.get('PROCESSOR_IDENTIFIER', 'Unknown Windows CPU')
    
def gpus():
    try:
        cmd = 'powershell "Get-CimInstance Win32_VideoController | Select-Object -ExpandProperty Name"'
        output = subprocess.check_output(cmd, shell=True).decode().strip()
        gpus = [line.strip() for line in output.split('\n') if line.strip()]
    
        igpu = gpus[0] if len(gpus) > 0 else "Unknown iGPU"
        dgpu = gpus[1] if len(gpus) > 1 else "None or Undetected"
        return igpu, dgpu
    except Exception:
        return "Unknown iGPU", "None or Undetected"

def storage():
    try:
        cmd = 'powershell "Get-PhysicalDisk | Select-Object MediaType, BusType | ConvertTo-Json"'
        output = subprocess.check_output(cmd, shell=True).decode().strip()
        
        data = json.loads(output)
        if isinstance(data, list):
            return data[0].get('MediaType', 'SSD')
        return data.get('MediaType', 'SSD')
    except Exception:
        return "SSD" 

def gather_specs():
    model = laptop_model()
    cpu = _cpu()
    igpu, dgpu = gpus()
    total_ram = round(psutil.virtual_memory().total / (1024 ** 3))
    storage_type = storage()
    
    specs_string = (
        f"Windows Hardware Profile:\n"
        f"- Laptop Model: {model}\n"
        f"- CPU: {cpu}\n"
        f"- iGPU: {igpu}\n"
        f"- dGPU: {dgpu}\n"
        f"- RAM: {total_ram} GB\n"
        f"- Primary Storage Type: {storage_type}\n"
    )
    return specs_string   

def analyze_with_gemini(specs):
    client = genai.Client(api_key="")
    
    prompt = (
        f"Analyze the following laptop hardware specifications.\n\n"
        f"{specs}\n"
        f"Instructions:\n"
        f"1. give short general concise and educating information about each component (except for storage type, is its a 'ssd' just say ssd detected, if not say ssd is not detected, thus a bottleneck).\n"
        f"2. Crucially, look at the specific 'Laptop Model' provided. Evaluate how these components "
        f"typically perform inside that specific chassis. Mention potential real-world constraints "
        f"if they are performing to their max capacity, how the laptop limits them and other constraints."
        f"talk about each component seperately, and focus your analysis on their performance"
    )
    
    print("Analysing (powered by gemini)\n")
    
    response = client.models.generate_content(
        model='gemini-3.5-flash',
        contents=prompt,
    )
    return response.text

def click():
    
    hardware_specs = gather_specs()

    
    ai_analysis = analyze_with_gemini(hardware_specs)


def run_process():
        try:
            
            hardware_specs = gather_specs()
            output_display.insert(tk.END, " Local Hardware Detected \n")
            output_display.insert(tk.END, hardware_specs + "\n")
            
            
            output_display.insert(tk.END, "AI analysis (powered by gemini) \n\n")
            ai_analysis = analyze_with_gemini(hardware_specs)
            
            output_display.insert(tk.END, ai_analysis)
        except Exception as e:
            output_display.insert(tk.END, f"Error: {e}")

threading.Thread(target=run_process).start()    

if __name__ == "__main__":

    window = tk.Tk()
    window.title("Bottle Z")
    window.geometry("1920x1080") 
    
    button = tk.Button(window, text="START", font=("Arial", 14, "bold"), bg="green", fg="white", width=15, height=2, command=click)
    button.pack(pady=40) 
    output_display = scrolledtext.ScrolledText(window, width=1080, height=1800, font=("Consolas", 10))
    output_display.pack(pady=10, padx=10)
    output_display.insert(tk.END, "Click START to begin...")
    
    
    window.mainloop()   