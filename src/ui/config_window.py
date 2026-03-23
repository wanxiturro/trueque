# Esto sigue en desarrollo, acá el usuario podrá (en un futuro) agregar y eliminar usuarios con permisos que solo
# el administrador o dueño admita a otras personas, como el vender solamente o vender y actualizar stock, etc, etc.
# Sigue en desarrollo :c

import customtkinter as ctk

class ConfigWindow(ctk.CTkFrame):
    def __init__(self, parent, user_data):
        super().__init__(parent, fg_color="transparent")
        self.parent = parent
        self.user_data = user_data
        
        self.pack(fill="both", expand=True, padx=30, pady=30)
        self.create_widgets()
    
    def create_widgets(self):
        header_frame = ctk.CTkFrame(self, fg_color="transparent")
        header_frame.pack(fill="x", pady=(0, 20))
        
        title_label = ctk.CTkLabel(
            header_frame,
            text="Configuración del Sistema",
            font=("Arial", 24, "bold")
        )
        title_label.pack(side="left")
        
        user_info_frame = ctk.CTkFrame(self, fg_color="#1a1a1a", corner_radius=10)
        user_info_frame.pack(fill="x", pady=10)
        
        ctk.CTkLabel(
            user_info_frame,
            text="Información del Usuario",
            font=("Arial", 16, "bold")
        ).pack(anchor="w", padx=15, pady=(15, 10))
        
        user_data_text = f"""
        Usuario: {self.user_data['username']}
        Nombre: {self.user_data['nombre']}
        Rol: {self.user_data['rol']}
        Email: {self.user_data['email']}
        """
        
        ctk.CTkLabel(
            user_info_frame,
            text=user_data_text.strip(),
            font=("Arial", 12),
            justify="left"
        ).pack(anchor="w", padx=15, pady=(0, 15))
        
        config_frame = ctk.CTkFrame(self, fg_color="transparent")
        config_frame.pack(fill="both", expand=True, pady=20)
        
        ctk.CTkLabel(
            config_frame,
            text="Panel de configuración en desarrollo...",
            font=("Arial", 16),
            text_color="gray"
        ).pack(expand=True)