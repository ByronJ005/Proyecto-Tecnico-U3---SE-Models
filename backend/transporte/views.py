"""
Views para el API REST
Convertido desde Flask a Django REST Framework
"""
from rest_framework import viewsets, status
from rest_framework.response import Response
from rest_framework.decorators import action
from django.db.models import Q, Count
from django.db import transaction
from django.utils import timezone
from datetime import datetime, timedelta

from .models import (
    Ciudad, Ruta, Cooperativa, RutaCooperativa,
    Usuario, BilleteraUsuario, Bus, Asiento, Turno,
    PasajeSolicitado, PasajeConfirmado, ContratoViaje, NotificacionUsuario
)
from .serializers import (
    CiudadSerializer, RutaSerializer, CooperativaSerializer,
    UsuarioSerializer, BilleteraUsuarioSerializer, TransaccionBilleteraSerializer,
    BusSerializer, BusDetalleSerializer, AsientoSerializer,
    TurnoSerializer, TurnoDetalleSerializer,
    PasajeSolicitadoSerializer, PasajeConfirmadoSerializer,
    ContratoViajeSerializer, NotificacionUsuarioSerializer,
    BusquedaTurnosSerializer, CrearReservaSerializer, RutaCooperativaSerializer
)
from .patterns import get_weather_for_city, get_database_config


class CiudadViewSet(viewsets.ReadOnlyModelViewSet):
    """
    ViewSet para ciudades (solo lectura)
    GET /api/ciudades/ - Lista todas las ciudades
    GET /api/ciudades/{id}/ - Obtiene una ciudad
    """
    queryset = Ciudad.objects.all()
    serializer_class = CiudadSerializer
    
    @action(detail=True, methods=['get'], url_path='clima')
    def obtener_clima(self, request, pk=None):
        """
        Obtener información climática de una ciudad
        Implementa el Patrón Adapter para convertir Fahrenheit a Celsius
        GET /api/ciudades/{id}/clima/
        """
        ciudad = self.get_object()
        
        try:
            # Usar el patrón Adapter para obtener clima
            weather_data = get_weather_for_city(ciudad.nombre)
            
            return Response({
                'ciudad': ciudad.nombre,
                'clima': weather_data,
                'mensaje': 'Datos climáticos obtenidos exitosamente'
            })
        except Exception as e:
            return Response(
                {'error': f'Error al obtener datos climáticos: {str(e)}'},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )


class RutaViewSet(viewsets.ModelViewSet):
    """
    ViewSet completo para rutas
    GET /api/rutas/ - Lista todas las rutas
    POST /api/rutas/ - Crea una nueva ruta
    GET /api/rutas/{id}/ - Obtiene una ruta
    PUT /api/rutas/{id}/ - Actualiza una ruta
    DELETE /api/rutas/{id}/ - Elimina una ruta
    """
    queryset = Ruta.objects.select_related('origen', 'destino').all()
    serializer_class = RutaSerializer
    
    def destroy(self, request, *args, **kwargs):
        """Elimina una ruta con validación de cooperativas asociadas"""
        instance = self.get_object()
        
        # Verificar si tiene cooperativas asociadas
        cooperativas_count = instance.cooperativas.count()
        if cooperativas_count > 0:
            return Response(
                {
                    'error': f'No se puede eliminar la ruta. Está asociada a {cooperativas_count} cooperativa(s)'
                },
                status=status.HTTP_409_CONFLICT
            )
        
        self.perform_destroy(instance)
        return Response(
            {'mensaje': 'Ruta eliminada correctamente'},
            status=status.HTTP_200_OK
        )


class CooperativaViewSet(viewsets.ModelViewSet):
    """
    ViewSet completo para cooperativas
    GET /api/cooperativas/ - Lista todas las cooperativas
    POST /api/cooperativas/ - Crea una nueva cooperativa
    GET /api/cooperativas/{id}/ - Obtiene una cooperativa
    PUT /api/cooperativas/{id}/ - Actualiza una cooperativa
    DELETE /api/cooperativas/{id}/ - Elimina una cooperativa
    """
    queryset = Cooperativa.objects.prefetch_related('rutacooperativa_set__ruta__origen', 'rutacooperativa_set__ruta__destino').all()
    serializer_class = CooperativaSerializer
    
    def create(self, request, *args, **kwargs):
        """Crear cooperativa con rutas y precios"""
        # Extraer datos básicos de cooperativa
        cooperativa_data = {
            'nombre': request.data.get('nombre'),
            'url_sitio': request.data.get('url_sitio', ''),
            'telefono_contacto': request.data.get('telefono_contacto', ''),
            'activa': request.data.get('activa', True)
        }
        
        # Crear cooperativa
        serializer = self.get_serializer(data=cooperativa_data)
        serializer.is_valid(raise_exception=True)
        cooperativa = serializer.save()
        
        # Asignar rutas con precios
        rutas_precios = request.data.get('rutas_precios', [])
        for ruta_precio in rutas_precios:
            RutaCooperativa.objects.create(
                cooperativa=cooperativa,
                ruta_id=ruta_precio['ruta_id'],
                precio=ruta_precio['precio']
            )
        
        # Retornar cooperativa con rutas
        return Response(
            self.get_serializer(cooperativa).data,
            status=status.HTTP_201_CREATED
        )
    
    def update(self, request, *args, **kwargs):
        """Actualizar cooperativa con rutas y precios"""
        cooperativa = self.get_object()
        
        # Actualizar datos básicos
        cooperativa_data = {
            'nombre': request.data.get('nombre', cooperativa.nombre),
            'url_sitio': request.data.get('url_sitio', cooperativa.url_sitio),
            'telefono_contacto': request.data.get('telefono_contacto', cooperativa.telefono_contacto),
            'activa': request.data.get('activa', cooperativa.activa)
        }
        
        serializer = self.get_serializer(cooperativa, data=cooperativa_data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        
        # Actualizar rutas y precios si se proporcionan
        if 'rutas_precios' in request.data:
            # Eliminar asignaciones anteriores
            RutaCooperativa.objects.filter(cooperativa=cooperativa).delete()
            
            # Crear nuevas asignaciones
            rutas_precios = request.data.get('rutas_precios', [])
            for ruta_precio in rutas_precios:
                RutaCooperativa.objects.create(
                    cooperativa=cooperativa,
                    ruta_id=ruta_precio['ruta_id'],
                    precio=ruta_precio['precio']
                )
        
        return Response(self.get_serializer(cooperativa).data)
    
    def destroy(self, request, *args, **kwargs):
        """Elimina una cooperativa"""
        instance = self.get_object()
        self.perform_destroy(instance)
        return Response(
            {'mensaje': 'Cooperativa eliminada correctamente'},
            status=status.HTTP_200_OK
        )


# ========== VIEWSETS PARA USUARIOS Y BILLETERA ==========
class UsuarioViewSet(viewsets.ModelViewSet):
    """ViewSet para gestión de usuarios"""
    queryset = Usuario.objects.select_related('user', 'billetera').all()
    serializer_class = UsuarioSerializer
    
    @action(detail=True, methods=['get'])
    def billetera(self, request, pk=None):
        """Obtener información de la billetera del usuario"""
        usuario = self.get_object()
        serializer = BilleteraUsuarioSerializer(usuario.billetera)
        return Response(serializer.data)
    
    @action(detail=True, methods=['get'])
    def notificaciones(self, request, pk=None):
        """Obtener notificaciones del usuario"""
        usuario = self.get_object()
        notificaciones = usuario.notificaciones.all()[:20]
        serializer = NotificacionUsuarioSerializer(notificaciones, many=True)
        return Response(serializer.data)
    
    @action(detail=True, methods=['get'])
    def mis_pasajes(self, request, pk=None):
        """Obtener pasajes confirmados del usuario"""
        usuario = self.get_object()
        pasajes = usuario.pasajes_confirmados.select_related(
            'turno', 'asiento', 'turno__bus', 'turno__ruta_cooperativa'
        ).all()
        serializer = PasajeConfirmadoSerializer(pasajes, many=True)
        return Response(serializer.data)


class BilleteraUsuarioViewSet(viewsets.ReadOnlyModelViewSet):
    """ViewSet para billeteras de usuario"""
    queryset = BilleteraUsuario.objects.select_related('usuario').all()
    serializer_class = BilleteraUsuarioSerializer
    
    @action(detail=True, methods=['post'])
    def acreditar(self, request, pk=None):
        """
        Acreditar saldo a la billetera
        Implementa Patrón Account y Observer (notifica cambios)
        """
        billetera = self.get_object()
        serializer = TransaccionBilleteraSerializer(data=request.data)
        
        if serializer.is_valid():
            try:
                monto = serializer.validated_data['monto']
                concepto = serializer.validated_data.get('concepto', 'Depósito')
                
                nuevo_saldo = billetera.acreditar(monto, concepto)
                
                return Response({
                    'mensaje': 'Acreditación exitosa',
                    'nuevo_saldo': nuevo_saldo,
                    'monto': monto,
                    'concepto': concepto
                })
            except Exception as e:
                return Response(
                    {'error': str(e)},
                    status=status.HTTP_400_BAD_REQUEST
                )
        
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    
    @action(detail=True, methods=['post'])
    def debitar(self, request, pk=None):
        """
        Debitar saldo de la billetera
        Implementa Patrón Account y Observer (notifica cambios)
        """
        billetera = self.get_object()
        serializer = TransaccionBilleteraSerializer(data=request.data)
        
        if serializer.is_valid():
            try:
                monto = serializer.validated_data['monto']
                concepto = serializer.validated_data.get('concepto', 'Retiro')
                
                nuevo_saldo = billetera.debitar(monto, concepto)
                
                return Response({
                    'mensaje': 'Débito exitoso',
                    'nuevo_saldo': nuevo_saldo,
                    'monto': monto,
                    'concepto': concepto
                })
            except Exception as e:
                return Response(
                    {'error': str(e)},
                    status=status.HTTP_400_BAD_REQUEST
                )
        
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


# ========== VIEWSETS PARA BUSES ==========
class BusViewSet(viewsets.ModelViewSet):
    """ViewSet para gestión de buses"""
    queryset = Bus.objects.select_related('cooperativa').prefetch_related('asientos').all()
    
    def get_serializer_class(self):
        if self.action == 'retrieve':
            return BusDetalleSerializer
        return BusSerializer
    
    def get_queryset(self):
        queryset = Bus.objects.select_related('cooperativa')
        
        # Filtrar por cooperativa si se especifica
        cooperativa_id = self.request.query_params.get('cooperativa_id')
        if cooperativa_id:
            queryset = queryset.filter(cooperativa_id=cooperativa_id)
        
        # Filtrar solo activos si se especifica
        activo = self.request.query_params.get('activo')
        if activo is not None:
            queryset = queryset.filter(activo=activo.lower() == 'true')
        
        return queryset


# ========== VIEWSETS PARA TURNOS ==========
class TurnoViewSet(viewsets.ModelViewSet):
    """ViewSet para gestión de turnos"""
    queryset = Turno.objects.select_related(
        'bus', 'bus__cooperativa', 'ruta_cooperativa', 'ruta_cooperativa__ruta'
    ).all()
    
    def get_serializer_class(self):
        if self.action == 'retrieve':
            return TurnoDetalleSerializer
        return TurnoSerializer
    
    def get_queryset(self):
        queryset = Turno.objects.select_related(
            'bus', 'bus__cooperativa', 'ruta_cooperativa', 
            'ruta_cooperativa__ruta', 'ruta_cooperativa__ruta__origen',
            'ruta_cooperativa__ruta__destino'
        )
        
        # Filtrar por fecha
        fecha = self.request.query_params.get('fecha')
        if fecha:
            queryset = queryset.filter(fecha_salida__date=fecha)
        
        # Filtrar por ruta
        origen_id = self.request.query_params.get('origen_id')
        destino_id = self.request.query_params.get('destino_id')
        if origen_id and destino_id:
            queryset = queryset.filter(
                ruta_cooperativa__ruta__origen_id=origen_id,
                ruta_cooperativa__ruta__destino_id=destino_id
            )
        
        # Solo turnos activos
        queryset = queryset.filter(activo=True)
        
        return queryset.order_by('fecha_salida', 'hora_salida')
    
    @action(detail=False, methods=['post'], url_path='buscar')
    def buscar_turnos(self, request):
        """
        Buscar turnos disponibles por origen, destino y fecha
        POST /api/turnos/buscar/
        """
        serializer = BusquedaTurnosSerializer(data=request.data)
        
        if serializer.is_valid():
            origen_id = serializer.validated_data['origen_id']
            destino_id = serializer.validated_data['destino_id']
            fecha = serializer.validated_data['fecha']
            
            # Buscar turnos
            turnos = Turno.objects.filter(
                ruta_cooperativa__ruta__origen_id=origen_id,
                ruta_cooperativa__ruta__destino_id=destino_id,
                fecha_salida__date=fecha,
                activo=True
            ).select_related(
                'bus', 'bus__cooperativa', 'ruta_cooperativa',
                'ruta_cooperativa__ruta'
            )
            
            # Agrupar por cooperativa
            turnos_por_cooperativa = {}
            for turno in turnos:
                coop_nombre = turno.bus.cooperativa.nombre
                if coop_nombre not in turnos_por_cooperativa:
                    turnos_por_cooperativa[coop_nombre] = []
                turnos_por_cooperativa[coop_nombre].append(turno)
            
            # Serializar
            resultado = []
            for coop_nombre, turnos_list in turnos_por_cooperativa.items():
                resultado.append({
                    'cooperativa': coop_nombre,
                    'turnos': TurnoSerializer(turnos_list, many=True).data
                })
            
            return Response({
                'origen': Ciudad.objects.get(pk=origen_id).nombre,
                'destino': Ciudad.objects.get(pk=destino_id).nombre,
                'fecha': fecha,
                'resultados': resultado
            })
        
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    
    @action(detail=True, methods=['get'], url_path='asientos')
    def ver_asientos(self, request, pk=None):
        """
        Ver estado de asientos de un turno
        GET /api/turnos/{id}/asientos/
        """
        turno = self.get_object()
        asientos = turno.bus.asientos.all()
        serializer = AsientoSerializer(
            asientos,
            many=True,
            context={'turno_id': turno.id}
        )
        
        return Response({
            'turno_id': turno.id,
            'bus': turno.bus.numero_bus,
            'capacidad': turno.bus.capacidad_asientos,
            'asientos': serializer.data
        })


# ========== VIEWSETS PARA PASAJES ==========
class PasajeSolicitadoViewSet(viewsets.ModelViewSet):
    """ViewSet para pasajes solicitados"""
    queryset = PasajeSolicitado.objects.select_related(
        'usuario', 'turno', 'asiento'
    ).all()
    serializer_class = PasajeSolicitadoSerializer
    
    @action(detail=True, methods=['post'])
    def confirmar(self, request, pk=None):
        """
        Confirmar un pasaje solicitado
        Implementa Patrón Resource Allocation y Contract
        """
        pasaje_solicitado = self.get_object()
        
        try:
            with transaction.atomic():
                pasaje_confirmado = pasaje_solicitado.confirmar_pasaje()
                
                return Response({
                    'mensaje': 'Pasaje confirmado exitosamente',
                    'pasaje_confirmado': PasajeConfirmadoSerializer(pasaje_confirmado).data
                })
        except Exception as e:
            return Response(
                {'error': str(e)},
                status=status.HTTP_400_BAD_REQUEST
            )


class PasajeConfirmadoViewSet(viewsets.ReadOnlyModelViewSet):
    """ViewSet para pasajes confirmados (solo lectura)"""
    queryset = PasajeConfirmado.objects.select_related(
        'usuario', 'turno', 'asiento', 'contrato'
    ).all()
    serializer_class = PasajeConfirmadoSerializer


class ReservaViewSet(viewsets.ViewSet):
    """ViewSet personalizado para el flujo completo de reserva"""
    
    @action(detail=False, methods=['post'], url_path='crear')
    def crear_reserva(self, request):
        """
        Crear una reserva completa (solicitud + confirmación + pago)
        Implementa Patrones: Resource Allocation, Account, Contract, Observer
        POST /api/reservas/crear/
        Body: {
            "usuario_id": 1,
            "turno_id": 1,
            "asientos_ids": [1, 2, 3]
        }
        """
        serializer = CrearReservaSerializer(data=request.data)
        
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
        
        usuario_id = request.data.get('usuario_id')
        turno_id = serializer.validated_data['turno_id']
        asientos_ids = serializer.validated_data['asientos_ids']
        
        try:
            with transaction.atomic():
                # Obtener objetos
                usuario = Usuario.objects.get(pk=usuario_id)
                turno = Turno.objects.select_related(
                    'bus', 'ruta_cooperativa'
                ).get(pk=turno_id)
                
                # Verificar que los asientos pertenezcan al bus del turno
                asientos = Asiento.objects.filter(
                    id__in=asientos_ids,
                    bus=turno.bus
                )
                
                if asientos.count() != len(asientos_ids):
                    return Response(
                        {'error': 'Algunos asientos no pertenecen a este bus'},
                        status=status.HTTP_400_BAD_REQUEST
                    )
                
                # Verificar que los asientos estén disponibles (Resource Allocation)
                asientos_ocupados = PasajeConfirmado.objects.filter(
                    turno=turno,
                    asiento__in=asientos
                )
                
                if asientos_ocupados.exists():
                    return Response(
                        {'error': 'Algunos asientos ya están ocupados'},
                        status=status.HTTP_400_BAD_REQUEST
                    )
                
                # Calcular precio total
                precio_unitario = turno.ruta_cooperativa.precio
                precio_total = precio_unitario * len(asientos_ids)
                
                # Verificar saldo suficiente (Patrón Account)
                if usuario.billetera.saldo < precio_total:
                    return Response(
                        {
                            'error': 'Saldo insuficiente',
                            'saldo_actual': float(usuario.billetera.saldo),
                            'precio_total': float(precio_total)
                        },
                        status=status.HTTP_400_BAD_REQUEST
                    )
                
                # Crear pasajes solicitados y confirmarlos
                pasajes_confirmados = []
                for asiento in asientos:
                    # Crear solicitud
                    pasaje_solicitado = PasajeSolicitado.objects.create(
                        usuario=usuario,
                        turno=turno,
                        asiento=asiento,
                        precio=precio_unitario
                    )
                    
                    # Confirmar inmediatamente
                    pasaje_confirmado = pasaje_solicitado.confirmar_pasaje()
                    pasajes_confirmados.append(pasaje_confirmado)
                
                return Response({
                    'mensaje': 'Reserva creada exitosamente',
                    'cantidad_pasajes': len(pasajes_confirmados),
                    'precio_total': float(precio_total),
                    'saldo_restante': float(usuario.billetera.saldo),
                    'pasajes': PasajeConfirmadoSerializer(pasajes_confirmados, many=True).data
                }, status=status.HTTP_201_CREATED)
                
        except Usuario.DoesNotExist:
            return Response(
                {'error': 'Usuario no encontrado'},
                status=status.HTTP_404_NOT_FOUND
            )
        except Turno.DoesNotExist:
            return Response(
                {'error': 'Turno no encontrado'},
                status=status.HTTP_404_NOT_FOUND
            )
        except Exception as e:
            return Response(
                {'error': f'Error al crear reserva: {str(e)}'},
                status=status.HTTP_400_BAD_REQUEST
            )


# ========== VIEWSETS PARA CONTRATOS ==========
class ContratoViajeViewSet(viewsets.ReadOnlyModelViewSet):
    """ViewSet para contratos de viaje (solo lectura)"""
    queryset = ContratoViaje.objects.select_related(
        'pasaje_confirmado', 'usuario', 'cooperativa'
    ).all()
    serializer_class = ContratoViajeSerializer


# ========== VIEWSETS PARA NOTIFICACIONES ==========
class NotificacionUsuarioViewSet(viewsets.ReadOnlyModelViewSet):
    """ViewSet para notificaciones de usuario"""
    queryset = NotificacionUsuario.objects.select_related('usuario').all()
    serializer_class = NotificacionUsuarioSerializer
    
    def get_queryset(self):
        queryset = NotificacionUsuario.objects.all()
        
        # Filtrar por usuario
        usuario_id = self.request.query_params.get('usuario_id')
        if usuario_id:
            queryset = queryset.filter(usuario_id=usuario_id)
        
        # Filtrar por leídas/no leídas
        leida = self.request.query_params.get('leida')
        if leida is not None:
            queryset = queryset.filter(leida=leida.lower() == 'true')
        
        return queryset.order_by('-fecha_creacion')
    
    @action(detail=True, methods=['post'], url_path='marcar-leida')
    def marcar_leida(self, request, pk=None):
        """Marcar notificación como leída"""
        notificacion = self.get_object()
        notificacion.marcar_como_leida()
        
        return Response({
            'mensaje': 'Notificación marcada como leída',
            'notificacion': NotificacionUsuarioSerializer(notificacion).data
        })
    
    @action(detail=False, methods=['post'], url_path='marcar-todas-leidas')
    def marcar_todas_leidas(self, request):
        """Marcar todas las notificaciones de un usuario como leídas"""
        usuario_id = request.data.get('usuario_id')
        
        if not usuario_id:
            return Response(
                {'error': 'Se requiere usuario_id'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        count = NotificacionUsuario.objects.filter(
            usuario_id=usuario_id,
            leida=False
        ).update(leida=True)
        
        return Response({
            'mensaje': f'{count} notificaciones marcadas como leídas'
        })


# ========== VIEWSETS PARA RUTAS COOPERATIVA ==========
class RutaCooperativaViewSet(viewsets.ModelViewSet):
    """ViewSet para gestión de rutas de cooperativas con precios"""
    queryset = RutaCooperativa.objects.select_related(
        'cooperativa', 'ruta', 'ruta__origen', 'ruta__destino'
    ).all()
    serializer_class = RutaCooperativaSerializer
    
    def get_queryset(self):
        queryset = RutaCooperativa.objects.select_related(
            'cooperativa', 'ruta', 'ruta__origen', 'ruta__destino'
        )
        
        # Filtrar por cooperativa
        cooperativa_id = self.request.query_params.get('cooperativa_id')
        if cooperativa_id:
            queryset = queryset.filter(cooperativa_id=cooperativa_id)
        
        return queryset


# ========== VISTA PARA CONFIGURACIÓN (Singleton) ==========
class ConfigViewSet(viewsets.ViewSet):
    """ViewSet para obtener configuración del sistema (Patrón Singleton)"""
    
    @action(detail=False, methods=['get'], url_path='database')
    def database_config(self, request):
        """Obtener configuración de base de datos usando Singleton"""
        config_manager = get_database_config()
        config = config_manager.get_config()
        
        return Response({
            'mensaje': 'Configuración de base de datos (Patrón Singleton)',
            'config': config,
            'connection_string': config_manager.get_connection_string()
        })

