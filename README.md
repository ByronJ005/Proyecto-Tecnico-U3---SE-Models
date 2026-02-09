# Sistema de Pasajes - Django + Vue.js

Este proyecto convierte la aplicación Flask original a un stack moderno de **Django (backend)** + **Vue.js (frontend)**.

## 📋 Estructura del Proyecto

```
web_app/
├── backend/              # Django Backend (API REST)
│   ├── backend/          # Configuración del proyecto Django
│   │   ├── settings.py   # Configuración principal
│   │   ├── urls.py       # URLs principales
│   │   └── ...
│   ├── transporte/       # App de transporte
│   │   ├── models.py     # Modelos: Ciudad, Ruta, Cooperativa
│   │   ├── serializers.py # Serializers DRF
│   │   ├── views.py      # ViewSets para las APIs
│   │   ├── urls.py       # URLs de la app
│   │   └── admin.py      # Configuración del admin
│   ├── manage.py         # Script de gestión de Django
│   ├── init_ciudades.py  # Script para inicializar ciudades
│   └── requirements.txt  # Dependencias Python
│
└── frontend/             # Vue.js Frontend
    ├── src/
    │   ├── views/        # Componentes de páginas
    │   │   ├── HomePage.vue
    │   │   ├── RutasPage.vue
    │   │   └── CooperativasPage.vue
    │   ├── router/       # Configuración de Vue Router
    │   ├── api.js        # Cliente API Axios
    │   ├── App.vue       # Componente raíz
    │   ├── main.js       # Punto de entrada
    │   └── style.css     # Estilos globales
    ├── index.html        # HTML principal
    ├── package.json      # Dependencias NPM
    └── vite.config.js    # Configuración de Vite
```

## 🚀 Instalación y Configuración

### Backend (Django)

1. **Navegar al directorio del backend:**
   ```bash
   cd backend
   ```

2. **Crear y activar un entorno virtual:**
   ```bash
   python -m venv venv
   
   # Windows
   venv\Scripts\activate
   
   # Linux/Mac
   source venv/bin/activate
   ```

3. **Instalar dependencias:**
   ```bash
   pip install -r requirements.txt
   ```

4. **Ejecutar migraciones:**
   ```bash
   python manage.py makemigrations
   python manage.py migrate
   ```

5. **Inicializar ciudades (opcional):**
   ```bash
   python init_ciudades.py
   ```

6. **Crear superusuario para el admin (opcional):**
   ```bash
   python manage.py createsuperuser
   ```

7. **Iniciar el servidor de desarrollo:**
   ```bash
   python manage.py runserver
   ```
   
   El backend estará disponible en: `http://localhost:8000`
   - API: `http://localhost:8000/api/`
   - Admin: `http://localhost:8000/admin/`

### Frontend (Vue.js)

1. **Navegar al directorio del frontend:**
   ```bash
   cd frontend
   ```

2. **Instalar dependencias:**
   ```bash
   npm install
   ```

3. **Iniciar el servidor de desarrollo:**
   ```bash
   npm run dev
   ```
   
   El frontend estará disponible en: `http://localhost:5173`

## 📡 Endpoints de la API

### Ciudades
- `GET /api/ciudades/` - Listar todas las ciudades
- `GET /api/ciudades/{id}/` - Obtener una ciudad específica

### Rutas
- `GET /api/rutas/` - Listar todas las rutas
- `POST /api/rutas/` - Crear una nueva ruta
- `GET /api/rutas/{id}/` - Obtener una ruta específica
- `PUT /api/rutas/{id}/` - Actualizar una ruta
- `DELETE /api/rutas/{id}/` - Eliminar una ruta

### Cooperativas
- `GET /api/cooperativas/` - Listar todas las cooperativas
- `POST /api/cooperativas/` - Crear una nueva cooperativa
- `GET /api/cooperativas/{id}/` - Obtener una cooperativa específica
- `PUT /api/cooperativas/{id}/` - Actualizar una cooperativa
- `DELETE /api/cooperativas/{id}/` - Eliminar una cooperativa

## 🔧 Tecnologías Utilizadas

### Backend
- **Django 4.2** - Framework web principal
- **Django REST Framework** - Para crear las APIs REST
- **django-cors-headers** - Para manejar CORS con el frontend
- **SQLite** - Base de datos (por defecto)

### Frontend
- **Vue 3** - Framework JavaScript progresivo
- **Vue Router** - Enrutamiento del lado del cliente
- **Axios** - Cliente HTTP para consumir las APIs
- **Vite** - Build tool y servidor de desarrollo

## 📝 Características Principales

### Gestión de Rutas
- Crear, editar y eliminar rutas entre ciudades
- Validación de rutas duplicadas
- Asignación de precios y duración
- Búsqueda y filtrado de rutas

### Gestión de Cooperativas
- CRUD completo de cooperativas
- Asignación de múltiples rutas por cooperativa
- Estado activo/inactivo
- Información de contacto y sitio web
- Visualización de rutas asignadas

## 🔄 Cambios Principales del Proyecto Original

### Backend
- ✅ Migrado de Flask a Django
- ✅ Convertido SQLAlchemy ORM a Django ORM
- ✅ Rutas Flask convertidas a ViewSets de DRF
- ✅ Validaciones mejoradas con serializers
- ✅ CORS configurado para desarrollo

### Frontend
- ✅ Migrado de JavaScript Vanilla a Vue.js 3
- ✅ Componentes reactivos con Composition API
- ✅ Navegación con Vue Router
- ✅ Cliente API centralizado con Axios
- ✅ Estilos CSS mantenidos y mejorados

## 🛠️ Comandos Útiles

### Backend
```bash
# Crear migraciones
python manage.py makemigrations

# Aplicar migraciones
python manage.py migrate

# Iniciar servidor
python manage.py runserver

# Crear superusuario
python manage.py createsuperuser

# Shell de Django
python manage.py shell
```

### Frontend
```bash
# Desarrollo
npm run dev

# Build para producción
npm run build

# Preview de build
npm run preview
```

## 📦 Producción

### Backend
1. Actualizar `SECRET_KEY` en `settings.py`
2. Configurar `DEBUG = False`
3. Actualizar `ALLOWED_HOSTS`
4. Configurar base de datos de producción (PostgreSQL recomendado)
5. Ejecutar `python manage.py collectstatic`

### Frontend
1. Ejecutar `npm run build`
2. Los archivos compilados estarán en `dist/`
3. Servir con cualquier servidor web estático

## 🤝 Contribución

Este proyecto fue convertido desde Flask a Django + Vue.js manteniendo toda la funcionalidad original.

## 📄 Licencia

Proyecto académico - Ciclo 7 - Software Engineering Models

---

**Nota:** Asegúrate de tener Python 3.8+ y Node.js 16+ instalados en tu sistema.
