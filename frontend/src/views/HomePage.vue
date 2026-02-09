<template>
  <div class="container">
    <header>
      <h1>Sistema de Pasajes en Línea</h1>
      <p>Administración de rutas y cooperativas</p>
    </header>

    <nav class="nav-menu">
      <router-link to="/rutas" class="nav-link">Gestión de Rutas</router-link>
      <router-link to="/cooperativas" class="nav-link">Gestión de Cooperativas</router-link>
    </nav>

    <main class="main-content">
      <section class="welcome">
        <h2>Bienvenido Usuario</h2>
        <p>Selecciona una opción del menú para comenzar a gestionar rutas y cooperativas de transporte.</p>
        
        <div class="features">
          <div class="feature-card">
            <h3>📍 Gestión de Rutas</h3>
            <p>Crea, edita y elimina rutas entre ciudades.</p>
          </div>
          
          <div class="feature-card">
            <h3>🏢 Gestión de Cooperativas</h3>
            <p>Administra las cooperativas, asigna rutas y controla su estado de actividad.</p>
          </div>
        </div>
      </section>
    </main>
  </div>
</template>

<script>
export default {
  name: 'HomePage'
}
</script>
