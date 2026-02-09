from django.contrib import admin
from .models import (
    Ciudad, Ruta, Cooperativa, RutaCooperativa,
    Usuario, BilleteraUsuario, Bus, Asiento, Turno,
    PasajeSolicitado, PasajeConfirmado, ContratoViaje, NotificacionUsuario
)


@admin.register(Ciudad)
class CiudadAdmin(admin.ModelAdmin):
    list_display = ['id', 'nombre']
    search_fields = ['nombre']


@admin.register(Ruta)
class RutaAdmin(admin.ModelAdmin):
    list_display = ['id', 'origen', 'destino', 'duracion_horas']
    list_filter = ['origen', 'destino']
    search_fields = ['origen__nombre', 'destino__nombre']


@admin.register(RutaCooperativa)
class RutaCooperativaAdmin(admin.ModelAdmin):
    list_display = ['id', 'cooperativa', 'ruta', 'precio']
    list_filter = ['cooperativa']
    search_fields = ['cooperativa__nombre', 'ruta__origen__nombre', 'ruta__destino__nombre']


@admin.register(Cooperativa)
class CooperativaAdmin(admin.ModelAdmin):
    list_display = ['id', 'nombre', 'telefono_contacto', 'activa']
    list_filter = ['activa']
    search_fields = ['nombre']
    filter_horizontal = ['rutas']


@admin.register(Usuario)
class UsuarioAdmin(admin.ModelAdmin):
    list_display = ['id', 'nombre', 'apellido', 'cedula', 'email', 'es_admin']
    list_filter = ['es_admin']
    search_fields = ['nombre', 'apellido', 'cedula', 'email']


@admin.register(BilleteraUsuario)
class BilleteraUsuarioAdmin(admin.ModelAdmin):
    list_display = ['id', 'usuario', 'saldo', 'fecha_actualizacion']
    search_fields = ['usuario__nombre', 'usuario__apellido']
    readonly_fields = ['fecha_creacion', 'fecha_actualizacion']


@admin.register(Bus)
class BusAdmin(admin.ModelAdmin):
    list_display = ['id', 'numero_bus', 'placa', 'cooperativa', 'capacidad_asientos', 'activo']
    list_filter = ['cooperativa', 'activo']
    search_fields = ['numero_bus', 'placa', 'cooperativa__nombre']


@admin.register(Asiento)
class AsientoAdmin(admin.ModelAdmin):
    list_display = ['id', 'bus', 'numero_asiento']
    list_filter = ['bus__cooperativa']
    search_fields = ['bus__numero_bus', 'bus__placa']


@admin.register(Turno)
class TurnoAdmin(admin.ModelAdmin):
    list_display = ['id', 'bus', 'ruta_cooperativa', 'fecha_salida', 'hora_salida', 'activo']
    list_filter = ['activo', 'fecha_salida', 'bus__cooperativa']
    search_fields = ['bus__numero_bus', 'ruta_cooperativa__ruta__origen__nombre']
    date_hierarchy = 'fecha_salida'


@admin.register(PasajeSolicitado)
class PasajeSolicitadoAdmin(admin.ModelAdmin):
    list_display = ['id', 'usuario', 'turno', 'asiento', 'estado', 'fecha_solicitud', 'precio']
    list_filter = ['estado', 'fecha_solicitud']
    search_fields = ['usuario__nombre', 'usuario__apellido']
    readonly_fields = ['fecha_solicitud']


@admin.register(PasajeConfirmado)
class PasajeConfirmadoAdmin(admin.ModelAdmin):
    list_display = ['id', 'usuario', 'turno', 'asiento', 'codigo_reserva', 'fecha_confirmacion', 'precio']
    list_filter = ['fecha_confirmacion']
    search_fields = ['usuario__nombre', 'usuario__apellido', 'codigo_reserva']
    readonly_fields = ['fecha_confirmacion', 'codigo_reserva']


@admin.register(ContratoViaje)
class ContratoViajeAdmin(admin.ModelAdmin):
    list_display = ['id', 'usuario', 'cooperativa', 'estado', 'fecha_creacion']
    list_filter = ['estado', 'cooperativa']
    search_fields = ['usuario__nombre', 'usuario__apellido', 'cooperativa__nombre']
    readonly_fields = ['fecha_creacion']


@admin.register(NotificacionUsuario)
class NotificacionUsuarioAdmin(admin.ModelAdmin):
    list_display = ['id', 'usuario', 'tipo', 'titulo', 'leida', 'fecha_creacion']
    list_filter = ['tipo', 'leida', 'fecha_creacion']
    search_fields = ['usuario__nombre', 'usuario__apellido', 'titulo', 'mensaje']
    readonly_fields = ['fecha_creacion']
