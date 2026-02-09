"""
URLs para el API de transporte
"""
from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import (
    CiudadViewSet, RutaViewSet, CooperativaViewSet, RutaCooperativaViewSet,
    UsuarioViewSet, BilleteraUsuarioViewSet,
    BusViewSet, TurnoViewSet,
    PasajeSolicitadoViewSet, PasajeConfirmadoViewSet, ReservaViewSet,
    ContratoViajeViewSet, NotificacionUsuarioViewSet, ConfigViewSet
)

# Crear router para las APIs
router = DefaultRouter()

# APIs principales
router.register(r'ciudades', CiudadViewSet, basename='ciudad')
router.register(r'rutas', RutaViewSet, basename='ruta')
router.register(r'cooperativas', CooperativaViewSet, basename='cooperativa')
router.register(r'rutas-cooperativa', RutaCooperativaViewSet, basename='ruta-cooperativa')

# APIs de usuarios y billetera
router.register(r'usuarios', UsuarioViewSet, basename='usuario')
router.register(r'billeteras', BilleteraUsuarioViewSet, basename='billetera')

# APIs de buses y turnos
router.register(r'buses', BusViewSet, basename='bus')
router.register(r'turnos', TurnoViewSet, basename='turno')

# APIs de pasajes y reservas
router.register(r'pasajes-solicitados', PasajeSolicitadoViewSet, basename='pasaje-solicitado')
router.register(r'pasajes-confirmados', PasajeConfirmadoViewSet, basename='pasaje-confirmado')
router.register(r'reservas', ReservaViewSet, basename='reserva')

# APIs de contratos y notificaciones
router.register(r'contratos', ContratoViajeViewSet, basename='contrato')
router.register(r'notificaciones', NotificacionUsuarioViewSet, basename='notificacion')

# API de configuración (Singleton)
router.register(r'config', ConfigViewSet, basename='config')

urlpatterns = [
    path('', include(router.urls)),
]

