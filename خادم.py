import os
import subprocess
import sys
import threading
import time
import socket
import tkinter as tk
from tkinter import messagebox, simpledialog

# تثبيت المكتبات تلقائياً لضمان العمل في كل مرة
try:
    import customtkinter as ctk
    import paramiko
except ImportError:
    subprocess.check_call([sys.executable, "-m", "pip", "install", "customtkinter", "paramiko"])
    import customtkinter as ctk
    import paramiko

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")

class FinalServerManager(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.title("Server Manager Pro - Auto Setup Edition")
        self.geometry("1200x950")

        # تقسيم الواجهة
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        # --- الشريط الجانبي ---
        self.sidebar = ctk.CTkFrame(self, width=280, corner_radius=0)
        self.sidebar.grid(row=0, column=0, sticky="nsew")
        
        ctk.CTkLabel(self.sidebar, text="🛠️ Control Panel", font=("Arial", 20, "bold")).pack(pady=20)
        
        # أزرار سريعة
        ctk.CTkButton(self.sidebar, text="🔄 Full Auto-Setup", command=self.run_full_setup, fg_color="#d35400").pack(pady=5, padx=20)
        ctk.CTkButton(self.sidebar, text="🖥️ Show Server Screen", command=self.setup_vnc, fg_color="#e74c3c").pack(pady=5, padx=20)
        ctk.CTkButton(self.sidebar, text="🌐 Deploy Web Site", command=self.deploy_web, fg_color="#9b59b6").pack(pady=5, padx=20)

        ctk.CTkLabel(self.sidebar, text="🎮 Game Servers", font=("Arial", 16)).pack(pady=(20, 5))
        
        ctk.CTkButton(self.sidebar, text="⛏️ Minecraft", command=self.deploy_minecraft, fg_color="#2ecc71").pack(pady=5, padx=20)
        ctk.CTkButton(self.sidebar, text="🌳 Terraria", command=self.deploy_terraria, fg_color="#27ae60").pack(pady=5, padx=20)
        ctk.CTkButton(self.sidebar, text="🔫 Counter-Strike 2", command=self.deploy_cs2, fg_color="#2980b9").pack(pady=5, padx=20)
        ctk.CTkButton(self.sidebar, text="✨ Custom Docker", command=self.deploy_custom_game, fg_color="#8e44ad").pack(pady=5, padx=20)

        self.stats_label = ctk.CTkLabel(self.sidebar, text="📊 Live Stats: Waiting...", font=("Arial", 12), justify="left")
        self.stats_label.pack(side="bottom", pady=30, padx=10)

        # --- الواجهة الرئيسية ---
        self.main_view = ctk.CTkFrame(self, corner_radius=15)
        self.main_view.grid(row=0, column=1, padx=20, pady=20, sticky="nsew")

        self.cred_frame = ctk.CTkFrame(self.main_view, fg_color="transparent")
        self.cred_frame.pack(pady=10)
        
        self.ip_entry = ctk.CTkEntry(self.cred_frame, placeholder_text="Server IP", width=160)
        self.ip_entry.grid(row=0, column=0, padx=5)
        
        self.user_entry = ctk.CTkEntry(self.cred_frame, placeholder_text="User", width=100)
        self.user_entry.grid(row=0, column=1, padx=5)
        
        self.pass_entry = ctk.CTkEntry(self.cred_frame, placeholder_text="Pass", width=100, show="*")
        self.pass_entry.grid(row=0, column=2, padx=5)
        
        self.btn_test = ctk.CTkButton(self.cred_frame, text="⚡ Connect & Setup", width=140, command=self.test_and_ask_setup, fg_color="#16a085")
        self.btn_test.grid(row=0, column=3, padx=5)

        self.btn_scan = ctk.CTkButton(self.cred_frame, text="🔍 Scan Network", width=130, command=self.start_network_scan, fg_color="#f39c12")
        self.btn_scan.grid(row=0, column=4, padx=5)

        self.console = ctk.CTkTextbox(self.main_view, width=750, height=580, font=("Consolas", 12))
        self.console.pack(pady=(10, 0), padx=20, fill="both", expand=True)

        self.progress_info = ctk.CTkLabel(self.main_view, text="Status: Idle", font=("Arial", 12))
        self.progress_info.pack(pady=(10, 0))
        self.progress_bar = ctk.CTkProgressBar(self.main_view, width=700, height=15)
        self.progress_bar.pack(pady=(5, 20), padx=20)
        self.progress_bar.set(0)

        threading.Thread(target=self.live_monitor, daemon=True).start()

    def log(self, text):
        self.console.insert("end", f"> {text}\n")
        self.console.see("end")

    def get_ssh(self):
        try:
            client = paramiko.SSHClient()
            client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
            client.connect(self.ip_entry.get().strip(), username=self.user_entry.get().strip(), password=self.pass_entry.get().strip(), timeout=4)
            return client
        except: return None

    # دالة ذكية للاتصال وسؤال المستخدم عن التهيئة
    def test_and_ask_setup(self):
        client = self.get_ssh()
        if client:
            client.close()
            ans = messagebox.askyesno("نجاح الاتصال", "تم الاتصال بنجاح! هل تريد تثبيت كافة الأدوات (Docker, VNC, Updates) الآن؟")
            if ans:
                self.run_full_setup()
            else:
                self.log("✅ Connection verified. Ready for manual tasks.")
        else:
            messagebox.showerror("خطأ", "فشل الاتصال.. تأكد من البيانات.")

    def run_full_setup(self):
        setup_cmds = [
            "sudo apt update -y",
            "sudo apt install -y docker.io curl git unzip xfce4 tightvncserver",
            "sudo systemctl enable --now docker",
            "sudo groupadd docker || true",
            "sudo usermod -aG docker $USER"
        ]
        self.execute_task(setup_cmds, "Full Environment Setup")

    # ------------------ فحص الشبكة المتطور ------------------
    def start_network_scan(self):
        self.btn_scan.configure(state="disabled", text="Scanning...")
        self.log("🔍 Scanning local network for SSH devices...")
        self.progress_bar.start()

        def scan_logic():
            try:
                s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
                s.connect(("8.8.8.8", 80))
                local_ip = s.getsockname()[0]
                s.close()
            except: local_ip = "192.168.1.1"

            base_ip = ".".join(local_ip.split(".")[:-1])
            devices = []

            def check_host(ip):
                sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
                sock.settimeout(0.3)
                if sock.connect_ex((ip, 22)) == 0:
                    try: name = socket.gethostbyaddr(ip)[0]
                    except: name = "Unknown Device"
                    devices.append((ip, name))
                sock.close()

            threads = []
            for i in range(1, 255):
                t = threading.Thread(target=check_host, args=(f"{base_ip}.{i}",))
                threads.append(t)
                t.start()

            for t in threads: t.join()
            self.after(0, lambda: self.show_devices_popup(devices))

        threading.Thread(target=scan_logic, daemon=True).start()

    def show_devices_popup(self, devices):
        self.btn_scan.configure(state="normal", text="🔍 Scan Network")
        self.progress_bar.stop()
        
        popup = ctk.CTkToplevel(self)
        popup.title("Select Server")
        popup.geometry("500x500")
        popup.attributes("-topmost", True)

        ctk.CTkLabel(popup, text="🌐 SSH Devices Found", font=("Arial", 16, "bold")).pack(pady=15)

        scroll_frame = ctk.CTkScrollableFrame(popup, width=450, height=350)
        scroll_frame.pack(pady=10, padx=10, fill="both", expand=True)

        if not devices:
            ctk.CTkLabel(scroll_frame, text="No devices found.").pack(pady=20)

        for ip, name in devices:
            row = ctk.CTkFrame(scroll_frame, fg_color="transparent")
            row.pack(fill="x", pady=5)
            ctk.CTkLabel(row, text=f"📛 {name}\n📍 {ip}", justify="left").pack(side="left", padx=10)
            ctk.CTkButton(row, text="Connect", width=80, fg_color="#2ecc71", 
                           command=lambda i=ip: self.select_and_connect(i, popup)).pack(side="right", padx=10)

    def select_and_connect(self, ip, window):
        self.ip_entry.delete(0, 'end')
        self.ip_entry.insert(0, ip)
        window.destroy()
        self.log(f"🎯 IP {ip} selected. Now click 'Connect & Setup'.")
    # -----------------------------------------------------------

    def live_monitor(self):
        while True:
            c = self.get_ssh()
            if c:
                try:
                    cmd = "free -m | awk 'NR==2{printf \"RAM: %s/%sMB\", $3,$2}' && top -bn1 | grep \"Cpu(s)\" | awk '{print \" | CPU: \" 100-$8 \"%\"}'"
                    _, stdout, _ = c.exec_command(cmd)
                    self.stats_label.configure(text=f"📊 Live Stats:\n{stdout.read().decode()}")
                except: pass
                c.close()
            time.sleep(15)

    def execute_task(self, cmds, name):
        def run():
            self.progress_info.configure(text=f"Executing: {name}...")
            self.progress_bar.start()
            self.log(f"🚀 Started: {name}")
            
            client = self.get_ssh()
            if not client:
                self.log("❌ Connection Error! Cannot run task.")
                self.progress_bar.stop()
                return

            for cmd in cmds:
                self.log(f"Running: {cmd}")
                stdin, stdout, stderr = client.exec_command(cmd)
                # الانتظار حتى انتهاء الأمر
                exit_status = stdout.channel.recv_exit_status()
                if exit_status != 0:
                    self.log(f"⚠️ Warning: Command '{cmd}' might have had issues.")
            
            client.close()
            self.progress_bar.stop()
            self.progress_bar.set(1)
            self.log(f"✅ Finished: {name}")
            messagebox.showinfo("Done", f"Task '{name}' completed successfully!")

        threading.Thread(target=run).start()

    # دوال الخدمات
    def setup_vnc(self): self.execute_task(["sudo apt update", "sudo apt install -y xfce4 tightvncserver", "vncserver :1"], "VNC Screen")
    def deploy_web(self): self.execute_task(["sudo docker run -d -p 80:80 --name kamel-web nginx"], "Nginx Web")
    def deploy_minecraft(self): self.execute_task(["sudo docker run -d -p 25565:25565 --name mc-srv -e EULA=TRUE itzg/minecraft-server"], "Minecraft")
    def deploy_terraria(self): self.execute_task(["sudo docker run -d -p 7777:7777 --name terra-srv -it ryshe/terraria:latest"], "Terraria")
    def deploy_cs2(self): self.execute_task(["sudo docker run -d -p 27015:27015/udp --name cs2-srv joedrumgoole/cs2-server"], "CS2 Server")
    def deploy_custom_game(self):
        img = simpledialog.askstring("Custom", "Docker Image Name:")
        if img: self.execute_task([f"sudo docker run -d --name {img}-srv {img}"], f"Deploying {img}")

if __name__ == "__main__":
    app = FinalServerManager()
    app.mainloop()
