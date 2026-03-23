# Invetario de productos, se guarda en la carpeta "data/inventario.json", si no está
# el archivo disponible crea uno para poder guardar los datos de inventario de la tienda.

import customtkinter as ctk
from tkinter import messagebox
import json
import os
import random
import string

class InventoryWindow(ctk.CTkFrame):
    def __init__(self, parent):
        super().__init__(parent, fg_color="transparent")
        self.parent = parent
        self.productos = []
        self.data_file = "data/inventario.json"
        
        os.makedirs("data", exist_ok=True)
        
        self.cargar_productos()
        self.pack(fill="both", expand=True, padx=30, pady=30)
        self.create_widgets()
        self.actualizar_lista()
    
    def cargar_productos(self):
        try:
            if os.path.exists(self.data_file):
                with open(self.data_file, 'r', encoding='utf-8') as f:
                    self.productos = json.load(f)
        except Exception as e:
            self.productos = []
    
    def guardar_productos(self):
        try:
            with open(self.data_file, 'w', encoding='utf-8') as f:
                json.dump(self.productos, f, ensure_ascii=False, indent=2)
        except Exception as e:
            messagebox.showerror("Error", f"No se pudieron guardar los productos: {e}")
    
    def generar_codigo_barras(self):

        while True:
            codigo = ''.join(random.choices(string.digits, k=12))

            suma = 0
            for i, digito in enumerate(codigo):
                if i % 2 == 0:
                    suma += int(digito) * 1
                else:
                    suma += int(digito) * 3
            
            digito_control = (10 - (suma % 10)) % 10
            codigo_completo = codigo + str(digito_control)
            
            if not any(p.get('codigo_barras') == codigo_completo for p in self.productos):
                return codigo_completo
    
    def create_widgets(self):

        header_frame = ctk.CTkFrame(self, fg_color="transparent")
        header_frame.pack(fill="x", pady=(0, 20))
        
        title_label = ctk.CTkLabel(
            header_frame,
            text="📦 Gestión de Inventario",
            font=("Arial", 24, "bold")
        )
        title_label.pack(side="left")
        
        actions_frame = ctk.CTkFrame(header_frame, fg_color="transparent")
        actions_frame.pack(side="right")
        
        add_btn = ctk.CTkButton(
            actions_frame,
            text="Agregar Producto",
            font=("Arial", 12),
            command=self.mostrar_formulario_agregar
        )
        add_btn.pack(side="left", padx=5)

        barcode_btn = ctk.CTkButton(
            actions_frame,
            text="Escanear Código",
            font=("Arial", 12),
            command=self.mostrar_lector_codigo,
            fg_color="#51C26F",
            hover_color="#45A85C"
        )
        barcode_btn.pack(side="left", padx=5)
        
        search_frame = ctk.CTkFrame(self, fg_color="transparent")
        search_frame.pack(fill="x", pady=(0, 15))
        
        search_header = ctk.CTkFrame(search_frame, fg_color="transparent")
        search_header.pack(fill="x", pady=(0, 10))
        
        ctk.CTkLabel(
            search_header,
            text="🔍 Buscar Producto",
            font=("Arial", 14, "bold")
        ).pack(side="left")
        
        self.contador_label = ctk.CTkLabel(
            search_header,
            text=f"({len(self.productos)} productos)",
            font=("Arial", 12),
            text_color="gray"
        )
        self.contador_label.pack(side="right")
        
        self.search_entry = ctk.CTkEntry(
            search_frame,
            placeholder_text="Buscar por nombre, descripción o código de barras...",
            height=40,
            font=("Arial", 12)
        )
        self.search_entry.pack(fill="x")
        self.search_entry.bind("<KeyRelease>", self.buscar_productos)
        
        clear_search_btn = ctk.CTkButton(
            search_frame,
            text="Limpiar",
            width=80,
            height=30,
            font=("Arial", 10),
            command=self.limpiar_busqueda
        )
        clear_search_btn.pack(anchor="e", pady=(5, 0))
        
        main_container = ctk.CTkFrame(self, fg_color="transparent")
        main_container.pack(fill="both", expand=True)
        main_container.grid_columnconfigure(1, weight=1)
        main_container.grid_rowconfigure(0, weight=1)
        
        self.form_frame = ctk.CTkFrame(main_container, width=300, fg_color="#1a1a1a")
        self.form_frame.grid(row=0, column=0, sticky="nsew", padx=(0, 10))
        self.form_frame.grid_propagate(False)
        
        self.list_frame = ctk.CTkFrame(main_container, fg_color="transparent")
        self.list_frame.grid(row=0, column=1, sticky="nsew")
        
        self.crear_formulario()
        self.crear_lista_productos()
    
    def buscar_productos(self, event=None):
        texto_busqueda = self.search_entry.get().strip().lower()

        if not texto_busqueda:
            self.actualizar_lista()
            return

        productos_filtrados = [
            producto for producto in self.productos
            if (texto_busqueda in producto['nombre'].lower() or 
                texto_busqueda in producto['descripcion'].lower() or
                texto_busqueda in producto.get('codigo_barras', '').lower())
        ]

        self.contador_label.configure(text=f"({len(productos_filtrados)} de {len(self.productos)} productos)")

        for widget in self.lista_container.winfo_children():
            widget.destroy()

        self.mostrar_productos_filtrados(productos_filtrados)

    def mostrar_productos_filtrados(self, productos_filtrados):
        if not productos_filtrados:
            no_results_frame = ctk.CTkFrame(self.lista_container, fg_color="transparent")
            no_results_frame.pack(expand=True, pady=50)

            ctk.CTkLabel(
                no_results_frame,
                text="🔍 No se encontraron productos",
                font=("Arial", 14),
                text_color="gray"
            ).pack()

            ctk.CTkLabel(
                no_results_frame,
                text="Intenta con otros términos de búsqueda",
                font=("Arial", 12),
                text_color="gray"
            ).pack(pady=5)
            return
        
        for producto in productos_filtrados:
            product_frame = ctk.CTkFrame(
                self.lista_container,
                fg_color="#1a1a1a",
                corner_radius=8
            )
            product_frame.pack(fill="x", pady=5)

            info_frame = ctk.CTkFrame(product_frame, fg_color="transparent")
            info_frame.pack(fill="x", padx=15, pady=10)
            info_frame.grid_columnconfigure(0, weight=1)

            nombre_precio_frame = ctk.CTkFrame(info_frame, fg_color="transparent")
            nombre_precio_frame.grid(row=0, column=0, sticky="w")

            ctk.CTkLabel(
                nombre_precio_frame,
                text=producto['nombre'],
                font=("Arial", 14, "bold")
            ).pack(side="left")

            ctk.CTkLabel(
                nombre_precio_frame,
                text=f"${producto['precio']:.2f}",
                font=("Arial", 12),
                text_color="#4CC9F0"
            ).pack(side="left", padx=(10, 0))

            ctk.CTkLabel(
                info_frame,
                text=producto['descripcion'],
                font=("Arial", 11),
                text_color="gray"
            ).grid(row=1, column=0, sticky="w", pady=(2, 0))

            codigo_barras = producto.get('codigo_barras', 'Sin código')
            ctk.CTkLabel(
                info_frame,
                text=f"📊 Código: {codigo_barras}",
                font=("Arial", 10),
                text_color="#FFA726"
            ).grid(row=2, column=0, sticky="w", pady=(2, 0))

            stock_color = "#FF6B6B" if producto['stock'] == 0 else "#4CC9F0" if producto['stock'] < 5 else "#51C26F"
            ctk.CTkLabel(
                info_frame,
                text=f"Stock: {producto['stock']}",
                font=("Arial", 11, "bold"),
                text_color=stock_color
            ).grid(row=3, column=0, sticky="w", pady=(5, 0))

            actions_frame = ctk.CTkFrame(info_frame, fg_color="transparent")
            actions_frame.grid(row=0, column=1, rowspan=4, sticky="e")

            ctk.CTkButton(
                actions_frame,
                text="📜",
                width=35,
                height=35,
                command=lambda p=producto: self.editar_producto(p)
            ).pack(side="left", padx=2)

            ctk.CTkButton(
                actions_frame,
                text="⛔",
                width=35,
                height=35,
                fg_color="#FF6B6B",
                hover_color="#E55A5A",
                command=lambda p=producto: self.eliminar_producto(p)
            ).pack(side="left", padx=2)
    
    def limpiar_busqueda(self):
        self.search_entry.delete(0, 'end')
        self.actualizar_lista()
    
    def crear_formulario(self):
        for widget in self.form_frame.winfo_children():
            widget.destroy()
        
        form_content = ctk.CTkFrame(self.form_frame, fg_color="transparent")
        form_content.pack(fill="both", expand=True, padx=20, pady=20)
        
        titulo = "Agregar Producto" if not hasattr(self, 'producto_editando') else "Editar Producto"
        
        ctk.CTkLabel(
            form_content,
            text=titulo,
            font=("Arial", 18, "bold")
        ).pack(anchor="w", pady=(0, 20))
        
        codigo_frame = ctk.CTkFrame(form_content, fg_color="transparent")
        codigo_frame.pack(fill="x", pady=(0, 10))
        
        ctk.CTkLabel(codigo_frame, text="Código de Barras:", font=("Arial", 12, "bold")).pack(anchor="w", pady=(0, 5))
        
        barcode_input_frame = ctk.CTkFrame(codigo_frame, fg_color="transparent")
        barcode_input_frame.pack(fill="x")
        
        self.codigo_barras_entry = ctk.CTkEntry(
            barcode_input_frame,
            placeholder_text="Código de 13 dígitos",
            height=35
        )
        self.codigo_barras_entry.pack(side="left", fill="x", expand=True)
        
        generate_barcode_btn = ctk.CTkButton(
            barcode_input_frame,
            text="🎲 Generar",
            width=80,
            height=35,
            font=("Arial", 10),
            command=self.generar_codigo_automatico
        )
        generate_barcode_btn.pack(side="right", padx=(5, 0))
        
        ctk.CTkLabel(form_content, text="Nombre:", font=("Arial", 12, "bold")).pack(anchor="w", pady=(0, 5))
        self.nombre_entry = ctk.CTkEntry(
            form_content,
            placeholder_text="Nombre del producto",
            height=35
        )
        self.nombre_entry.pack(fill="x", pady=(0, 15))
        
        ctk.CTkLabel(form_content, text="Descripción:", font=("Arial", 12, "bold")).pack(anchor="w", pady=(0, 5))
        self.descripcion_entry = ctk.CTkEntry(
            form_content,
            placeholder_text="Descripción del producto",
            height=35
        )
        self.descripcion_entry.pack(fill="x", pady=(0, 15))
        
        precio_stock_frame = ctk.CTkFrame(form_content, fg_color="transparent")
        precio_stock_frame.pack(fill="x", pady=(0, 15))
        precio_stock_frame.grid_columnconfigure(0, weight=1)
        precio_stock_frame.grid_columnconfigure(1, weight=1)
        
        ctk.CTkLabel(precio_stock_frame, text="Precio:", font=("Arial", 12, "bold")).grid(row=0, column=0, sticky="w", pady=(0, 5))
        self.precio_entry = ctk.CTkEntry(
            precio_stock_frame,
            placeholder_text="0.00",
            height=35
        )
        self.precio_entry.grid(row=1, column=0, sticky="ew", padx=(0, 5))
        
        ctk.CTkLabel(precio_stock_frame, text="Stock:", font=("Arial", 12, "bold")).grid(row=0, column=1, sticky="w", pady=(0, 5))
        self.stock_entry = ctk.CTkEntry(
            precio_stock_frame,
            placeholder_text="0",
            height=35
        )
        self.stock_entry.grid(row=1, column=1, sticky="ew", padx=(5, 0))
        
        botones_frame = ctk.CTkFrame(form_content, fg_color="transparent")
        botones_frame.pack(fill="x", pady=10)
        
        if hasattr(self, 'producto_editando'):
            ctk.CTkButton(
                botones_frame,
                text="Guardar Cambios",
                command=self.guardar_edicion,
                fg_color="#4CC9F0",
                hover_color="#3AA8C9"
            ).pack(fill="x", pady=5)
            
            ctk.CTkButton(
                botones_frame,
                text="❌ Cancelar",
                command=self.cancelar_edicion,
                fg_color="transparent",
                hover_color="#2a2a2a"
            ).pack(fill="x", pady=5)
        else:
            ctk.CTkButton(
                botones_frame,
                text="Agregar Producto",
                command=self.agregar_producto,
                fg_color="#4CC9F0",
                hover_color="#3AA8C9"
            ).pack(fill="x", pady=5)
        
        if hasattr(self, 'producto_editando'):
            producto = self.producto_editando
            self.nombre_entry.insert(0, producto['nombre'])
            self.descripcion_entry.insert(0, producto['descripcion'])
            self.precio_entry.insert(0, str(producto['precio']))
            self.stock_entry.insert(0, str(producto['stock']))
            self.codigo_barras_entry.insert(0, producto.get('codigo_barras', ''))
    
    def generar_codigo_automatico(self):
        """Genera y coloca un código de barras automático en el campo"""
        codigo = self.generar_codigo_barras()
        self.codigo_barras_entry.delete(0, 'end')
        self.codigo_barras_entry.insert(0, codigo)
    
    def crear_lista_productos(self):
        """Crea la lista de productos"""
        list_header = ctk.CTkFrame(self.list_frame, fg_color="transparent")
        list_header.pack(fill="x", pady=(0, 10))
        
        ctk.CTkLabel(
            list_header,
            text="Lista de Productos",
            font=("Arial", 16, "bold")
        ).pack(side="left")
        
        self.lista_container = ctk.CTkScrollableFrame(
            self.list_frame,
            fg_color="transparent"
        )
        self.lista_container.pack(fill="both", expand=True)
    
    def actualizar_lista(self):
        """Actualiza la lista de productos mostrando todos"""
        for widget in self.lista_container.winfo_children():
            widget.destroy()

        self.contador_label.configure(text=f"({len(self.productos)} productos)")

        if not self.productos:
            no_results_frame = ctk.CTkFrame(self.lista_container, fg_color="transparent")
            no_results_frame.pack(expand=True, pady=50)

            ctk.CTkLabel(
                no_results_frame,
                text="No hay productos en el inventario",
                font=("Arial", 14),
                text_color="gray"
            ).pack()
            return

        for producto in self.productos:
            product_frame = ctk.CTkFrame(
                self.lista_container,
                fg_color="#1a1a1a",
                corner_radius=8
            )
            product_frame.pack(fill="x", pady=5)

            info_frame = ctk.CTkFrame(product_frame, fg_color="transparent")
            info_frame.pack(fill="x", padx=15, pady=10)
            info_frame.grid_columnconfigure(0, weight=1)

            nombre_precio_frame = ctk.CTkFrame(info_frame, fg_color="transparent")
            nombre_precio_frame.grid(row=0, column=0, sticky="w")

            ctk.CTkLabel(
                nombre_precio_frame,
                text=producto['nombre'],
                font=("Arial", 14, "bold")
            ).pack(side="left")

            ctk.CTkLabel(
                nombre_precio_frame,
                text=f"${producto['precio']:.2f}",
                font=("Arial", 12),
                text_color="#4CC9F0"
            ).pack(side="left", padx=(10, 0))

            ctk.CTkLabel(
                info_frame,
                text=producto['descripcion'],
                font=("Arial", 11),
                text_color="gray"
            ).grid(row=1, column=0, sticky="w", pady=(2, 0))

            codigo_barras = producto.get('codigo_barras', 'Sin código')
            ctk.CTkLabel(
                info_frame,
                text=f"📊 Código: {codigo_barras}",
                font=("Arial", 10),
                text_color="#FFA726"
            ).grid(row=2, column=0, sticky="w", pady=(2, 0))

            stock_color = "#FF6B6B" if producto['stock'] == 0 else "#4CC9F0" if producto['stock'] < 5 else "#51C26F"
            ctk.CTkLabel(
                info_frame,
                text=f"Stock: {producto['stock']}",
                font=("Arial", 11, "bold"),
                text_color=stock_color
            ).grid(row=3, column=0, sticky="w", pady=(5, 0))

            actions_frame = ctk.CTkFrame(info_frame, fg_color="transparent")
            actions_frame.grid(row=0, column=1, rowspan=4, sticky="e")

            ctk.CTkButton(
                actions_frame,
                text="📜",
                width=35,
                height=35,
                command=lambda p=producto: self.editar_producto(p)
            ).pack(side="left", padx=2)

            ctk.CTkButton(
                actions_frame,
                text="⛔",
                width=35,
                height=35,
                fg_color="#FF6B6B",
                hover_color="#E55A5A",
                command=lambda p=producto: self.eliminar_producto(p)
            ).pack(side="left", padx=2)
    
    def agregar_producto(self):
        nombre = self.nombre_entry.get().strip()
        descripcion = self.descripcion_entry.get().strip()
        precio = self.precio_entry.get().strip()
        stock = self.stock_entry.get().strip()
        codigo_barras = self.codigo_barras_entry.get().strip()
        
        if not nombre:
            messagebox.showerror("Error", "El nombre es obligatorio")
            return
        
        if codigo_barras:
            if len(codigo_barras) != 13 or not codigo_barras.isdigit():
                messagebox.showerror("Error", "El código de barras debe tener exactamente 13 dígitos")
                return
            
            if any(p.get('codigo_barras') == codigo_barras for p in self.productos):
                messagebox.showerror("Error", "El código de barras ya existe")
                return
        else:
            codigo_barras = self.generar_codigo_barras()
        
        try:
            precio = float(precio) if precio else 0.0
            if precio < 0:
                raise ValueError("El precio no puede ser negativo")
        except ValueError:
            messagebox.showerror("Error", "El precio debe ser un número válido")
            return
        
        try:
            stock = int(stock) if stock else 0
            if stock < 0:
                raise ValueError("El stock no puede ser negativo")
        except ValueError:
            messagebox.showerror("Error", "El stock debe ser un número entero válido")
            return
        
        nuevo_producto = {
            'id': len(self.productos) + 1,
            'nombre': nombre,
            'descripcion': descripcion,
            'precio': precio,
            'stock': stock,
            'codigo_barras': codigo_barras
        }
        
        self.productos.append(nuevo_producto)
        self.guardar_productos()
        self.actualizar_lista() 
        self.limpiar_formulario()
        
        messagebox.showinfo("Éxito", f"Producto agregado correctamente\nCódigo: {codigo_barras}")
    
    def editar_producto(self, producto):
        self.producto_editando = producto
        self.crear_formulario()
    
    def guardar_edicion(self):
        nombre = self.nombre_entry.get().strip()
        descripcion = self.descripcion_entry.get().strip()
        precio = self.precio_entry.get().strip()
        stock = self.stock_entry.get().strip()
        codigo_barras = self.codigo_barras_entry.get().strip()
        
        if not nombre:
            messagebox.showerror("Error", "El nombre es obligatorio")
            return
        
        if codigo_barras:
            if len(codigo_barras) != 13 or not codigo_barras.isdigit():
                messagebox.showerror("Error", "El código de barras debe tener exactamente 13 dígitos")
                return
            
            if any(p.get('codigo_barras') == codigo_barras and p['id'] != self.producto_editando['id'] for p in self.productos):
                messagebox.showerror("Error", "El código de barras ya existe en otro producto")
                return
        else:
            codigo_barras = self.producto_editando.get('codigo_barras', self.generar_codigo_barras())
        
        try:
            precio = float(precio) if precio else 0.0
            if precio < 0:
                raise ValueError("El precio no puede ser negativo")
        except ValueError:
            messagebox.showerror("Error", "El precio debe ser un número válido")
            return
        
        try:
            stock = int(stock) if stock else 0
            if stock < 0:
                raise ValueError("El stock no puede ser negativo")
        except ValueError:
            messagebox.showerror("Error", "El stock debe ser un número entero válido")
            return
        
        self.producto_editando.update({
            'nombre': nombre,
            'descripcion': descripcion,
            'precio': precio,
            'stock': stock,
            'codigo_barras': codigo_barras
        })
        
        self.guardar_productos()
        self.actualizar_lista()
        self.cancelar_edicion()
        
        messagebox.showinfo("Éxito", "Producto actualizado correctamente")
    
    def cancelar_edicion(self):
        if hasattr(self, 'producto_editando'):
            del self.producto_editando
        self.crear_formulario()
    
    def eliminar_producto(self, producto):
        respuesta = messagebox.askyesno(
            "Confirmar eliminación",
            f"¿Estás seguro de que quieres eliminar el producto '{producto['nombre']}'?"
        )
        
        if respuesta:
            self.productos = [p for p in self.productos if p['id'] != producto['id']]
            self.guardar_productos()
            self.actualizar_lista()
            messagebox.showinfo("Éxito", "Producto eliminado correctamente")
    
    def limpiar_formulario(self):
        self.nombre_entry.delete(0, 'end')
        self.descripcion_entry.delete(0, 'end')
        self.precio_entry.delete(0, 'end')
        self.stock_entry.delete(0, 'end')
        self.codigo_barras_entry.delete(0, 'end')
        self.nombre_entry.focus()

    def mostrar_formulario_agregar(self):
        if hasattr(self, 'producto_editando'):
            del self.producto_editando
        self.crear_formulario()
        self.limpiar_busqueda()
    
    def mostrar_lector_codigo(self):
        dialogo = ctk.CTkInputDialog(
            text="Ingresa el código de barras a buscar:",
            title="🔍 Buscar por Código de Barras"
        )
        codigo = dialogo.get_input()
        
        if codigo:
            self.search_entry.delete(0, 'end')
            self.search_entry.insert(0, codigo)
            self.buscar_productos()

    def buscar_por_codigo(self, codigo):
        for producto in self.productos:
            if producto.get('codigo_barras') == codigo:
                return producto
        return None