# Patrones de Diseño Implementados

Este documento describe los tres patrones de diseño implementados en el sistema de transporte.

---

## 1. Patrón Adapter - Conversión de Temperatura

### 📁 Archivo
`backend/transporte/patterns.py`

### 🎯 Propósito
Convertir la interfaz incompatible de una API externa que retorna temperatura en Fahrenheit a la interfaz esperada por nuestro sistema que trabaja con Celsius.

### 🏗️ Estructura
- **WeatherAPIInterface**: Interfaz objetivo que espera temperatura en Celsius
- **WeatherAPIFahrenheit**: API externa (adaptee) que retorna Fahrenheit
- **WeatherAPIAdapter**: Adapter que realiza la conversión

### 💡 Implementación
```python
class WeatherAPIAdapter(WeatherAPIInterface):
    def __init__(self):
        self.api_fahrenheit = WeatherAPIFahrenheit()
    
    def get_temperature(self, city_name):
        # Obtener temperatura en Fahrenheit
        temp_fahrenheit = self.api_fahrenheit.fetch_temperature(city_name)
        
        # Convertir a Celsius usando: C = (F - 32) × 5/9
        temp_celsius = (temp_fahrenheit - 32) * 5 / 9
        
        return {
            'city': city_name,
            'temperature': round(temp_celsius, 1),
            'unit': 'Celsius'
        }
```

### 🔧 Uso
Endpoint: `GET /api/ciudades/{id}/clima/`

```python
# En views.py
@action(detail=True, methods=['get'])
def obtener_clima(self, request, pk=None):
    ciudad = self.get_object()
    adapter = WeatherAPIAdapter()
    clima = adapter.get_weather_info(ciudad.nombre)
    return Response(clima)
```

### ✅ Beneficios
- Permite integrar APIs externas sin modificar el código cliente
- Convierte automáticamente entre unidades de medida
- Facilita el cambio de proveedores de API sin afectar el sistema

---

## 2. Patrón Observer - Notificaciones de Transacciones

### 📁 Archivo
`backend/transporte/models.py` (clase `BilleteraUsuario` y `NotificacionUsuario`)

### 🎯 Propósito
Notificar automáticamente a los usuarios cuando ocurren cambios en su billetera (débitos o créditos).

### 🏗️ Estructura
- **BilleteraUsuario**: Subject que notifica cambios
- **NotificacionUsuario**: Observer que se crea automáticamente
- **Usuario**: Recibe las notificaciones

### 💡 Implementación
```python
class BilleteraUsuario(models.Model):
    def debitar(self, monto, concepto="Débito"):
        if self.saldo < monto:
            raise ValidationError("Saldo insuficiente")
        
        self.saldo -= Decimal(str(monto))
        self.save()
        
        # Notificar automáticamente (Patrón Observer)
        self._notificar_transaccion('DEBITO', monto, concepto)
        
        return self.saldo
    
    def _notificar_transaccion(self, tipo, monto, concepto):
        """Crear notificación automática"""
        NotificacionUsuario.objects.create(
            usuario=self.usuario,
            tipo='TRANSACCION',
            titulo=f'{tipo} en billetera',
            mensaje=f'{concepto}: {monto} Bs. Nuevo saldo: {self.saldo} Bs',
            leida=False
        )
```

### 🔧 Uso
```python
# Al confirmar un pasaje
billetera = usuario.billetera
billetera.debitar(25.50, "Pago pasaje - Asiento 15")

# Automáticamente crea NotificacionUsuario:
# Tipo: TRANSACCION
# Título: "DEBITO en billetera"
# Mensaje: "Pago pasaje - Asiento 15: 25.50 Bs. Nuevo saldo: 974.50 Bs"
```

### 📱 Endpoints
- `GET /api/notificaciones/` - Listar notificaciones del usuario
- `POST /api/notificaciones/{id}/marcar_leida/` - Marcar como leída
- `POST /api/notificaciones/marcar_todas_leidas/` - Marcar todas como leídas

### ✅ Beneficios
- Desacoplamiento entre billetera y notificaciones
- Historial automático de transacciones
- Fácil agregar más observadores (SMS, email, etc.)

---

## 3. Patrón Singleton - Configuración de Base de Datos

### 📁 Archivo
`backend/transporte/patterns.py`

### 🎯 Propósito
Garantizar una única instancia global de configuración de base de datos en toda la aplicación, con acceso thread-safe.

### 🏗️ Estructura
- **DatabaseConfigManager**: Singleton que gestiona configuración centralizada
- Usa `Lock` para thread-safety
- Implementa lazy initialization

### 💡 Implementación
```python
class DatabaseConfigManager:
    _instance = None
    _lock = Lock()
    
    def __new__(cls):
        if cls._instance is None:
            with cls._lock:  # Thread-safe
                if cls._instance is None:  # Double-checked locking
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
        if cls._instance is None:
            cls._instance = cls()
        return cls._instance
```

### 🔧 Uso
```python
# Obtener instancia única
config = DatabaseConfigManager.get_instance()

# O directamente con el constructor
config1 = DatabaseConfigManager()
config2 = DatabaseConfigManager()

# config1 is config2 → True (misma instancia)

# Obtener configuración
db_name = config.get_config('database_name')
all_config = config.get_config()

# Actualizar configuración
config.update_config('timeout', 60)

# Obtener cadena de conexión
connection_string = config.get_connection_string()
```

### ✅ Beneficios
- Una única fuente de verdad para configuración
- Thread-safe (seguro para ambientes multi-hilo)
- Evita múltiples instancias de configuración
- Centraliza cambios de configuración en runtime

---

## 📊 Diagramas PlantUML

Los diagramas de cada patrón se encuentran en:
- `doc/patterns/adapter-pattern.puml`
- `doc/patterns/observer-pattern.puml`
- `doc/patterns/singleton-pattern.puml`

### Visualizar diagramas
Puedes visualizar los diagramas usando:
1. **VS Code**: Extensión "PlantUML"
2. **Online**: https://www.plantuml.com/plantuml/uml/
3. **Comando**: `java -jar plantuml.jar archivo.puml`

---

## 🔗 Integración en el Sistema

### Flujo de Reserva Completo (Todos los patrones)

1. **Usuario busca viajes** → Frontend consulta `/api/turnos/`
2. **Muestra clima de destino** → Usa **Adapter** para obtener temperatura en Celsius
3. **Selecciona asiento y confirma** → Crea `PasajeSolicitado`
4. **Procesa pago**:
   - Llama `billetera.debitar(precio, concepto)`
   - Se ejecuta el **Observer** que crea `NotificacionUsuario` automáticamente
5. **Configura conexión DB** → Usa **Singleton** para obtener parámetros de conexión

### Endpoints que usan los patrones

| Endpoint | Patrón | Descripción |
|----------|--------|-------------|
| `/api/ciudades/{id}/clima/` | Adapter | Obtiene clima en Celsius |
| `/api/billeteras/{id}/debitar/` | Observer | Crea notificación automática |
| `/api/billeteras/{id}/acreditar/` | Observer | Crea notificación automática |
| `/api/notificaciones/` | Observer | Lista notificaciones creadas |
| Toda la aplicación | Singleton | Usa configuración centralizada |

---

## 📝 Notas de Implementación

### Patrón Adapter
- Simula una API externa con temperaturas hardcodeadas
- En producción, conectaría a OpenWeatherMap u otro servicio
- Fácil cambiar de proveedor cambiando solo el adaptee

### Patrón Observer
- Implementado como notificación automática, no como lista de observadores
- Puede extenderse para agregar más tipos de observadores (email, SMS)
- Notificaciones se almacenan en DB para historial

### Patrón Singleton
- Usa double-checked locking para thread-safety
- Lazy initialization: se crea solo cuando se necesita
- Almacena configuración en memoria para acceso rápido

---

## 🧪 Testing

### Probar Adapter
```bash
curl http://localhost:8000/api/ciudades/1/clima/
```

### Probar Observer
```python
# En Django shell
from transporte.models import Usuario
usuario = Usuario.objects.first()
billetera = usuario.billetera

# Esto crea automáticamente una notificación
billetera.acreditar(100, "Recarga de prueba")

# Verificar
usuario.notificaciones.all()
```

### Probar Singleton
```python
# En Django shell
from transporte.patterns import DatabaseConfigManager

config1 = DatabaseConfigManager()
config2 = DatabaseConfigManager.get_instance()

print(config1 is config2)  # True
print(config1.get_config())
```
