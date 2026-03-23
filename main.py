import customtkinter as ctk
from src.app import VentasApp

if __name__ == "__main__":
    ctk.set_appearance_mode("Dark")
    ctk.set_default_color_theme("blue")
    
    app = VentasApp()
    app.mainloop()