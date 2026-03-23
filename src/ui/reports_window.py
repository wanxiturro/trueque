# Página de reportes, acá se muestran los datos reales de ventas del negocio guardado localmente en "/data"
# falta poner para que al imprimir un reporte lo haga bajo PDF de momento lo hace con una vetana emergente para que
# puedan ver los resultados del mismo.

import customtkinter as ctk
from tkinter import messagebox
from datetime import datetime, timedelta
from src.models.reports import ReportManager

class ReportsWindow(ctk.CTkFrame):
    def __init__(self, parent, client_manager):
        super().__init__(parent, fg_color="transparent")
        self.parent = parent
        self.client_manager = client_manager
        self.report_manager = ReportManager(client_manager)
        self.ventas_actuales = []
        
        self.pack(fill="both", expand=True, padx=30, pady=30)
        self.create_widgets()
        self.cargar_reporte_diario()  # Cargar reporte diario por defecto
    
    def create_widgets(self):
        """Crea los widgets de la ventana de reportes"""
        # Header
        header_frame = ctk.CTkFrame(self, fg_color="transparent")
        header_frame.pack(fill="x", pady=(0, 20))
        
        ctk.CTkLabel(
            header_frame,
            text="📊 REPORTES DE VENTAS",
            font=("Arial", 24, "bold"),
            text_color="#4CC9F0"
        ).pack(side="left")
        
        # Botones de acción
        actions_frame = ctk.CTkFrame(header_frame, fg_color="transparent")
        actions_frame.pack(side="right")
        
        # Botón imprimir
        ctk.CTkButton(
            actions_frame,
            text="🖨️ Imprimir Reporte",
            command=self.imprimir_reporte,
            width=140,
            height=35,
            font=("Arial", 12, "bold"),
            fg_color="#4CC9F0",
            hover_color="#3AA8C9"
        ).pack(side="left", padx=5)
        
        # Botón actualizar
        ctk.CTkButton(
            actions_frame,
            text="🔄 Actualizar",
            command=self.actualizar_datos,
            width=100,
            height=35,
            font=("Arial", 12, "bold")
        ).pack(side="left", padx=5)
        
        # Filtros de fecha
        filters_frame = ctk.CTkFrame(self, fg_color="#1a1a1a", corner_radius=10)
        filters_frame.pack(fill="x", pady=(0, 20))
        
        filters_content = ctk.CTkFrame(filters_frame, fg_color="transparent")
        filters_content.pack(fill="x", padx=20, pady=15)
        
        ctk.CTkLabel(
            filters_content,
            text="📅 FILTRAR POR PERÍODO:",
            font=("Arial", 16, "bold")
        ).pack(anchor="w", pady=(0, 10))
        
        # Botones de período rápido
        period_frame = ctk.CTkFrame(filters_content, fg_color="transparent")
        period_frame.pack(fill="x")
        
        periodos = [
            ("📅 HOY", self.cargar_reporte_diario),
            ("📅 ESTA SEMANA", self.cargar_reporte_semanal),
            ("📅 ESTE MES", self.cargar_reporte_mensual),
            ("📅 PERSONALIZADO", self.mostrar_selector_fechas)
        ]
        
        for i, (texto, comando) in enumerate(periodos):
            ctk.CTkButton(
                period_frame,
                text=texto,
                command=comando,
                width=140,
                height=35,
                font=("Arial", 11, "bold"),
                fg_color="#2a2a2a",
                hover_color="#3a3a3a"
            ).grid(row=0, column=i, padx=5, pady=5)
            period_frame.grid_columnconfigure(i, weight=1)
        
        # Información del período actual
        self.periodo_label = ctk.CTkLabel(
            filters_content,
            text="Período: Cargando...",
            font=("Arial", 12),
            text_color="gray"
        )
        self.periodo_label.pack(anchor="w", pady=(10, 0))
        
        # Contenedor principal con pestañas
        self.create_tabs()
    
    def create_tabs(self):
        """Crea las pestañas de reportes"""
        # Frame para las pestañas
        tabs_frame = ctk.CTkFrame(self, fg_color="transparent")
        tabs_frame.pack(fill="both", expand=True)
        
        # Pestañas
        self.tabview = ctk.CTkTabview(tabs_frame, fg_color="#1a1a1a")
        self.tabview.pack(fill="both", expand=True)
        
        # Crear pestañas
        self.tabview.add("📈 Resumen")
        self.tabview.add("🛒 Ventas")
        self.tabview.add("📦 Productos")
        self.tabview.add("👥 Clientes")
        
        # Configurar cada pestaña
        self.setup_resumen_tab()
        self.setup_ventas_tab()
        self.setup_productos_tab()
        self.setup_clientes_tab()
    
    def setup_resumen_tab(self):
        """Configura la pestaña de resumen"""
        tab = self.tabview.tab("📈 Resumen")
        
        # Container con scroll
        scroll_frame = ctk.CTkScrollableFrame(tab, fg_color="transparent")
        scroll_frame.pack(fill="both", expand=True, padx=10, pady=10)
        
        # Estadísticas principales
        self.stats_frame = ctk.CTkFrame(scroll_frame, fg_color="transparent")
        self.stats_frame.pack(fill="x", pady=(0, 20))
        
        # Gráfico de ventas (placeholder)
        chart_frame = ctk.CTkFrame(scroll_frame, fg_color="#2a2a2a", corner_radius=10)
        chart_frame.pack(fill="x", pady=(0, 20))
        
        chart_content = ctk.CTkFrame(chart_frame, fg_color="transparent")
        chart_content.pack(fill="x", padx=20, pady=20)
        
        ctk.CTkLabel(
            chart_content,
            text="📊 RESUMEN GRÁFICO",
            font=("Arial", 16, "bold"),
            text_color="#4CC9F0"
        ).pack(anchor="w", pady=(0, 10))
        
        # Placeholder para gráfico
        ctk.CTkLabel(
            chart_content,
            text="🔧 Gráficos estarán disponibles en la próxima versión",
            font=("Arial", 14),
            text_color="gray"
        ).pack(expand=True, pady=20)
        
        # Resumen ejecutivo
        summary_frame = ctk.CTkFrame(scroll_frame, fg_color="#2a2a2a", corner_radius=10)
        summary_frame.pack(fill="x")
        
        summary_content = ctk.CTkFrame(summary_frame, fg_color="transparent")
        summary_content.pack(fill="x", padx=20, pady=20)
        
        ctk.CTkLabel(
            summary_content,
            text="📋 RESUMEN EJECUTIVO",
            font=("Arial", 16, "bold"),
            text_color="#4CC9F0"
        ).pack(anchor="w", pady=(0, 15))
        
        self.summary_text = ctk.CTkTextbox(
            summary_content,
            height=150,
            font=("Arial", 12),
            fg_color="#1a1a1a"
        )
        self.summary_text.pack(fill="x")
        self.summary_text.configure(state="disabled")
    
    def setup_ventas_tab(self):
        """Configura la pestaña de ventas detalladas"""
        tab = self.tabview.tab("🛒 Ventas")
        
        # Container con scroll
        scroll_frame = ctk.CTkScrollableFrame(tab, fg_color="transparent")
        scroll_frame.pack(fill="both", expand=True, padx=10, pady=10)
        
        # Lista de ventas
        self.ventas_container = ctk.CTkFrame(scroll_frame, fg_color="transparent")
        self.ventas_container.pack(fill="both", expand=True)
    
    def setup_productos_tab(self):
        """Configura la pestaña de productos más vendidos"""
        tab = self.tabview.tab("📦 Productos")
        
        # Container con scroll
        scroll_frame = ctk.CTkScrollableFrame(tab, fg_color="transparent")
        scroll_frame.pack(fill="both", expand=True, padx=10, pady=10)
        
        # Lista de productos
        self.productos_container = ctk.CTkFrame(scroll_frame, fg_color="transparent")
        self.productos_container.pack(fill="both", expand=True)
    
    def setup_clientes_tab(self):
        """Configura la pestaña de clientes top"""
        tab = self.tabview.tab("👥 Clientes")
        
        # Container con scroll
        scroll_frame = ctk.CTkScrollableFrame(tab, fg_color="transparent")
        scroll_frame.pack(fill="both", expand=True, padx=10, pady=10)
        
        # Lista de clientes
        self.clientes_container = ctk.CTkFrame(scroll_frame, fg_color="transparent")
        self.clientes_container.pack(fill="both", expand=True)
    
    def actualizar_datos(self):
        """Actualiza todos los datos del reporte"""
        self.client_manager.cargar_ventas()
        if self.ventas_actuales:
            self.mostrar_reporte(self.ventas_actuales)
        messagebox.showinfo("Actualizado", "✅ Datos del reporte actualizados")
    
    def cargar_reporte_diario(self):
        """Carga el reporte del día actual"""
        self.ventas_actuales = self.report_manager.obtener_ventas_hoy()
        self.periodo_label.configure(text="Período: Hoy")
        self.mostrar_reporte(self.ventas_actuales)
    
    def cargar_reporte_semanal(self):
        """Carga el reporte de la semana actual"""
        self.ventas_actuales = self.report_manager.obtener_ventas_semana()
        self.periodo_label.configure(text="Período: Esta semana")
        self.mostrar_reporte(self.ventas_actuales)
    
    def cargar_reporte_mensual(self):
        """Carga el reporte del mes actual"""
        self.ventas_actuales = self.report_manager.obtener_ventas_mes()
        self.periodo_label.configure(text="Período: Este mes")
        self.mostrar_reporte(self.ventas_actuales)
    
    def mostrar_selector_fechas(self):
        """Muestra un diálogo para seleccionar fechas personalizadas"""
        dialog = ctk.CTkToplevel(self)
        dialog.title("Seleccionar Rango de Fechas")
        dialog.geometry("400x300")
        dialog.resizable(False, False)
        dialog.transient(self)
        dialog.grab_set()
        
        # Centrar diálogo
        dialog.update_idletasks()
        screen_width = dialog.winfo_screenwidth()
        screen_height = dialog.winfo_screenheight()
        x = (screen_width - dialog.winfo_width()) // 2
        y = (screen_height - dialog.winfo_height()) // 2
        dialog.geometry(f"+{x}+{y}")
        
        main_frame = ctk.CTkFrame(dialog, fg_color="transparent")
        main_frame.pack(fill="both", expand=True, padx=25, pady=25)
        
        ctk.CTkLabel(
            main_frame,
            text="📅 SELECCIONAR FECHAS",
            font=("Arial", 18, "bold"),
            text_color="#4CC9F0"
        ).pack(pady=(0, 20))
        
        # Fecha inicio
        ctk.CTkLabel(main_frame, text="Fecha de inicio:", font=("Arial", 12, "bold")).pack(anchor="w", pady=(0, 5))
        fecha_inicio_frame = ctk.CTkFrame(main_frame, fg_color="transparent")
        fecha_inicio_frame.pack(fill="x", pady=(0, 15))
        
        # Placeholder para selector de fecha (en una versión real usaríamos DateEntry)
        self.fecha_inicio_entry = ctk.CTkEntry(
            fecha_inicio_frame,
            placeholder_text="YYYY-MM-DD (ej: 2024-01-15)",
            height=35
        )
        self.fecha_inicio_entry.pack(fill="x")
        
        # Fecha fin
        ctk.CTkLabel(main_frame, text="Fecha de fin:", font=("Arial", 12, "bold")).pack(anchor="w", pady=(0, 5))
        fecha_fin_frame = ctk.CTkFrame(main_frame, fg_color="transparent")
        fecha_fin_frame.pack(fill="x", pady=(0, 25))
        
        self.fecha_fin_entry = ctk.CTkEntry(
            fecha_fin_frame,
            placeholder_text="YYYY-MM-DD (ej: 2024-01-20)",
            height=35
        )
        self.fecha_fin_entry.pack(fill="x")
        
        def aplicar_filtro():
            fecha_inicio_str = self.fecha_inicio_entry.get().strip()
            fecha_fin_str = self.fecha_fin_entry.get().strip()
            
            try:
                fecha_inicio = datetime.strptime(fecha_inicio_str, "%Y-%m-%d")
                fecha_fin = datetime.strptime(fecha_fin_str, "%Y-%m-%d")
                fecha_fin = fecha_fin.replace(hour=23, minute=59, second=59)
                
                if fecha_inicio > fecha_fin:
                    messagebox.showerror("Error", "La fecha de inicio no puede ser mayor a la fecha de fin")
                    return
                
                self.ventas_actuales = self.report_manager.obtener_ventas_por_fecha(fecha_inicio, fecha_fin)
                self.periodo_label.configure(text=f"Período: {fecha_inicio_str} a {fecha_fin_str}")
                self.mostrar_reporte(self.ventas_actuales)
                dialog.destroy()
                
            except ValueError:
                messagebox.showerror("Error", "Formato de fecha inválido. Use YYYY-MM-DD")
        
        ctk.CTkButton(
            main_frame,
            text="✅ APLICAR FILTRO",
            command=aplicar_filtro,
            height=40,
            font=("Arial", 14, "bold"),
            fg_color="#4CC9F0",
            hover_color="#3AA8C9"
        ).pack(fill="x", pady=10)
    
    def mostrar_reporte(self, ventas):
        """Muestra el reporte completo"""
        estadisticas = self.report_manager.generar_estadisticas(ventas)
        productos_top = self.report_manager.obtener_productos_mas_vendidos(ventas)
        clientes_top = self.report_manager.obtener_clientes_top(ventas)
        
        self.mostrar_estadisticas(estadisticas)
        self.mostrar_ventas_detalladas(ventas)
        self.mostrar_productos_top(productos_top)
        self.mostrar_clientes_top(clientes_top)
        self.mostrar_resumen_ejecutivo(estadisticas, productos_top, clientes_top)
    
    def mostrar_estadisticas(self, estadisticas):
        """Muestra las estadísticas principales"""
        # Limpiar frame de estadísticas
        for widget in self.stats_frame.winfo_children():
            widget.destroy()
        
        # Crear grid de estadísticas
        metrics = [
            {
                "title": "Total Ventas",
                "value": f"{estadisticas['total_ventas']}",
                "icon": "🛒",
                "color": "#4CC9F0"
            },
            {
                "title": "Ingreso Total USD",
                "value": f"${estadisticas['total_usd']:.2f}",
                "icon": "💰",
                "color": "#51C26F"
            },
            {
                "title": "Ingreso Total Bs",
                "value": f"Bs {estadisticas['total_bs']:,.2f}",
                "icon": "💲",
                "color": "#FFD700"
            },
            {
                "title": "Promedio por Venta",
                "value": f"${estadisticas['promedio_venta_usd']:.2f}",
                "icon": "📊",
                "color": "#9B59B6"
            },
            {
                "title": "Productos Vendidos",
                "value": f"{estadisticas['productos_vendidos']}",
                "icon": "📦",
                "color": "#E74C3C"
            },
            {
                "title": "Clientes Únicos",
                "value": f"{estadisticas['clientes_unicos']}",
                "icon": "👥",
                "color": "#3498DB"
            }
        ]
        
        # Mostrar métricas en grid 2x3
        for i, metric in enumerate(metrics):
            row = i // 3
            col = i % 3
            
            metric_frame = ctk.CTkFrame(
                self.stats_frame,
                fg_color="#2a2a2a",
                corner_radius=10
            )
            metric_frame.grid(row=row, column=col, padx=5, pady=5, sticky="nsew")
            self.stats_frame.grid_columnconfigure(col, weight=1)
            self.stats_frame.grid_rowconfigure(row, weight=1)
            
            metric_content = ctk.CTkFrame(metric_frame, fg_color="transparent")
            metric_content.pack(fill="both", expand=True, padx=15, pady=15)
            
            # Icono y título
            icon_title_frame = ctk.CTkFrame(metric_content, fg_color="transparent")
            icon_title_frame.pack(fill="x")
            
            ctk.CTkLabel(
                icon_title_frame,
                text=metric["icon"],
                font=("Arial", 20)
            ).pack(side="left")
            
            ctk.CTkLabel(
                icon_title_frame,
                text=metric["title"],
                font=("Arial", 11),
                text_color="gray"
            ).pack(side="right")
            
            # Valor
            ctk.CTkLabel(
                metric_content,
                text=metric["value"],
                font=("Arial", 18, "bold"),
                text_color=metric["color"]
            ).pack(expand=True)
    
    def mostrar_ventas_detalladas(self, ventas):
        """Muestra la lista detallada de ventas"""
        # Limpiar container
        for widget in self.ventas_container.winfo_children():
            widget.destroy()
        
        if not ventas:
            ctk.CTkLabel(
                self.ventas_container,
                text="No hay ventas en este período",
                font=("Arial", 14),
                text_color="gray"
            ).pack(expand=True, pady=50)
            return
        
        for venta in ventas:
            self.crear_item_venta_reporte(venta, self.ventas_container)
    
    def crear_item_venta_reporte(self, venta, container):
        """Crea un item de venta para el reporte"""
        venta_frame = ctk.CTkFrame(
            container,
            fg_color="#2a2a2a",
            corner_radius=8
        )
        venta_frame.pack(fill="x", pady=5)
        
        info_frame = ctk.CTkFrame(venta_frame, fg_color="transparent")
        info_frame.pack(fill="x", padx=15, pady=10)
        info_frame.grid_columnconfigure(0, weight=1)
        
        # Información de la venta
        cliente_nombre = "Venta anónima"
        if venta['cliente_id']:
            cliente = self.client_manager.obtener_cliente(venta['cliente_id'])
            if cliente:
                cliente_nombre = cliente['nombre']
        
        # Fecha y cliente
        ctk.CTkLabel(
            info_frame,
            text=f"📅 {venta['fecha']} | 👤 {cliente_nombre}",
            font=("Arial", 12, "bold")
        ).grid(row=0, column=0, sticky="w")
        
        # Total
        ctk.CTkLabel(
            info_frame,
            text=f"${venta['total_usd']:.2f} | Bs {venta['total_bs']:,.2f}",
            font=("Arial", 12, "bold"),
            text_color="#4CC9F0"
        ).grid(row=0, column=1, sticky="e")
        
        # Productos
        productos_text = ", ".join([f"{p['nombre']} x{p['cantidad']}" for p in venta['productos']])
        ctk.CTkLabel(
            info_frame,
            text=f"Productos: {productos_text}",
            font=("Arial", 11),
            text_color="gray"
        ).grid(row=1, column=0, columnspan=2, sticky="w", pady=(5, 0))
    
    def mostrar_productos_top(self, productos_top):
        """Muestra los productos más vendidos"""
        # Limpiar container
        for widget in self.productos_container.winfo_children():
            widget.destroy()
        
        if not productos_top:
            ctk.CTkLabel(
                self.productos_container,
                text="No hay datos de productos",
                font=("Arial", 14),
                text_color="gray"
            ).pack(expand=True, pady=50)
            return
        
        # Header
        ctk.CTkLabel(
            self.productos_container,
            text="🏆 PRODUCTOS MÁS VENDIDOS",
            font=("Arial", 16, "bold"),
            text_color="#4CC9F0"
        ).pack(anchor="w", pady=(0, 10))
        
        for i, (producto_id, datos) in enumerate(productos_top, 1):
            producto_frame = ctk.CTkFrame(
                self.productos_container,
                fg_color="#2a2a2a",
                corner_radius=8
            )
            producto_frame.pack(fill="x", pady=3)
            
            info_frame = ctk.CTkFrame(producto_frame, fg_color="transparent")
            info_frame.pack(fill="x", padx=15, pady=8)
            info_frame.grid_columnconfigure(0, weight=1)
            
            # Posición y nombre
            ctk.CTkLabel(
                info_frame,
                text=f"{i}. {datos['nombre']}",
                font=("Arial", 12, "bold")
            ).grid(row=0, column=0, sticky="w")
            
            # Estadísticas
            ctk.CTkLabel(
                info_frame,
                text=f"📦 {datos['cantidad_vendida']} unidades | 💰 ${datos['total_usd']:.2f}",
                font=("Arial", 11),
                text_color="gray"
            ).grid(row=1, column=0, sticky="w", pady=(2, 0))
    
    def mostrar_clientes_top(self, clientes_top):
        """Muestra los clientes top"""
        # Limpiar container
        for widget in self.clientes_container.winfo_children():
            widget.destroy()
        
        if not clientes_top:
            ctk.CTkLabel(
                self.clientes_container,
                text="No hay datos de clientes",
                font=("Arial", 14),
                text_color="gray"
            ).pack(expand=True, pady=50)
            return
        
        # Header
        ctk.CTkLabel(
            self.clientes_container,
            text="🏆 CLIENTES TOP",
            font=("Arial", 16, "bold"),
            text_color="#4CC9F0"
        ).pack(anchor="w", pady=(0, 10))
        
        for i, (cliente_id, datos) in enumerate(clientes_top, 1):
            cliente_frame = ctk.CTkFrame(
                self.clientes_container,
                fg_color="#2a2a2a",
                corner_radius=8
            )
            cliente_frame.pack(fill="x", pady=3)
            
            info_frame = ctk.CTkFrame(cliente_frame, fg_color="transparent")
            info_frame.pack(fill="x", padx=15, pady=8)
            info_frame.grid_columnconfigure(0, weight=1)
            
            # Posición y nombre
            ctk.CTkLabel(
                info_frame,
                text=f"{i}. {datos['nombre']}",
                font=("Arial", 12, "bold")
            ).grid(row=0, column=0, sticky="w")
            
            # Cédula
            ctk.CTkLabel(
                info_frame,
                text=f"🆔 {datos['cedula']}",
                font=("Arial", 10),
                text_color="gray"
            ).grid(row=0, column=1, sticky="e")
            
            # Estadísticas
            ctk.CTkLabel(
                info_frame,
                text=f"🛍️ {datos['cantidad_compras']} compras | 💰 ${datos['total_compras']:.2f}",
                font=("Arial", 11),
                text_color="#51C26F"
            ).grid(row=1, column=0, columnspan=2, sticky="w", pady=(2, 0))
    
    def mostrar_resumen_ejecutivo(self, estadisticas, productos_top, clientes_top):
        """Muestra el resumen ejecutivo"""
        self.summary_text.configure(state="normal")
        self.summary_text.delete("1.0", "end")
        
        resumen = f"""RESUMEN EJECUTIVO

📊 ESTADÍSTICAS PRINCIPALES:
• Total de ventas: {estadisticas['total_ventas']}
• Ingreso total: ${estadisticas['total_usd']:.2f} (Bs {estadisticas['total_bs']:,.2f})
• Promedio por venta: ${estadisticas['promedio_venta_usd']:.2f}
• Productos vendidos: {estadisticas['productos_vendidos']}
• Clientes únicos: {estadisticas['clientes_unicos']}

🏆 PRODUCTOS DESTACADOS:
"""
        
        if productos_top:
            for i, (producto_id, datos) in enumerate(productos_top[:3], 1):
                resumen += f"{i}. {datos['nombre']} - {datos['cantidad_vendida']} unidades (${datos['total_usd']:.2f})\n"
        else:
            resumen += "No hay datos de productos\n"
        
        resumen += "\n👥 CLIENTES DESTACADOS:\n"
        
        if clientes_top:
            for i, (cliente_id, datos) in enumerate(clientes_top[:3], 1):
                resumen += f"{i}. {datos['nombre']} - {datos['cantidad_compras']} compras (${datos['total_compras']:.2f})\n"
        else:
            resumen += "No hay datos de clientes\n"
        
        resumen += f"\n📈 VENTA MÁS ALTA: ${estadisticas['venta_mas_alta']:.2f}"
        
        self.summary_text.insert("1.0", resumen)
        self.summary_text.configure(state="disabled")
    
    def imprimir_reporte(self):
        """Simula la impresión del reporte"""
        if not self.ventas_actuales:
            messagebox.showwarning("Sin datos", "No hay datos para imprimir")
            return
        
        # En una aplicación real, aquí generaríamos un PDF o mostraríamos diálogo de impresión
        messagebox.showinfo(
            "Imprimir Reporte", 
            "🖨️ Funcionalidad de impresión\n\n"
            "En una versión completa, aquí se generaría un PDF del reporte "
            "o se abriría el diálogo de impresión del sistema.\n\n"
            "Por ahora, puedes tomar capturas de pantalla de los reportes."
        )