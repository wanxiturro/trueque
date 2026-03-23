# Página principal que aparce al iniciar la aplicación.

import customtkinter as ctk
from src.auth.security import authenticate_user

class LoginWindow(ctk.CTkFrame):
    def __init__(self, parent, login_callback):
        super().__init__(parent, fg_color="transparent")
        self.parent = parent
        self.login_callback = login_callback
        
        self.create_widgets()
        
    def create_widgets(self):
        self.grid_columnconfigure(0, weight=1)
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)
        
        left_frame = ctk.CTkFrame(self, fg_color="#1a1a1a", corner_radius=0)
        left_frame.grid(row=0, column=0, sticky="nsew", padx=(0, 1))
        
        right_frame = ctk.CTkFrame(self, fg_color="#2b2b2b", corner_radius=0)
        right_frame.grid(row=0, column=1, sticky="nsew")
        
        left_frame.grid_columnconfigure(0, weight=1)
        left_frame.grid_rowconfigure(1, weight=1)
        right_frame.grid_columnconfigure(0, weight=1)
        right_frame.grid_rowconfigure(1, weight=1)
        
        self.create_left_panel(left_frame)
        
        self.create_right_panel(right_frame)
    
    def create_left_panel(self, parent):
        content_frame = ctk.CTkFrame(parent, fg_color="transparent")
        content_frame.grid(row=1, column=0, sticky="nsew", padx=40, pady=40)
        content_frame.grid_columnconfigure(0, weight=1)
        
        logo_label = ctk.CTkLabel(
            content_frame,
            text="⚡",
            font=("Arial", 80),
            text_color="#4CC9F0"
        )
        logo_label.pack(pady=(0, 20))
        
        company_label = ctk.CTkLabel(
            content_frame,
            text="TRUEQUE",
            font=("Arial", 32, "bold"),
            text_color="#4CC9F0"
        )
        company_label.pack(pady=(0, 10))
        
        slogan_label = ctk.CTkLabel(
            content_frame,
            text="Punto de Venta de software libre \npara comerciantes y emprendedores",
            font=("Arial", 18),
            text_color="#CCCCCC"
        )
        slogan_label.pack(pady=(0, 20))
        
        # Características
        features = [
            "- Sistema de punto de venta",
            "- Gestión de inventario", 
            "- Conversión a BCV directa",
            "- Resguardo de datos"
        ]
        
        for feature in features:
            feature_label = ctk.CTkLabel(
                content_frame,
                text=feature,
                font=("Arial", 14),
                text_color="#AAAAAA"
            )
            feature_label.pack(anchor="w", pady=1)
        
        contact_frame = ctk.CTkFrame(content_frame, fg_color="transparent")
        contact_frame.pack(side="bottom", fill="x", pady=(20, 0))
        
        contact_label = ctk.CTkLabel(
            contact_frame,
            text="Correo: info@softwans.com\nTeléfono: +58 (424) 267-0533\nWeb: www.softwans.com",
            font=("Arial", 12),
            text_color="#888888",
            justify="left"
        )
        contact_label.pack(anchor="w")
    
    def create_right_panel(self, parent):
        form_frame = ctk.CTkFrame(parent, fg_color="transparent")
        form_frame.grid(row=1, column=0, sticky="nsew", padx=60, pady=40)
        form_frame.grid_columnconfigure(0, weight=1)
        
        title_label = ctk.CTkLabel(
            form_frame,
            text="Bienvenido",
            font=("Arial", 28, "bold")
        )
        title_label.pack(pady=(0, 10))
        
        subtitle_label = ctk.CTkLabel(
            form_frame,
            text="Inicia sesión en tu cuenta",
            font=("Arial", 16),
            text_color="gray"
        )
        subtitle_label.pack(pady=(0, 40))
        
        user_label = ctk.CTkLabel(
            form_frame, 
            text="Usuario",
            font=("Arial", 14, "bold")
        )
        user_label.pack(anchor="w", pady=(0, 8))
        
        self.user_entry = ctk.CTkEntry(
            form_frame,
            placeholder_text="Ingresa tu usuario",
            height=45,
            font=("Arial", 14),
            corner_radius=8
        )
        self.user_entry.pack(fill="x", pady=(0, 20))
        
        password_label = ctk.CTkLabel(
            form_frame,
            text="Contraseña", 
            font=("Arial", 14, "bold")
        )
        password_label.pack(anchor="w", pady=(0, 8))
        
        self.password_entry = ctk.CTkEntry(
            form_frame,
            placeholder_text="Ingresa tu contraseña",
            height=45,
            font=("Arial", 14),
            show="*",
            corner_radius=8
        )
        self.password_entry.pack(fill="x", pady=(0, 30))
        self.password_entry.bind("<Return>", lambda e: self.do_login())
        
        self.login_button = ctk.CTkButton(
            form_frame,
            text="Iniciar Sesión",
            command=self.do_login,
            height=45,
            font=("Arial", 16, "bold"),
            corner_radius=8,
            fg_color="#4CC9F0",
            hover_color="#3AA8C9"
        )
        self.login_button.pack(fill="x", pady=(0, 20))
        
        self.error_label = ctk.CTkLabel(
            form_frame,
            text="",
            text_color="#FF6B6B",
            font=("Arial", 12)
        )
        self.error_label.pack()
        
        info_frame = ctk.CTkFrame(form_frame, fg_color="transparent")
        info_frame.pack(side="bottom", fill="x", pady=(40, 0))
        
        self.user_entry.focus()
    
    def do_login(self):

        username = self.user_entry.get().strip()
        password = self.password_entry.get().strip()
        
        if not username or not password:
            self.show_error("Por favor completa todos los campos")
            return
        
        self.login_button.configure(state="disabled", text="Verificando...")
        self.update()
        
        user_data = authenticate_user(username, password)
        
        if user_data:
            self.show_error("") 
            self.login_button.configure(text="¡Acceso concedido!")
            self.update()
            self.after(500, lambda: self.login_callback(user_data))  # Pequeño delay para feedback
        else:
            self.show_error("Usuario o contraseña incorrectos")
            self.login_button.configure(state="normal", text="Iniciar Sesión")
    
    def show_error(self, message):
        self.error_label.configure(text=message)