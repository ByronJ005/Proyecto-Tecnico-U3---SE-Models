# Sistema de Gestión de Transporte - Documentación Completa

## 📋 Descripción del Proyecto

Sistema integral de gestión de transporte que implementa patrones de diseño y análisis para la administración de cooperativas, rutas, buses y reservas de pasajes.

### ✨ Características Principales

#### Backend (Django REST Framework)
- **Gestión completa de entidades**: Ciudades, Rutas, Cooperativas, Buses, Turnos
- **Sistema de usuarios y billeteras**: Con transacciones de crédito/débito
- **Reserva de pasajes**: Con selección de asientos y pago integrado
- **Notificaciones en tiempo real**: Sistema de alertas para usuarios

#### Frontend (Vue.js 3)
- **Dashboard de Administrador**: Gestión de rutas, cooperativas, buses y turnos
- **Dashboard de Pasajero**: Búsqueda y reserva de viajes, notificaciones
- **Interfaz moderna**: Diseño responsivo con gradientes y animaciones
- **Integración climática**: Información del clima del destino

## 🎨 Patrones Implementados

### Patrones de Análisis

1. **Account Pattern** (`BilleteraUsuario`)
   - Gestión de saldo de usuarios
   - Métodos `acreditar()` y `debitar()`
   - Control de transacciones financieras

2. **Resource Allocation** (`PasajeSolicitado`, `PasajeConfirmado`)
   - Asignación de asientos en buses
   - Control de disponibilidad en tiempo real
   - Gestión de recursos limitados (asientos)

3. **Contract Pattern** (`ContratoViaje`)
   - Contratos entre usuario y cooperativa
   - Generados automáticamente al confirmar pago
   - Estados: Activo, Completado, Cancelado

### Patrones de Diseño

1. **Singleton** (`DatabaseConfigManager`)
   - Gestión centralizada de configuración de BD
   - Única instancia en toda la aplicación
   - Thread-safe con Lock

2. **Adapter** (`WeatherAPIAdapter`)
   - Conversión de temperatura Fahrenheit → Celsius
   - Adaptación de API externa al formato interno
   - Ubicación: `transporte/patterns.py`

3. **Observer** (`BilleteraUsuario` → `NotificacionUsuario`)
   - Notificaciones automáticas en cambios de billetera
   - Implementado en métodos `acreditar()` y `debitar()`
   - Observadores notificados en tiempo real

## 🚀 Instalación y Configuración

### Requisitos Previos
- Python 3.8+
- Node.js 16+
- npm o yarn

### Backend (Django)

```bash
# Navegar a la carpeta backend
cd backend

# Crear entorno virtual (opcional pero recomendado)
python -m venv venv
# Windows:
venv\Scripts\activate
# Linux/Mac:
source venv/bin/activate

# Instalar dependencias
pip install -r requirements.txt

# Crear migraciones
python manage.py makemigrations

# Aplicar migraciones
python manage.py migrate

# Cargar datos de prueba
python manage.py shell < init_data_completo.py

# Iniciar servidor
python manage.py runserver
```

El backend estará disponible en `http://localhost:8000`

### Frontend (Vue.js)

```bash
# Navegar a la carpeta frontend
cd frontend

# Instalar dependencias
npm install

# Iniciar servidor de desarrollo
npm run dev
```

El frontend estará disponible en `http://localhost:5173`

## 📱 Uso del Sistema

### Acceso a Dashboards

#### Panel Administrador
- URL: `http://localhost:5173/admin/rutas`
- **Funcionalidades**:
  - Gestionar Rutas: Crear rutas entre ciudades con duración
  - Gestionar Cooperativas: Asignar rutas y definir precios
  - Gestionar Buses: Registrar flota con asientos automáticos
  - Gestionar Turnos: Programar horarios de viaje

#### Dashboard Pasajero
- URL: `http://localhost:5173/pasajero/reservas`
- **Funcionalidades**:
  - Buscar Viajes: Por origen, destino y fecha
  - Ver Clima: Información climática del destino (Patrón Adapter)
  - Seleccionar Asientos: Interfaz visual de asientos disponibles
  - Confirmar Pago: Descuento automático de billetera
  - Ver Notificaciones: Alertas de transacciones (Patrón Observer)

### Credenciales de Prueba

**Administrador:**
- Usuario: `admin`
- Password: `admin123`
- Saldo inicial: 5000 Bs

**Pasajero:**
- Usuario: `pasajero1`
- Password: `pass123`
- Saldo inicial: 1000 Bs

## 🔧 Estructura del Proyecto

```
web_app/
├── backend/
│   ├── transporte/
│   │   ├── models.py          # Modelos con patrones implementados
│   │   ├── serializers.py     # Serializers REST
│   │   ├── views.py           # ViewSets y lógica de negocio
│   │   ├── urls.py            # Rutas del API
│   │   └── patterns.py        # Patrones Singleton y Adapter
│   ├── manage.py
│   └── init_data_completo.py  # Script de datos de prueba
│
├── frontend/
│   ├── src/
│   │   ├── views/
│   │   │   ├── admin/         # Vistas de administrador
│   │   │   │   ├── AdminDashboard.vue
│   │   │   │   ├── RutasAdmin.vue
│   │   │   │   ├── CooperativasAdmin.vue
│   │   │   │   ├── BusesAdmin.vue
│   │   │   │   └── TurnosAdmin.vue
│   │   │   ├── pasajero/      # Vistas de pasajero
│   │   │   │   ├── PasajeroDashboard.vue
│   │   │   │   ├── ReservasPage.vue
│   │   │   │   └── NotificacionesPage.vue
│   │   │   └── HomePageNew.vue
│   │   ├── router/
│   │   │   └── index.js       # Configuración de rutas
│   │   ├── api.js             # Cliente API
│   │   └── styles/
│   │       └── admin-common.css
│   └── package.json
│
└── README_COMPLETO.md
```

## 🎯 Endpoints Principales del API

### Ciudades
- `GET /api/ciudades/` - Listar todas
- `GET /api/ciudades/{id}/clima/` - **Obtener clima (Patrón Adapter)**

### Rutas
- `GET /api/rutas/` - Listar todas
- `POST /api/rutas/` - Crear nueva
- `PUT /api/rutas/{id}/` - Actualizar
- `DELETE /api/rutas/{id}/` - Eliminar

### Cooperativas
- `GET /api/cooperativas/` - Listar todas
- `POST /api/cooperativas/` - Crear nueva

### Buses
- `GET /api/buses/` - Listar todos
- `POST /api/buses/` - Crear nuevo (crea asientos automáticamente)

### Turnos
- `GET /api/turnos/` - Listar todos
- `POST /api/turnos/buscar/` - **Buscar turnos por origen/destino/fecha**
- `GET /api/turnos/{id}/asientos/` - Ver asientos disponibles

### Reservas
- `POST /api/reservas/crear/` - **Crear reserva completa**
  - Aplica: Resource Allocation, Account, Contract, Observer

### Billeteras
- `POST /api/billeteras/{id}/acreditar/` - **Acreditar saldo (Patrón Account + Observer)**
- `POST /api/billeteras/{id}/debitar/` - **Debitar saldo (Patrón Account + Observer)**

### Notificaciones
- `GET /api/notificaciones/?usuario_id={id}` - **Listar notificaciones (Patrón Observer)**
- `POST /api/notificaciones/{id}/marcar-leida/` - Marcar como leída
- `POST /api/notificaciones/marcar-todas-leidas/` - Marcar todas

### Configuración
- `GET /api/config/database/` - **Config de BD (Patrón Singleton)**

## 🔍 Ejemplos de Uso

### 1. Buscar Viajes (Pasajero)
```javascript
// Frontend: ReservasPage.vue
const buscarTurnos = async () => {
  const res = await turnosAPI.buscar({
    origen_id: 1,    // Quito
    destino_id: 2,   // Guayaquil
    fecha: '2026-02-15'
  })
  // Retorna turnos agrupados por cooperativa
}
```

### 2. Ver Clima del Destino (Patrón Adapter)
```javascript
// Frontend: ReservasPage.vue
const mostrarClima = async () => {
  const res = await ciudadesAPI.getClima(ciudadId)
  // Backend convierte Fahrenheit → Celsius
  // Retorna: { temperature: 20, unit: 'Celsius', original: { temperature: 68, unit: 'Fahrenheit' } }
}
```

### 3. Crear Reserva Completa
```javascript
// Frontend: ReservasPage.vue
const confirmarPago = async () => {
  const res = await reservasAPI.crear({
    usuario_id: 1,
    turno_id: 5,
    asientos_ids: [10, 11, 12]  // Máximo 4 asientos
  })
  // Backend ejecuta:
  // 1. Verifica disponibilidad (Resource Allocation)
  // 2. Debita de billetera (Account Pattern)
  // 3. Crea pasajes confirmados
  // 4. Genera contrato (Contract Pattern)
  // 5. Envía notificación (Observer Pattern)
}
```

### 4. Acreditar Billetera (Observer + Account)
```javascript
// Frontend
const acreditar = async () => {
  const res = await billeterasAPI.acreditar(billeteraId, {
    monto: 500.00,
    concepto: 'Recarga de saldo'
  })
  // Backend automáticamente:
  // 1. Actualiza saldo (Account)
  // 2. Crea notificación (Observer)
}
```

## 📊 Modelo de Datos

### Entidades Principales

1. **Usuario** - Usuarios del sistema (admin o pasajero)
2. **BilleteraUsuario** - Cuenta de saldo del usuario
3. **Ciudad** - Ciudades disponibles
4. **Ruta** - Conexiones entre ciudades
5. **Cooperativa** - Empresas de transporte
6. **RutaCooperativa** - Relación con precio
7. **Bus** - Vehículos de las cooperativas
8. **Asiento** - Asientos de cada bus
9. **Turno** - Horarios de viaje
10. **PasajeSolicitado** - Solicitudes pendientes
11. **PasajeConfirmado** - Reservas confirmadas
12. **ContratoViaje** - Contratos generados
13. **NotificacionUsuario** - Alertas del sistema

## 🐛 Solución de Problemas

### El backend no inicia
```bash
# Verificar que las migraciones estén aplicadas
python manage.py migrate

# Revisar errores en consola
python manage.py check
```

### El frontend no conecta con el backend
- Verificar que el backend esté corriendo en `http://localhost:8000`
- Revisar configuración de CORS en `backend/settings.py`
- Verificar que la URL en `frontend/src/api.js` sea correcta

### No aparecen datos
```bash
# Ejecutar script de datos de prueba
cd backend
python manage.py shell < init_data_completo.py
```

## 📝 Notas Importantes

1. **Autenticación**: Actualmente el sistema usa IDs fijos (usuario_id=1 para pasajero). En producción, implementar autenticación JWT o session-based.

2. **Patrones Observable**: Las notificaciones se crean automáticamente al cambiar el saldo de la billetera. No requiere intervención manual.

3. **Asientos**: Se crean automáticamente al registrar un bus según la capacidad especificada.

4. **Clima**: La API de clima es simulada. Para producción, integrar con OpenWeatherMap u otra API real.

5. **Singleton**: El DatabaseConfigManager garantiza una única instancia de configuración en todo el sistema.

## 🎓 Patrones Educativos

Este proyecto fue diseñado con fines educativos para demostrar la implementación práctica de:
- ✅ Patrones de análisis (Account, Resource Allocation, Contract)
- ✅ Patrones de diseño (Singleton, Adapter, Observer)
- ✅ Arquitectura REST
- ✅ Separación Frontend/Backend
- ✅ Gestión de estado y transacciones

## 📧 Soporte

Para cualquier consulta sobre la implementación de los patrones o funcionamiento del sistema, revisar el código fuente con comentarios detallados en:
- `backend/transporte/models.py` - Patrones de análisis
- `backend/transporte/patterns.py` - Patrones de diseño
- `backend/transporte/views.py` - Lógica de negocio

---

**Desarrollado como proyecto académico para Ingeniería de Software - 2026**
