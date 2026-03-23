# Inicio de la app, ventanas de la misma.

import customtkinter as ctk
from src.ui.login_window import LoginWindow

class VentasApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        
        self.title("TRUEQUE - POS de software libre")
        self.geometry("900x900")
        self.minsize(900, 580)
        
        self.center_window()
        
        self.show_login()
    
    def center_window(self):
        self.update_idletasks()
        width = self.winfo_width()
        height = self.winfo_height()
        screen_width = self.winfo_screenwidth()
        screen_height = self.winfo_screenheight()
        x = (screen_width - width) // 3
        y = (screen_height - height) // 5
        self.geometry(f"{width}x{height}+{x}+{y}")
    
    def show_login(self):
        for widget in self.winfo_children():
            widget.destroy()
        
        self.login_frame = LoginWindow(self, self.on_login_success)
        self.login_frame.pack(fill="both", expand=True)
    
    def on_login_success(self, user_data):
        self.show_main_menu(user_data)
    
    def show_main_menu(self, user_data):
        from src.ui.main_window import MainWindow
        for widget in self.winfo_children():
            widget.destroy()
        
        MainWindow(self, user_data)