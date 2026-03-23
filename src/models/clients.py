import json
import os
from datetime import datetime

class ClientManager:
    def __init__(self):
        self.data_file = "data/clientes.json"
        self.ventas_file = "data/ventas.json"
        self.clientes = []
        self.ventas = []
        self.cargar_clientes()
        self.cargar_ventas()
    
    def cargar_clientes(self):
        """Carga los clientes desde el archivo JSON"""
        try:
            if os.path.exists(self.data_file):
                with open(self.data_file, 'r', encoding='utf-8') as f:
                    self.clientes = json.load(f)
        except Exception as e:
            print(f"Error cargando clientes: {e}")
            self.clientes = []
    
    def cargar_ventas(self):
        """Carga las ventas desde el archivo JSON"""
        try:
            if os.path.exists(self.ventas_file):
                with open(self.ventas_file, 'r', encoding='utf-8') as f:
                    self.ventas = json.load(f)
        except Exception as e:
            print(f"Error cargando ventas: {e}")
            self.ventas = []
    
    def guardar_clientes(self):
        """Guarda los clientes en el archivo JSON"""
        try:
            os.makedirs("data", exist_ok=True)
            with open(self.data_file, 'w', encoding='utf-8') as f:
                json.dump(self.clientes, f, ensure_ascii=False, indent=2)
            return True
        except Exception as e:
            print(f"Error guardando clientes: {e}")
            return False
    
    def guardar_ventas(self):
        """Guarda las ventas en el archivo JSON"""
        try:
            os.makedirs("data", exist_ok=True)
            with open(self.ventas_file, 'w', encoding='utf-8') as f:
                json.dump(self.ventas, f, ensure_ascii=False, indent=2)
            return True
        except Exception as e:
            print(f"Error guardando ventas: {e}")
            return False
    
    def agregar_cliente(self, nombre, cedula, telefono):
        """Agrega un nuevo cliente"""
        # Verificar si la cédula ya existe
        for cliente in self.clientes:
            if cliente['cedula'] == cedula.strip():
                return None  # Cédula ya existe
        
        nuevo_cliente = {
            'id': len(self.clientes) + 1,
            'nombre': nombre.strip(),
            'cedula': cedula.strip(),
            'telefono': telefono.strip(),
            'fecha_registro': datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            'total_compras': 0,
            'cantidad_compras': 0,
            'ultima_compra': None
        }
        
        self.clientes.append(nuevo_cliente)
        if self.guardar_clientes():
            return nuevo_cliente
        return None
    
    def registrar_venta(self, cliente_id, productos, total_usd, total_bs, tasa_cambio, metodo_pago="efectivo"):
        """Registra una venta en el historial"""
        nueva_venta = {
            'id': len(self.ventas) + 1,
            'cliente_id': cliente_id,
            'fecha': datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            'productos': productos,
            'total_usd': total_usd,
            'total_bs': total_bs,
            'tasa_cambio': tasa_cambio,
            'metodo_pago': metodo_pago  # NUEVO CAMPO
        }
        
        self.ventas.append(nueva_venta)
        
        # Actualizar estadísticas del cliente
        for cliente in self.clientes:
            if cliente['id'] == cliente_id:
                cliente['total_compras'] += total_usd
                cliente['cantidad_compras'] += 1
                cliente['ultima_compra'] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                break
        
        # Guardar ambos archivos
        self.guardar_ventas()
        self.guardar_clientes()
        
        return nueva_venta
    
    def obtener_ventas_cliente(self, cliente_id):
        """Obtiene todas las ventas de un cliente"""
        return [venta for venta in self.ventas if venta['cliente_id'] == cliente_id]
    
    def obtener_cliente(self, cliente_id):
        """Obtiene un cliente por ID"""
        for cliente in self.clientes:
            if cliente['id'] == cliente_id:
                return cliente
        return None
    
    def buscar_clientes(self, texto):
        """Busca clientes por nombre, cédula o teléfono"""
        texto = texto.lower()
        return [
            cliente for cliente in self.clientes
            if (texto in cliente['nombre'].lower() or 
                texto in cliente['cedula'] or 
                texto in cliente['telefono'])
        ]
    
    def obtener_todos_clientes(self):
        """Retorna todos los clientes"""
        return self.clientes
    
    def obtener_estadisticas_cliente(self, cliente_id):
        """Obtiene estadísticas de un cliente"""
        ventas_cliente = self.obtener_ventas_cliente(cliente_id)
        cliente = self.obtener_cliente(cliente_id)
        
        if not cliente:
            return None
        
        return {
            'cliente': cliente,
            'total_ventas': len(ventas_cliente),
            'monto_total_usd': cliente['total_compras'],
            'promedio_compra': cliente['total_compras'] / cliente['cantidad_compras'] if cliente['cantidad_compras'] > 0 else 0,
            'ultima_compra': cliente['ultima_compra'],
            'ventas_recientes': sorted(ventas_cliente, key=lambda x: x['fecha'], reverse=True)[:5]  # Últimas 5 ventas
        }