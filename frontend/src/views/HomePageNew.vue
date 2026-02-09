<template>
  <div class="home-page">
    <div class="hero">
      <h1>Sistema de Gestión de Transporte</h1>
      <p>Gestión integral de cooperativas, rutas y reservas de pasajes</p>
    </div>

    <div class="dashboard-cards">
      <router-link to="/admin/rutas" class="dashboard-card admin-card">
        <div class="card-icon">⚙️</div>
        <h2>Panel Administrador</h2>
        <p>Gestión de rutas, cooperativas, buses y turnos</p>
        <ul>
          <li>Crear y editar rutas</li>
          <li>Gestionar cooperativas con precios</li>
          <li>Administrar flota de buses</li>
          <li>Programar turnos de viaje</li>
        </ul>
      </router-link>

      <router-link to="/pasajero/reservas" class="dashboard-card pasajero-card">
        <div class="card-icon">🎫</div>
        <h2>Dashboard Pasajero</h2>
        <p>Reserva de pasajes y gestión de viajes</p>
        <ul>
          <li>Buscar y reservar viajes</li>
          <li>Seleccionar asientos disponibles</li>
          <li>Ver información climática del destino</li>
          <li>Recibir notificaciones de transacciones</li>
        </ul>
      </router-link>
    </div>

    <div class="features">
      <h2>Patrones Implementados</h2>
      <div class="features-grid">
        <div class="feature-item">
          <h3>🏦 Account Pattern</h3>
          <p>Gestión de billetera de usuario con transacciones de crédito y débito</p>
        </div>
        <div class="feature-item">
          <h3>🪑 Resource Allocation</h3>
          <p>Asignación inteligente de asientos en turnos de viaje</p>
        </div>
        <div class="feature-item">
          <h3>📋 Contract Pattern</h3>
          <p>Contratos de viaje entre cooperativas y usuarios</p>
        </div>
        <div class="feature-item">
          <h3>🔌 Adapter Pattern</h3>
          <p>Conversión de temperatura Fahrenheit a Celsius desde API externa</p>
        </div>
        <div class="feature-item">
          <h3>👀 Observer Pattern</h3>
          <p>Notificaciones automáticas en cambios de billetera</p>
        </div>
        <div class="feature-item">
          <h3>⭐ Singleton Pattern</h3>
          <p>Gestión centralizada de configuración de base de datos</p>
        </div>
      </div>
    </div>
  </div>
</template>

<script>
export default {
  name: 'HomePageNew'
}
</script>

<style scoped>
.home-page {
  max-width: 1200px;
  margin: 0 auto;
  padding: 2rem;
}

.hero {
  text-align: center;
  padding: 4rem 2rem;
  background: linear-gradient(135deg, #87CEEB 0%, #4A90E2 100%);
  color: white;
  border-radius: 16px;
  margin-bottom: 3rem;
}

.hero h1 {
  font-size: 3rem;
  margin: 0 0 1rem 0;
}

.hero p {
  font-size: 1.25rem;
  opacity: 0.95;
  margin: 0;
}

.dashboard-cards {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(400px, 1fr));
  gap: 2rem;
  margin-bottom: 4rem;
}

.dashboard-card {
  background: white;
  border-radius: 12px;
  padding: 2rem;
  box-shadow: 0 4px 12px rgba(74, 144, 226, 0.1);
  text-decoration: none;
  transition: all 0.3s;
  border: 2px solid transparent;
}

.dashboard-card:hover {
  transform: translateY(-8px);
  box-shadow: 0 8px 24px rgba(74, 144, 226, 0.2);
}

.admin-card:hover {
  border-color: #4A90E2;
}

.pasajero-card:hover {
  border-color: #5FCF80;
}

.card-icon {
  font-size: 4rem;
  margin-bottom: 1rem;
}

.dashboard-card h2 {
  color: #1f2937;
  margin: 0 0 0.5rem 0;
}

.dashboard-card p {
  color: #6b7280;
  margin: 0 0 1.5rem 0;
}

.dashboard-card ul {
  list-style: none;
  padding: 0;
  margin: 0;
}

.dashboard-card li {
  padding: 0.5rem 0;
  color: #374151;
  position: relative;
  padding-left: 1.5rem;
}

.dashboard-card li::before {
  content: '✓';
  position: absolute;
  left: 0;
  color: #5FCF80;
  font-weight: bold;
}

.features {
  text-align: center;
  margin-top: 4rem;
  background: #F0F8FF;
  padding: 3rem 2rem;
  border-radius: 16px;
}

.features h2 {
  font-size: 2rem;
  color: #1f2937;
  margin-bottom: 2rem;
}

.features-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(300px, 1fr));
  gap: 1.5rem;
}

.feature-item {
  background: white;
}

.feature-item h3 {
  color: #4A90E2
}

.feature-item h3 {
  color: #667eea;
  margin: 0 0 0.75rem 0;
  font-size: 1.1rem;
}

.feature-item p {
  color: #6b7280;
  margin: 0;
  font-size: 0.95rem;
  line-height: 1.5;
}

@media (max-width: 768px) {
  .hero h1 {
    font-size: 2rem;
  }
  
  .dashboard-cards {
    grid-template-columns: 1fr;
  }
  
  .features-grid {
    grid-template-columns: 1fr;
  }
}
</style>
