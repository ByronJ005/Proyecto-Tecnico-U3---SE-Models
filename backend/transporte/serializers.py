"""
Serializers para el API REST
Convierte modelos Django a JSON y viceversa
"""
from rest_framework import serializers
from django.contrib.auth.models import User
from .models import (
    Ciudad, Ruta, Cooperativa, RutaCooperativa,
    Usuario, BilleteraUsuario, Bus, Asiento, Turno,
    PasajeSolicitado, PasajeConfirmado, ContratoViaje, NotificacionUsuario
)


class CiudadSerializer(serializers.ModelSerializer):
    """Serializer para el modelo Ciudad"""
    
    class Meta:
        model = Ciudad
        fields = ['id', 'nombre']


class RutaSerializer(serializers.ModelSerializer):
    """Serializer para el modelo Ruta"""
    origen_nombre = serializers.CharField(source='origen.nombre', read_only=True)
    destino_nombre = serializers.CharField(source='destino.nombre', read_only=True)
    
    class Meta:
        model = Ruta
        fields = [
            'id', 
            'origen', 
            'origen_nombre', 
            'destino', 
            'destino_nombre', 
            'duracion_horas'
        ]
    
    def validate(self, data):
        """Validaciones personalizadas"""
        # Validar que origen y destino sean diferentes
        if data.get('origen') == data.get('destino'):
            raise serializers.ValidationError(
                "La ciudad de origen y destino no pueden ser iguales"
            )
        
        # Validar duración
        if data.get('duracion_horas') and data['duracion_horas'] <= 0:
            raise serializers.ValidationError(
                "La duración debe ser mayor a 0"
            )
        
        # Validar ruta duplicada (solo en creación)
        if not self.instance:
            if Ruta.objects.filter(
                origen=data.get('origen'),
                destino=data.get('destino')
            ).exists():
                raise serializers.ValidationError(
                    f"Ya existe una ruta de {data['origen'].nombre} a {data['destino'].nombre}"
                )
        
        return data


class RutaCooperativaSimpleSerializer(serializers.ModelSerializer):
    """Serializer para RutaCooperativa con detalles de ruta"""
    ruta_id = serializers.IntegerField(source='ruta.id', read_only=True)
    origen_nombre = serializers.CharField(source='ruta.origen.nombre', read_only=True)
    destino_nombre = serializers.CharField(source='ruta.destino.nombre', read_only=True)
    duracion_horas = serializers.DecimalField(source='ruta.duracion_horas', max_digits=4, decimal_places=2, read_only=True)
    
    class Meta:
        model = RutaCooperativa
        fields = ['id', 'ruta_id', 'origen_nombre', 'destino_nombre', 'duracion_horas', 'precio']
        read_only_fields = ['id']


class CooperativaSerializer(serializers.ModelSerializer):
    """Serializer para el modelo Cooperativa"""
    rutas_precios = RutaCooperativaSimpleSerializer(source='rutacooperativa_set', many=True, read_only=True)
    
    class Meta:
        model = Cooperativa
        fields = [
            'id',
            'nombre',
            'url_sitio',
            'telefono_contacto',
            'activa',
            'rutas_precios'
        ]
    
    def validate_nombre(self, value):
        """Validar nombre único"""
        # En actualización, excluir la instancia actual
        queryset = Cooperativa.objects.filter(nombre=value)
        if self.instance:
            queryset = queryset.exclude(pk=self.instance.pk)
        
        if queryset.exists():
            raise serializers.ValidationError(
                f"La cooperativa '{value}' ya está registrada"
            )
        return value


# ========== SERIALIZERS PARA USUARIOS Y BILLETERA ==========
class UserSerializer(serializers.ModelSerializer):
    """Serializer para el modelo User de Django"""
    
    class Meta:
        model = User
        fields = ['id', 'username', 'email', 'first_name', 'last_name']
        read_only_fields = ['id']


class UsuarioSerializer(serializers.ModelSerializer):
    """Serializer para el modelo Usuario - Campos sensibles cifrados en BD"""
    user_info = UserSerializer(source='user', read_only=True)
    saldo_billetera = serializers.DecimalField(
        source='billetera.saldo',
        max_digits=10,
        decimal_places=2,
        read_only=True
    )
    # Campos descifrados (gracias a las propiedades @property en modelo)
    cedula = serializers.CharField(max_length=20)
    telefono = serializers.CharField(max_length=20)
    email = serializers.EmailField()
    
    class Meta:
        model = Usuario
        fields = [
            'id', 'user', 'user_info', 'nombre', 'apellido', 
            'cedula', 'telefono', 'email', 'es_admin', 
            'fecha_registro', 'saldo_billetera'
        ]
        read_only_fields = ['id', 'fecha_registro']
    
    def create(self, validated_data):
        """Crear usuario - Los campos cifrados se manejan automáticamente"""
        return super().create(validated_data)


class BilleteraUsuarioSerializer(serializers.ModelSerializer):
    """Serializer para el modelo BilleteraUsuario"""
    usuario_nombre = serializers.CharField(source='usuario.nombre', read_only=True)
    usuario_apellido = serializers.CharField(source='usuario.apellido', read_only=True)
    
    class Meta:
        model = BilleteraUsuario
        fields = [
            'id', 'usuario', 'usuario_nombre', 'usuario_apellido',
            'saldo', 'fecha_creacion', 'fecha_actualizacion'
        ]
        read_only_fields = ['id', 'fecha_creacion', 'fecha_actualizacion']


class TransaccionBilleteraSerializer(serializers.Serializer):
    """Serializer para transacciones de billetera"""
    monto = serializers.DecimalField(max_digits=10, decimal_places=2, min_value=0.01)
    concepto = serializers.CharField(max_length=200, required=False, default="Transacción")


# ========== SERIALIZERS PARA BUSES Y ASIENTOS ==========
class AsientoSerializer(serializers.ModelSerializer):
    """Serializer para el modelo Asiento"""
    ocupado = serializers.SerializerMethodField()
    
    class Meta:
        model = Asiento
        fields = ['id', 'bus', 'numero_asiento', 'ocupado']
        read_only_fields = ['id']
    
    def get_ocupado(self, obj):
        """Verificar si el asiento está ocupado en un turno específico"""
        turno_id = self.context.get('turno_id')
        if turno_id:
            return PasajeConfirmado.objects.filter(
                turno_id=turno_id,
                asiento=obj
            ).exists()
        return False


class BusSerializer(serializers.ModelSerializer):
    """Serializer para el modelo Bus"""
    cooperativa_nombre = serializers.CharField(source='cooperativa.nombre', read_only=True)
    asientos_count = serializers.SerializerMethodField()
    
    class Meta:
        model = Bus
        fields = [
            'id', 'cooperativa', 'cooperativa_nombre', 'numero_bus',
            'placa', 'capacidad_asientos', 'activo', 'asientos_count'
        ]
        read_only_fields = ['id']
    
    def get_asientos_count(self, obj):
        """Contar asientos del bus"""
        return obj.asientos.count()


class BusDetalleSerializer(BusSerializer):
    """Serializer detallado para Bus con sus asientos"""
    asientos = AsientoSerializer(many=True, read_only=True)
    
    class Meta(BusSerializer.Meta):
        fields = BusSerializer.Meta.fields + ['asientos']


# ========== SERIALIZERS PARA RUTAS Y COOPERATIVAS EXTENDIDO ==========
class RutaCooperativaSerializer(serializers.ModelSerializer):
    """Serializer para el modelo RutaCooperativa"""
    ruta_detalle = RutaSerializer(source='ruta', read_only=True)
    cooperativa_nombre = serializers.CharField(source='cooperativa.nombre', read_only=True)
    
    class Meta:
        model = RutaCooperativa
        fields = [
            'id', 'cooperativa', 'cooperativa_nombre', 
            'ruta', 'ruta_detalle', 'precio'
        ]


# ========== SERIALIZERS PARA TURNOS ==========
class TurnoSerializer(serializers.ModelSerializer):
    """Serializer para el modelo Turno"""
    bus_info = BusSerializer(source='bus', read_only=True)
    ruta_cooperativa_info = RutaCooperativaSerializer(source='ruta_cooperativa', read_only=True)
    asientos_disponibles_count = serializers.SerializerMethodField()
    asientos_ocupados_count = serializers.SerializerMethodField()
    
    class Meta:
        model = Turno
        fields = [
            'id', 'bus', 'bus_info', 'ruta_cooperativa', 'ruta_cooperativa_info',
            'fecha_salida', 'hora_salida', 'activo',
            'asientos_disponibles_count', 'asientos_ocupados_count'
        ]
        read_only_fields = ['id']
    
    def get_asientos_disponibles_count(self, obj):
        """Contar asientos disponibles"""
        return obj.asientos_disponibles().count()
    
    def get_asientos_ocupados_count(self, obj):
        """Contar asientos ocupados"""
        return PasajeConfirmado.objects.filter(turno=obj).count()


class TurnoDetalleSerializer(TurnoSerializer):
    """Serializer detallado de Turno con información de asientos"""
    asientos = serializers.SerializerMethodField()
    
    class Meta(TurnoSerializer.Meta):
        fields = TurnoSerializer.Meta.fields + ['asientos']
    
    def get_asientos(self, obj):
        """Obtener todos los asientos con su estado"""
        asientos = obj.bus.asientos.all()
        serializer = AsientoSerializer(
            asientos,
            many=True,
            context={'turno_id': obj.id}
        )
        return serializer.data


# ========== SERIALIZERS PARA PASAJES ==========
class PasajeSolicitadoSerializer(serializers.ModelSerializer):
    """Serializer para el modelo PasajeSolicitado"""
    usuario_info = UsuarioSerializer(source='usuario', read_only=True)
    turno_info = TurnoSerializer(source='turno', read_only=True)
    asiento_numero = serializers.IntegerField(source='asiento.numero_asiento', read_only=True)
    
    class Meta:
        model = PasajeSolicitado
        fields = [
            'id', 'usuario', 'usuario_info', 'turno', 'turno_info',
            'asiento', 'asiento_numero', 'estado', 'fecha_solicitud', 'precio'
        ]
        read_only_fields = ['id', 'fecha_solicitud', 'estado']


class PasajeConfirmadoSerializer(serializers.ModelSerializer):
    """Serializer para el modelo PasajeConfirmado"""
    usuario_info = UsuarioSerializer(source='usuario', read_only=True)
    turno_info = TurnoSerializer(source='turno', read_only=True)
    asiento_numero = serializers.IntegerField(source='asiento.numero_asiento', read_only=True)
    contrato_id = serializers.IntegerField(source='contrato.id', read_only=True)
    
    class Meta:
        model = PasajeConfirmado
        fields = [
            'id', 'usuario', 'usuario_info', 'turno', 'turno_info',
            'asiento', 'asiento_numero', 'precio', 'fecha_confirmacion',
            'codigo_reserva', 'contrato_id'
        ]
        read_only_fields = ['id', 'fecha_confirmacion', 'codigo_reserva']


# ========== SERIALIZERS PARA CONTRATOS ==========
class ContratoViajeSerializer(serializers.ModelSerializer):
    """Serializer para el modelo ContratoViaje"""
    pasaje_info = PasajeConfirmadoSerializer(source='pasaje_confirmado', read_only=True)
    usuario_info = UsuarioSerializer(source='usuario', read_only=True)
    cooperativa_nombre = serializers.CharField(source='cooperativa.nombre', read_only=True)
    
    class Meta:
        model = ContratoViaje
        fields = [
            'id', 'pasaje_confirmado', 'pasaje_info', 'usuario', 'usuario_info',
            'cooperativa', 'cooperativa_nombre', 'fecha_creacion',
            'estado', 'terminos_aceptados'
        ]
        read_only_fields = ['id', 'fecha_creacion']


# ========== SERIALIZERS PARA NOTIFICACIONES ==========
class NotificacionUsuarioSerializer(serializers.ModelSerializer):
    """Serializer para el modelo NotificacionUsuario"""
    
    class Meta:
        model = NotificacionUsuario
        fields = [
            'id', 'usuario', 'tipo', 'titulo', 'mensaje',
            'leida', 'fecha_creacion'
        ]
        read_only_fields = ['id', 'fecha_creacion']


# ========== SERIALIZERS PARA BÚSQUEDA DE TURNOS ==========
class BusquedaTurnosSerializer(serializers.Serializer):
    """Serializer para búsqueda de turnos disponibles"""
    origen_id = serializers.IntegerField()
    destino_id = serializers.IntegerField()
    fecha = serializers.DateField()
    
    def validate(self, data):
        """Validar que origen y destino sean diferentes"""
        if data['origen_id'] == data['destino_id']:
            raise serializers.ValidationError(
                "El origen y destino deben ser diferentes"
            )
        return data


# ========== SERIALIZERS PARA CREACIÓN DE RESERVA ==========
class CrearReservaSerializer(serializers.Serializer):
    """Serializer para crear una reserva (múltiples asientos)"""
    turno_id = serializers.IntegerField()
    asientos_ids = serializers.ListField(
        child=serializers.IntegerField(),
        min_length=1,
        max_length=4
    )
    
    def validate_asientos_ids(self, value):
        """Validar que no haya duplicados"""
        if len(value) != len(set(value)):
            raise serializers.ValidationError("No se pueden seleccionar asientos duplicados")
        return value

        representation['rutas'] = representation.pop('rutas_detalle')
        # Eliminar rutas_ids de la salida
        representation.pop('rutas_ids', None)
        return representation
