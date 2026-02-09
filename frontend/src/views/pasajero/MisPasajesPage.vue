<template>
  <div class="mis-pasajes-page">
    <div class="page-header">
      <h1>📄 Mis Pasajes Confirmados</h1>
      <p class="subtitle">Historial de tus viajes reservados</p>
    </div>

    <div v-if="cargando" class="loading">
      <p>⏳ Cargando pasajes...</p>
    </div>

    <div v-else-if="pasajesPorFecha.length === 0" class="sin-pasajes">
      <div class="mensaje-vacio">
        <span class="icono">🎫</span>
        <h3>No tienes pasajes confirmados</h3>
        <p>Cuando reserves un viaje, aparecerá aquí</p>
        <router-link to="/pasajero/reservas" class="btn-reservar">
          Buscar Viajes
        </router-link>
      </div>
    </div>

    <div v-else class="pasajes-container">
      <div v-for="grupo in pasajesPorFecha" :key="grupo.fecha" class="grupo-fecha">
        <div class="fecha-header">
          <span class="icono-fecha">📅</span>
          <h2>{{ formatearFecha(grupo.fecha) }}</h2>
          <span class="count-badge">{{ grupo.totalPasajes }} pasaje(s)</span>
        </div>

        <div v-for="cooperativa in grupo.cooperativas" :key="cooperativa.nombre" class="grupo-cooperativa">
          <div class="cooperativa-header">
            <span class="icono-cooperativa">🚌</span>
            <h3>{{ cooperativa.nombre }}</h3>
            <span class="count-secondary">{{ cooperativa.pasajes.length }} viaje(s)</span>
          </div>

          <div class="pasajes-grid">
            <div v-for="pasaje in cooperativa.pasajes" :key="pasaje.id" class="pasaje-card">
              <div class="pasaje-ruta">
                <div class="ciudad-origen">
                  <span class="ciudad-label">Origen</span>
                  <span class="ciudad-nombre">{{ pasaje.origen }}</span>
                </div>
                <div class="ruta-arrow">→</div>
                <div class="ciudad-destino">
                  <span class="ciudad-label">Destino</span>
                  <span class="ciudad-nombre">{{ pasaje.destino }}</span>
                </div>
              </div>

              <div class="pasaje-detalles">
                <div class="detalle-item">
                  <span class="icono">🕐</span>
                  <div class="detalle-info">
                    <span class="label">Hora de Salida</span>
                    <span class="valor">{{ pasaje.hora }}</span>
                  </div>
                </div>

                <div class="detalle-item">
                  <span class="icono">🚐</span>
                  <div class="detalle-info">
                    <span class="label">Bus</span>
                    <span class="valor">{{ pasaje.bus }}</span>
                  </div>
                </div>

                <div class="detalle-item">
                  <span class="icono">🪑</span>
                  <div class="detalle-info">
                    <span class="label">Asiento</span>
                    <span class="valor asiento">{{ pasaje.asiento }}</span>
                  </div>
                </div>

                <div class="detalle-item">
                  <span class="icono">💵</span>
                  <div class="detalle-info">
                    <span class="label">Precio</span>
                    <span class="valor precio">${{ pasaje.precio }}</span>
                  </div>
                </div>
              </div>

              <!---
              <div class="pasaje-footer">
                <span class="estado confirmado">✓ Confirmado</span>
                <span class="codigo">ID: {{ pasaje.id }}</span>
              </div>
              -->
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script>
import { usuariosAPI } from '@/api'

export default {
  name: 'MisPasajesPage',
  data() {
    return {
      usuarioId: 4, // En producción vendría de autenticación
      pasajes: [],
      cargando: true
    }
  },
  computed: {
    pasajesPorFecha() {
      if (!this.pasajes || this.pasajes.length === 0) return []

      // Agrupar por fecha
      const grupos = {}
      
      this.pasajes.forEach(pasaje => {
        const fecha = pasaje.turno_info?.fecha_salida || 'Sin fecha'
        
        if (!grupos[fecha]) {
          grupos[fecha] = {
            fecha: fecha,
            cooperativas: {},
            totalPasajes: 0
          }
        }

        const cooperativa = pasaje.turno_info?.ruta_cooperativa_info?.cooperativa_nombre || 'Sin cooperativa'
        
        if (!grupos[fecha].cooperativas[cooperativa]) {
          grupos[fecha].cooperativas[cooperativa] = {
            nombre: cooperativa,
            pasajes: []
          }
        }

        grupos[fecha].cooperativas[cooperativa].pasajes.push({
          id: pasaje.id,
          origen: pasaje.turno_info?.ruta_cooperativa_info?.ruta_detalle?.origen_nombre || 'N/A',
          destino: pasaje.turno_info?.ruta_cooperativa_info?.ruta_detalle?.destino_nombre || 'N/A',
          hora: pasaje.turno_info?.hora_salida || 'N/A',
          bus: pasaje.turno_info?.bus_info?.numero_bus || 'N/A',
          asiento: pasaje.asiento_info?.numero_asiento || '2',
          precio: pasaje.precio || '0.00'
        })

        grupos[fecha].totalPasajes++
      })

      // Convertir a array y ordenar por fecha
      return Object.values(grupos)
        .map(grupo => ({
          ...grupo,
          cooperativas: Object.values(grupo.cooperativas)
        }))
        .sort((a, b) => new Date(b.fecha) - new Date(a.fecha))
    }
  },
  created() {
    this.cargarPasajes()
  },
  methods: {
    async cargarPasajes() {
      this.cargando = true
      try {
        const res = await usuariosAPI.getMisPasajes(this.usuarioId)
        this.pasajes = res.data
      } catch (error) {
        console.error('Error al cargar pasajes:', error)
        alert('Error al cargar los pasajes')
      } finally {
        this.cargando = false
      }
    },
    formatearFecha(fecha) {
      if (!fecha || fecha === 'Sin fecha') return 'Fecha no disponible'
      const date = new Date(fecha)
      const opciones = { 
        weekday: 'long', 
        year: 'numeric', 
        month: 'long', 
        day: 'numeric' 
      }
      return date.toLocaleDateString('es-ES', opciones)
    }
  }
}
</script>

<style scoped>
.mis-pasajes-page {
  max-width: 1200px;
  margin: 0 auto;
  padding: 2rem;
  font-family: Georgia, serif;
}

.page-header {
  text-align: center;
  margin-bottom: 3rem;
  padding: 2rem;
  background: linear-gradient(135deg, #F0F8FF 0%, #E0F2FF 100%);
  border-radius: 12px;
}

.page-header h1 {
  font-size: 2.5rem;
  color: #2C3E50;
  margin: 0 0 0.5rem 0;
}

.subtitle {
  color: #6B7C93;
  font-size: 1.1rem;
  margin: 0;
}

.loading {
  text-align: center;
  padding: 4rem;
  color: #4A90E2;
  font-size: 1.2rem;
}

.sin-pasajes {
  display: flex;
  justify-content: center;
  align-items: center;
  min-height: 400px;
}

.mensaje-vacio {
  text-align: center;
  padding: 3rem;
  background: white;
  border-radius: 12px;
  box-shadow: 0 4px 12px rgba(74, 144, 226, 0.1);
  max-width: 400px;
}

.mensaje-vacio .icono {
  font-size: 5rem;
  display: block;
  margin-bottom: 1rem;
}

.mensaje-vacio h3 {
  color: #2C3E50;
  margin: 0 0 0.5rem 0;
}

.mensaje-vacio p {
  color: #6B7C93;
  margin: 0 0 2rem 0;
}

.btn-reservar {
  display: inline-block;
  padding: 0.875rem 2rem;
  background: linear-gradient(135deg, #87CEEB 0%, #4A90E2 100%);
  color: white;
  text-decoration: none;
  border-radius: 8px;
  font-weight: 600;
  transition: all 0.3s;
}

.btn-reservar:hover {
  transform: translateY(-2px);
  box-shadow: 0 4px 12px rgba(74, 144, 226, 0.3);
}

.pasajes-container {
  display: flex;
  flex-direction: column;
  gap: 2.5rem;
}

.grupo-fecha {
  background: white;
  border-radius: 12px;
  padding: 2rem;
  box-shadow: 0 4px 12px rgba(74, 144, 226, 0.08);
}

.fecha-header {
  display: flex;
  align-items: center;
  gap: 1rem;
  padding-bottom: 1.5rem;
  border-bottom: 2px solid #D4E8F5;
  margin-bottom: 2rem;
}

.icono-fecha {
  font-size: 2rem;
}

.fecha-header h2 {
  flex: 1;
  font-size: 1.8rem;
  color: #2C3E50;
  margin: 0;
  text-transform: capitalize;
}

.count-badge {
  background: linear-gradient(135deg, #87CEEB 0%, #4A90E2 100%);
  color: white;
  padding: 0.5rem 1rem;
  border-radius: 20px;
  font-size: 0.9rem;
  font-weight: 600;
}

.grupo-cooperativa {
  margin-bottom: 2rem;
}

.grupo-cooperativa:last-child {
  margin-bottom: 0;
}

.cooperativa-header {
  display: flex;
  align-items: center;
  gap: 1rem;
  margin-bottom: 1.5rem;
  padding: 1rem;
  background: #F0F8FF;
  border-radius: 8px;
}

.icono-cooperativa {
  font-size: 1.5rem;
}

.cooperativa-header h3 {
  flex: 1;
  font-size: 1.4rem;
  color: #4A90E2;
  margin: 0;
}

.count-secondary {
  background: white;
  color: #4A90E2;
  padding: 0.4rem 0.8rem;
  border-radius: 15px;
  font-size: 0.85rem;
  font-weight: 600;
  border: 2px solid #D4E8F5;
}

.pasajes-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(350px, 1fr));
  gap: 1.5rem;
}

.pasaje-card {
  background: #FAFCFF;
  border: 2px solid #D4E8F5;
  border-radius: 12px;
  padding: 1.5rem;
  transition: all 0.3s;
}

.pasaje-card:hover {
  border-color: #87CEEB;
  transform: translateY(-4px);
  box-shadow: 0 8px 16px rgba(74, 144, 226, 0.15);
}

.pasaje-ruta {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 1.5rem;
  background: white;
  border-radius: 8px;
  margin-bottom: 1.5rem;
  box-shadow: 0 2px 8px rgba(74, 144, 226, 0.08);
}

.ciudad-origen,
.ciudad-destino {
  display: flex;
  flex-direction: column;
  gap: 0.3rem;
}

.ciudad-label {
  font-size: 0.75rem;
  color: #6B7C93;
  text-transform: uppercase;
  font-weight: 600;
}

.ciudad-nombre {
  font-size: 1.2rem;
  color: #2C3E50;
  font-weight: 600;
}

.ruta-arrow {
  font-size: 2rem;
  color: #4A90E2;
  font-weight: bold;
}

.pasaje-detalles {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 1rem;
  margin-bottom: 1.5rem;
}

.detalle-item {
  display: flex;
  align-items: center;
  gap: 0.75rem;
  padding: 0.75rem;
  background: white;
  border-radius: 6px;
}

.detalle-item .icono {
  font-size: 1.5rem;
}

.detalle-info {
  display: flex;
  flex-direction: column;
  gap: 0.2rem;
}

.detalle-info .label {
  font-size: 0.75rem;
  color: #6B7C93;
  font-weight: 600;
}

.detalle-info .valor {
  font-size: 1rem;
  color: #2C3E50;
  font-weight: 600;
}

.detalle-info .valor.asiento {
  color: #4A90E2;
  font-size: 1.2rem;
}

.detalle-info .valor.precio {
  color: #5FCF80;
  font-size: 1.1rem;
}

.pasaje-footer {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding-top: 1rem;
  border-top: 1px solid #D4E8F5;
}

.estado.confirmado {
  background: #E8F8EF;
  color: #5FCF80;
  padding: 0.5rem 1rem;
  border-radius: 20px;
  font-size: 0.85rem;
  font-weight: 600;
  border: 2px solid #5FCF80;
}

.codigo {
  color: #6B7C93;
  font-size: 0.85rem;
  font-family: monospace;
}

@media (max-width: 768px) {
  .mis-pasajes-page {
    padding: 1rem;
  }

  .page-header h1 {
    font-size: 1.8rem;
  }

  .pasajes-grid {
    grid-template-columns: 1fr;
  }

  .pasaje-ruta {
    flex-direction: column;
    gap: 1rem;
  }

  .ruta-arrow {
    transform: rotate(90deg);
  }

  .pasaje-detalles {
    grid-template-columns: 1fr;
  }

  .fecha-header {
    flex-wrap: wrap;
  }
}
</style>
