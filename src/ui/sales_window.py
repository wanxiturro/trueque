# Página de ventas, acá podrás seleccionar un cliente y hacerle la venta directamente para que quede registrad
# luego en la db del negocio. Puedes hacer ventas anónimas si no quieres tener datos de las ventas y 
# seleccionar el método de pago de la preferencia del cliente.


import customtkinter as ctk
from tkinter import messagebox
import json
import os
import requests
from datetime import datetime
from src.models.clients import ClientManager

class SalesWindow(ctk.CTkFrame):
    def __init__(self, parent):
        super().__init__(parent, fg_color="transparent")
        self.parent = parent
        self.carrito = []
        self.tasa_cambio = 0.0
        self.data_file = "data/inventario.json"
        self.productos = []
        self.cliente_seleccionado = None
        self.client_manager = ClientManager()
        
        self.cargar_productos()
        self.obtener_tasa_dolar()
        
        self.mostrar_seleccion_cliente()
    
    def obtener_tasa_dolar(self):

        try:
            response = requests.get("https://ve.dolarapi.com/v1/dolares/oficial", timeout=10)
            if response.status_code == 200:
                data = response.json()
                self.tasa_cambio = data.get('promedio', 0.0)
            else:
                self.tasa_cambio = 36.0

        except Exception as e:
            self.tasa_cambio = 36.0
    
    def cargar_productos(self):
        try:
            if os.path.exists(self.data_file):
                with open(self.data_file, 'r', encoding='utf-8') as f:
                    self.productos = json.load(f)
        except Exception as e:
            print(f"Error cargando productos: {e}")
            self.productos = []
    
    def buscar_producto_por_codigo(self, codigo):
        for producto in self.productos:
            if producto.get('codigo_barras') == codigo:
                return producto
        return None
    
    def procesar_escaneo_codigo(self, event=None):
        codigo = self.codigo_barras_entry.get().strip()
        
        if codigo and len(codigo) >= 13: 
            producto = self.buscar_producto_por_codigo(codigo)
            
            if producto:
                if producto['stock'] > 0:
                    self.agregar_al_carrito_automatico(producto)

                    self.mostrar_feedback_escaneo(f"✅ {producto['nombre']}")
                    
                else:
                    self.mostrar_feedback_escaneo(f"❌ Sin stock: {producto['nombre']}")
            else:
                self.mostrar_feedback_escaneo("❌ Producto no encontrado")
            
            self.codigo_barras_entry.delete(0, 'end')
    
    def mostrar_feedback_escaneo(self, mensaje):
        self.feedback_label.configure(text=mensaje)
        self.after(2000, lambda: self.feedback_label.configure(text=""))
    
    def agregar_al_carrito_automatico(self, producto):
        for item in self.carrito:
            if item['id'] == producto['id']:
                if item['cantidad'] < producto['stock']:
                    item['cantidad'] += 1
                else:
                    return 
                self.actualizar_carrito()
                return
        
        if producto['stock'] > 0:
            self.carrito.append({
                'id': producto['id'],
                'nombre': producto['nombre'],
                'precio': producto['precio'],
                'cantidad': 1
            })
            self.actualizar_carrito()
    
    def mostrar_seleccion_cliente(self):
        dialog = ctk.CTkToplevel(self)
        dialog.title("Seleccionar Cliente - TRUEQUE")
        dialog.geometry("600x650")
        dialog.minsize(550, 600)
        dialog.resizable(True, True)
        dialog.transient(self)
        dialog.grab_set()
        dialog.focus_set()

        dialog.update_idletasks()
        screen_width = dialog.winfo_screenwidth()
        screen_height = dialog.winfo_screenheight()
        x = (screen_width - dialog.winfo_width()) // 2
        y = (screen_height - dialog.winfo_height()) // 2
        dialog.geometry(f"+{x}+{y}")

        main_frame = ctk.CTkFrame(dialog, fg_color="transparent")
        main_frame.pack(fill="both", expand=True, padx=20, pady=20)
        
        ctk.CTkLabel(
            main_frame,
            text="Seleccionar Cliente",
            font=("Arial", 20, "bold"),
            text_color="#4CC9F0"
        ).pack(pady=(0, 5))
        
        ctk.CTkLabel(
            main_frame,
            text="Selecciona un cliente existente o agrega uno nuevo",
            font=("Arial", 12),
            text_color="gray"
        ).pack(pady=(0, 20))
        
        quick_buttons_frame = ctk.CTkFrame(main_frame, fg_color="transparent")
        quick_buttons_frame.pack(fill="x", pady=(0, 15))
        
        ctk.CTkButton(
            quick_buttons_frame,
            text="Cliente Anónimo",
            command=lambda: self.iniciar_venta_anonima(dialog),
            height=35,
            font=("Arial", 12),
            fg_color="#008CFF",
            hover_color="#008CFF"
        ).pack(side="left", fill="x", expand=True, padx=(0, 5))
        
        ctk.CTkButton(
            quick_buttons_frame,
            text="➕ Nuevo Cliente",
            command=lambda: self.agregar_cliente_desde_dialogo(dialog),
            height=35,
            font=("Arial", 12),
            fg_color="#51C26F",
            hover_color="#45A85C"
        ).pack(side="right", fill="x", expand=True, padx=(5, 0))
        
        ctk.CTkLabel(
            main_frame,
            text="─── Clientes Existentes ───",
            font=("Arial", 11),
            text_color="gray"
        ).pack(pady=15)
        
        search_frame = ctk.CTkFrame(main_frame, fg_color="transparent")
        search_frame.pack(fill="x", pady=(0, 10))
        
        self.client_search_entry = ctk.CTkEntry(
            search_frame,
            placeholder_text="Buscar por nombre, cédula o teléfono...",
            height=35,
            font=("Arial", 12)
        )
        self.client_search_entry.pack(fill="x")
        self.client_search_entry.bind("<KeyRelease>", lambda e: self.buscar_clientes_dialogo(clients_container))
        
        count_frame = ctk.CTkFrame(main_frame, fg_color="transparent")
        count_frame.pack(fill="x", pady=(0, 8))
        
        self.client_count_label = ctk.CTkLabel(
            count_frame,
            text=f"Clientes registrados: {len(self.client_manager.obtener_todos_clientes())}",
            font=("Arial", 11),
            text_color="gray"
        )
        self.client_count_label.pack(side="left")
        
        ctk.CTkButton(
            count_frame,
            text="Limpiar",
            width=80,
            height=25,
            font=("Arial", 10),
            command=lambda: self.limpiar_busqueda_cliente(clients_container)
        ).pack(side="right")

        clients_container = ctk.CTkScrollableFrame(
            main_frame,
            fg_color="transparent",
            height=300
        )
        clients_container.pack(fill="both", expand=True, pady=(0, 15))
        
        self.actualizar_lista_clientes_dialogo(clients_container)
        
        self.client_search_entry.focus()
    
    def iniciar_venta_anonima(self, dialog):
        self.cliente_seleccionado = None
        dialog.destroy()
        self.mostrar_ventana_principal()
    
    def agregar_cliente_desde_dialogo(self, parent_dialog):
        dialog = ctk.CTkToplevel(parent_dialog)
        dialog.title("Agregar Nuevo Cliente")
        dialog.geometry("450x400")  
        dialog.minsize(400, 350)
        dialog.resizable(False, False)
        dialog.transient(parent_dialog)
        dialog.grab_set()

        dialog.update_idletasks()
        screen_width = dialog.winfo_screenwidth()
        screen_height = dialog.winfo_screenheight()
        x = (screen_width - dialog.winfo_width()) // 2
        y = (screen_height - dialog.winfo_height()) // 2
        dialog.geometry(f"+{x}+{y}")
        
        form_frame = ctk.CTkFrame(dialog, fg_color="transparent")
        form_frame.pack(fill="both", expand=True, padx=20, pady=20)
        
        ctk.CTkLabel(
            form_frame,
            text="➕ Nuevo Cliente",
            font=("Arial", 18, "bold")
        ).pack(anchor="w", pady=(0, 15))
        
        ctk.CTkLabel(form_frame, text="Nombre completo:", font=("Arial", 12, "bold")).pack(anchor="w", pady=(0, 5))
        nombre_entry = ctk.CTkEntry(form_frame, placeholder_text="Nombre del cliente", height=35, font=("Arial", 11))
        nombre_entry.pack(fill="x", pady=(0, 12))
        
        ctk.CTkLabel(form_frame, text="Cédula:", font=("Arial", 12, "bold")).pack(anchor="w", pady=(0, 5))
        cedula_entry = ctk.CTkEntry(form_frame, placeholder_text="Número de cédula", height=35, font=("Arial", 11))
        cedula_entry.pack(fill="x", pady=(0, 12))

        ctk.CTkLabel(form_frame, text="Teléfono:", font=("Arial", 12, "bold")).pack(anchor="w", pady=(0, 5))
        telefono_entry = ctk.CTkEntry(form_frame, placeholder_text="Número de teléfono", height=35, font=("Arial", 11))
        telefono_entry.pack(fill="x", pady=(0, 20))
        
        def guardar_y_seleccionar():
            nombre = nombre_entry.get().strip()
            cedula = cedula_entry.get().strip()
            telefono = telefono_entry.get().strip()
            
            if not nombre:
                messagebox.showerror("Error", "El nombre es obligatorio")
                return
            
            if not cedula:
                messagebox.showerror("Error", "La cédula es obligatoria")
                return
            
            if not telefono:
                messagebox.showerror("Error", "El teléfono es obligatorio")
                return
            
            cliente = self.client_manager.agregar_cliente(nombre, cedula, telefono)
            if cliente:
                messagebox.showinfo("Éxito", "Cliente agregado correctamente")
                self.cliente_seleccionado = cliente
                dialog.destroy()
                parent_dialog.destroy()
                self.mostrar_ventana_principal()
            else:
                messagebox.showerror("Error", "Ya existe un cliente con esta cédula")
        
        ctk.CTkButton(
            form_frame,
            text="Guardar y Seleccionar",
            command=guardar_y_seleccionar,
            height=40,
            font=("Arial", 12, "bold"),
            fg_color="#4CC9F0",
            hover_color="#3AA8C9"
        ).pack(fill="x", pady=10)
        
        nombre_entry.focus()
    
    def actualizar_lista_clientes_dialogo(self, container):
        for widget in container.winfo_children():
            widget.destroy()

        clientes = self.client_manager.obtener_todos_clientes()
        self.client_count_label.configure(text=f"Clientes registrados: {len(clientes)}")

        if not clientes:
            ctk.CTkLabel(
                container,
                text="No hay clientes registrados",
                font=("Arial", 12),
                text_color="gray"
            ).pack(expand=True, pady=20)
            return

        parent_dialog = container.master.master.master.master

        for cliente in clientes:
            cliente_frame = ctk.CTkFrame(
                container,
                fg_color="#2a2a2a",
                corner_radius=6
            )
            cliente_frame.pack(fill="x", pady=4)

            info_frame = ctk.CTkFrame(cliente_frame, fg_color="transparent")
            info_frame.pack(fill="x", padx=12, pady=10)

            ctk.CTkLabel(
                info_frame,
                text=cliente['nombre'],
                font=("Arial", 12, "bold"),
                wraplength=350
            ).pack(anchor="w")

            info_text = f"🆔 {cliente['cedula']} | 📞 {cliente['telefono']}"
            ctk.CTkLabel(
                info_frame,
                text=info_text,
                font=("Arial", 10),
                text_color="gray",
                wraplength=350
            ).pack(anchor="w", pady=(3, 0))

            ctk.CTkButton(
                info_frame,
                text="✅ Seleccionar",
                command=lambda c=cliente, dialog=parent_dialog: self.seleccionar_cliente_desde_dialogo(c, dialog),
                width=120,
                height=28,
                font=("Arial", 10),
                fg_color="#51C26F",
                hover_color="#45A85C"
            ).pack(anchor="e", pady=(8, 0))
    
    def buscar_clientes_dialogo(self, container):
        for widget in container.winfo_children():
            widget.destroy()

        texto = self.client_search_entry.get().strip()
        if texto:
            clientes = self.client_manager.buscar_clientes(texto)
        else:
            clientes = self.client_manager.obtener_todos_clientes()

        self.client_count_label.configure(text=f"Clientes encontrados: {len(clientes)}")

        if not clientes:
            ctk.CTkLabel(
                container,
                text="No se encontraron clientes que coincidan",
                font=("Arial", 12),
                text_color="gray"
            ).pack(expand=True, pady=20)
            return

        parent_dialog = container.master.master.master.master

        for cliente in clientes:
            cliente_frame = ctk.CTkFrame(
                container,
                fg_color="#2a2a2a",
                corner_radius=6
            )
            cliente_frame.pack(fill="x", pady=4)

            info_frame = ctk.CTkFrame(cliente_frame, fg_color="transparent")
            info_frame.pack(fill="x", padx=12, pady=10)

            ctk.CTkLabel(
                info_frame,
                text=cliente['nombre'],
                font=("Arial", 12, "bold"),
                wraplength=350
            ).pack(anchor="w")

            info_text = f"{cliente['cedula']} | {cliente['telefono']}"
            ctk.CTkLabel(
                info_frame,
                text=info_text,
                font=("Arial", 10),
                text_color="gray",
                wraplength=350
            ).pack(anchor="w", pady=(3, 0))

            ctk.CTkButton(
                info_frame,
                text="Seleccionar",
                command=lambda c=cliente, dialog=parent_dialog: self.seleccionar_cliente_desde_dialogo(c, dialog),
                width=120,
                height=28,
                font=("Arial", 10),
                fg_color="#51C26F",
                hover_color="#45A85C"
            ).pack(anchor="e", pady=(8, 0))
    
    def limpiar_busqueda_cliente(self, container):
        self.client_search_entry.delete(0, 'end')
        self.actualizar_lista_clientes_dialogo(container)
    
    def seleccionar_cliente_desde_dialogo(self, cliente, parent_dialog):
        self.cliente_seleccionado = cliente
        parent_dialog.destroy()
        self.mostrar_ventana_principal()
    
    def mostrar_ventana_principal(self):
        self.pack(fill="both", expand=True, padx=30, pady=30)
        self.create_widgets()
        self.actualizar_lista_productos()
        self.actualizar_carrito()
    
    def create_widgets(self):
        header_frame = ctk.CTkFrame(self, fg_color="transparent")
        header_frame.pack(fill="x", pady=(0, 20))

        title_frame = ctk.CTkFrame(header_frame, fg_color="transparent")
        title_frame.pack(side="left", fill="x", expand=True)
        
        ctk.CTkLabel(
            title_frame,
            text="VENTA ACTIVA",
            font=("Arial", 24, "bold")
        ).pack(anchor="w")
        
        if self.cliente_seleccionado:
            cliente_info = f"Cliente: {self.cliente_seleccionado['nombre']} | {self.cliente_seleccionado['cedula']}"
            cliente_color = "#4CC9F0"
        else:
            cliente_info = "VENTA ANÓNIMA"
            cliente_color = "#FFA726"
        
        ctk.CTkLabel(
            title_frame,
            text=cliente_info,
            font=("Arial", 14, "bold"),
            text_color=cliente_color
        ).pack(anchor="w", pady=(5, 0))

        info_frame = ctk.CTkFrame(header_frame, fg_color="transparent")
        info_frame.pack(side="right")
        
        ctk.CTkLabel(
            info_frame,
            text=f"Tasa: {self.tasa_cambio:.2f} Bs/$",
            font=("Arial", 12),
            text_color="#4CC9F0"
        ).pack(anchor="e")
        
        ctk.CTkButton(
            info_frame,
            text="Cambiar Cliente",
            command=self.cambiar_cliente,
            width=120,
            height=30,
            font=("Arial", 11)
        ).pack(anchor="e", pady=(5, 0))
        
        escaner_frame = ctk.CTkFrame(self, fg_color="#2a2a2a", corner_radius=8)
        escaner_frame.pack(fill="x", pady=(0, 15))
        
        escaner_content = ctk.CTkFrame(escaner_frame, fg_color="transparent")
        escaner_content.pack(fill="x", padx=15, pady=10)
        
        ctk.CTkLabel(
            escaner_content,
            text="ESCANER DE CÓDIGO DE BARRAS",
            font=("Arial", 12, "bold"),
            text_color="#4CC9F0"
        ).pack(anchor="w", pady=(0, 5))
        
        input_frame = ctk.CTkFrame(escaner_content, fg_color="transparent")
        input_frame.pack(fill="x")
        
        ctk.CTkLabel(
            input_frame,
            text="Escanear código:",
            font=("Arial", 11)
        ).pack(side="left")
        
        self.codigo_barras_entry = ctk.CTkEntry(
            input_frame,
            placeholder_text="Pasa el código de barras por el escáner...",
            height=35,
            font=("Arial", 11)
        )
        self.codigo_barras_entry.pack(side="left", fill="x", expand=True, padx=(10, 10))
        self.codigo_barras_entry.bind("<Return>", self.procesar_escaneo_codigo)
        self.codigo_barras_entry.bind("<KeyRelease>", self.procesar_escaneo_automatico)
        
        self.feedback_label = ctk.CTkLabel(
            input_frame,
            text="",
            font=("Arial", 10),
            text_color="#51C26F"
        )
        self.feedback_label.pack(side="right")

        main_container = ctk.CTkFrame(self, fg_color="transparent")
        main_container.pack(fill="both", expand=True)
        main_container.grid_columnconfigure(0, weight=3)
        main_container.grid_columnconfigure(1, weight=2)
        main_container.grid_rowconfigure(0, weight=1)

        products_frame = ctk.CTkFrame(main_container, fg_color="transparent")
        products_frame.grid(row=0, column=0, sticky="nsew", padx=(0, 15))

        cart_frame = ctk.CTkFrame(main_container, fg_color="#1a1a1a", corner_radius=10)
        cart_frame.grid(row=0, column=1, sticky="nsew")
        
        self.crear_lista_productos(products_frame)
        self.crear_carrito(cart_frame)

        self.codigo_barras_entry.focus()
    
    def procesar_escaneo_automatico(self, event=None):
        codigo = self.codigo_barras_entry.get().strip()
        
        if len(codigo) == 13 and codigo.isdigit():
            self.procesar_escaneo_codigo()
    
    def cambiar_cliente(self):
        respuesta = messagebox.askyesno(
            "Cambiar cliente",
            "¿Deseas seleccionar un cliente diferente?\n\nSe perderá el carrito actual."
        )
        if respuesta:
            self.carrito = []
            for widget in self.winfo_children():
                widget.destroy()
            self.mostrar_seleccion_cliente()
    
    def crear_lista_productos(self, parent):
        list_header = ctk.CTkFrame(parent, fg_color="transparent")
        list_header.pack(fill="x", pady=(0, 15))

        ctk.CTkLabel(
            list_header,
            text="PRODUCTOS DISPONIBLES",
            font=("Arial", 18, "bold"),
            text_color="#4CC9F0"
        ).pack(side="left")

        self.products_count_label = ctk.CTkLabel(
            list_header,
            text=f"({len([p for p in self.productos if p['stock'] > 0])} disponibles)",
            font=("Arial", 12),
            text_color="gray"
        )
        self.products_count_label.pack(side="right")

        search_frame = ctk.CTkFrame(parent, fg_color="transparent")
        search_frame.pack(fill="x", pady=(0, 15))

        ctk.CTkLabel(
            search_frame,
            text="Buscar Producto:",
            font=("Arial", 12, "bold")
        ).pack(anchor="w", pady=(0, 5))

        self.search_entry = ctk.CTkEntry(
            search_frame,
            placeholder_text="Escribe nombre, descripción o código...",
            height=40,
            font=("Arial", 12)
        )
        self.search_entry.pack(fill="x")
        self.search_entry.bind("<KeyRelease>", self.buscar_productos)

        self.products_container = ctk.CTkScrollableFrame(
            parent,
            fg_color="transparent"
        )
        self.products_container.pack(fill="both", expand=True)
    
    def crear_carrito(self, parent):
        cart_content = ctk.CTkFrame(parent, fg_color="transparent")
        cart_content.pack(fill="both", expand=True, padx=20, pady=20)

        ctk.CTkLabel(
            cart_content,
            text="Carrito de Venta",
            font=("Arial", 18, "bold")
        ).pack(anchor="w", pady=(0, 20))

        self.cart_client_frame = ctk.CTkFrame(cart_content, fg_color="#2a2a2a", corner_radius=8)
        self.cart_client_frame.pack(fill="x", pady=(0, 15))

        self.cart_client_label = ctk.CTkLabel(
            self.cart_client_frame,
            text="CLIENTE ANÓNIMO" if not self.cliente_seleccionado else f"Cliente: {self.cliente_seleccionado['nombre']}",
            font=("Arial", 11, "bold"),
            text_color="#FFA726" if not self.cliente_seleccionado else "#4CC9F0"
        )
        self.cart_client_label.pack(padx=10, pady=8)

        self.cart_container = ctk.CTkScrollableFrame(
            cart_content,
            fg_color="transparent",
            height=200
        )
        self.cart_container.pack(fill="x", pady=(0, 20))

        totales_frame = ctk.CTkFrame(cart_content, fg_color="transparent")
        totales_frame.pack(fill="x", pady=10)

        self.subtotal_usd_label = ctk.CTkLabel(
            totales_frame,
            text="Subtotal: $0.00",
            font=("Arial", 14, "bold")
        )
        self.subtotal_usd_label.pack(anchor="w", pady=2)

        self.total_bs_label = ctk.CTkLabel(
            totales_frame,
            text="Total: Bs 0.00",
            font=("Arial", 16, "bold"),
            text_color="#4CC9F0"
        )
        self.total_bs_label.pack(anchor="w", pady=2)

        botones_frame = ctk.CTkFrame(cart_content, fg_color="transparent")
        botones_frame.pack(fill="x", pady=10)

        ctk.CTkButton(
            botones_frame,
            text="Finalizar Venta y Pagar",
            command=self.mostrar_seleccion_metodo_pago, 
            fg_color="#51C26F",
            hover_color="#45A85C",
            height=40,
            font=("Arial", 12, "bold")
        ).pack(fill="x", pady=5)

        ctk.CTkButton(
            botones_frame,
            text="Limpiar Carrito",
            command=self.limpiar_carrito,
            fg_color="#FF6B6B",
            hover_color="#E55A5A",
            height=35
        ).pack(fill="x", pady=5)
    
    def mostrar_seleccion_metodo_pago(self):
        if not self.carrito:
            messagebox.showwarning("Carrito vacío", "No hay productos en el carrito")
            return
        
        subtotal_usd = sum(item['precio'] * item['cantidad'] for item in self.carrito)
        total_bs = subtotal_usd * self.tasa_cambio
        
        dialog = ctk.CTkToplevel(self)
        dialog.title("Seleccionar Método de Pago")
        dialog.geometry("550x600") 
        dialog.minsize(500, 550)
        dialog.resizable(True, True) 
        dialog.transient(self)
        dialog.grab_set()
        dialog.focus_set()
    
        dialog.update_idletasks()
        screen_width = dialog.winfo_screenwidth()
        screen_height = dialog.winfo_screenheight()
        x = (screen_width - dialog.winfo_width()) // 2
        y = (screen_height - dialog.winfo_height()) // 2
        dialog.geometry(f"+{x}+{y}")
        
        main_scrollable = ctk.CTkScrollableFrame(dialog, fg_color="transparent")
        main_scrollable.pack(fill="both", expand=True, padx=25, pady=25)
        
        main_frame = ctk.CTkFrame(main_scrollable, fg_color="transparent")
        main_frame.pack(fill="both", expand=True)
        
        ctk.CTkLabel(
            main_frame,
            text="MÉTODO DE PAGO",
            font=("Arial", 20, "bold"),
            text_color="#4CC9F0"
        ).pack(pady=(0, 15))
        
        resumen_frame = ctk.CTkFrame(main_frame, fg_color="#2a2a2a", corner_radius=8)
        resumen_frame.pack(fill="x", pady=(0, 20))
        
        resumen_content = ctk.CTkFrame(resumen_frame, fg_color="transparent")
        resumen_content.pack(fill="x", padx=15, pady=12)
        
        ctk.CTkLabel(
            resumen_content,
            text="Resumen de Venta",
            font=("Arial", 14, "bold")
        ).pack(anchor="w")
        
        ctk.CTkLabel(
            resumen_content,
            text=f"Productos: {len(self.carrito)}",
            font=("Arial", 12)
        ).pack(anchor="w", pady=(5, 0))
        
        ctk.CTkLabel(
            resumen_content,
            text=f"Total USD: ${subtotal_usd:.2f}",
            font=("Arial", 12, "bold")
        ).pack(anchor="w", pady=(2, 0))
        
        ctk.CTkLabel(
            resumen_content,
            text=f"Total Bs: Bs {total_bs:,.2f}",
            font=("Arial", 12, "bold"),
            text_color="#4CC9F0"
        ).pack(anchor="w", pady=(2, 0))
        
        ctk.CTkLabel(
            main_frame,
            text="Selecciona el método de pago:",
            font=("Arial", 14, "bold")
        ).pack(anchor="w", pady=(0, 15))
        
        efectivo_frame = ctk.CTkFrame(main_frame, fg_color="#1a1a1a", corner_radius=8)
        efectivo_frame.pack(fill="x", pady=(0, 10))
        
        efectivo_content = ctk.CTkFrame(efectivo_frame, fg_color="transparent")
        efectivo_content.pack(fill="x", padx=15, pady=12)
        
        ctk.CTkLabel(
            efectivo_content,
            text="EFECTIVO",
            font=("Arial", 13, "bold"),
            text_color="#51C26F"
        ).pack(anchor="w")
        
        ctk.CTkLabel(
            efectivo_content,
            text="Pago en efectivo",
            font=("Arial", 11),
            text_color="gray"
        ).pack(anchor="w", pady=(2, 10))
        
        ctk.CTkButton(
            efectivo_content,
            text="Seleccionar Efectivo",
            command=lambda: self.procesar_pago_efectivo(dialog, subtotal_usd),
            height=35,
            font=("Arial", 11, "bold"),
            fg_color="#51C26F",
            hover_color="#45A85C"
        ).pack(fill="x")
        
        tarjeta_frame = ctk.CTkFrame(main_frame, fg_color="#1a1a1a", corner_radius=8)
        tarjeta_frame.pack(fill="x", pady=(0, 10))
        
        tarjeta_content = ctk.CTkFrame(tarjeta_frame, fg_color="transparent")
        tarjeta_content.pack(fill="x", padx=15, pady=12)
        
        ctk.CTkLabel(
            tarjeta_content,
            text="💳 TARJETA",
            font=("Arial", 13, "bold"),
            text_color="#4CC9F0"
        ).pack(anchor="w")
        
        ctk.CTkLabel(
            tarjeta_content,
            text="Pago con tarjeta de débito/crédito",
            font=("Arial", 11),
            text_color="gray"
        ).pack(anchor="w", pady=(2, 10))
        
        ctk.CTkButton(
            tarjeta_content,
            text="Seleccionar Tarjeta",
            command=lambda: self.procesar_pago_tarjeta(dialog, subtotal_usd),
            height=35,
            font=("Arial", 11, "bold"),
            fg_color="#4CC9F0",
            hover_color="#3AA8C9"
        ).pack(fill="x")
        
        transferencia_frame = ctk.CTkFrame(main_frame, fg_color="#1a1a1a", corner_radius=8)
        transferencia_frame.pack(fill="x", pady=(0, 10))
        
        transferencia_content = ctk.CTkFrame(transferencia_frame, fg_color="transparent")
        transferencia_content.pack(fill="x", padx=15, pady=12)
        
        ctk.CTkLabel(
            transferencia_content,
            text="🏦 TRANSFERENCIA",
            font=("Arial", 13, "bold"),
            text_color="#FFA726"
        ).pack(anchor="w")
        
        ctk.CTkLabel(
            transferencia_content,
            text="Pago por transferencia bancaria",
            font=("Arial", 11),
            text_color="gray"
        ).pack(anchor="w", pady=(2, 10))
        
        ctk.CTkButton(
            transferencia_content,
            text="Seleccionar Transferencia",
            command=lambda: self.procesar_pago_transferencia(dialog, subtotal_usd),
            height=35,
            font=("Arial", 11, "bold"),
            fg_color="#FFA726",
            hover_color="#E5941D"
        ).pack(fill="x")
        
        
        pago_movil_frame = ctk.CTkFrame(main_frame, fg_color="#1a1a1a", corner_radius=8)
        pago_movil_frame.pack(fill="x", pady=(0, 10))
        
        pago_movil_content = ctk.CTkFrame(pago_movil_frame, fg_color="transparent")
        pago_movil_content.pack(fill="x", padx=15, pady=12)
        
        ctk.CTkLabel(
            pago_movil_content,
            text="📱 PAGO MÓVIL",
            font=("Arial", 13, "bold"),
            text_color="#9C27B0"
        ).pack(anchor="w")
        
        ctk.CTkLabel(
            pago_movil_content,
            text="Pago mediante Pago Móvil",
            font=("Arial", 11),
            text_color="gray"
        ).pack(anchor="w", pady=(2, 10))
        
        ctk.CTkButton(
            pago_movil_content,
            text="Seleccionar Pago Móvil",
            command=lambda: self.procesar_pago_movil(dialog, subtotal_usd),
            height=35,
            font=("Arial", 11, "bold"),
            fg_color="#9C27B0",
            hover_color="#7B1FA2"
        ).pack(fill="x")
        
        binance_frame = ctk.CTkFrame(main_frame, fg_color="#1a1a1a", corner_radius=8)
        binance_frame.pack(fill="x", pady=(0, 10))
        
        binance_content = ctk.CTkFrame(binance_frame, fg_color="transparent")
        binance_content.pack(fill="x", padx=15, pady=12)
        
        ctk.CTkLabel(
            binance_content,
            text="₿ BINANCE",
            font=("Arial", 13, "bold"),
            text_color="#F0B90B"
        ).pack(anchor="w")
        
        ctk.CTkLabel(
            binance_content,
            text="Pago con criptomonedas (USDT, BUSD)",
            font=("Arial", 11),
            text_color="gray"
        ).pack(anchor="w", pady=(2, 10))
        
        ctk.CTkButton(
            binance_content,
            text="Seleccionar Binance",
            command=lambda: self.procesar_pago_binance(dialog, subtotal_usd),
            height=35,
            font=("Arial", 11, "bold"),
            fg_color="#F0B90B",
            hover_color="#D4A506",
            text_color="black"
        ).pack(fill="x")
        
        zelle_frame = ctk.CTkFrame(main_frame, fg_color="#1a1a1a", corner_radius=8)
        zelle_frame.pack(fill="x", pady=(0, 10))
        
        zelle_content = ctk.CTkFrame(zelle_frame, fg_color="transparent")
        zelle_content.pack(fill="x", padx=15, pady=12)
        
        ctk.CTkLabel(
            zelle_content,
            text="💸 ZELLE",
            font=("Arial", 13, "bold"),
            text_color="#6D4C41"
        ).pack(anchor="w")
        
        ctk.CTkLabel(
            zelle_content,
            text="Pago mediante Zelle",
            font=("Arial", 11),
            text_color="gray"
        ).pack(anchor="w", pady=(2, 10))
        
        ctk.CTkButton(
            zelle_content,
            text="Seleccionar Zelle",
            command=lambda: self.procesar_pago_zelle(dialog, subtotal_usd),
            height=35,
            font=("Arial", 11, "bold"),
            fg_color="#6D4C41",
            hover_color="#5D4037"
        ).pack(fill="x")

        mixto_frame = ctk.CTkFrame(main_frame, fg_color="#1a1a1a", corner_radius=8)
        mixto_frame.pack(fill="x", pady=(0, 10))
        
        mixto_content = ctk.CTkFrame(mixto_frame, fg_color="transparent")
        mixto_content.pack(fill="x", padx=15, pady=12)
        
        ctk.CTkLabel(
            mixto_content,
            text="🔀 PAGO MIXTO",
            font=("Arial", 13, "bold"),
            text_color="#607D8B"
        ).pack(anchor="w")
        
        ctk.CTkLabel(
            mixto_content,
            text="Combinar varios métodos de pago",
            font=("Arial", 11),
            text_color="gray"
        ).pack(anchor="w", pady=(2, 10))
        
        ctk.CTkButton(
            mixto_content,
            text="Seleccionar Pago Mixto",
            command=lambda: self.procesar_pago_mixto(dialog, subtotal_usd),
            height=35,
            font=("Arial", 11, "bold"),
            fg_color="#607D8B",
            hover_color="#546E7A"
        ).pack(fill="x")
        
        cancelar_frame = ctk.CTkFrame(main_frame, fg_color="transparent")
        cancelar_frame.pack(fill="x", pady=(15, 0))
        
        ctk.CTkButton(
            cancelar_frame,
            text="❌ Cancelar Venta",
            command=dialog.destroy,
            height=35,
            font=("Arial", 11),
            fg_color="transparent",
            hover_color="#2a2a2a",
            border_color="#FF6B6B",
            border_width=1
        ).pack(fill="x")
    
    def procesar_pago_movil(self, parent_dialog, total_usd):
        respuesta = messagebox.askyesno(
            "Pago Móvil",
            f"Total a pagar: ${total_usd:.2f}\n\n"
            f"Por favor, confirma que el cliente ha realizado:\n"
            f"• Pago Móvil por ${total_usd:.2f}\n"
            f"• O el equivalente en Bs: {total_usd * self.tasa_cambio:,.2f}\n\n"
            f"¿Ya confirmaste el pago móvil?"
        )
        
        if respuesta:
            parent_dialog.destroy()
            self.finalizar_venta("pago_movil", total_usd)
        else:
            messagebox.showinfo("Pago Móvil Pendiente", "Espera la confirmación del pago móvil")
    
    def procesar_pago_binance(self, parent_dialog, total_usd):
        """Procesa el pago por Binance"""
        respuesta = messagebox.askyesno(
            "Pago con Binance",
            f"Total a pagar: ${total_usd:.2f}\n\n"
            f"Por favor, confirma que el cliente ha realizado:\n"
            f"• Transferencia en USDT/BUSD por ${total_usd:.2f}\n"
            f"• Verifica el monto exacto en tu wallet\n\n"
            f"¿Ya confirmaste la transferencia en Binance?"
        )
        
        if respuesta:
            parent_dialog.destroy()
            self.finalizar_venta("binance", total_usd)
        else:
            messagebox.showinfo("Pago Binance Pendiente", "Espera la confirmación en Binance")
    
    def procesar_pago_zelle(self, parent_dialog, total_usd):
        """Procesa el pago por Zelle"""
        respuesta = messagebox.askyesno(
            "Pago con Zelle",
            f"Total a pagar: ${total_usd:.2f}\n\n"
            f"Por favor, confirma que el cliente ha realizado:\n"
            f"• Transferencia Zelle por ${total_usd:.2f}\n"
            f"• Verifica el monto en tu cuenta bancaria\n\n"
            f"¿Ya confirmaste la transferencia Zelle?"
        )
        
        if respuesta:
            parent_dialog.destroy()
            self.finalizar_venta("zelle", total_usd)
        else:
            messagebox.showinfo("Pago Zelle Pendiente", "Espera la confirmación de Zelle")
    
    def procesar_pago_mixto(self, parent_dialog, total_usd):
        dialog = ctk.CTkToplevel(parent_dialog)
        dialog.title("Pago Mixto")
        dialog.geometry("500x400")
        dialog.minsize(450, 350)
        dialog.resizable(True, True)
        dialog.transient(parent_dialog)
        dialog.grab_set()
        dialog.focus_set()
    
        dialog.update_idletasks()
        screen_width = dialog.winfo_screenwidth()
        screen_height = dialog.winfo_screenheight()
        x = (screen_width - dialog.winfo_width()) // 2
        y = (screen_height - dialog.winfo_height()) // 2
        dialog.geometry(f"+{x}+{y}")
        
        main_frame = ctk.CTkFrame(dialog, fg_color="transparent")
        main_frame.pack(fill="both", expand=True, padx=20, pady=20)
        
        ctk.CTkLabel(
            main_frame,
            text="🔀 PAGO MIXTO",
            font=("Arial", 18, "bold"),
            text_color="#607D8B"
        ).pack(pady=(0, 15))
        
        ctk.CTkLabel(
            main_frame,
            text=f"Total a pagar: ${total_usd:.2f}",
            font=("Arial", 16, "bold")
        ).pack(pady=(0, 20))
        
        ctk.CTkLabel(
            main_frame,
            text="Selecciona los métodos de pago utilizados:",
            font=("Arial", 12, "bold")
        ).pack(anchor="w", pady=(0, 10))
        
        metodos_frame = ctk.CTkFrame(main_frame, fg_color="transparent")
        metodos_frame.pack(fill="x", pady=(0, 20))
        
        efectivo_var = ctk.BooleanVar()
        tarjeta_var = ctk.BooleanVar()
        transferencia_var = ctk.BooleanVar()
        pago_movil_var = ctk.BooleanVar()
        
        ctk.CTkCheckBox(
            metodos_frame,
            text="💰 Efectivo",
            variable=efectivo_var,
            font=("Arial", 11)
        ).pack(anchor="w", pady=5)
        
        ctk.CTkCheckBox(
            metodos_frame,
            text="💳 Tarjeta",
            variable=tarjeta_var,
            font=("Arial", 11)
        ).pack(anchor="w", pady=5)
        
        ctk.CTkCheckBox(
            metodos_frame,
            text="🏦 Transferencia",
            variable=transferencia_var,
            font=("Arial", 11)
        ).pack(anchor="w", pady=5)
        
        ctk.CTkCheckBox(
            metodos_frame,
            text="📱 Pago Móvil",
            variable=pago_movil_var,
            font=("Arial", 11)
        ).pack(anchor="w", pady=5)
        
        def confirmar_pago_mixto():
            metodos_seleccionados = []
            if efectivo_var.get(): metodos_seleccionados.append("efectivo")
            if tarjeta_var.get(): metodos_seleccionados.append("tarjeta")
            if transferencia_var.get(): metodos_seleccionados.append("transferencia")
            if pago_movil_var.get(): metodos_seleccionados.append("pago_movil")
            
            if not metodos_seleccionados:
                messagebox.showerror("Error", "Selecciona al menos un método de pago")
                return
            
            metodo_texto = " + ".join(metodos_seleccionados)
            dialog.destroy()
            parent_dialog.destroy()
            self.finalizar_venta(f"mixto ({metodo_texto})", total_usd)
        
        ctk.CTkButton(
            main_frame,
            text="Confirmar Pago Mixto",
            command=confirmar_pago_mixto,
            height=40,
            font=("Arial", 12, "bold"),
            fg_color="#607D8B",
            hover_color="#546E7A"
        ).pack(fill="x", pady=10)
    
    def procesar_pago_efectivo(self, parent_dialog, total_usd):
        dialog = ctk.CTkToplevel(parent_dialog)
        dialog.title("Pago en Efectivo")
        dialog.geometry("450x500")
        dialog.minsize(400, 450)
        dialog.resizable(False, False)
        dialog.transient(parent_dialog)
        dialog.grab_set()
        dialog.focus_set()
    
        dialog.update_idletasks()
        screen_width = dialog.winfo_screenwidth()
        screen_height = dialog.winfo_screenheight()
        x = (screen_width - dialog.winfo_width()) // 2
        y = (screen_height - dialog.winfo_height()) // 2
        dialog.geometry(f"+{x}+{y}")
        
        main_frame = ctk.CTkFrame(dialog, fg_color="transparent")
        main_frame.pack(fill="both", expand=True, padx=20, pady=20)
        
        ctk.CTkLabel(
            main_frame,
            text="💰 PAGO EN EFECTIVO",
            font=("Arial", 18, "bold"),
            text_color="#51C26F"
        ).pack(pady=(0, 15))
        
        total_frame = ctk.CTkFrame(main_frame, fg_color="#2a2a2a", corner_radius=8)
        total_frame.pack(fill="x", pady=(0, 20))
        
        total_content = ctk.CTkFrame(total_frame, fg_color="transparent")
        total_content.pack(fill="x", padx=15, pady=12)
        
        ctk.CTkLabel(
            total_content,
            text=f"Total a pagar: ${total_usd:.2f}",
            font=("Arial", 16, "bold")
        ).pack()
        
        ctk.CTkLabel(
            total_content,
            text=f"Equivalente: Bs {total_usd * self.tasa_cambio:,.2f}",
            font=("Arial", 14),
            text_color="#4CC9F0"
        ).pack(pady=(5, 0))
        
        ctk.CTkLabel(
            main_frame,
            text="Monto recibido ($):",
            font=("Arial", 12, "bold")
        ).pack(anchor="w", pady=(0, 8))
        
        monto_entry = ctk.CTkEntry(
            main_frame,
            placeholder_text="0.00",
            height=40,
            font=("Arial", 12)
        )
        monto_entry.pack(fill="x", pady=(0, 15))
        monto_entry.focus()
        
        calcular_btn = ctk.CTkButton(
            main_frame,
            text="Calcular Cambio",
            command=lambda: self.calcular_cambio_efectivo(monto_entry, total_usd, resultado_frame),
            height=35,
            font=("Arial", 11, "bold"),
            fg_color="#4CC9F0",
            hover_color="#3AA8C9"
        )
        calcular_btn.pack(fill="x", pady=(0, 15))

        resultado_frame = ctk.CTkFrame(main_frame, fg_color="#1a1a1a", corner_radius=8)
        resultado_frame.pack(fill="x", pady=(0, 20))
        
        self.cambio_label = ctk.CTkLabel(
            resultado_frame,
            text="Ingrese el monto recibido",
            font=("Arial", 12),
            text_color="gray"
        )
        self.cambio_label.pack(padx=15, pady=12)
        
        botones_frame = ctk.CTkFrame(main_frame, fg_color="transparent")
        botones_frame.pack(fill="x", pady=10)
        
        self.confirmar_btn = ctk.CTkButton(
            botones_frame,
            text="Confirmar Venta",
            command=lambda: self.confirmar_pago_efectivo(dialog, parent_dialog, monto_entry, total_usd),
            height=40,
            font=("Arial", 12, "bold"),
            fg_color="#51C26F",
            hover_color="#45A85C",
            state="disabled" 
        )
        self.confirmar_btn.pack(fill="x", pady=(0, 5))

        ctk.CTkButton(
            botones_frame,
            text="❌ Cancelar",
            command=dialog.destroy,
            height=35,
            font=("Arial", 11),
            fg_color="transparent",
            hover_color="#2a2a2a",
            border_color="#FF6B6B",
            border_width=1
        ).pack(fill="x")
        
        def calcular_automatico(event=None):
            self.calcular_cambio_efectivo(monto_entry, total_usd, resultado_frame)
        
        monto_entry.bind("<KeyRelease>", calcular_automatico)
        monto_entry.bind("<Return>", lambda e: self.confirmar_pago_efectivo(dialog, parent_dialog, monto_entry, total_usd))
    
    def calcular_cambio_efectivo(self, monto_entry, total_usd, resultado_frame):
        try:
            monto_texto = monto_entry.get().strip()
            if not monto_texto:
                self.cambio_label.configure(
                    text="Ingrese el monto recibido",
                    text_color="gray"
                )
                self.confirmar_btn.configure(state="disabled")
                return
                
            monto_recibido = float(monto_texto)
            
            if monto_recibido < total_usd:
                faltante = total_usd - monto_recibido
                self.cambio_label.configure(
                    text=f"Faltan: ${faltante:.2f}",
                    text_color="#FF6B6B",
                    font=("Arial", 13, "bold")
                )
                self.confirmar_btn.configure(state="disabled")
            else:
                cambio = monto_recibido - total_usd
                self.cambio_label.configure(
                    text=f"✅ Cambio: ${cambio:.2f}",
                    text_color="#51C26F",
                    font=("Arial", 14, "bold")
                )
                self.confirmar_btn.configure(state="normal") 
                
        except ValueError:
            self.cambio_label.configure(
                text="Ingrese un monto válido",
                text_color="#FF6B6B",
                font=("Arial", 12, "bold")
            )
            self.confirmar_btn.configure(state="disabled")
    
    def confirmar_pago_efectivo(self, dialog, parent_dialog, monto_entry, total_usd):
        try:
            monto_texto = monto_entry.get().strip()
            if not monto_texto:
                messagebox.showerror("Error", "Ingrese el monto recibido")
                return
                
            monto_recibido = float(monto_texto)
            
            if monto_recibido < total_usd:
                messagebox.showerror("Error", "El monto recibido es menor al total a pagar")
                return
            
            cambio = monto_recibido - total_usd
            
            confirmacion = messagebox.askyesno(
                "Confirmar Venta",
                f"¿Confirmar venta con pago en efectivo?\n\n"
                f"Total: ${total_usd:.2f}\n"
                f"Recibido: ${monto_recibido:.2f}\n"
                f"Cambio: ${cambio:.2f}"
            )
            
            if confirmacion:
                dialog.destroy()
                parent_dialog.destroy()
                self.finalizar_venta("efectivo", total_usd, monto_recibido, cambio)
                
        except ValueError:
            messagebox.showerror("Error", "Ingrese un monto válido")
    
    def procesar_pago_tarjeta(self, parent_dialog, total_usd):
        respuesta = messagebox.askyesno(
            "Pago con Tarjeta",
            f"Total a cobrar: ${total_usd:.2f}\n\n"
            f"Por favor, pasa la tarjeta por la terminal.\n"
            f"¿El pago fue exitoso?\n"
            f"Está acción no se podrá deshacer"
        )
        
        if respuesta:
            parent_dialog.destroy()
            self.finalizar_venta("tarjeta", total_usd)
        else:
            messagebox.showinfo("Pago Cancelado", "El pago con tarjeta fue cancelado")
    
    def procesar_pago_transferencia(self, parent_dialog, total_usd):
        respuesta = messagebox.askyesno(
            "Pago por Transferencia",
            f"Total a transferir: ${total_usd:.2f}\n\n"
            f"Por favor, confirma que el cliente ha realizado:\n"
            f"• La transferencia por ${total_usd:.2f}\n"
            f"• O el equivalente en Bs: {total_usd * self.tasa_cambio:,.2f}\n\n"
            f"¿Ya confirmaste la transferencia?\n"
            f"Está acción no se podrá deshacer"
        )
        
        if respuesta:
            parent_dialog.destroy()
            self.finalizar_venta("transferencia", total_usd)
        else:
            messagebox.showinfo("Transferencia Pendiente", "Espera la confirmación de la transferencia")
    
    def actualizar_lista_productos(self):
        for widget in self.products_container.winfo_children():
            widget.destroy()
        
        productos_filtrados = self.productos

        busqueda = self.search_entry.get().lower()
        if busqueda:
            productos_filtrados = [
                p for p in self.productos 
                if (busqueda in p['nombre'].lower() or 
                    busqueda in p['descripcion'].lower() or
                    busqueda in p.get('codigo_barras', '').lower())
            ]
        
        if not productos_filtrados:
            ctk.CTkLabel(
                self.products_container,
                text="No hay productos disponibles",
                font=("Arial", 14),
                text_color="gray"
            ).pack(expand=True, pady=50)
            return

        for producto in productos_filtrados:
            if producto['stock'] > 0:
                self.crear_item_producto(producto)
    
    def crear_item_producto(self, producto):
        product_frame = ctk.CTkFrame(
            self.products_container,
            fg_color="#1a1a1a",
            corner_radius=10
        )
        product_frame.pack(fill="x", pady=8)

        info_frame = ctk.CTkFrame(product_frame, fg_color="transparent")
        info_frame.pack(fill="x", padx=20, pady=15)
        info_frame.grid_columnconfigure(0, weight=1)

        name_price_frame = ctk.CTkFrame(info_frame, fg_color="transparent")
        name_price_frame.grid(row=0, column=0, sticky="w")

        ctk.CTkLabel(
            name_price_frame,
            text=producto['nombre'],
            font=("Arial", 15, "bold"),
            wraplength=300
        ).pack(side="left")

        ctk.CTkLabel(
            name_price_frame,
            text=f"${producto['precio']:.2f}",
            font=("Arial", 14, "bold"),
            text_color="#4CC9F0"
        ).pack(side="left", padx=(15, 0))

        codigo_frame = ctk.CTkFrame(info_frame, fg_color="transparent")
        codigo_frame.grid(row=1, column=0, sticky="w", pady=(5, 0))
        
        codigo_barras = producto.get('codigo_barras', 'Sin código')
        ctk.CTkLabel(
            codigo_frame,
            text=f"Código: {codigo_barras}",
            font=("Arial", 11),
            text_color="#FFA726"
        ).pack(anchor="w")

        desc_frame = ctk.CTkFrame(info_frame, fg_color="transparent")
        desc_frame.grid(row=2, column=0, sticky="w", pady=(8, 0))

        ctk.CTkLabel(
            desc_frame,
            text=producto['descripcion'],
            font=("Arial", 12),
            text_color="gray",
            wraplength=400
        ).pack(anchor="w")

        stock_btn_frame = ctk.CTkFrame(info_frame, fg_color="transparent")
        stock_btn_frame.grid(row=3, column=0, sticky="w", pady=(10, 0))

        stock_color = "#FF6B6B" if producto['stock'] == 0 else "#4CC9F0" if producto['stock'] < 5 else "#51C26F"
        ctk.CTkLabel(
            stock_btn_frame,
            text=f"Stock disponible: {producto['stock']}",
            font=("Arial", 12, "bold"),
            text_color=stock_color
        ).pack(side="left")

        ctk.CTkButton(
            stock_btn_frame,
            text="➕ AGREGAR AL CARRITO",
            command=lambda p=producto: self.agregar_al_carrito(p),
            width=150,
            height=35,
            font=("Arial", 12, "bold"),
            fg_color="#51C26F",
            hover_color="#45A85C"
        ).pack(side="right", padx=(20, 0))
    
    def agregar_al_carrito(self, producto):
        for item in self.carrito:
            if item['id'] == producto['id']:
                if item['cantidad'] < producto['stock']:
                    item['cantidad'] += 1
                else:
                    messagebox.showwarning("Stock insuficiente", f"No hay suficiente stock de {producto['nombre']}")
                self.actualizar_carrito()
                return
        
        if producto['stock'] > 0:
            self.carrito.append({
                'id': producto['id'],
                'nombre': producto['nombre'],
                'precio': producto['precio'],
                'cantidad': 1
            })
            self.actualizar_carrito()
        else:
            messagebox.showwarning("Sin stock", f"El producto {producto['nombre']} no tiene stock disponible")
    
    def actualizar_carrito(self):
        for widget in self.cart_container.winfo_children():
            widget.destroy()
        
        if not self.carrito:
            ctk.CTkLabel(
                self.cart_container,
                text="El carrito está vacío",
                font=("Arial", 14),
                text_color="gray"
            ).pack(expand=True, pady=50)
            
            self.subtotal_usd_label.configure(text="Subtotal: $0.00")
            self.total_bs_label.configure(text="Total: Bs 0.00")
            return

        for item in self.carrito:
            self.crear_item_carrito(item)

        self.calcular_totales()
    
    def crear_item_carrito(self, item):
        item_frame = ctk.CTkFrame(
            self.cart_container,
            fg_color="#2a2a2a",
            corner_radius=6
        )
        item_frame.pack(fill="x", pady=2)
        
        info_frame = ctk.CTkFrame(item_frame, fg_color="transparent")
        info_frame.pack(fill="x", padx=10, pady=8)
        info_frame.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            info_frame,
            text=item['nombre'],
            font=("Arial", 12, "bold")
        ).grid(row=0, column=0, sticky="w")
        
        ctk.CTkLabel(
            info_frame,
            text=f"${item['precio']:.2f} x {item['cantidad']}",
            font=("Arial", 11)
        ).grid(row=1, column=0, sticky="w", pady=(2, 0))
        
        subtotal = item['precio'] * item['cantidad']
        ctk.CTkLabel(
            info_frame,
            text=f"${subtotal:.2f}",
            font=("Arial", 11, "bold"),
            text_color="#4CC9F0"
        ).grid(row=0, column=1, rowspan=2, sticky="e")
        
        controls_frame = ctk.CTkFrame(info_frame, fg_color="transparent")
        controls_frame.grid(row=0, column=2, rowspan=2, padx=(10, 0))
        
        ctk.CTkButton(
            controls_frame,
            text="➖",
            width=25,
            height=25,
            command=lambda i=item: self.modificar_cantidad(i, -1)
        ).pack(side="left", padx=2)
        
        ctk.CTkButton(
            controls_frame,
            text="➕",
            width=25,
            height=25,
            command=lambda i=item: self.modificar_cantidad(i, 1)
        ).pack(side="left", padx=2)
        
        ctk.CTkButton(
            controls_frame,
            text="🚫",
            width=25,
            height=25,
            fg_color="#FF6B6B",
            hover_color="#E55A5A",
            command=lambda i=item: self.eliminar_del_carrito(i)
        ).pack(side="left", padx=2)
    
    def modificar_cantidad(self, item, cambio):
        producto_original = next((p for p in self.productos if p['id'] == item['id']), None)
        
        if producto_original:
            nueva_cantidad = item['cantidad'] + cambio
            
            if nueva_cantidad <= 0:
                self.eliminar_del_carrito(item)
            elif nueva_cantidad <= producto_original['stock']:
                item['cantidad'] = nueva_cantidad
                self.actualizar_carrito()
            else:
                messagebox.showwarning("Stock insuficiente", f"No hay suficiente stock de {item['nombre']}")
    
    def eliminar_del_carrito(self, item):
        self.carrito = [i for i in self.carrito if i['id'] != item['id']]
        self.actualizar_carrito()
    
    def calcular_totales(self):
        subtotal_usd = sum(item['precio'] * item['cantidad'] for item in self.carrito)
        total_bs = subtotal_usd * self.tasa_cambio
        
        self.subtotal_usd_label.configure(text=f"Subtotal: ${subtotal_usd:.2f}")
        self.total_bs_label.configure(text=f"Total: Bs {total_bs:,.2f}")
    
    def buscar_productos(self, event=None):
        self.actualizar_lista_productos()
    
    def limpiar_carrito(self):
        if self.carrito:
            respuesta = messagebox.askyesno(
                "Limpiar carrito",
                "¿Estás seguro de que quieres limpiar el carrito?"
            )
            if respuesta:
                self.carrito = []
                self.actualizar_carrito()
    
    def finalizar_venta(self, metodo_pago=None, total_usd=None, monto_recibido=0, cambio=0):
        if not self.carrito:
            messagebox.showwarning("Carrito vacío", "No hay productos en el carrito")
            return

        if metodo_pago is None:
            self.mostrar_seleccion_metodo_pago()
            return

        for item in self.carrito:
            for producto in self.productos:
                if producto['id'] == item['id']:
                    producto['stock'] -= item['cantidad']
                    break

        try:
            with open(self.data_file, 'w', encoding='utf-8') as f:
                json.dump(self.productos, f, ensure_ascii=False, indent=2)
        except Exception as e:
            messagebox.showerror("Error", f"No se pudo actualizar el inventario: {e}")
            return

        if total_usd is None:
            total_usd = sum(item['precio'] * item['cantidad'] for item in self.carrito)

        total_bs = total_usd * self.tasa_cambio

        if self.cliente_seleccionado:
            self.client_manager.registrar_venta(
                cliente_id=self.cliente_seleccionado['id'],
                productos=self.carrito.copy(),
                total_usd=total_usd,
                total_bs=total_bs,
                tasa_cambio=self.tasa_cambio,
                metodo_pago=metodo_pago
            )

        cliente_info = "CLIENTE ANÓNIMO" if not self.cliente_seleccionado else f"Cliente: {self.cliente_seleccionado['nombre']}"

        if metodo_pago == "efectivo":
            mensaje = (
                f"Venta finalizada - PAGO EN EFECTIVO\n\n"
                f"{cliente_info}\n"
                f"Productos vendidos: {len(self.carrito)}\n"
                f"Total: ${total_usd:.2f}\n"
                f"Recibido: ${monto_recibido:.2f}\n"
                f"Cambio: ${cambio:.2f}\n"
                f"Equivalente: Bs {total_bs:,.2f}"
            )
        elif metodo_pago == "tarjeta":
            mensaje = (
                f"Venta finalizada - PAGO CON TARJETA\n\n"
                f"{cliente_info}\n"
                f"Productos vendidos: {len(self.carrito)}\n"
                f"Total: ${total_usd:.2f}\n"
                f"Equivalente: Bs {total_bs:,.2f}\n"
                f"Pago procesado exitosamente"
            )
        elif metodo_pago == "transferencia":
            mensaje = (
                f"Venta finalizada - TRANSFERENCIA\n\n"
                f"{cliente_info}\n"
                f"Productos vendidos: {len(self.carrito)}\n"
                f"Total: ${total_usd:.2f}\n"
                f"Equivalente: Bs {total_bs:,.2f}\n"
                f"Transferencia confirmada"
            )
        elif metodo_pago == "pago_movil":
            mensaje = (
                f"Venta finalizada - PAGO MÓVIL\n\n"
                f"{cliente_info}\n"
                f"Productos vendidos: {len(self.carrito)}\n"
                f"Total: ${total_usd:.2f}\n"
                f"Equivalente: Bs {total_bs:,.2f}\n"
                f"Pago móvil confirmado"
            )
        elif metodo_pago == "binance":
            mensaje = (
                f"Venta finalizada - BINANCE\n\n"
                f"{cliente_info}\n"
                f"Productos vendidos: {len(self.carrito)}\n"
                f"Total: ${total_usd:.2f}\n"
                f"Equivalente: Bs {total_bs:,.2f}\n"
                f"Pago en cripto confirmado"
            )
        elif metodo_pago == "zelle":
            mensaje = (
                f"Venta finalizada - ZELLE\n\n"
                f"{cliente_info}\n"
                f"Productos vendidos: {len(self.carrito)}\n"
                f"Total: ${total_usd:.2f}\n"
                f"Equivalente: Bs {total_bs:,.2f}\n"
                f"Pago Zelle confirmado"
            )
        else: 
            mensaje = (
                f"Venta finalizada - {metodo_pago.upper()}\n\n"
                f"{cliente_info}\n"
                f"Productos vendidos: {len(self.carrito)}\n"
                f"Total: ${total_usd:.2f}\n"
                f"Equivalente: Bs {total_bs:,.2f}\n"
                f"Pago completado"
            )

        messagebox.showinfo("Venta Exitosa", mensaje)

        self.carrito = []
        self.actualizar_carrito()
        self.actualizar_lista_productos()