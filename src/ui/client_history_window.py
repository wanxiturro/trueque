# Ventana principal del Historial de clientes

import customtkinter as ctk
from tkinter import messagebox
from datetime import datetime

class ClientHistoryWindow(ctk.CTkFrame):
    def __init__(self, parent, client_manager):
        super().__init__(parent, fg_color="transparent")
        self.parent = parent
        self.client_manager = client_manager
        
        self.pack(fill="both", expand=True, padx=30, pady=30)
        self.create_widgets()
        self.actualizar_lista_clientes()
    
    def create_widgets(self):
        header_frame = ctk.CTkFrame(self, fg_color="transparent")
        header_frame.pack(fill="x", pady=(0, 20))
        
        ctk.CTkLabel(
            header_frame,
            text="👥 HISTORIAL DE CLIENTES",
            font=("Arial", 24, "bold"),
            text_color="#4CC9F0"
        ).pack(side="left")
        
        refresh_btn = ctk.CTkButton(
            header_frame,
            text="🔄 Actualizar",
            command=self.actualizar_lista_clientes,
            width=120,
            height=35,
            font=("Arial", 12, "bold"),
            fg_color="#4CC9F0",
            hover_color="#3AA8C9"
        )
        refresh_btn.pack(side="right", padx=(10, 0))
        
        self.client_count_label = ctk.CTkLabel(
            header_frame,
            text="Cargando...",
            font=("Arial", 12),
            text_color="gray"
        )
        self.client_count_label.pack(side="right")
        
        search_frame = ctk.CTkFrame(self, fg_color="transparent")
        search_frame.pack(fill="x", pady=(0, 15))
        
        ctk.CTkLabel(
            search_frame,
            text="Buscar cliente:",
            font=("Arial", 14, "bold")
        ).pack(anchor="w", pady=(0, 8))
        
        search_input_frame = ctk.CTkFrame(search_frame, fg_color="transparent")
        search_input_frame.pack(fill="x")
        search_input_frame.grid_columnconfigure(0, weight=1)
        
        self.search_entry = ctk.CTkEntry(
            search_input_frame,
            placeholder_text="🔍 Escribe nombre, cédula o teléfono...",
            height=45,
            font=("Arial", 13)
        )
        self.search_entry.pack(fill="x", side="left", expand=True)
        self.search_entry.bind("<KeyRelease>", self.buscar_clientes)
        
        ctk.CTkButton(
            search_input_frame,
            text="❌ Limpiar",
            command=self.limpiar_busqueda,
            width=80,
            height=35,
            font=("Arial", 11)
        ).pack(side="right", padx=(10, 0))
        
        main_container = ctk.CTkFrame(self, fg_color="transparent")
        main_container.pack(fill="both", expand=True)
        main_container.grid_columnconfigure(0, weight=1)
        main_container.grid_rowconfigure(0, weight=1)

        self.clients_container = ctk.CTkScrollableFrame(
            main_container,
            fg_color="transparent"
        )
        self.clients_container.pack(fill="both", expand=True)
    
    def actualizar_lista_clientes(self):
        
        self.client_manager.cargar_clientes()
        self.client_manager.cargar_ventas()
        
        for widget in self.clients_container.winfo_children():
            widget.destroy()
        
        clientes = self.client_manager.obtener_todos_clientes()
        
        total_clientes = len(clientes)
        clientes_con_compras = len([c for c in clientes if c.get('cantidad_compras', 0) > 0])
        self.client_count_label.configure(
            text=f"{total_clientes} clientes ({clientes_con_compras} con compras)"
        )
        
        if not clientes:
            ctk.CTkLabel(
                self.clients_container,
                text="No hay clientes registrados",
                font=("Arial", 14),
                text_color="gray"
            ).pack(expand=True, pady=50)
            return
        
        for cliente in clientes:
            self.crear_item_cliente(cliente)
    
    def limpiar_busqueda(self):
        self.search_entry.delete(0, 'end')
        self.actualizar_lista_clientes()
    
    def crear_item_cliente(self, cliente):
        cliente_frame = ctk.CTkFrame(
            self.clients_container,
            fg_color="#1a1a1a",
            corner_radius=10
        )
        cliente_frame.pack(fill="x", pady=8)
        
        main_frame = ctk.CTkFrame(cliente_frame, fg_color="transparent")
        main_frame.pack(fill="x", padx=20, pady=15)
        main_frame.grid_columnconfigure(0, weight=1)
        
        info_frame = ctk.CTkFrame(main_frame, fg_color="transparent")
        info_frame.grid(row=0, column=0, sticky="w")
        
        ctk.CTkLabel(
            info_frame,
            text=cliente['nombre'],
            font=("Arial", 16, "bold")
        ).pack(anchor="w")
        
        ctk.CTkLabel(
            info_frame,
            text=f"🆔 {cliente['cedula']} | 📞 {cliente['telefono']}",
            font=("Arial", 12),
            text_color="gray"
        ).pack(anchor="w", pady=(2, 0))
        
        stats_frame = ctk.CTkFrame(main_frame, fg_color="transparent")
        stats_frame.grid(row=1, column=0, sticky="w", pady=(10, 0))
        
        total_compras = cliente.get('cantidad_compras', 0)
        total_gastado = cliente.get('total_compras', 0.0)
        ultima_compra = cliente.get('ultima_compra', 'Nunca')
        
        compras_text = f"🛍️ Compras realizadas: {total_compras}"
        total_text = f"💰 Total gastado: ${total_gastado:.2f}"
        
        if total_compras > 0:
            promedio = total_gastado / total_compras
            promedio_text = f"📊 Promedio por compra: ${promedio:.2f}"
            ultima_text = f"🕒 Última compra: {ultima_compra}"
        else:
            promedio_text = "📊 Promedio por compra: $0.00"
            ultima_text = "🕒 Última compra: Nunca"
        
        ctk.CTkLabel(
            stats_frame,
            text=compras_text,
            font=("Arial", 11, "bold"),
            text_color="#4CC9F0"
        ).pack(anchor="w")
        
        ctk.CTkLabel(
            stats_frame,
            text=total_text,
            font=("Arial", 11),
            text_color="#51C26F"
        ).pack(anchor="w", pady=(2, 0))
        
        ctk.CTkLabel(
            stats_frame,
            text=promedio_text,
            font=("Arial", 11),
            text_color="gray"
        ).pack(anchor="w", pady=(2, 0))
        
        ctk.CTkLabel(
            stats_frame,
            text=ultima_text,
            font=("Arial", 10),
            text_color="gray"
        ).pack(anchor="w", pady=(2, 0))
        
        btn_frame = ctk.CTkFrame(main_frame, fg_color="transparent")
        btn_frame.grid(row=0, column=1, rowspan=2, sticky="e", padx=(20, 0))
        
        if total_compras > 0:
            ctk.CTkButton(
                btn_frame,
                text="📋 VER HISTORIAL",
                command=lambda c=cliente: self.mostrar_historial_detallado(c),
                width=120,
                height=35,
                font=("Arial", 11, "bold")
            ).pack(pady=2)
        
        ctk.CTkButton(
            btn_frame,
            text="🔄 ACTUALIZAR",
            command=lambda c=cliente: self.actualizar_cliente_especifico(c),
            width=120,
            height=30,
            font=("Arial", 10, "bold"),
            fg_color="#4CC9F0",
            hover_color="#3AA8C9"
        ).pack(pady=2)
    
    def actualizar_cliente_especifico(self, cliente):
        
        self.client_manager.cargar_clientes()
        self.client_manager.cargar_ventas()
        
        cliente_actualizado = None
        for c in self.client_manager.obtener_todos_clientes():
            if c['id'] == cliente['id']:
                cliente_actualizado = c
                break
        
        if cliente_actualizado:
            total_compras = cliente_actualizado.get('cantidad_compras', 0)
            messagebox.showinfo(
                "Actualizado", 
                f"✅ Cliente actualizado\n\n"
                f"Nombre: {cliente_actualizado['nombre']}\n"
                f"Compras: {total_compras}\n"
                f"Total: ${cliente_actualizado.get('total_compras', 0):.2f}"
            )
            
            self.actualizar_lista_clientes()
        else:
            messagebox.showerror("Error", "No se pudo actualizar el cliente")
    
    def mostrar_historial_detallado(self, cliente):

        self.client_manager.cargar_ventas()
        
        estadisticas = self.client_manager.obtener_estadisticas_cliente(cliente['id'])
        
        if not estadisticas:
            messagebox.showinfo("Historial", "Este cliente no tiene compras registradas")
            return
        
        dialog = ctk.CTkToplevel(self)
        dialog.title(f"Historial de Compras - {cliente['nombre']}")
        dialog.geometry("700x600")
        dialog.minsize(600, 500)
        dialog.resizable(True, True)
        dialog.transient(self)
        dialog.grab_set()
        
        dialog.update_idletasks()
        screen_width = dialog.winfo_screenwidth()
        screen_height = dialog.winfo_screenheight()
        x = (screen_width - dialog.winfo_width()) // 2
        y = (screen_height - dialog.winfo_height()) // 2
        dialog.geometry(f"+{x}+{y}")
        
        main_frame = ctk.CTkFrame(dialog, fg_color="transparent")
        main_frame.pack(fill="both", expand=True, padx=25, pady=25)
        
        header_frame = ctk.CTkFrame(main_frame, fg_color="transparent")
        header_frame.pack(fill="x", pady=(0, 20))
        
        ctk.CTkLabel(
            header_frame,
            text=f"📋 HISTORIAL DE COMPRAS",
            font=("Arial", 20, "bold"),
            text_color="#4CC9F0"
        ).pack(side="left")
        
        ctk.CTkButton(
            header_frame,
            text="🔄 Actualizar",
            command=lambda: self.actualizar_historial_dialog(dialog, cliente),
            width=100,
            height=30,
            font=("Arial", 11)
        ).pack(side="right")
        
        ctk.CTkLabel(
            main_frame,
            text=f"Cliente: {cliente['nombre']} | 🆔 {cliente['cedula']}",
            font=("Arial", 14),
            text_color="gray"
        ).pack(anchor="w", pady=(0, 20))
        
        self.mostrar_estadisticas_historial(estadisticas, main_frame)
    
    def actualizar_historial_dialog(self, dialog, cliente):
        self.client_manager.cargar_ventas()
        
        dialog.destroy()
        self.mostrar_historial_detallado(cliente)
    
    def mostrar_estadisticas_historial(self, estadisticas, parent):
        stats_frame = ctk.CTkFrame(parent, fg_color="#1a1a1a", corner_radius=10)
        stats_frame.pack(fill="x", pady=(0, 20))
        
        stats_content = ctk.CTkFrame(stats_frame, fg_color="transparent")
        stats_content.pack(fill="x", padx=20, pady=15)
        
        stats_grid = ctk.CTkFrame(stats_content, fg_color="transparent")
        stats_grid.pack(fill="x")
        stats_grid.grid_columnconfigure(0, weight=1)
        stats_grid.grid_columnconfigure(1, weight=1)
        
        ctk.CTkLabel(
            stats_grid,
            text=f"Total de Compras: {estadisticas['total_ventas']}",
            font=("Arial", 13, "bold"),
            text_color="#4CC9F0"
        ).grid(row=0, column=0, sticky="w")
        
        ctk.CTkLabel(
            stats_grid,
            text=f"Monto Total: ${estadisticas['monto_total_usd']:.2f}",
            font=("Arial", 13, "bold"),
            text_color="#51C26F"
        ).grid(row=0, column=1, sticky="w")
        
        ctk.CTkLabel(
            stats_grid,
            text=f"Promedio por Compra: ${estadisticas['promedio_compra']:.2f}",
            font=("Arial", 12),
            text_color="gray"
        ).grid(row=1, column=0, sticky="w", pady=(5, 0))
        
        ctk.CTkLabel(
            stats_grid,
            text=f"Última Compra: {estadisticas['ultima_compra'] or 'Nunca'}",
            font=("Arial", 12),
            text_color="gray"
        ).grid(row=1, column=1, sticky="w", pady=(5, 0))
        
        ctk.CTkLabel(
            parent,
            text="🛒 Últimas Compras:",
            font=("Arial", 16, "bold")
        ).pack(anchor="w", pady=(0, 10))
        
        ventas_container = ctk.CTkScrollableFrame(
            parent,
            fg_color="transparent",
            height=300
        )
        ventas_container.pack(fill="both", expand=True)
        
        if not estadisticas['ventas_recientes']:
            ctk.CTkLabel(
                ventas_container,
                text="No hay compras registradas",
                font=("Arial", 14),
                text_color="gray"
            ).pack(expand=True, pady=50)
        else:
            for venta in estadisticas['ventas_recientes']:
                self.crear_item_venta(venta, ventas_container)
    
    def crear_item_venta(self, venta, container):
        venta_frame = ctk.CTkFrame(
            container,
            fg_color="#2a2a2a",
            corner_radius=8
        )
        venta_frame.pack(fill="x", pady=5)
        
        info_frame = ctk.CTkFrame(venta_frame, fg_color="transparent")
        info_frame.pack(fill="x", padx=15, pady=10)
        info_frame.grid_columnconfigure(0, weight=1)
        
        metodo_pago = venta.get('metodo_pago', 'efectivo')
        fecha_metodo_frame = ctk.CTkFrame(info_frame, fg_color="transparent")
        fecha_metodo_frame.grid(row=0, column=0, sticky="w")
        
        ctk.CTkLabel(
            fecha_metodo_frame,
            text=f"📅 {venta['fecha']}",
            font=("Arial", 12, "bold")
        ).pack(side="left")
        
        ctk.CTkLabel(
            fecha_metodo_frame,
            text=f" • {metodo_pago.upper()}",
            font=("Arial", 11, "bold"),
            text_color=self.obtener_color_metodo_pago(metodo_pago)
        ).pack(side="left", padx=(5, 0))

        ctk.CTkLabel(
            info_frame,
            text=f"${venta['total_usd']:.2f} | Bs {venta['total_bs']:,.2f}",
            font=("Arial", 11, "bold"),
            text_color="#4CC9F0"
        ).grid(row=0, column=1, sticky="e")

        productos_text = ", ".join([f"{p['nombre']} x{p['cantidad']}" for p in venta['productos']])
        ctk.CTkLabel(
            info_frame,
            text=f"📦 {productos_text}",
            font=("Arial", 10),
            text_color="gray",
            wraplength=400
        ).grid(row=1, column=0, columnspan=2, sticky="w", pady=(5, 0))
    
    def obtener_color_metodo_pago(self, metodo_pago):

        colores = {
            'efectivo': '#51C26F',      
            'tarjeta': '#4CC9F0',       
            'transferencia': '#FFA726', 
            'pago_movil': '#9C27B0',    
            'binance': '#F0B90B',       
            'zelle': '#6D4C41',         
            'mixto': '#607D8B'         
        }
        return colores.get(metodo_pago.lower().split(' ')[0], '#4CC9F0') 
    
    def buscar_clientes(self, event=None):

        for widget in self.clients_container.winfo_children():
            widget.destroy()
        
        texto = self.search_entry.get().strip()
        if texto:
            clientes = self.client_manager.buscar_clientes(texto)
        else:
            clientes = self.client_manager.obtener_todos_clientes()
        
        if not clientes:
            ctk.CTkLabel(
                self.clients_container,
                text="No se encontraron clientes",
                font=("Arial", 14),
                text_color="gray"
            ).pack(expand=True, pady=50)
            return
        
        for cliente in clientes:
            self.crear_item_cliente(cliente)