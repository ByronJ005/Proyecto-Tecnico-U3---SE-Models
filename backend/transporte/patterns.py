"""
Implementación de Patrones de Diseño
- Singleton: para gestión de configuración de base de datos
- Adapter: para conversión de temperatura Fahrenheit a Celsius
- Observer: para sistema de notificaciones
"""
import requests
from django.conf import settings
from threading import Lock
from abc import ABC, abstractmethod
from typing import List


# SINGLETON paara Configuración
class DatabaseConfigManager:
    """
    Singleton para gestión centralizada de configuración de base de datos
    Garantiza una única instancia en toda la aplicación
    """
    _instance = None
    _lock = Lock()
    
    def __new__(cls):
        if cls._instance is None:
            with cls._lock:
                if cls._instance is None:
                    cls._instance = super().__new__(cls)
                    cls._instance._initialized = False
        return cls._instance
    
    def __init__(self):
        if self._initialized:
            return
        
        self._initialized = True
        self._config = {
            'database_name': settings.DATABASES['default']['NAME'],
            'engine': settings.DATABASES['default']['ENGINE'],
            'max_connections': 100,
            'timeout': 30,
            'pool_size': 10
        }
    
    @classmethod
    def get_instance(cls):
        """Método para obtener la instancia singleton"""
        if cls._instance is None:
            cls._instance = cls()
        return cls._instance
    
    def get_config(self, key=None):
        """Obtener configuración completa o por clave"""
        if key:
            return self._config.get(key)
        return self._config.copy()
    
    def update_config(self, key, value):
        """Actualizar un valor de configuración"""
        self._config[key] = value
    
    def get_connection_string(self):
        """Obtener cadena de conexión"""
        return f"{self._config['engine']}://{self._config['database_name']}"
    
    def reset_config(self):
        """Resetear configuración a valores por defecto"""
        self.__init__()


# ADAPTER
class WeatherAPIInterface:
    
    def get_temperature(self, city_name):
        """Debe retornar temperatura en Celsius"""
        raise NotImplementedError


class WeatherAPIFahrenheit:
    """API externa que retorna temperatura en Fahrenheit"""
    
    def fetch_temperature(self, city):
        
        # Simulación de temperaturas en Fahrenheit
        mock_temperatures = {
            'Quito': 68.0,
            'Guayaquil': 86.0,
            'Cuenca': 64.4,
            'Manta': 82.4,
            'Loja': 66.2,
            'Ambato': 59.0,
            'Riobamba': 57.2,
            'Ibarra': 70.0,
            'Santo Domingo': 75.2,
            'Machala': 84.2
        }
        
        # Intenta obtener de la API simulada
        return mock_temperatures.get(city, 70.0)  # Por defecto 70°F
    
    def fetch_weather_data(self, city):
        """Datos completos del clima"""
        temp_f = self.fetch_temperature(city)
        return {
            'city': city,
            'temperature': temp_f,
            'unit': 'Fahrenheit',
            'humidity': 65,
            'conditions': 'Partly Cloudy'
        }


class WeatherAPIAdapter(WeatherAPIInterface):
    """Adapter que convierte la API de Fahrenheit a Celsius"""
    
    def __init__(self):
        self.api_fahrenheit = WeatherAPIFahrenheit()
    
    def get_temperature(self, city_name):
        # Obtener temperatura en Fahrenheit de la API
        temp_fahrenheit = self.api_fahrenheit.fetch_temperature(city_name)
        
        # Convertir a Celsius
        temp_celsius = self._convert_to_celsius(temp_fahrenheit)
        
        return {
            'city': city_name,
            'temperature': round(temp_celsius, 1),
            'unit': 'Celsius',
            'original_temperature': temp_fahrenheit,
            'original_unit': 'Fahrenheit'
        }
    
    def get_weather_info(self, city_name):
        # Obtener datos completos de la API
        weather_data = self.api_fahrenheit.fetch_weather_data(city_name)
        
        # Convertir temperatura a Celsius
        temp_celsius = self._convert_to_celsius(weather_data['temperature'])
        
        return {
            'city': city_name,
            'temperature': round(temp_celsius, 1),
            'unit': 'Celsius',
            'humidity': weather_data['humidity'],
            'conditions': weather_data['conditions'],
            'original_data': {
                'temperature': weather_data['temperature'],
                'unit': 'Fahrenheit'
            }
        }
    
    @staticmethod
    def _convert_to_celsius(fahrenheit):
        """C = (F - 32) × 5/9"""
        return (fahrenheit - 32) * 5 / 9


# ========== FUNCIÓN PARA OBTENER CLIMA ==========
def get_weather_for_city(city_name):
    adapter = WeatherAPIAdapter()
    return adapter.get_weather_info(city_name)


# ========== CONFIGURACIÓN GLOBAL SINGLETON ==========
def get_database_config():
    return DatabaseConfigManager.get_instance()


# OBSERVER
class Observer(ABC):
    """Interfaz abstracta para observadores"""
    
    @abstractmethod
    def update(self, subject, event_type: str, data: dict):
        """
        Método llamado cuando el subject notifica un cambio
        
        Args:
            subject: Objeto que genera la notificación
            event_type: Tipo de evento (DEBITO, CREDITO, etc.)
            data: Datos del evento
        """
        pass


class Subject:
    """Clase base para subjects que pueden ser observados"""
    
    def __init__(self):
        self._observers: List[Observer] = []
    
    def attach(self, observer: Observer):
        """Agregar un observador"""
        if observer not in self._observers:
            self._observers.append(observer)
    
    def detach(self, observer: Observer):
        """Eliminar un observador"""
        if observer in self._observers:
            self._observers.remove(observer)
    
    def notify(self, event_type: str, data: dict):
        """Notificar a todos los observadores"""
        for observer in self._observers:
            observer.update(self, event_type, data)


class NotificationObserver(Observer):
    """
    Observador concreto que crea notificaciones en la base de datos
    cuando ocurren eventos en la billetera
    """
    
    def update(self, subject, event_type: str, data: dict):
        """
        Crear notificación en la base de datos
        
        Args:
            subject: BilleteraUsuario que generó el evento
            event_type: 'DEBITO' o 'CREDITO'
            data: {'monto': Decimal, 'concepto': str, 'nuevo_saldo': Decimal}
        """
        # Importar aquí para evitar importación circular
        from .models import NotificacionUsuario
        
        monto = data.get('monto')
        concepto = data.get('concepto', 'Transacción')
        nuevo_saldo = data.get('nuevo_saldo')
        usuario = subject.usuario
        
        # Crear notificación
        NotificacionUsuario.objects.create(
            usuario=usuario,
            tipo='TRANSACCION',
            titulo=f'{event_type} en billetera',
            mensaje=f'{concepto}: {monto} Bs. Nuevo saldo: {nuevo_saldo} Bs',
            leida=False
        )


class BilleteraObservable(Subject):
    """
    Mixin para hacer observable una billetera
    Hereda de Subject para implementar el patrón Observer
    """
    
    def __init__(self, *args, **kwargs):
        super().__init__()
        # Agregar observador de notificaciones por defecto
        self.attach(NotificationObserver())
    
    def notificar_transaccion(self, tipo: str, monto, concepto: str, nuevo_saldo):
        """
        Notificar a todos los observadores sobre una transacción
        
        Args:
            tipo: 'DEBITO' o 'CREDITO'
            monto: Monto de la transacción
            concepto: Descripción de la transacción
            nuevo_saldo: Saldo resultante después de la transacción
        """
        self.notify(tipo, {
            'monto': monto,
            'concepto': concepto,
            'nuevo_saldo': nuevo_saldo
        })
