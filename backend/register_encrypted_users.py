"""
Script para registrar dos usuarios y demostrar el cifrado en la BD

Uso:
    python manage.py shell < backend/register_encrypted_users.py

O:
    python manage.py shell
    exec(open('backend/register_encrypted_users.py').read())

Este script:
1. Crea dos usuarios: admin y pasajero
2. Encripta cédula, teléfono y email con AES-256-GCM (salt aleatorio)
3. Hashea contraseña con Argon2id
4. Muestra los valores cifrados en BD vs descifrados en memoria
"""

import os
import sys
from decimal import Decimal
from django.contrib.auth.models import User
from transporte.models import Usuario, Ciudad, BilleteraUsuario
from transporte.security import AES256GCMCipher

print("=" * 80)
print("REGISTRANDO USUARIOS CON CIFRADO AES-256-GCM Y ARGON2ID")
print("=" * 80)

"""
print("\n[1/5] Limpiando datos anteriores...")
try:
    # Obtener IDs de usuarios Django a eliminar
    user_ids = User.objects.filter(username__in=['admin', 'pasajero']).values_list('id', flat=True)
    User.objects.filter(id__in=user_ids).delete()
    print("✓ Usuarios anteriores eliminados")
except Exception as e:
    print(f"⚠ No hay usuarios anteriores o error: {e}")"""

# ============================================================================
# 2. CREAR USUARIOS DJANGO + USUARIOS SISTEMA CON CIFRADO
# ============================================================================
print("\n[2/5] Creando usuarios con campos encriptados...")

# Usuario 1: Administrador
print("\n  Creando: ADMIN")
user_admin = User.objects.create_user(
    username='admin2',
    password='AdminPassword123!',  # Será hasheado con Argon2id
    first_name='Carlos',
    last_name='González',
    email='admin_user@transport.com'
)

usuario_admin = Usuario.objects.create(
    user=user_admin,
    nombre='Carlos',
    apellido='González',
    cedula='0912345678',  # Se cifrará automáticamente
    telefono='+593987654321',  # Se cifrará automáticamente
    email='carlos.gonzalez@transport.com',  # Se cifrará automáticamente
    es_admin=True
)

# Crear billetera para admin
billetera_admin = BilleteraUsuario.objects.create(
    usuario=usuario_admin,
    saldo=Decimal('5000.00')  # NO cifrado
)

print(f"    ✓ Usuario admin creado")
print(f"      - Username: admin")
print(f"      - Nombre: {usuario_admin.nombre} {usuario_admin.apellido}")
print(f"      - Cédula: {usuario_admin.cedula} (DESCIFRADO)")
print(f"      - Teléfono: {usuario_admin.telefono} (DESCIFRADO)")
print(f"      - Email: {usuario_admin.email} (DESCIFRADO)")
print(f"      - Saldo: ${billetera_admin.saldo:.2f} (NO cifrado)")
print(f"      - Contraseña: hasheada con Argon2id")

# Usuario 2: Pasajero
print("\n  Creando: PASAJERO")
user_pasajero = User.objects.create_user(
    username='pasajero2',
    password='PasajeroPassword456!',  # Será hasheado con Argon2id
    first_name='María',
    last_name='Rodríguez',
    email='pasajero_user@transport.com'
)

usuario_pasajero = Usuario.objects.create(
    user=user_pasajero,
    nombre='María',
    apellido='Rodríguez',
    cedula='1012345678',  # Se cifrará automáticamente
    telefono='+593998765432',  # Se cifrará automáticamente
    email='maria.rodriguez@transport.com',  # Se cifrará automáticamente
    es_admin=False
)

# Crear billetera para pasajero
billetera_pasajero = BilleteraUsuario.objects.create(
    usuario=usuario_pasajero,
    saldo=Decimal('150.00')  # NO cifrado
)

print(f"    ✓ Usuario pasajero creado")
print(f"      - Username: pasajero")
print(f"      - Nombre: {usuario_pasajero.nombre} {usuario_pasajero.apellido}")
print(f"      - Cédula: {usuario_pasajero.cedula} (DESCIFRADO)")
print(f"      - Teléfono: {usuario_pasajero.telefono} (DESCIFRADO)")
print(f"      - Email: {usuario_pasajero.email} (DESCIFRADO)")
print(f"      - Saldo: ${billetera_pasajero.saldo:.2f} (NO cifrado)")
print(f"      - Contraseña: hasheada con Argon2id")

# ============================================================================
# 3. MOSTRAR DATOS CIFRADOS EN BD
# ============================================================================
print("\n[3/5] Datos CIFRADOS almacenados en la base de datos:")
print("      (Estos son los valores reales guardados en transporte.db)")

from django.db import connection
cursor = connection.cursor()

# Consulta directa para ver cédula cifrada del admin
cursor.execute("""
    SELECT id, nombre, apellido, cedula_cifrada, telefono_cifrado, email_cifrado 
    FROM usuarios 
    WHERE nombre = 'Carlos'
""")
admin_row = cursor.fetchone()

if admin_row:
    print(f"\n  ADMIN (en BD):")
    print(f"    - ID: {admin_row[0]}")
    print(f"    - Nombre: {admin_row[1]} {admin_row[2]}")
    print(f"    - cedula_cifrada: {admin_row[3][:50]}..." if len(admin_row[3]) > 50 else f"    - cedula_cifrada: {admin_row[3]}")
    print(f"    - telefono_cifrada: {admin_row[4][:50]}..." if len(admin_row[4]) > 50 else f"    - telefono_cifrada: {admin_row[4]}")
    print(f"    - email_cifrada: {admin_row[5][:50]}..." if len(admin_row[5]) > 50 else f"    - email_cifrada: {admin_row[5]}")

# Consulta directa para ver cédula cifrada del pasajero
cursor.execute("""
    SELECT id, nombre, apellido, cedula_cifrada, telefono_cifrada, email_cifrada 
    FROM usuarios 
    WHERE nombre = 'María'
""")
pasajero_row = cursor.fetchone()

if pasajero_row:
    print(f"\n  PASAJERO (en BD):")
    print(f"    - ID: {pasajero_row[0]}")
    print(f"    - Nombre: {pasajero_row[1]} {pasajero_row[2]}")
    print(f"    - cedula_cifrada: {pasajero_row[3][:50]}..." if len(pasajero_row[3]) > 50 else f"    - cedula_cifrada: {pasajero_row[3]}")
    print(f"    - telefono_cifrada: {pasajero_row[4][:50]}..." if len(pasajero_row[4]) > 50 else f"    - telefono_cifrada: {pasajero_row[4]}")
    print(f"    - email_cifrada: {pasajero_row[5][:50]}..." if len(pasajero_row[5]) > 50 else f"    - email_cifrada: {pasajero_row[5]}")

# ============================================================================
# 4. MOSTRAR CONTRASEÑAS HASHEADAS CON ARGON2ID
# ============================================================================
print("\n[4/5] Contraseñas HASHEADAS con Argon2id (en BD):")
print("      (Django User.password, no los passwords originales)")

cursor.execute("""
    SELECT username, password 
    FROM auth_user 
    WHERE username IN ('admin', 'pasajero')
    ORDER BY username
""")

for row in cursor.fetchall():
    username, password_hash = row
    print(f"\n  {username.upper()}:")
    print(f"    - Algoritmo: Argon2id (detectado por prefijo '$argon2')")
    print(f"    - Hash: {password_hash[:70]}..." if len(password_hash) > 70 else f"    - Hash: {password_hash}")
    print(f"    - Salt: Incluido en el hash (aleatorio, se regenera cada vez)")

# ============================================================================
# 5. DEMOSTRAR DESCIFRADO EN MEMORIA
# ============================================================================
print("\n[5/5] Valores DESCIFRADOS en memoria (acceso a través de Django ORM):")
print("      (Usando las propiedades @property del modelo Usuario)")

# Recargar usuarios desde BD
usuario_admin_reload = Usuario.objects.get(nombre='Carlos')
usuario_pasajero_reload = Usuario.objects.get(nombre='María')

print(f"\n  ADMIN (descifrado):")
print(f"    - Cédula: {usuario_admin_reload.cedula}")
print(f"    - Teléfono: {usuario_admin_reload.telefono}")
print(f"    - Email: {usuario_admin_reload.email}")

print(f"\n  PASAJERO (descifrado):")
print(f"    - Cédula: {usuario_pasajero_reload.cedula}")
print(f"    - Teléfono: {usuario_pasajero_reload.telefono}")
print(f"    - Email: {usuario_pasajero_reload.email}")

# ============================================================================
# RESUMEN
# ============================================================================
print("\n" + "=" * 80)
print("RESUMEN DE SEGURIDAD")
print("=" * 80)

print("\n✓ CONTRASEÑAS:")
print("  - Algoritmo: Argon2id (hash adaptativo con salt aleatorio)")
print("  - Resistencia: ~0.5-1 segundo por intento (muy seguro contra fuerza bruta)")
print("  - Verificación: Django.contrib.auth.hashers.Argon2PasswordHasher")

print("\n✓ CÉDULA, TELÉFONO, EMAIL:")
print("  - Cifrado: AES-256-GCM")
print("  - Salt aleatorio: 16 bytes (generado para cada cifrado)")
print("  - Nonce aleatorio: 12 bytes (generado para cada cifrado)")
print("  - KDF: PBKDF2-SHA256 con 100,000 iteraciones")
print("  - Tag de autenticación: 16 bytes (protección contra manipulación)")

print("\n✓ SALDO:")
print("  - Sin cifrar (solo ejemplo, en producción evaluar según regulación)")
print("  - Saldo admin: $5000.00")
print("  - Saldo pasajero: $150.00")

print("\n✓ TRANSMISIÓN (TLS 1.3):")
print("  - Backend: django runserver (HTTP en dev, HTTPS con certificados)")
print("  - Frontend: Vite con HTTPS si existen certificados")
print("  - Proxy: Cambiar a https://localhost:8000 automáticamente")
print("  - Certificados: Auto-generados en ./certs/ (self-signed para dev)")

print("\n✓ LLAVE DE CIFRADO (ENCRYPTION_KEY):")
print(f"  - Fuente: Variable de entorno $ENCRYPTION_KEY")
print(f"  - En desarrollo: Fallback a SECRET_KEY (con advertencia)")
print(f"  - En producción: DEBE estar en variable de entorno o Key Vault")
print(f"  - Rotación: Implementar estrategia de rotación de llaves")

print("\n" + "=" * 80)
print("✓ USUARIOS REGISTRADOS EXITOSAMENTE CON SEGURIDAD IMPLEMENTADA")
print("=" * 80)
print("\nPara probar con la API REST:")
print("  - Admin: username='admin', password='AdminPassword123!'")
print("  - Pasajero: username='pasajero', password='PasajeroPassword456!'")
print("\nPara generar certificados SSL para HTTPS:")
print("  - python generate_certs.py")
