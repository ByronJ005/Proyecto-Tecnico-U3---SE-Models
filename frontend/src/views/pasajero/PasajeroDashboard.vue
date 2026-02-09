<template>
  <div class="pasajero-dashboard">
    <aside class="sidebar">
      <div class="sidebar-header">
        <h2>Dashboard Pasajero</h2>
        <div class="usuario-info">
          <p><strong>Saldo:</strong> ${{ saldo }}</p>
        </div>
        <router-link to="/" class="btn-home">🏠 Inicio</router-link>
      </div>
      <nav class="sidebar-nav">
        <router-link to="/pasajero/reservas" class="nav-item">
          <span class="icon">🎫</span>
          <span>Reservas</span>
        </router-link>
        <router-link to="/pasajero/recarga" class="nav-item">
          <span class="icon">💳</span>
          <span>Recargar Saldo</span>
        </router-link>
        <router-link to="/pasajero/notificaciones" class="nav-item">
          <span class="icon">🔔</span>
          <span>Notificaciones</span>
          <span v-if="notificacionesNoLeidas > 0" class="badge-notification">{{ notificacionesNoLeidas }}</span>
        </router-link>
        <router-link to="/pasajero/mis-pasajes" class="nav-item">
          <span class="icon">📄</span>
          <span>Mis Pasajes</span>
        </router-link>
      </nav>
    </aside>
    <main class="main-content">
      <router-view @actualizar-saldo="actualizarSaldo" />
    </main>
  </div>
</template>

<script>
import { usuariosAPI, notificacionesAPI } from '@/api'

export default {
  name: 'PasajeroDashboard',
  data() {
    return {
      usuarioId: 4, // En producción vendría de autenticación
      saldo: 0,
      notificacionesNoLeidas: 0
    }
  },
  created() {
    this.cargarDatos()
    // Actualizar notificaciones cada 30 segundos
    this.interval = setInterval(this.cargarNotificaciones, 30000)
  },
  beforeUnmount() {
    if (this.interval) clearInterval(this.interval)
  },
  methods: {
    async cargarDatos() {
      await Promise.all([
        this.actualizarSaldo(),
        this.cargarNotificaciones()
      ])
    },
    async actualizarSaldo() {
      try {
        const res = await usuariosAPI.getBilletera(this.usuarioId)
        this.saldo = parseFloat(res.data.saldo).toFixed(2)
      } catch (error) {
        console.error('Error al cargar saldo:', error)
      }
    },
    async cargarNotificaciones() {
      try {
        const res = await notificacionesAPI.getAll(this.usuarioId, false)
        this.notificacionesNoLeidas = res.data.length
      } catch (error) {
        console.error('Error al cargar notificaciones:', error)
      }
    }
  }
}
</script>

<style scoped>
.pasajero-dashboard {
  display: flex;
  min-height: 100vh;
  background-color: #f5f7fa;
}

.sidebar {
  width: 280px;
  background: linear-gradient(135deg, #87CEEB 0%, #4A90E2 100%);
  color: white;
  box-shadow: 2px 0 10px rgba(74, 144, 226, 0.15);
}

.sidebar-header {
  padding: 2rem 1.5rem;
  border-bottom: 1px solid rgba(255,255,255,0.1);
}

.sidebar-header h2 {
  margin: 0 0 1rem 0;
  font-size: 1.5rem;
}

.usuario-info p {
  margin: 0.5rem 0;
  font-size: 0.9rem;
}

.btn-home {
  display: inline-block;
  margin-top: 1rem;
  padding: 0.5rem 1rem;
  background-color: rgba(255,255,255,0.2);
  color: white;
  text-decoration: none;
  border-radius: 8px;
  font-size: 0.9rem;
  transition: all 0.3s;
  text-align: center;
  width: 100%;
}

.btn-home:hover {
  background-color: rgba(255,255,255,0.3);
  transform: translateY(-2px);
}

.sidebar-nav {
  padding: 1rem 0;
}

.nav-item {
  display: flex;
  align-items: center;
  padding: 1rem 1.5rem;
  color: white;
  text-decoration: none;
  transition: all 0.3s;
  position: relative;
}

.nav-item:hover {
  background-color: rgba(255,255,255,0.1);
}

.nav-item.router-link-active {
  background-color: rgba(255,255,255,0.2);
  border-left: 4px solid white;
}

.nav-item .icon {
  font-size: 1.5rem;
  margin-right: 1rem;
}

.badge-notification {
  margin-left: auto;
  background: #ef4444;
  padding: 0.25rem 0.5rem;
  border-radius: 12px;
  font-size: 0.75rem;
  font-weight: 600;
}

.main-content {
  flex: 1;
  padding: 2rem;
  overflow-y: auto;
}
</style>
