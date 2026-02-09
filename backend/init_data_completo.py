"""
Script para inicializar datos de prueba del sistema de transporte
Ejecutar con: python manage.py shell < init_data_completo.py
"""

import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'backend.settings')
django.setup()

from django.contrib.auth.models import User
from django.utils import timezone
from transporte.models import (
    Ciudad, Ruta, Cooperativa, RutaCooperativa,
    Usuario, BilleteraUsuario, Bus, Turno,
    NotificacionUsuario
)
from datetime import datetime, timedelta

print("🚀 Iniciando carga de datos de prueba...")

# Limpiar datos anteriores
print("🗑️  Limpiando datos anteriores...")
NotificacionUsuario.objects.all().delete()
Turno.objects.all().delete()
Bus.objects.all().delete()
RutaCooperativa.objects.all().delete()
Cooperativa.objects.all().delete()
Ruta.objects.all().delete()
BilleteraUsuario.objects.all().delete()
Usuario.objects.all().delete()
User.objects.filter(is_superuser=False).delete()

# 1. Crear ciudades (reutilizando si existen)
print("\n📍 Creando ciudades...")
ciudades_data = [
    'Quito', 'Guayaquil', 'Cuenca', 'Manta', 'Loja',
    'Ambato', 'Riobamba', 'Ibarra', 'Santo Domingo', 'Machala'
]

ciudades = {}
for nombre in ciudades_data:
    ciudad, created = Ciudad.objects.get_or_create(nombre=nombre)
    ciudades[nombre] = ciudad
    if created:
        print(f"  ✓ Ciudad creada: {nombre}")

# 2. Crear usuarios de prueba
print("\n👤 Creando usuarios...")

# Usuario administrador
user_admin = User.objects.create_user(
    username='admin',
    email='admin@transporte.com',
    password='admin123',
    first_name='Admin',
    last_name='Sistema'
)

usuario_admin = Usuario.objects.create(
    user=user_admin,
    nombre='Admin',
    apellido='Sistema',
    cedula='0000000001',
    telefono='0999999999',
    email='admin@transporte.com',
    es_admin=True
)

billetera_admin = BilleteraUsuario.objects.create(
    usuario=usuario_admin,
    saldo=5000.00
)
print(f"  ✓ Usuario Admin creado con billetera de ${billetera_admin.saldo} Bs")

# Usuario pasajero de prueba
user_pasajero = User.objects.create_user(
    username='pasajero1',
    email='pasajero@example.com',
    password='pass123',
    first_name='Juan',
    last_name='Pérez'
)

usuario_pasajero = Usuario.objects.create(
    user=user_pasajero,
    nombre='Juan',
    apellido='Pérez',
    cedula='1234567890',
    telefono='0987654321',
    email='pasajero@example.com',
    es_admin=False
)

billetera_pasajero = BilleteraUsuario.objects.create(
    usuario=usuario_pasajero,
    saldo=150.00
)
print(f"  ✓ Usuario Pasajero creado con billetera de ${billetera_pasajero.saldo} Bs")

# 3. Crear rutas
print("\n🛣️  Creando rutas...")
rutas_data = [
    ('Quito', 'Guayaquil', 8.5),
    ('Quito', 'Cuenca', 7.0),
    ('Quito', 'Manta', 6.5),
    ('Guayaquil', 'Cuenca', 4.5),
    ('Guayaquil', 'Manta', 3.5),
    ('Cuenca', 'Loja', 3.0),
    ('Quito', 'Ambato', 2.5),
    ('Quito', 'Ibarra', 2.0),
]

rutas = []
for origen_nombre, destino_nombre, duracion in rutas_data:
    ruta = Ruta.objects.create(
        origen=ciudades[origen_nombre],
        destino=ciudades[destino_nombre],
        duracion_horas=duracion
    )
    rutas.append(ruta)
    print(f"  ✓ Ruta: {origen_nombre} → {destino_nombre} ({duracion}h)")

# 4. Crear cooperativas
print("\n🚌 Creando cooperativas...")
cooperativas_data = [
    {
        'nombre': 'Trans Esmeraldas',
        'url_sitio': 'https://transesmeraldas.com',
        'telefono': '02-2345678',
        'rutas_precios': {
            0: 25.50,  # Quito-Guayaquil
            1: 22.00,  # Quito-Cuenca
            2: 18.50,  # Quito-Manta
        }
    },
    {
        'nombre': 'Cooperativa Baños',
        'url_sitio': 'https://coopbanos.com',
        'telefono': '03-2741234',
        'rutas_precios': {
            3: 15.00,  # Guayaquil-Cuenca
            4: 12.00,  # Guayaquil-Manta
        }
    },
    {
        'nombre': 'Coop. Loja',
        'url_sitio': 'https://cooploja.com',
        'telefono': '07-2575678',
        'rutas_precios': {
            5: 10.00,  # Cuenca-Loja
            1: 20.00,  # Quito-Cuenca
        }
    },
]

cooperativas = []
for coop_data in cooperativas_data:
    cooperativa = Cooperativa.objects.create(
        nombre=coop_data['nombre'],
        url_sitio=coop_data['url_sitio'],
        telefono_contacto=coop_data['telefono'],
        activa=True
    )
    cooperativas.append(cooperativa)
    print(f"  ✓ Cooperativa: {coop_data['nombre']}")
    
    # Asignar rutas con precios
    for ruta_idx, precio in coop_data['rutas_precios'].items():
        RutaCooperativa.objects.create(
            cooperativa=cooperativa,
            ruta=rutas[ruta_idx],
            precio=precio
        )
        print(f"    - Ruta asignada: {rutas[ruta_idx]} a ${precio} Bs")

# 5. Crear buses
print("\n🚐 Creando buses...")
buses = []
for i, cooperativa in enumerate(cooperativas):
    for j in range(2):  # 2 buses por cooperativa
        bus = Bus.objects.create(
            cooperativa=cooperativa,
            numero_bus=f"{i+1}{j+1}",
            placa=f"ABC-{i+1}{j+1}{i+j}",
            capacidad_asientos=40,
            activo=True
        )
        buses.append(bus)
        print(f"  ✓ Bus {bus.numero_bus} de {cooperativa.nombre} - {bus.asientos.count()} asientos creados")

# 6. Crear turnos
print("\n📅 Creando turnos...")
fecha_base = datetime.now().date() + timedelta(days=1)

turnos_creados = 0
for cooperativa in cooperativas:
    rutas_coop = RutaCooperativa.objects.filter(cooperativa=cooperativa)
    buses_coop = Bus.objects.filter(cooperativa=cooperativa)
    
    for ruta_coop in rutas_coop[:2]:  # Primeras 2 rutas
        for bus in buses_coop:
            for dia in range(3):  # 3 días
                for hora in ['06:00', '10:00', '14:00', '18:00']:
                    fecha = fecha_base + timedelta(days=dia)
                    fecha_hora_naive = datetime.combine(fecha, datetime.strptime(hora, '%H:%M').time())
                    fecha_hora_aware = timezone.make_aware(fecha_hora_naive)
                    Turno.objects.create(
                        bus=bus,
                        ruta_cooperativa=ruta_coop,
                        fecha_salida=fecha_hora_aware,
                        hora_salida=hora,
                        activo=True
                    )
                    turnos_creados += 1

print(f"  ✓ {turnos_creados} turnos creados")

# 7. Crear notificaciones de bienvenida
print("\n🔔 Creando notificaciones de prueba...")
NotificacionUsuario.objects.create(
    usuario=usuario_pasajero,
    tipo='SISTEMA',
    titulo='Bienvenido al Sistema',
    mensaje='Bienvenido al sistema de reservas de transporte. Su billetera tiene un saldo de 1000.00 Bs',
    leida=False
)

NotificacionUsuario.objects.create(
    usuario=usuario_admin,
    tipo='SISTEMA',
    titulo='Panel de Administración',
    mensaje='Bienvenido al panel de administración. Sistema inicializado correctamente.',
    leida=False
)

print("  ✓ Notificaciones creadas")

# Resumen
print("\n" + "="*50)
print("✅ DATOS CARGADOS EXITOSAMENTE")
print("="*50)
print(f"📍 Ciudades: {Ciudad.objects.count()}")
print(f"🛣️  Rutas: {Ruta.objects.count()}")
print(f"🚌 Cooperativas: {Cooperativa.objects.count()}")
print(f"🚐 Buses: {Bus.objects.count()}")
print(f"🪑 Asientos: {sum(bus.asientos.count() for bus in Bus.objects.all())}")
print(f"📅 Turnos: {Turno.objects.count()}")
print(f"👤 Usuarios: {Usuario.objects.count()}")
print(f"💰 Billeteras: {BilleteraUsuario.objects.count()}")
print(f"🔔 Notificaciones: {NotificacionUsuario.objects.count()}")
print("\n" + "="*50)
print("CREDENCIALES DE PRUEBA:")
print("="*50)
print("Admin:")
print("  Usuario: admin")
print("  Password: admin123")
print("\nPasajero:")
print("  Usuario: pasajero1")
print("  Password: pass123")
print("="*50)
