# Dashboard principal que ve el usuario al iniciar sesión, en este se muestran estádisticas de su negocio,
# clientes activos, ingresos del día y clientes activos, a su vez también muestra advertencias de stock bajo
# alertas y acciones y ventas registradas cada 24h.

import customtkinter as ctk
from src.ui.inventory_window import InventoryWindow
from src.ui.sales_window import SalesWindow
from src.ui.config_window import ConfigWindow
from src.ui.client_history_window import ClientHistoryWindow
from src.ui.reports_window import ReportsWindow
from src.models.clients import ClientManager
from src.models.reports import ReportManager
import json
import os
from datetime import datetime

class MainWindow(ctk.CTkFrame):
    def __init__(self, parent, user_data):
        super().__init__(parent, fg_color="transparent")
        self.parent = parent
        self.user_data = user_data
        self.client_manager = ClientManager()
        self.report_manager = ReportManager(self.client_manager)
        
        self.parent.title(f"Sistema de Ventas - {self.user_data['nombre']}")
        self.parent.state('zoomed')
        
        self.create_widgets()
        self.show_dashboard()
    
    def create_widgets(self):
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)
        self.pack(fill="both", expand=True)
        
        self.create_sidebar()
        
        self.content_frame = ctk.CTkFrame(self, fg_color="#2b2b2b")
        self.content_frame.grid(row=0, column=1, sticky="nsew", padx=(1, 0))
        self.content_frame.grid_columnconfigure(0, weight=1)
        self.content_frame.grid_rowconfigure(0, weight=1)
    
    def create_sidebar(self):
        sidebar = ctk.CTkFrame(self, fg_color="#1a1a1a", width=250, corner_radius=0)
        sidebar.grid(row=0, column=0, sticky="nsew")
        sidebar.grid_propagate(False)
        
        logo_frame = ctk.CTkFrame(sidebar, fg_color="transparent")
        logo_frame.pack(fill="x", padx=20, pady=20)
        
        logo_label = ctk.CTkLabel(
            logo_frame,
            text="⚡ TRUEQUE",
            font=("Arial", 20, "bold"),
            text_color="#4CC9F0"
        )
        logo_label.pack(anchor="w")
        
        version_label = ctk.CTkLabel(
            logo_frame,
            text="Sistema de Ventas v0.0.2",
            font=("Arial", 10),
            text_color="#666666"
        )
        version_label.pack(anchor="w", pady=(5, 0))
        
        ctk.CTkFrame(sidebar, height=2, fg_color="#333333").pack(fill="x", padx=10, pady=10)
        
        user_frame = ctk.CTkFrame(sidebar, fg_color="transparent")
        user_frame.pack(fill="x", padx=15, pady=10)
        
        user_icon = ctk.CTkLabel(
            user_frame,
            text="👤",
            font=("Arial", 14)
        )
        user_icon.pack(side="left", padx=(0, 10))
        
        user_info_frame = ctk.CTkFrame(user_frame, fg_color="transparent")
        user_info_frame.pack(side="left", fill="x", expand=True)
        
        user_name = ctk.CTkLabel(
            user_info_frame,
            text=self.user_data["nombre"],
            font=("Arial", 12, "bold"),
            anchor="w"
        )
        user_name.pack(fill="x")
        
        user_role = ctk.CTkLabel(
            user_info_frame,
            text=self.user_data["rol"].title(),
            font=("Arial", 10),
            text_color="#4CC9F0",
            anchor="w"
        )
        user_role.pack(fill="x")
        
        ctk.CTkFrame(sidebar, height=2, fg_color="#333333").pack(fill="x", padx=10, pady=10)
        
        nav_frame = ctk.CTkFrame(sidebar, fg_color="transparent")
        nav_frame.pack(fill="x", padx=10, pady=10)
        
        self.menu_buttons = {}
        
        menu_items = [
            ("Dashboard", "dashboard"),
            ("Inventario", "inventory"),
            ("Ventas", "sales"),
            ("Clientes", "clients"),
            ("Reportes", "reports"),
            ("Configuración", "config")
        ]
        
        for text, key in menu_items:
            btn = ctk.CTkButton(
                nav_frame,
                text=text,
                font=("Arial", 14),
                height=40,
                fg_color="transparent",
                hover_color="#2a2a2a",
                anchor="w",
                command=lambda k=key: self.show_module(k)
            )
            btn.pack(fill="x", pady=2)
            self.menu_buttons[key] = btn
        
        ctk.CTkFrame(sidebar, height=2, fg_color="#333333").pack(fill="x", padx=10, pady=20)
        
        logout_btn = ctk.CTkButton(
            sidebar,
            text="Cerrar Sesión",
            font=("Arial", 14),
            height=40,
            fg_color="#FF6B6B",
            hover_color="#E55A5A",
            command=self.logout
        )
        logout_btn.pack(side="bottom", fill="x", padx=10, pady=20)
    
    def show_module(self, module):
        for btn in self.menu_buttons.values():
            btn.configure(fg_color="transparent")

        if module in self.menu_buttons:
            self.menu_buttons[module].configure(fg_color="#2a2a2a")

        for widget in self.content_frame.winfo_children():
            widget.destroy()

        if module == "dashboard":
            self.show_dashboard()
        elif module == "inventory":
            InventoryWindow(self.content_frame)
        elif module == "sales":
            SalesWindow(self.content_frame)
        elif module == "clients":
            ClientHistoryWindow(self.content_frame, self.client_manager)
        elif module == "reports":
            ReportsWindow(self.content_frame, self.client_manager)
        elif module == "config":
            ConfigWindow(self.content_frame, self.user_data)
        else:
            self.show_placeholder(module)
    
    def show_dashboard(self):

        datos_reales = self.report_manager.obtener_estadisticas_dashboard()
        
        header_frame = ctk.CTkFrame(self.content_frame, fg_color="transparent")
        header_frame.pack(fill="x", padx=30, pady=30)
        
        welcome_label = ctk.CTkLabel(
            header_frame,
            text=f"¡Bienvenido, {self.user_data['nombre']}!",
            font=("Arial", 28, "bold")
        )
        welcome_label.pack(anchor="w")
        
        fecha_actual = datetime.now().strftime("%d/%m/%Y %H:%M")
        date_label = ctk.CTkLabel(
            header_frame,
            text=f"Dashboard - {fecha_actual}",
            font=("Arial", 16),
            text_color="gray"
        )
        date_label.pack(anchor="w", pady=(5, 0))
        
        refresh_btn = ctk.CTkButton(
            header_frame,
            text="🔄 Actualizar",
            command=self.actualizar_dashboard,
            width=100,
            height=30,
            font=("Arial", 11)
        )
        refresh_btn.pack(side="right", pady=(0, 20))
        
        metrics_frame = ctk.CTkFrame(self.content_frame, fg_color="transparent")
        metrics_frame.pack(fill="x", padx=30, pady=20)
        
        metrics = [
            {
                "title": "Ventas Hoy", 
                "value": f"{datos_reales['ventas_hoy']['cantidad']}", 
                "change": f"{datos_reales['ventas_hoy']['cambio_ventas']:+.1f}%", 
                "icon": "💰",
                "color": "#4CC9F0"
            },
            {
                "title": "Ingresos Hoy", 
                "value": f"${datos_reales['ventas_hoy']['ingreso']:.2f}", 
                "change": f"{datos_reales['ventas_hoy']['cambio_ingresos']:+.1f}%", 
                "icon": "💵",
                "color": "#51C26F"
            },
            {
                "title": "Productos", 
                "value": f"{datos_reales['productos']['total']}", 
                "change": f"{datos_reales['productos']['cambio_productos']:+.1f}%", 
                "icon": "📦",
                "color": "#9B59B6"
            },
            {
                "title": "Clientes", 
                "value": f"{datos_reales['clientes']['total']}", 
                "change": f"{datos_reales['clientes']['cambio_clientes']:+.1f}%", 
                "icon": "👥",
                "color": "#E74C3C"
            },
            {
                "title": "Stock Bajo", 
                "value": f"{datos_reales['alertas']['stock_bajo']}", 
                "change": f"Alerta", 
                "icon": "⚠️",
                "color": "#FF6B6B"
            },
            {
                "title": "Clientes Activos", 
                "value": f"{datos_reales['clientes']['activos']}", 
                "change": f"{datos_reales['clientes']['cambio_clientes']:+.1f}%", 
                "icon": "✅",
                "color": "#3498DB"
            }
        ]
        
        for i, metric in enumerate(metrics):
            row = i // 3
            col = i % 3
            
            metric_frame = ctk.CTkFrame(
                metrics_frame, 
                fg_color="#1a1a1a",
                corner_radius=10
            )
            metric_frame.grid(row=row, column=col, padx=5, pady=5, sticky="nsew")
            metrics_frame.grid_columnconfigure(col, weight=1)
            metrics_frame.grid_rowconfigure(row, weight=1)
            
            icon_label = ctk.CTkLabel(
                metric_frame,
                text=metric["icon"],
                font=("Arial", 24)
            )
            icon_label.pack(anchor="w", padx=15, pady=(15, 5))
            
            value_label = ctk.CTkLabel(
                metric_frame,
                text=metric["value"],
                font=("Arial", 20, "bold"),
                text_color=metric["color"]
            )
            value_label.pack(anchor="w", padx=15, pady=5)
            
            title_label = ctk.CTkLabel(
                metric_frame,
                text=metric["title"],
                font=("Arial", 12),
                text_color="gray"
            )
            title_label.pack(anchor="w", padx=15, pady=(0, 5))
            
            change_color = "#4CC9F0" if "+" in metric["change"] else "#FF6B6B" if "Alerta" in metric["change"] else "#51C26F"
            change_label = ctk.CTkLabel(
                metric_frame,
                text=metric["change"],
                font=("Arial", 11, "bold"),
                text_color=change_color
            )
            change_label.pack(anchor="w", padx=15, pady=(0, 15))
        
        bottom_container = ctk.CTkFrame(self.content_frame, fg_color="transparent")
        bottom_container.pack(fill="both", expand=True, padx=30, pady=20)
        bottom_container.grid_columnconfigure(0, weight=1)
        bottom_container.grid_columnconfigure(1, weight=1)
        bottom_container.grid_rowconfigure(0, weight=1)
        
        ventas_frame = ctk.CTkFrame(bottom_container, fg_color="#1a1a1a", corner_radius=10)
        ventas_frame.grid(row=0, column=0, sticky="nsew", padx=(0, 10))
        
        ventas_content = ctk.CTkFrame(ventas_frame, fg_color="transparent")
        ventas_content.pack(fill="both", expand=True, padx=20, pady=20)
        
        ctk.CTkLabel(
            ventas_content,
            text="VENTAS RECIENTES",
            font=("Arial", 16, "bold"),
            text_color="#4CC9F0"
        ).pack(anchor="w", pady=(0, 15))
        
        ventas_scroll = ctk.CTkScrollableFrame(ventas_content, fg_color="transparent", height=200)
        ventas_scroll.pack(fill="both", expand=True)
        
        if datos_reales['ventas_recientes']:
            for venta in datos_reales['ventas_recientes']:
                self.crear_item_venta_dashboard(venta, ventas_scroll)
        else:
            ctk.CTkLabel(
                ventas_scroll,
                text="No hay ventas hoy",
                font=("Arial", 14),
                text_color="gray"
            ).pack(expand=True, pady=20)
        
        alertas_frame = ctk.CTkFrame(bottom_container, fg_color="#1a1a1a", corner_radius=10)
        alertas_frame.grid(row=0, column=1, sticky="nsew", padx=(10, 0))
        
        alertas_content = ctk.CTkFrame(alertas_frame, fg_color="transparent")
        alertas_content.pack(fill="both", expand=True, padx=20, pady=20)
        
        ctk.CTkLabel(
            alertas_content,
            text="ALERTAS Y ACCIONES",
            font=("Arial", 16, "bold"),
            text_color="#4CC9F0"
        ).pack(anchor="w", pady=(0, 15))

        alertas_scroll = ctk.CTkScrollableFrame(alertas_content, fg_color="transparent", height=200)
        alertas_scroll.pack(fill="both", expand=True)
        
        self.mostrar_alertas_dashboard(datos_reales, alertas_scroll)
    
    def crear_item_venta_dashboard(self, venta, container):

        venta_frame = ctk.CTkFrame(
            container,
            fg_color="#2a2a2a",
            corner_radius=8
        )
        venta_frame.pack(fill="x", pady=3)
        
        info_frame = ctk.CTkFrame(venta_frame, fg_color="transparent")
        info_frame.pack(fill="x", padx=12, pady=8)
        
        fecha_venta = datetime.strptime(venta['fecha'], "%Y-%m-%d %H:%M:%S")
        hora_str = fecha_venta.strftime("%H:%M")

        cliente_nombre = "Anónimo"
        if venta['cliente_id']:
            cliente = self.client_manager.obtener_cliente(venta['cliente_id'])
            if cliente:
                cliente_nombre = cliente['nombre'][:15] + "..." if len(cliente['nombre']) > 15 else cliente['nombre']
        
        ctk.CTkLabel(
            info_frame,
            text=f"🕒 {hora_str} | 👤 {cliente_nombre}",
            font=("Arial", 10)
        ).pack(anchor="w")
        
        ctk.CTkLabel(
            info_frame,
            text=f"${venta['total_usd']:.2f} | {len(venta['productos'])} productos",
            font=("Arial", 9, "bold"),
            text_color="#4CC9F0"
        ).pack(anchor="w", pady=(2, 0))
    
    def mostrar_alertas_dashboard(self, datos_reales, container):

        alertas = []
        
        if datos_reales['alertas']['stock_bajo'] > 0:
            alertas.append({
                "tipo": "⚠️",
                "mensaje": f"{datos_reales['alertas']['stock_bajo']} productos con stock bajo",
                "color": "#FF6B6B",
                "accion": "inventory"
            })
        
        productos_sin_stock = datos_reales['alertas']['sin_stock']
        if productos_sin_stock:
            alertas.append({
                "tipo": "🚫",
                "mensaje": f"{len(productos_sin_stock)} productos sin stock",
                "color": "#E74C3C",
                "accion": "inventory"
            })
        
        if datos_reales['ventas_hoy']['cantidad'] == 0:
            alertas.append({
                "tipo": "💡",
                "mensaje": "No hay ventas registradas hoy",
                "color": "#F39C12",
                "accion": "sales"
            })
        
        if datos_reales['clientes']['activos'] < 3 and datos_reales['clientes']['total'] > 5:
            alertas.append({
                "tipo": "👥",
                "mensaje": "Pocos clientes activos",
                "color": "#3498DB",
                "accion": "clients"
            })
        
        if not alertas:
            ctk.CTkLabel(
                container,
                text="✅ Todo en orden - No hay alertas",
                font=("Arial", 12),
                text_color="#51C26F"
            ).pack(expand=True, pady=20)
            return
        
        for alerta in alertas:
            alerta_frame = ctk.CTkFrame(
                container,
                fg_color="#2a2a2a",
                corner_radius=8
            )
            alerta_frame.pack(fill="x", pady=3)
            
            alerta_content = ctk.CTkFrame(alerta_frame, fg_color="transparent")
            alerta_content.pack(fill="x", padx=12, pady=8)
            
            ctk.CTkLabel(
                alerta_content,
                text=alerta["tipo"],
                font=("Arial", 14)
            ).pack(side="left")
            
            text_frame = ctk.CTkFrame(alerta_content, fg_color="transparent")
            text_frame.pack(side="left", fill="x", expand=True, padx=(8, 0))
            
            ctk.CTkLabel(
                text_frame,
                text=alerta["mensaje"],
                font=("Arial", 11, "bold"),
                text_color=alerta["color"]
            ).pack(anchor="w")
            
            ctk.CTkButton(
                alerta_content,
                text="→",
                width=25,
                height=25,
                font=("Arial", 10, "bold"),
                command=lambda accion=alerta["accion"]: self.show_module(accion)
            ).pack(side="right")
    
    def actualizar_dashboard(self):
        self.client_manager.cargar_clientes()
        self.client_manager.cargar_ventas()
        
        for widget in self.content_frame.winfo_children():
            widget.destroy()
        
        self.show_dashboard()
    
    def show_placeholder(self, module):
        placeholder_frame = ctk.CTkFrame(self.content_frame, fg_color="transparent")
        placeholder_frame.pack(fill="both", expand=True)
        
        ctk.CTkLabel(
            placeholder_frame,
            text="Módulo en Desarrollo",
            font=("Arial", 24, "bold")
        ).pack(pady=20)
        
        ctk.CTkLabel(
            placeholder_frame,
            text=f"El módulo '{module}' estará disponible pronto",
            font=("Arial", 16),
            text_color="gray"
        ).pack(pady=10)
    
    def logout(self):
        from src.ui.login_window import LoginWindow
        
        for widget in self.parent.winfo_children():
            widget.destroy()
        
        self.parent.title("Sistema de Ventas - Login")
        self.parent.geometry("900x500")
        LoginWindow(self.parent, self.parent.on_login_success)