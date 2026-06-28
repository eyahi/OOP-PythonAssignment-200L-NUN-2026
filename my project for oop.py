import cv2
import numpy as np
from pyzbar import pyzbar
import tkinter as tk
from tkinter import messagebox
from PIL import Image, ImageTk
import threading
import time

class QRScannerApp:
    def __init__(self, window_size=(800, 600)):
        self.window_size = window_size
        self.cap = None
        self.scanning = False
        self.detected_qr = None
        
        # Create GUI
        self.root = tk.Tk()
        self.root.title("QR Code Scanner")
        self.root.geometry(f"{window_size[0]}x{window_size[1]}")
        self.root.resizable(False, False)
        
        # Video frame
        self.video_label = tk.Label(self.root)
        self.video_label.pack(pady=10)
        
        # QR Code result display
        self.result_label = tk.Label(self.root, text="Point camera at QR code", 
                                   font=("Arial", 14), fg="white", bg="black",
                                   wraplength=window_size[0]-40, justify="center")
        self.result_label.pack(pady=10, padx=20, fill="x")
        
        # Control buttons
        button_frame = tk.Frame(self.root)
        button_frame.pack(pady=20)
        
        self.start_btn = tk.Button(button_frame, text="Start Scanner", 
                                  command=self.start_scanning, bg="green", fg="white",
                                  font=("Arial", 12), padx=20)
        self.start_btn.pack(side=tk.LEFT, padx=10)
        
        self.stop_btn = tk.Button(button_frame, text="Stop Scanner", 
                                 command=self.stop_scanning, bg="red", fg="white",
                                 font=("Arial", 12), padx=20, state="disabled")
        self.stop_btn.pack(side=tk.LEFT, padx=10)
        
        self.root.protocol("WM_DELETE_WINDOW", self.on_closing)
        
    def start_scanning(self):
        if self.cap is None:
            self.cap = cv2.VideoCapture(0)
            if not self.cap.isOpened():
                messagebox.showerror("Error", "Cannot open camera")
                return
                
        self.scanning = True
        self.start_btn.config(state="disabled")
        self.stop_btn.config(state="normal")
        self.result_label.config(text="Scanning for QR codes...", fg="yellow")
        
        # Start scanning in separate thread
        self.scan_thread = threading.Thread(target=self.scan_loop, daemon=True)
        self.scan_thread.start()
        
    def stop_scanning(self):
        self.scanning = False
        self.start_btn.config(state="normal")
        self.stop_btn.config(state="disabled")
        self.result_label.config(text="Scanner stopped", fg="red")
        
        if self.cap:
            self.cap.release()
            self.cap = None
            
    def scan_loop(self):
        while self.scanning:
            ret, frame = self.cap.read()
            if not ret:
                continue
                
            # Resize frame for display
            frame_display = cv2.resize(frame, self.window_size)
            
            # Decode QR codes
            qr_codes = pyzbar.decode(frame)
            
            # Draw rectangles and info on frame
            for qr in qr_codes:
                # Extract QR data
                qr_data = qr.data.decode('utf-8')
                qr_type = qr.type
                
                # Draw bounding box
                points = qr.polygon
                if len(points) == 4:
                    pts = np.array([point for point in points], np.int32)
                    pts = pts.reshape((-1, 1, 2))
                    cv2.polylines(frame_display, [pts], True, (0, 255, 0), 3)
                    
                    # Draw QR data on frame
                    cv2.putText(frame_display, f"{qr_data[:50]}...", 
                              (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
                
                # Update detected QR
                self.detected_qr = {
                    'data': qr_data,
                    'type': qr_type
                }
                
                # Update result label (GUI must be updated in main thread)
                self.root.after(0, self.update_result, qr_data)
            
            # Convert BGR to RGB for tkinter
            frame_rgb = cv2.cvtColor(frame_display, cv2.COLOR_BGR2RGB)
            frame_pil = Image.fromarray(frame_rgb)
            frame_tk = ImageTk.PhotoImage(image=frame_pil)
            
            # Update video label
            self.root.after(0, self.update_video, frame_tk)
            
            time.sleep(0.03)  # ~30 FPS
            
    def update_video(self, frame_tk):
        self.video_label.configure(image=frame_tk)
        self.video_label.image = frame_tk  # Keep a reference
        
    def update_result(self, qr_data):
        if qr_data:
            self.result_label.config(
                text=f"QR Code Found!\n\nData: {qr_data}\n\nCopy to clipboard?", 
                fg="green"
            )
            
    def on_closing(self):
        self.stop_scanning()
        self.root.destroy()
        
    def run(self):
        self.root.mainloop()

# Alternative: Simple console version
def simple_qr_scanner():
    """Simple console-based QR scanner"""
    cap = cv2.VideoCapture(0)
    
    print("QR Scanner started. Press 'q' to quit.")
    print("Point camera at QR code...")
    
    while True:
        ret, frame = cap.read()
        if not ret:
            break
            
        # Decode QR codes
        qr_codes = pyzbar.decode(frame)
        
        for qr in qr_codes:
            qr_data = qr.data.decode('utf-8')
            print(f"\n🎉 QR Code detected!")
            print(f"Type: {qr.type}")
            print(f"Data: {qr_data}")
            print("-" * 50)
            
            # Draw bounding box
            points = qr.polygon
            if len(points) == 4:
                pts = np.array([point for point in points], np.int32)
                pts = pts.reshape((-1, 1, 2))
                cv2.polylines(frame, [pts], True, (0, 255, 0), 3)
                
        cv2.imshow('QR Scanner', frame)
        
        if cv2.waitKey(1) & 0xFF == ord('q'):
            break
            
    cap.release()
    cv2.destroyAllWindows()

if __name__ == "__main__":
    print("Choose scanner mode:")
    print("1. GUI Scanner (recommended)")
    print("2. Console Scanner")
    
    choice = input("Enter choice (1 or 2): ").strip()
    
    if choice == "2":
        simple_qr_scanner()
    else:
        app = QRScannerApp()
        app.run()