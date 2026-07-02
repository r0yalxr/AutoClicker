import tkinter as tk
from tkinter import ttk, messagebox
import random
import time
import threading
import pywintypes
import win32api
import win32con

class AutoClicker:
    def __init__(self, root):
        self.root = root
        self.root.title("自动点击器")
        self.root.geometry("450x480")
        self.root.resizable(False, False)
        
        self.running = False
        self.count = 0
        self.thread = None
        
        self.capture_mode = 0
        self.last_mouse_state = 0
        self.last_esc_state = 0
        
        self.setup_ui()
        self.start_input_polling()
    
    def setup_ui(self):
        title_label = ttk.Label(self.root, text="自动点击器", font=("微软雅黑", 18, "bold"))
        title_label.pack(pady=15)
        
        interval_frame = ttk.LabelFrame(self.root, text="随机间隔设置", padding=10)
        interval_frame.pack(fill="x", padx=20, pady=5)
        
        ttk.Label(interval_frame, text="最小间隔 (秒):").grid(row=0, column=0, sticky="w", pady=5)
        self.min_interval = ttk.Entry(interval_frame, width=10)
        self.min_interval.insert(0, "3")
        self.min_interval.grid(row=0, column=1, padx=10, pady=5)
        
        ttk.Label(interval_frame, text="最大间隔 (秒):").grid(row=0, column=2, sticky="w", pady=5, padx=(10,0))
        self.max_interval = ttk.Entry(interval_frame, width=10)
        self.max_interval.insert(0, "5")
        self.max_interval.grid(row=0, column=3, pady=5)
        
        ttk.Label(interval_frame, text="总点击次数 (n):").grid(row=1, column=0, sticky="w", pady=5)
        self.total_clicks = ttk.Entry(interval_frame, width=10)
        self.total_clicks.insert(0, "50")
        self.total_clicks.grid(row=1, column=1, padx=10, pady=5)
        
        position_frame = ttk.LabelFrame(self.root, text="点击位置设置 (矩形区域)", padding=10)
        position_frame.pack(fill="x", padx=20, pady=5)
        
        ttk.Label(position_frame, text="左上角 X:").grid(row=0, column=0, sticky="w", pady=5)
        self.pos_x1 = ttk.Entry(position_frame, width=10)
        self.pos_x1.insert(0, "100")
        self.pos_x1.grid(row=0, column=1, padx=5, pady=5)
        
        ttk.Label(position_frame, text="Y:").grid(row=0, column=2, sticky="w", pady=5)
        self.pos_y1 = ttk.Entry(position_frame, width=10)
        self.pos_y1.insert(0, "100")
        self.pos_y1.grid(row=0, column=3, padx=5, pady=5)
        
        ttk.Label(position_frame, text="右下角 X:").grid(row=1, column=0, sticky="w", pady=5)
        self.pos_x2 = ttk.Entry(position_frame, width=10)
        self.pos_x2.insert(0, "800")
        self.pos_x2.grid(row=1, column=1, padx=5, pady=5)
        
        ttk.Label(position_frame, text="Y:").grid(row=1, column=2, sticky="w", pady=5)
        self.pos_y2 = ttk.Entry(position_frame, width=10)
        self.pos_y2.insert(0, "600")
        self.pos_y2.grid(row=1, column=3, padx=5, pady=5)
        
        btn_frame_pos = ttk.Frame(position_frame)
        btn_frame_pos.grid(row=2, column=0, columnspan=4, pady=5)
        
        self.capture_btn1 = ttk.Button(btn_frame_pos, text="获取左上角", command=lambda: self.toggle_capture(1), width=12)
        self.capture_btn1.pack(side="left", padx=5)
        
        self.capture_btn2 = ttk.Button(btn_frame_pos, text="获取右下角", command=lambda: self.toggle_capture(2), width=12)
        self.capture_btn2.pack(side="left", padx=5)
        
        self.capture_label = ttk.Label(position_frame, text="", foreground="red")
        self.capture_label.grid(row=3, column=0, columnspan=4)
        
        ttk.Label(position_frame, text="提示：点击按钮后移动鼠标，左键点击锁定坐标，ESC取消", font=("微软雅黑", 8)).grid(row=4, column=0, columnspan=4, sticky="w")
        
        btn_frame = ttk.Frame(self.root)
        btn_frame.pack(pady=15)
        
        self.start_btn = ttk.Button(btn_frame, text="开始", command=self.start, width=12)
        self.start_btn.pack(side="left", padx=10)
        
        self.stop_btn = ttk.Button(btn_frame, text="停止", command=self.stop, state="disabled", width=12)
        self.stop_btn.pack(side="left", padx=10)
        
        self.reset_btn = ttk.Button(btn_frame, text="重置", command=self.reset, width=12)
        self.reset_btn.pack(side="left", padx=10)
        
        status_frame = ttk.LabelFrame(self.root, text="状态", padding=10)
        status_frame.pack(fill="x", padx=20, pady=5)
        
        self.status_label = ttk.Label(status_frame, text="当前状态: 未启动", font=("微软雅黑", 11))
        self.status_label.pack(pady=5)
        
        self.count_label = ttk.Label(status_frame, text="已点击次数: 0 / 0", font=("微软雅黑", 11))
        self.count_label.pack(pady=5)
        
        self.interval_label = ttk.Label(status_frame, text="本次间隔: 0.00 秒", font=("微软雅黑", 10))
        self.interval_label.pack(pady=5)
    
    def start_input_polling(self):
        self.poll_input()
    
    def poll_input(self):
        try:
            mouse_state = win32api.GetAsyncKeyState(win32con.VK_LBUTTON)
            esc_state = win32api.GetAsyncKeyState(0x1B)
            
            if mouse_state != self.last_mouse_state:
                self.last_mouse_state = mouse_state
                if mouse_state < 0 and self.capture_mode:
                    x, y = win32api.GetCursorPos()
                    self.handle_mouse_click(x, y)
            
            if esc_state != self.last_esc_state:
                self.last_esc_state = esc_state
                if esc_state < 0:
                    if self.capture_mode:
                        self.cancel_capture()
                    elif self.running:
                        self.stop()
        except:
            pass
        
        self.root.after(50, self.poll_input)
    
    def toggle_capture(self, mode):
        if self.capture_mode == mode:
            self.cancel_capture()
        else:
            self.capture_mode = mode
            pos_name = "左上角" if mode == 1 else "右下角"
            self.capture_label.config(text=f"移动鼠标，左键点击锁定{pos_name}坐标...")
            self.root.config(cursor="cross")
            self.update_cursor_pos()
    
    def update_cursor_pos(self):
        if not self.capture_mode:
            return
        try:
            x, y = win32api.GetCursorPos()
            self.capture_label.config(text=f"当前鼠标位置: X={x}, Y={y}")
        except:
            pass
        self.cursor_timer = self.root.after(50, self.update_cursor_pos)
    
    def cancel_capture(self):
        self.capture_mode = 0
        if hasattr(self, 'cursor_timer'):
            self.root.after_cancel(self.cursor_timer)
        self.capture_label.config(text="")
        self.root.config(cursor="")
    
    def handle_mouse_click(self, x, y):
        if self.capture_mode == 1:
            self.pos_x1.delete(0, tk.END)
            self.pos_x1.insert(0, str(x))
            self.pos_y1.delete(0, tk.END)
            self.pos_y1.insert(0, str(y))
            pos_name = "左上角"
        else:
            self.pos_x2.delete(0, tk.END)
            self.pos_x2.insert(0, str(x))
            self.pos_y2.delete(0, tk.END)
            self.pos_y2.insert(0, str(y))
            pos_name = "右下角"
        self.cancel_capture()
        messagebox.showinfo("提示", f"{pos_name}坐标已锁定: X={x}, Y={y}")
    
    def get_click_area(self):
        try:
            x1 = int(self.pos_x1.get())
            y1 = int(self.pos_y1.get())
            x2 = int(self.pos_x2.get())
            y2 = int(self.pos_y2.get())
            min_x, max_x = min(x1, x2), max(x1, x2)
            min_y, max_y = min(y1, y2), max(y1, y2)
            return min_x, min_y, max_x, max_y
        except ValueError:
            return None, None, None, None
    
    def do_click(self, x, y):
        try:
            win32api.SetCursorPos((x, y))
            win32api.mouse_event(win32con.MOUSEEVENTF_LEFTDOWN, x, y, 0, 0)
            win32api.mouse_event(win32con.MOUSEEVENTF_LEFTUP, x, y, 0, 0)
            return True
        except pywintypes.error:
            return False
    
    def start(self):
        if self.running:
            return
        
        try:
            min_int = float(self.min_interval.get())
            max_int = float(self.max_interval.get())
            total = int(self.total_clicks.get())
            min_x, min_y, max_x, max_y = self.get_click_area()
            
            if min_int <= 0 or max_int <= 0:
                messagebox.showerror("错误", "间隔时间必须大于0")
                return
            if min_int > max_int:
                messagebox.showerror("错误", "最小间隔不能大于最大间隔")
                return
            if total <= 0:
                messagebox.showerror("错误", "点击次数必须大于0")
                return
            if min_x is None:
                messagebox.showerror("错误", "请输入有效的区域坐标")
                return
            if min_x == max_x or min_y == max_y:
                messagebox.showerror("错误", "区域范围太小，请确保X和Y坐标不同")
                return
        except ValueError:
            messagebox.showerror("错误", "请输入有效的数字")
            return
        
        self.running = True
        self.count = 0
        self.start_btn.config(state="disabled")
        self.stop_btn.config(state="normal")
        
        self.thread = threading.Thread(target=self.run_loop, args=(min_int, max_int, total, min_x, min_y, max_x, max_y))
        self.thread.daemon = True
        self.thread.start()
    
    def run_loop(self, min_int, max_int, total, min_x, min_y, max_x, max_y):
        self.root.after(0, self.update_status, f"当前状态: 运行中 (区域: ({min_x},{min_y}) - ({max_x},{max_y}))")
        self.root.after(0, self.update_count, 0, total)
        
        while self.running and self.count < total:
            interval = random.uniform(min_int, max_int)
            self.root.after(0, self.update_interval, interval)
            
            remaining = interval
            while remaining > 0 and self.running:
                time.sleep(0.1)
                remaining -= 0.1
            
            if not self.running:
                break
            
            click_x = random.randint(min_x, max_x)
            click_y = random.randint(min_y, max_y)
            
            if self.do_click(click_x, click_y):
                self.count += 1
                self.root.after(0, self.update_count, self.count, total)
            else:
                self.root.after(0, self.update_status, "错误: 鼠标操作失败")
                break
        
        if self.count >= total:
            self.root.after(0, self.update_status, "当前状态: 已完成 (达到指定次数)")
        else:
            self.root.after(0, self.update_status, "当前状态: 已停止")
        
        self.running = False
        self.root.after(0, self.reset_buttons)
    
    def update_status(self, text):
        self.status_label.config(text=text)
    
    def update_count(self, count, total):
        self.count_label.config(text=f"已点击次数: {count} / {total}")
    
    def update_interval(self, interval):
        self.interval_label.config(text=f"本次间隔: {interval:.2f} 秒")
    
    def reset_buttons(self):
        self.start_btn.config(state="normal")
        self.stop_btn.config(state="disabled")
    
    def stop(self):
        self.running = False
        self.status_label.config(text="当前状态: 正在停止...")
    
    def reset(self):
        self.stop()
        time.sleep(0.1)
        self.count = 0
        self.status_label.config(text="当前状态: 未启动")
        self.count_label.config(text="已点击次数: 0 / 0")
        self.interval_label.config(text="本次间隔: 0.00 秒")
        self.start_btn.config(state="normal")
        self.stop_btn.config(state="disabled")

if __name__ == "__main__":
    root = tk.Tk()
    app = AutoClicker(root)
    root.mainloop()
