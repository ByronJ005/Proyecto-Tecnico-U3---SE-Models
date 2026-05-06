from django.db import models
from django.contrib.auth.models import User
from django.core.exceptions import ValidationError
from decimal import Decimal
from datetime import datetime
from .patterns import BilleteraObservable
from .security import AES256GCMCipher


class Ciudad(models.Model):
    """Modelo para las ciudades  AAA """
    nombre = models.CharField(max_length=100, unique=True)
    
    class Meta:
        db_table = 'ciudades'
        verbose_name = 'Ciudad'
        verbose_name_plural = 'Ciudades'
        ordering = ['nombre']
    
    def __str__(self):
        return self.nombre


class Ruta(models.Model):
    """Modelo para las rutas entre ciudades"""
    origen = models.ForeignKey(
        Ciudad,
        on_delete=models.CASCADE,
        related_name='rutas_origen'
    )
    destino = models.ForeignKey(
        Ciudad,
        on_delete=models.CASCADE,
        related_name='rutas_destino'
    )
    duracion_horas = models.DecimalField(max_digits=5, decimal_places=2)
    
    class Meta:
        db_table = 'rutas'
        verbose_name = 'Ruta'
        verbose_name_plural = 'Rutas'
        unique_together = [['origen', 'destino']]
        ordering = ['origen__nombre', 'destino__nombre']
    
    def __str__(self):
        return f"{self.origen.nombre} → {self.destino.nombre}"
    
    def clean(self):
        from django.core.exceptions import ValidationError
        if self.origen_id == self.destino_id:
            raise ValidationError('La ciudad de origen y destino no pueden ser iguales')
        if self.duracion_horas <= 0:
            raise ValidationError('La duración debe ser mayor a 0')


class RutaCooperativa(models.Model):
    """Modelo intermedio para la relación muchos a muchos entre Cooperativa y Ruta"""
    cooperativa = models.ForeignKey('Cooperativa', on_delete=models.CASCADE)
    ruta = models.ForeignKey('Ruta', on_delete=models.CASCADE)
    precio = models.DecimalField(max_digits=10, decimal_places=2)
    
    class Meta:
        db_table = 'ruta_cooperativa'
        unique_together = [['cooperativa', 'ruta']]
        verbose_name = 'Ruta Cooperativa'
        verbose_name_plural = 'Rutas Cooperativas'
    
    def __str__(self):
        return f"{self.cooperativa.nombre} - {self.ruta} - {self.precio} Bs"


class Cooperativa(models.Model):
    """Modelo para las cooperativas de transporte"""
    nombre = models.CharField(max_length=150, unique=True)
    url_sitio = models.URLField(max_length=255)
    telefono_contacto = models.CharField(max_length=20)
    activa = models.BooleanField(default=True)
    rutas = models.ManyToManyField(Ruta, through=RutaCooperativa, related_name='cooperativas')
    
    class Meta:
        db_table = 'cooperativas'
        verbose_name = 'Cooperativa'
        verbose_name_plural = 'Cooperativas'
        ordering = ['nombre']
    
    def __str__(self):
        return self.nombre


# ========== PATRÓN ACCOUNT: Gestión de Billetera del Usuario ==========
class Usuario(models.Model):
    """Modelo para usuarios del sistema - Patrón Account
    
    Campos cifrados con AES-256-GCM (salt aleatorio para cada cifrado):
    - cedula
    - telefono
    - email
    
    Contraseña hasheada con Argon2id (almacenada en User.password)
    """
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='usuario_perfil')
    nombre = models.CharField(max_length=150)
    apellido = models.CharField(max_length=150)
    # Campos cifrados con AES-256-GCM
    cedula_cifrada = models.TextField(unique=False, null=True)  # No unique en BD por cifrado
    telefono_cifrado = models.TextField(null=True)  # No unique en BD por cifrado
    email_cifrado = models.TextField(unique=False, null=True)  # No unique en BD por cifrado
    es_admin = models.BooleanField(default=False)
    fecha_registro = models.DateTimeField(auto_now_add=True)
    
    # Variables temporales para almacenar valores descifrados
    _cedula_cache = None
    _telefono_cache = None
    _email_cache = None
    
    class Meta:
        db_table = 'usuarios'
        verbose_name = 'Usuario'
        verbose_name_plural = 'Usuarios'
        ordering = ['apellido', 'nombre']
    
    def __str__(self):
        return f"{self.nombre} {self.apellido}"
    
    # ========== PROPIEDADES PARA CIFRADO/DESCIFRADO ==========
    @property
    def cedula(self):
        """Descifrar cédula al acceder"""
        if self._cedula_cache is None and self.cedula_cifrada:
            try:
                self._cedula_cache = AES256GCMCipher.decrypt(self.cedula_cifrada)
            except Exception as e:
                print(f"Error al descifrar cédula: {e}")
                return None
        return self._cedula_cache
    
    @cedula.setter
    def cedula(self, value):
        """Cifrar cédula al asignar"""
        self._cedula_cache = value
        if value:
            self.cedula_cifrada = AES256GCMCipher.encrypt(str(value))
    
    @property
    def telefono(self):
        """Descifrar teléfono al acceder"""
        if self._telefono_cache is None and self.telefono_cifrado:
            try:
                self._telefono_cache = AES256GCMCipher.decrypt(self.telefono_cifrado)
            except Exception as e:
                print(f"Error al descifrar teléfono: {e}")
                return None
        return self._telefono_cache
    
    @telefono.setter
    def telefono(self, value):
        """Cifrar teléfono al asignar"""
        self._telefono_cache = value
        if value:
            self.telefono_cifrado = AES256GCMCipher.encrypt(str(value))
    
    @property
    def email(self):
        """Descifrar email al acceder"""
        if self._email_cache is None and self.email_cifrado:
            try:
                self._email_cache = AES256GCMCipher.decrypt(self.email_cifrado)
            except Exception as e:
                print(f"Error al descifrar email: {e}")
                return None
        return self._email_cache
    
    @email.setter
    def email(self, value):
        """Cifrar email al asignar"""
        self._email_cache = value
        if value:
            self.email_cifrado = AES256GCMCipher.encrypt(str(value))
    
    def __init__(self, *args, **kwargs):
        """Inicializar modelo y descifrar valores si existen"""
        super().__init__(*args, **kwargs)
        # Limpiar cache al inicializar
        self._cedula_cache = None
        self._telefono_cache = None
        self._email_cache = None


class BilleteraUsuario(BilleteraObservable, models.Model):
    """Modelo para billetera del usuario - Patrón Account + Observer"""
    usuario = models.OneToOneField(Usuario, on_delete=models.CASCADE, related_name='billetera')
    saldo = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)
    fecha_creacion = models.DateTimeField(auto_now_add=True)
    fecha_actualizacion = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'billeteras_usuario'
        verbose_name = 'Billetera Usuario'
        verbose_name_plural = 'Billeteras Usuario'
    
    def __str__(self):
        return f"Billetera de {self.usuario.nombre} - Saldo: {self.saldo} Bs"
    
    def __init__(self, *args, **kwargs):
        """Inicializar billetera con observadores"""
        models.Model.__init__(self, *args, **kwargs)
        # Solo inicializar observadores si la instancia ya existe en BD
        if self.pk:
            BilleteraObservable.__init__(self)
    
    def debitar(self, monto, concepto="Débito"):
        """Debitar de la billetera - Patrón Account"""
        if monto <= 0:
            raise ValidationError("El monto debe ser mayor a 0")
        if self.saldo < monto:
            raise ValidationError("Saldo insuficiente")
        
        self.saldo -= Decimal(str(monto))
        self.save()
        
        # Notificar a observadores usando el patrón Observer de patterns.py
        if hasattr(self, '_observers'):
            self.notificar_transaccion('DEBITO', monto, concepto, self.saldo)
        
        return self.saldo
    
    def acreditar(self, monto, concepto="Crédito"):
        """Acreditar a la billetera - Patrón Account"""
        if monto <= 0:
            raise ValidationError("El monto debe ser mayor a 0")
        
        self.saldo += Decimal(str(monto))
        self.save()
        
        # Notificar a observadores usando el patrón Observer de patterns.py
        if hasattr(self, '_observers'):
            self.notificar_transaccion('CREDITO', monto, concepto, self.saldo)
        
        return self.saldo


# ========== GESTIÓN DE BUSES Y ASIENTOS ==========
class Bus(models.Model):
    """Modelo para buses de las cooperativas"""
    cooperativa = models.ForeignKey(Cooperativa, on_delete=models.CASCADE, related_name='buses')
    numero_bus = models.CharField(max_length=20)
    placa = models.CharField(max_length=20, unique=True)
    capacidad_asientos = models.IntegerField(default=40)
    activo = models.BooleanField(default=True)
    
    class Meta:
        db_table = 'buses'
        verbose_name = 'Bus'
        verbose_name_plural = 'Buses'
        unique_together = [['cooperativa', 'numero_bus']]
        ordering = ['cooperativa__nombre', 'numero_bus']
    
    def __str__(self):
        return f"Bus {self.numero_bus} - {self.cooperativa.nombre}"
    
    def save(self, *args, **kwargs):
        """Al crear el bus, generar automáticamente sus asientos"""
        is_new = self.pk is None
        super().save(*args, **kwargs)
        
        if is_new:
            # Crear asientos automáticamente
            for numero in range(1, self.capacidad_asientos + 1):
                Asiento.objects.create(
                    bus=self,
                    numero_asiento=numero
                )


class Asiento(models.Model):
    """Modelo para asientos de un bus"""
    bus = models.ForeignKey(Bus, on_delete=models.CASCADE, related_name='asientos')
    numero_asiento = models.IntegerField()
    
    class Meta:
        db_table = 'asientos'
        verbose_name = 'Asiento'
        verbose_name_plural = 'Asientos'
        unique_together = [['bus', 'numero_asiento']]
        ordering = ['bus', 'numero_asiento']
    
    def __str__(self):
        return f"Asiento {self.numero_asiento} - {self.bus}"


# ========== GESTIÓN DE TURNOS ==========
class Turno(models.Model):
    """Modelo para turnos de viaje"""
    bus = models.ForeignKey(Bus, on_delete=models.CASCADE, related_name='turnos')
    ruta_cooperativa = models.ForeignKey('RutaCooperativa', on_delete=models.CASCADE, related_name='turnos')
    fecha_salida = models.DateTimeField()
    hora_salida = models.TimeField()
    activo = models.BooleanField(default=True)
    
    class Meta:
        db_table = 'turnos'
        verbose_name = 'Turno'
        verbose_name_plural = 'Turnos'
        ordering = ['fecha_salida', 'hora_salida']
    
    def __str__(self):
        return f"Turno {self.bus} - {self.ruta_cooperativa.ruta} - {self.fecha_salida}"
    
    def asientos_disponibles(self):
        """Obtener asientos disponibles para este turno - Patrón Resource Allocation"""
        asientos_ocupados = PasajeConfirmado.objects.filter(
            turno=self
        ).values_list('asiento_id', flat=True)
        
        return Asiento.objects.filter(
            bus=self.bus
        ).exclude(id__in=asientos_ocupados)
    
    def asientos_solicitados(self):
        """Obtener asientos en estado solicitado - Patrón Resource Allocation"""
        return PasajeSolicitado.objects.filter(
            turno=self,
            estado='PENDIENTE'
        ).values_list('asiento_id', flat=True)


# ========== PATRÓN RESOURCE ALLOCATION: Gestión de Asientos ==========
class PasajeSolicitado(models.Model):
    """Modelo para pasajes solicitados - Patrón Resource Allocation"""
    ESTADOS = [
        ('PENDIENTE', 'Pendiente'),
        ('CONFIRMADO', 'Confirmado'),
        ('CANCELADO', 'Cancelado'),
        ('EXPIRADO', 'Expirado')
    ]
    
    usuario = models.ForeignKey(Usuario, on_delete=models.CASCADE, related_name='pasajes_solicitados')
    turno = models.ForeignKey(Turno, on_delete=models.CASCADE, related_name='pasajes_solicitados')
    asiento = models.ForeignKey(Asiento, on_delete=models.CASCADE, related_name='pasajes_solicitados')
    estado = models.CharField(max_length=20, choices=ESTADOS, default='PENDIENTE')
    fecha_solicitud = models.DateTimeField(auto_now_add=True)
    precio = models.DecimalField(max_digits=10, decimal_places=2)
    
    class Meta:
        db_table = 'pasajes_solicitados'
        verbose_name = 'Pasaje Solicitado'
        verbose_name_plural = 'Pasajes Solicitados'
        ordering = ['-fecha_solicitud']
    
    def __str__(self):
        return f"Solicitud {self.id} - {self.usuario} - Asiento {self.asiento.numero_asiento}"
    
    def confirmar_pasaje(self):
        """Confirmar pasaje y crear PasajeConfirmado - Patrón Resource Allocation"""
        if self.estado != 'PENDIENTE':
            raise ValidationError("Solo se pueden confirmar pasajes pendientes")
        
        # Verificar que el asiento esté disponible
        if PasajeConfirmado.objects.filter(turno=self.turno, asiento=self.asiento).exists():
            raise ValidationError("El asiento ya está ocupado")
        
        # Debitar de la billetera
        self.usuario.billetera.debitar(self.precio, f"Pago pasaje - Asiento {self.asiento.numero_asiento}")
        
        # Crear pasaje confirmado
        pasaje_confirmado = PasajeConfirmado.objects.create(
            usuario=self.usuario,
            turno=self.turno,
            asiento=self.asiento,
            precio=self.precio
        )
        
        # Cambiar estado de la solicitud
        self.estado = 'CONFIRMADO'
        self.save()
        
        # Crear contrato de viaje
        ContratoViaje.objects.create(
            pasaje_confirmado=pasaje_confirmado,
            usuario=self.usuario,
            cooperativa=self.turno.bus.cooperativa
        )
        
        return pasaje_confirmado


class PasajeConfirmado(models.Model):
    """Modelo para pasajes confirmados - Patrón Resource Allocation"""
    usuario = models.ForeignKey(Usuario, on_delete=models.CASCADE, related_name='pasajes_confirmados')
    turno = models.ForeignKey(Turno, on_delete=models.CASCADE, related_name='pasajes_confirmados')
    asiento = models.ForeignKey(Asiento, on_delete=models.CASCADE, related_name='pasajes_confirmados')
    precio = models.DecimalField(max_digits=10, decimal_places=2)
    fecha_confirmacion = models.DateTimeField(auto_now_add=True)
    codigo_reserva = models.CharField(max_length=20, unique=True, blank=True)
    
    class Meta:
        db_table = 'pasajes_confirmados'
        verbose_name = 'Pasaje Confirmado'
        verbose_name_plural = 'Pasajes Confirmados'
        unique_together = [['turno', 'asiento']]
        ordering = ['-fecha_confirmacion']
    
    def __str__(self):
        return f"Pasaje {self.codigo_reserva} - {self.usuario}"
    
    def save(self, *args, **kwargs):
        """Generar código de reserva único"""
        if not self.codigo_reserva:
            import random
            import string
            self.codigo_reserva = ''.join(random.choices(string.ascii_uppercase + string.digits, k=10))
        super().save(*args, **kwargs)


# ========== PATRÓN CONTRACT: Contrato de Viaje ==========
class ContratoViaje(models.Model):
    """Modelo para contratos de viaje - Patrón Contract"""
    ESTADOS = [
        ('ACTIVO', 'Activo'),
        ('COMPLETADO', 'Completado'),
        ('CANCELADO', 'Cancelado')
    ]
    
    pasaje_confirmado = models.OneToOneField(PasajeConfirmado, on_delete=models.CASCADE, related_name='contrato')
    usuario = models.ForeignKey(Usuario, on_delete=models.CASCADE, related_name='contratos')
    cooperativa = models.ForeignKey(Cooperativa, on_delete=models.CASCADE, related_name='contratos')
    fecha_creacion = models.DateTimeField(auto_now_add=True)
    estado = models.CharField(max_length=20, choices=ESTADOS, default='ACTIVO')
    terminos_aceptados = models.BooleanField(default=True)
    
    class Meta:
        db_table = 'contratos_viaje'
        verbose_name = 'Contrato de Viaje'
        verbose_name_plural = 'Contratos de Viaje'
        ordering = ['-fecha_creacion']
    
    def __str__(self):
        return f"Contrato {self.id} - {self.usuario} - {self.cooperativa}"


# ========== PATRÓN OBSERVER: Notificaciones ==========
class NotificacionUsuario(models.Model):
    """Modelo para notificaciones a usuarios - Patrón Observer"""
    TIPOS = [
        ('TRANSACCION', 'Transacción'),
        ('RESERVA', 'Reserva'),
        ('SISTEMA', 'Sistema')
    ]
    
    usuario = models.ForeignKey(Usuario, on_delete=models.CASCADE, related_name='notificaciones')
    tipo = models.CharField(max_length=20, choices=TIPOS)
    titulo = models.CharField(max_length=200)
    mensaje = models.TextField()
    leida = models.BooleanField(default=False)
    fecha_creacion = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        db_table = 'notificaciones_usuario'
        verbose_name = 'Notificación'
        verbose_name_plural = 'Notificaciones'
        ordering = ['-fecha_creacion']
    
    def __str__(self):
        return f"{self.tipo} - {self.usuario} - {self.titulo}"
    
    def marcar_como_leida(self):
        """Marcar notificación como leída"""
        self.leida = True
        self.save()

