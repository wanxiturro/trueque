import json
import os
from datetime import datetime, timedelta
from src.models.clients import ClientManager

class ReportManager:
    def __init__(self, client_manager):
        self.client_manager = client_manager
    
    def obtener_ventas_por_fecha(self, fecha_inicio, fecha_fin):
        """Obtiene ventas dentro de un rango de fechas"""
        ventas_filtradas = []
        
        for venta in self.client_manager.ventas:
            fecha_venta = datetime.strptime(venta['fecha'], "%Y-%m-%d %H:%M:%S")
            if fecha_inicio <= fecha_venta <= fecha_fin:
                ventas_filtradas.append(venta)
        
        return sorted(ventas_filtradas, key=lambda x: x['fecha'], reverse=True)
    
    def obtener_ventas_hoy(self):
        """Obtiene ventas del día actual"""
        hoy = datetime.now().replace(hour=0, minute=0, second=0, microsecond=0)
        manana = hoy + timedelta(days=1)
        return self.obtener_ventas_por_fecha(hoy, manana)
    
    def obtener_ventas_ayer(self):
        """Obtiene ventas del día anterior"""
        hoy = datetime.now().replace(hour=0, minute=0, second=0, microsecond=0)
        ayer = hoy - timedelta(days=1)
        return self.obtener_ventas_por_fecha(ayer, hoy)
    
    def obtener_ventas_semana(self):
        """Obtiene ventas de la semana actual"""
        hoy = datetime.now()
        inicio_semana = hoy - timedelta(days=hoy.weekday())
        inicio_semana = inicio_semana.replace(hour=0, minute=0, second=0, microsecond=0)
        fin_semana = inicio_semana + timedelta(days=7)
        return self.obtener_ventas_por_fecha(inicio_semana, fin_semana)
    
    def obtener_ventas_mes(self):
        """Obtiene ventas del mes actual"""
        hoy = datetime.now()
        inicio_mes = hoy.replace(day=1, hour=0, minute=0, second=0, microsecond=0)
        if hoy.month == 12:
            fin_mes = hoy.replace(year=hoy.year + 1, month=1, day=1)
        else:
            fin_mes = hoy.replace(month=hoy.month + 1, day=1)
        return self.obtener_ventas_por_fecha(inicio_mes, fin_mes)
    
    def generar_estadisticas(self, ventas):
        """Genera estadísticas de un conjunto de ventas"""
        if not ventas:
            return {
                'total_ventas': 0,
                'total_usd': 0.0,
                'total_bs': 0.0,
                'promedio_venta_usd': 0.0,
                'productos_vendidos': 0,
                'clientes_unicos': 0,
                'venta_mas_alta': 0.0
            }
        
        total_ventas = len(ventas)
        total_usd = sum(venta['total_usd'] for venta in ventas)
        total_bs = sum(venta['total_bs'] for venta in ventas)
        productos_vendidos = sum(sum(item['cantidad'] for item in venta['productos']) for venta in ventas)
        clientes_unicos = len(set(venta['cliente_id'] for venta in ventas if venta['cliente_id']))
        venta_mas_alta = max(venta['total_usd'] for venta in ventas) if ventas else 0.0
        promedio_venta_usd = total_usd / total_ventas if total_ventas > 0 else 0.0
        
        return {
            'total_ventas': total_ventas,
            'total_usd': total_usd,
            'total_bs': total_bs,
            'promedio_venta_usd': promedio_venta_usd,
            'productos_vendidos': productos_vendidos,
            'clientes_unicos': clientes_unicos,
            'venta_mas_alta': venta_mas_alta
        }
    
    def obtener_productos_mas_vendidos(self, ventas, limite=10):
        """Obtiene los productos más vendidos"""
        productos = {}
        
        for venta in ventas:
            for item in venta['productos']:
                producto_id = item['id']
                if producto_id not in productos:
                    productos[producto_id] = {
                        'nombre': item['nombre'],
                        'precio': item['precio'],
                        'cantidad_vendida': 0,
                        'total_usd': 0.0
                    }
                
                productos[producto_id]['cantidad_vendida'] += item['cantidad']
                productos[producto_id]['total_usd'] += item['precio'] * item['cantidad']
        
        # Ordenar por cantidad vendida (descendente)
        productos_ordenados = sorted(
            productos.items(),
            key=lambda x: x[1]['cantidad_vendida'],
            reverse=True
        )
        
        return productos_ordenados[:limite]
    
    def obtener_clientes_top(self, ventas, limite=5):
        """Obtiene los clientes que más compran"""
        clientes = {}
        
        for venta in ventas:
            if venta['cliente_id']:
                cliente_id = venta['cliente_id']
                if cliente_id not in clientes:
                    cliente = self.client_manager.obtener_cliente(cliente_id)
                    if cliente:
                        clientes[cliente_id] = {
                            'nombre': cliente['nombre'],
                            'cedula': cliente['cedula'],
                            'total_compras': 0.0,
                            'cantidad_compras': 0
                        }
                
                if cliente_id in clientes:
                    clientes[cliente_id]['total_compras'] += venta['total_usd']
                    clientes[cliente_id]['cantidad_compras'] += 1
        
        # Ordenar por total gastado (descendente)
        clientes_ordenados = sorted(
            clientes.items(),
            key=lambda x: x[1]['total_compras'],
            reverse=True
        )
        
        return clientes_ordenados[:limite]
    
    # NUEVAS FUNCIONES PARA EL DASHBOARD
    def obtener_estadisticas_dashboard(self):
        """Obtiene estadísticas en tiempo real para el dashboard"""
        # Ventas de hoy
        ventas_hoy = self.obtener_ventas_hoy()
        stats_hoy = self.generar_estadisticas(ventas_hoy)
        
        # Ventas de ayer (para comparación)
        ventas_ayer = self.obtener_ventas_ayer()
        stats_ayer = self.generar_estadisticas(ventas_ayer)
        
        # Productos con stock bajo
        productos_stock_bajo = self.obtener_productos_stock_bajo()
        
        # Total de clientes registrados
        total_clientes = len(self.client_manager.obtener_todos_clientes())
        clientes_con_compras = len([c for c in self.client_manager.obtener_todos_clientes() if c.get('cantidad_compras', 0) > 0])
        
        # Calcular cambios porcentuales vs ayer
        cambio_ventas = self.calcular_cambio_porcentual(stats_ayer['total_ventas'], stats_hoy['total_ventas'])
        cambio_ingresos = self.calcular_cambio_porcentual(stats_ayer['total_usd'], stats_hoy['total_usd'])
        cambio_clientes = self.calcular_cambio_porcentual(total_clientes - 1, total_clientes)  # Simulado
        
        return {
            'ventas_hoy': {
                'cantidad': stats_hoy['total_ventas'],
                'ingreso': stats_hoy['total_usd'],
                'cambio_ventas': cambio_ventas,
                'cambio_ingresos': cambio_ingresos
            },
            'productos': {
                'total': self.obtener_total_productos(),
                'stock_bajo': len(productos_stock_bajo),
                'cambio_productos': 0  # Podríamos trackear esto también
            },
            'clientes': {
                'total': total_clientes,
                'activos': clientes_con_compras,
                'cambio_clientes': cambio_clientes
            },
            'alertas': {
                'stock_bajo': len(productos_stock_bajo),
                'sin_stock': self.obtener_productos_sin_stock()
            },
            'ventas_recientes': ventas_hoy[:5]  # Últimas 5 ventas de hoy
        }
    
    def obtener_total_productos(self):
        """Obtiene el total de productos en inventario"""
        try:
            with open('data/inventario.json', 'r', encoding='utf-8') as f:
                productos = json.load(f)
                return len(productos)
        except:
            return 0
    
    def obtener_productos_stock_bajo(self, limite_stock=5):
        """Obtiene productos con stock bajo"""
        try:
            with open('data/inventario.json', 'r', encoding='utf-8') as f:
                productos = json.load(f)
                return [p for p in productos if 0 < p['stock'] <= limite_stock]
        except:
            return []
    
    def obtener_productos_sin_stock(self):
        """Obtiene productos sin stock"""
        try:
            with open('data/inventario.json', 'r', encoding='utf-8') as f:
                productos = json.load(f)
                return [p for p in productos if p['stock'] == 0]
        except:
            return []
    
    def calcular_cambio_porcentual(self, valor_anterior, valor_actual):
        """Calcula el cambio porcentual entre dos valores"""
        if valor_anterior == 0:
            return 100 if valor_actual > 0 else 0
        return ((valor_actual - valor_anterior) / valor_anterior) * 100
    
    def obtener_tasa_cambio_actual(self):
        """Obtiene la tasa de cambio actual (simulada o de una API)"""
        # Por ahora retornamos una tasa fija, pero podríamos conectar con la API
        return 36.0

    # NUEVAS FUNCIONES PARA EL DASHBOARD
    def obtener_estadisticas_dashboard(self):
        """Obtiene estadísticas en tiempo real para el dashboard"""
        # Ventas de hoy
        ventas_hoy = self.obtener_ventas_hoy()
        stats_hoy = self.generar_estadisticas(ventas_hoy)
        
        # Ventas de ayer (para comparación)
        ventas_ayer = self.obtener_ventas_ayer()
        stats_ayer = self.generar_estadisticas(ventas_ayer)
        
        # Productos con stock bajo (con límite más realista)
        productos_stock_bajo = self.obtener_productos_stock_bajo(limite_stock=10)  # Aumentado a 10
        
        # Total de clientes registrados
        total_clientes = len(self.client_manager.obtener_todos_clientes())
        clientes_con_compras = len([c for c in self.client_manager.obtener_todos_clientes() if c.get('cantidad_compras', 0) > 0])
        
        # Calcular cambios porcentuales vs ayer
        cambio_ventas = self.calcular_cambio_porcentual(stats_ayer['total_ventas'], stats_hoy['total_ventas'])
        cambio_ingresos = self.calcular_cambio_porcentual(stats_ayer['total_usd'], stats_hoy['total_usd'])
        
        # Para clientes, usar un cálculo más realista
        clientes_ayer = max(0, total_clientes - 1)  # Simulación mejorada
        cambio_clientes = self.calcular_cambio_porcentual(clientes_ayer, total_clientes)
        
        return {
            'ventas_hoy': {
                'cantidad': stats_hoy['total_ventas'],
                'ingreso': stats_hoy['total_usd'],
                'cambio_ventas': cambio_ventas,
                'cambio_ingresos': cambio_ingresos
            },
            'productos': {
                'total': self.obtener_total_productos(),
                'stock_bajo': len(productos_stock_bajo),
                'sin_stock': len(self.obtener_productos_sin_stock()),
                'cambio_productos': 0  # Podríamos trackear esto también
            },
            'clientes': {
                'total': total_clientes,
                'activos': clientes_con_compras,
                'cambio_clientes': cambio_clientes
            },
            'alertas': {
                'stock_bajo': len(productos_stock_bajo),
                'sin_stock': len(self.obtener_productos_sin_stock())
            },
            'ventas_recientes': ventas_hoy[:5]  # Últimas 5 ventas de hoy
        }
    
    def obtener_total_productos(self):
        """Obtiene el total de productos en inventario"""
        try:
            with open('data/inventario.json', 'r', encoding='utf-8') as f:
                productos = json.load(f)
                # Filtrar solo productos activos (con stock >= 0)
                productos_activos = [p for p in productos if p.get('stock', 0) >= 0]
                return len(productos_activos)
        except Exception as e:
            print(f"Error cargando productos: {e}")
            return 0
    
    def obtener_productos_stock_bajo(self, limite_stock=10):
        """Obtiene productos con stock bajo (límite aumentado)"""
        try:
            with open('data/inventario.json', 'r', encoding='utf-8') as f:
                productos = json.load(f)
                # Solo productos con stock positivo pero bajo
                return [p for p in productos if 0 < p.get('stock', 0) <= limite_stock]
        except Exception as e:
            print(f"Error cargando productos stock bajo: {e}")
            return []
    
    def obtener_productos_sin_stock(self):
        """Obtiene productos sin stock"""
        try:
            with open('data/inventario.json', 'r', encoding='utf-8') as f:
                productos = json.load(f)
                return [p for p in productos if p.get('stock', 0) == 0]
        except Exception as e:
            print(f"Error cargando productos sin stock: {e}")
            return []
    
    def obtener_productos_con_stock(self):
        """Obtiene productos con stock disponible"""
        try:
            with open('data/inventario.json', 'r', encoding='utf-8') as f:
                productos = json.load(f)
                return [p for p in productos if p.get('stock', 0) > 0]
        except Exception as e:
            print(f"Error cargando productos con stock: {e}")
            return []
    
    def calcular_cambio_porcentual(self, valor_anterior, valor_actual):
        """Calcula el cambio porcentual entre dos valores"""
        if valor_anterior == 0:
            return 100.0 if valor_actual > 0 else 0.0
        cambio = ((valor_actual - valor_anterior) / abs(valor_anterior)) * 100
        return round(cambio, 1)
    
    def obtener_tasa_cambio_actual(self):
        """Obtiene la tasa de cambio actual (simulada o de una API)"""
        # Por ahora retornamos una tasa fija, pero podríamos conectar con la API
        return 36.0
    
    def obtener_resumen_inventario(self):
        """Obtiene un resumen completo del inventario"""
        try:
            with open('data/inventario.json', 'r', encoding='utf-8') as f:
                productos = json.load(f)
                
            total_productos = len(productos)
            sin_stock = len([p for p in productos if p.get('stock', 0) == 0])
            stock_bajo = len([p for p in productos if 0 < p.get('stock', 0) <= 10])
            stock_suficiente = len([p for p in productos if p.get('stock', 0) > 10])
            valor_total_inventario = sum(p.get('precio', 0) * p.get('stock', 0) for p in productos)
            
            return {
                'total_productos': total_productos,
                'sin_stock': sin_stock,
                'stock_bajo': stock_bajo,
                'stock_suficiente': stock_suficiente,
                'valor_total': valor_total_inventario
            }
        except Exception as e:
            print(f"Error obteniendo resumen inventario: {e}")
            return {
                'total_productos': 0,
                'sin_stock': 0,
                'stock_bajo': 0,
                'stock_suficiente': 0,
                'valor_total': 0
            }