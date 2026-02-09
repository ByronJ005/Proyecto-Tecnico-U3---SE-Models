<template>
  <div class="notificaciones-page">
    <div class="page-header">
      <h1>Notificaciones</h1>
      <button 
        v-if="notificacionesNoLeidas > 0"
        @click="marcarTodasLeidas" 
        class="btn-secondary"
      >
        Marcar todas como leídas
      </button>
    </div>

    <div class="notificaciones-container">
      <div v-if="notificaciones.length === 0" class="empty-state">
        <p>📭 No tienes notificaciones</p>
      </div>

      <div 
        v-for="notif in notificaciones" 
        :key="notif.id" 
        class="notificacion-card"
        :class="{ 'no-leida': !notif.leida }"
        @click="marcarComoLeida(notif)"
      >
        <div class="notif-icon">
          {{ getIcono(notif.tipo) }}
        </div>
        <div class="notif-content">
          <div class="notif-header">
            <h3>{{ notif.titulo }}</h3>
            <span class="notif-fecha">{{ formatDate(notif.fecha_creacion) }}</span>
          </div>
          <p class="notif-mensaje">{{ notif.mensaje }}</p>
          <span class="notif-tipo" :class="`tipo-${notif.tipo.toLowerCase()}`">
            {{ notif.tipo }}
          </span>
        </div>
        <div v-if="!notif.leida" class="notif-badge">NUEVO</div>
      </div>
    </div>
  </div>
</template>

<script>
import { notificacionesAPI } from '@/api'

export default {
  name: 'NotificacionesPage',
  data() {
    return {
      usuarioId: 4, // En producción vendría de autenticación
      notificaciones: [],
      notificacionesNoLeidas: 0
    }
  },
  created() {
    this.cargarNotificaciones()
    // Actualizar cada 15 segundos para mostrar nuevas notificaciones (Patrón Observer)
    this.interval = setInterval(this.cargarNotificaciones, 15000)
  },
  beforeUnmount() {
    if (this.interval) clearInterval(this.interval)
  },
  methods: {
    async cargarNotificaciones() {
      try {
        const res = await notificacionesAPI.getAll(this.usuarioId)
        this.notificaciones = res.data
        this.notificacionesNoLeidas = res.data.filter(n => !n.leida).length
      } catch (error) {
        console.error('Error al cargar notificaciones:', error)
      }
    },
    async marcarComoLeida(notificacion) {
      if (notificacion.leida) return
      
      try {
        await notificacionesAPI.marcarLeida(notificacion.id)
        notificacion.leida = true
        this.notificacionesNoLeidas--
      } catch (error) {
        console.error('Error:', error)
      }
    },
    async marcarTodasLeidas() {
      try {
        await notificacionesAPI.marcarTodasLeidas(this.usuarioId)
        this.notificaciones.forEach(n => n.leida = true)
        this.notificacionesNoLeidas = 0
        alert('Todas las notificaciones marcadas como leídas')
      } catch (error) {
        console.error('Error:', error)
      }
    },
    getIcono(tipo) {
      const iconos = {
        'TRANSACCION': '💰',
        'RESERVA': '🎫',
        'SISTEMA': 'ℹ️'
      }
      return iconos[tipo] || '📨'
    },
    formatDate(dateString) {
      const date = new Date(dateString)
      const now = new Date()
      const diff = now - date
      const minutes = Math.floor(diff / 60000)
      const hours = Math.floor(diff / 3600000)
      const days = Math.floor(diff / 86400000)

      if (minutes < 1) return 'Ahora'
      if (minutes < 60) return `Hace ${minutes}m`
      if (hours < 24) return `Hace ${hours}h`
      if (days < 7) return `Hace ${days}d`
      return date.toLocaleDateString()
    }
  }
}
</script>

<style scoped>
.notificaciones-page {
  max-width: 900px;
  margin: 0 auto;
}

.page-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 2rem;
}

h1 {
  color: #1f2937;
  margin: 0;
}

.notificaciones-container {
  display: flex;
  flex-direction: column;
  gap: 1rem;
}

.empty-state {
  text-align: center;
  padding: 4rem 2rem;
  background: white;
  border-radius: 8px;
  color: #6b7280;
}

.empty-state p {
  font-size: 1.25rem;
  margin: 0;
}

.notificacion-card {
  display: flex;
  gap: 1rem;
  background: white;
  border-radius: 8px;
  padding: 1.5rem;
  box-shadow: 0 2px 4px rgba(0,0,0,0.1);
  cursor: pointer;
  transition: all 0.3s;
  position: relative;
  border-left: 4px solid transparent;
}

.notificacion-card:hover {
  box-shadow: 0 4px 12px rgba(0,0,0,0.15);
  transform: translateY(-2px);
}

.notificacion-card.no-leida {
  background: #eff6ff;
  border-left-color: #3b82f6;
}

.notif-icon {
  font-size: 2.5rem;
  flex-shrink: 0;
}

.notif-content {
  flex: 1;
}

.notif-header {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  margin-bottom: 0.5rem;
}

.notif-header h3 {
  margin: 0;
  font-size: 1.1rem;
  color: #1f2937;
}

.notif-fecha {
  font-size: 0.85rem;
  color: #6b7280;
  white-space: nowrap;
}

.notif-mensaje {
  margin: 0.5rem 0;
  color: #374151;
  line-height: 1.5;
}

.notif-tipo {
  display: inline-block;
  padding: 0.25rem 0.75rem;
  border-radius: 12px;
  font-size: 0.75rem;
  font-weight: 600;
  text-transform: uppercase;
}

.tipo-transaccion {
  background: #d1fae5;
  color: #065f46;
}

.tipo-reserva {
  background: #dbeafe;
  color: #1e40af;
}

.tipo-sistema {
  background: #e0e7ff;
  color: #3730a3;
}

.notif-badge {
  position: absolute;
  top: 1rem;
  right: 1rem;
  background: #ef4444;
  color: white;
  padding: 0.25rem 0.75rem;
  border-radius: 12px;
  font-size: 0.7rem;
  font-weight: 700;
}

.btn-secondary {
  padding: 0.75rem 1.5rem;
  background: #e5e7eb;
  color: #374151;
  border: none;
  border-radius: 6px;
  font-weight: 600;
  cursor: pointer;
  transition: all 0.3s;
}

.btn-secondary:hover {
  background: #d1d5db;
}
</style>
