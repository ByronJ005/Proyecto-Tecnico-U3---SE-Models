"""
Script de inicialización de ciudades
Equivalente al init_ciudades.py de Flask
"""
import os
import django

# Configurar Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'backend.settings')
django.setup()

from transporte.models import Ciudad


def init_ciudades():
    """Inicializa las ciudades en la base de datos"""
    ciudades = [
        'Loja',
        'Quito',
        'Guayaquil',
        'Cuenca',
        'Machala',
        'Ambato',
        'Riobamba',
        'Manta',
        'Portoviejo',
        'Santo Domingo',
        'Esmeraldas',
        'Ibarra',
        'Latacunga',
        'Tulcán',
        'Babahoyo'
    ]
    
    for nombre_ciudad in ciudades:
        ciudad, created = Ciudad.objects.get_or_create(nombre=nombre_ciudad)
        if created:
            print(f'✓ Ciudad creada: {nombre_ciudad}')
        else:
            print(f'- Ciudad ya existe: {nombre_ciudad}')
    
    print(f'\nTotal de ciudades: {Ciudad.objects.count()}')


if __name__ == '__main__':
    print('Inicializando ciudades...\n')
    init_ciudades()
    print('\n¡Listo!')
