<template>
  <div class="admin-dashboard">
    <aside class="sidebar">
      <div class="sidebar-header">
        <h2>Panel Admin</h2>
        <router-link to="/" class="btn-home">🏠 Inicio</router-link>
      </div>
      <nav class="sidebar-nav">
        <router-link to="/admin/rutas" class="nav-item">
          <span class="icon">🛣️</span>
          <span>Rutas</span>
        </router-link>
        <router-link to="/admin/cooperativas" class="nav-item">
          <span class="icon">🚌</span>
          <span>Cooperativas</span>
        </router-link>
        <router-link to="/admin/buses" class="nav-item">
          <span class="icon">🚐</span>
          <span>Buses</span>
        </router-link>
        <router-link to="/admin/turnos" class="nav-item">
          <span class="icon">📅</span>
          <span>Turnos</span>
        </router-link>
      </nav>
    </aside>
    <main class="main-content">
      <router-view />
    </main>
  </div>
</template>

<script>
export default {
  name: 'AdminDashboard'
}
</script>

<style scoped>
.admin-dashboard {
  display: flex;
  min-height: 100vh;
  background-color: #f5f7fa;
}

.sidebar {
  width: 250px;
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
  font-weight: 600;
}

.btn-home {
  display: inline-block;
  padding: 0.5rem 1rem;
  background-color: rgba(255,255,255,0.2);
  color: white;
  text-decoration: none;
  border-radius: 8px;
  font-size: 0.9rem;
  transition: all 0.3s;
  text-align: center;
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

.main-content {
  flex: 1;
  padding: 2rem;
  overflow-y: auto;
}
</style>
