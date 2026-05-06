#!/usr/bin/env python
"""
Script para generar certificados SSL autoFirmados (self-signed)
para desarrollo con TLS 1.3

Uso:
    python generate_certs.py

Crea dos archivos en ../certs/:
    - cert.pem (certificado público)
    - key.pem (clave privada)

En producción, usar Let's Encrypt en lugar de self-signed
"""

import os
import subprocess
import sys
from pathlib import Path

def generate_self_signed_cert():
    """Generar certificado SSL autoFirmado con OpenSSL"""
    
    # Crear carpeta de certificados
    certs_dir = Path(__file__).parent.parent / 'certs'
    certs_dir.mkdir(exist_ok=True)
    
    cert_file = certs_dir / 'cert.pem'
    key_file = certs_dir / 'key.pem'
    
    # Si ya existen, preguntar si sobrescribir
    if cert_file.exists() and key_file.exists():
        response = input(
            f"Los certificados ya existen en {certs_dir}. "
            "¿Deseas sobrescribirlos? (s/n): "
        )
        if response.lower() != 's':
            print("Operación cancelada.")
            return
    
    print("Generando certificados SSL autoFirmados con TLS 1.3...")
    print(f"Ubicación: {certs_dir}/")
    
    try:
        # Comando openssl para generar certificado autoFirmado
        # - req: genera request/certificado
        # - -x509: autoFirmado (no necesita CA)
        # - -newkey rsa:4096: RSA 4096 bits (muy seguro)
        # - -nodes: no encriptar clave privada
        # - -out: archivo de certificado
        # - -keyout: archivo de clave privada
        # - -days 365: válido por 1 año
        # - -subj: datos del certificado sin prompt interactivo
        
        cmd = [
            'openssl', 'req', '-x509',
            '-newkey', 'rsa:4096',
            '-nodes',
            '-out', str(cert_file),
            '-keyout', str(key_file),
            '-days', '365',
            '-subj', '/C=EC/ST=Pichincha/L=Quito/O=Development/CN=localhost'
        ]
        
        result = subprocess.run(cmd, capture_output=True, text=True)
        
        if result.returncode == 0:
            print("✓ Certificados generados exitosamente:")
            print(f"  - Clave privada: {key_file}")
            print(f"  - Certificado público: {cert_file}")
            print("\n⚠️  IMPORTANTE:")
            print("  - Estos son certificados autoFirmados para DESARROLLO SOLAMENTE")
            print("  - En PRODUCCIÓN, usar Let's Encrypt o autoridad certificadora real")
            print("  - El navegador mostrará advertencia de seguridad (es normal)")
            print("  - En Chrome/Firefox, hacer clic en 'Avanzado' y 'Proceder'")
            return True
        else:
            print(f"✗ Error al generar certificados:")
            print(f"  {result.stderr}")
            return False
            
    except FileNotFoundError:
        print("✗ OpenSSL no está instalado.")
        print("  En Windows:")
        print("    - Instalar desde: https://slproweb.com/products/Win32OpenSSL.html")
        print("  En macOS:")
        print("    - brew install openssl")
        print("  En Linux:")
        print("    - sudo apt-get install openssl")
        return False
    except Exception as e:
        print(f"✗ Error inesperado: {e}")
        return False

if __name__ == '__main__':
    success = generate_self_signed_cert()
    sys.exit(0 if success else 1)
