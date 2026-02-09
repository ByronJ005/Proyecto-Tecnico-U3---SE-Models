<template>
  <div class="reservas-page">
    <h1>Búsqueda de Viajes</h1>

    <!-- Formulario de búsqueda -->
    <div class="card search-card">
      <form @submit.prevent="buscarTurnos" class="search-form">
        <div class="form-row">
          <div class="form-group">
            <label>Origen</label>
            <select v-model.number="busqueda.origen_id" required>
              <option value="">Seleccione origen</option>
              <option v-for="ciudad in ciudades" :key="ciudad.id" :value="ciudad.id">
                {{ ciudad.nombre }}
              </option>
            </select>
          </div>
          <div class="form-group">
            <label>Destino</label>
            <select v-model.number="busqueda.destino_id" required>
              <option value="">Seleccione destino</option>
              <option v-for="ciudad in ciudades" :key="ciudad.id" :value="ciudad.id">
                {{ ciudad.nombre }}
              </option>
            </select>
            <button 
              v-if="busqueda.destino_id" 
              type="button" 
              @click="mostrarClima" 
              class="btn-clima"
            >
              🌤️ Mostrar Clima
            </button>
          </div>
          <div class="form-group">
            <label>Fecha</label>
            <input type="date" v-model="busqueda.fecha" required />
          </div>
          <button type="submit" class="btn-primary">Buscar</button>
        </div>
      </form>
    </div>

    <!-- Modal de Clima (Patrón Adapter) -->
    <div v-if="climaVisible" class="modal-overlay" @click.self="climaVisible = false">
      <div class="modal-content clima-modal">
        <h2>Información Climática</h2>
        <div v-if="climaData" class="clima-info">
          <h3>{{ climaData.ciudad }}</h3>
          <p class="temperatura">{{ climaData.clima.temperature }}°C</p>
          <p><strong>Condiciones:</strong> {{ climaData.clima.conditions }}</p>
          <p><strong>Humedad:</strong> {{ climaData.clima.humidity }}%</p>
          <div class="clima-note">
            <small>
              * Temperatura convertida de {{ climaData.clima.original_data.temperature }}°F usando Patrón Adapter
            </small>
          </div>
        </div>
        <button @click="climaVisible = false" class="btn-secondary">Cerrar</button>
      </div>
    </div>

    <!-- Resultados de búsqueda -->
    <div v-if="resultados" class="resultados">
      <h2>Turnos Disponibles</h2>
      <div v-for="resultado in resultados.resultados" :key="resultado.cooperativa" class="cooperativa-section">
        <h3>🚌 {{ resultado.cooperativa }}</h3>
        <div class="turnos-grid">
          <div v-for="turno in resultado.turnos" :key="turno.id" class="turno-card">
            <div class="turno-header">
              <span class="hora">{{ turno.hora_salida }}</span>
              <span class="precio">${{ turno.ruta_cooperativa_info.precio }}</span>
            </div>
            <div class="turno-info">
              <p><strong>Bus:</strong> {{ turno.bus_info.numero_bus }}</p>
              <p><strong>Disponibles:</strong> {{ turno.asientos_disponibles_count }} asientos</p>
            </div>
            <button @click="seleccionarTurno(turno)" class="btn-primary">Seleccionar</button>
          </div>
        </div>
      </div>
    </div>

    <!-- Modal de selección de asientos (Patrón Resource Allocation) -->
    <div v-if="turnoSeleccionado" class="modal-overlay" @click.self="cerrarSeleccionAsientos">
      <div class="modal-content asientos-modal">
        <h2>Selección de Asientos</h2>
        <p>Turno: {{ turnoSeleccionado.ruta_cooperativa_info.ruta_detalle.origen_nombre }} → 
           {{ turnoSeleccionado.ruta_cooperativa_info.ruta_detalle.destino_nombre }}</p>
        <p><strong>Precio por asiento:</strong> ${{ turnoSeleccionado.ruta_cooperativa_info.precio }}</p>
        
        <div class="asientos-grid">
          <div 
            v-for="asiento in asientos" 
            :key="asiento.id"
            class="asiento"
            :class="{
              'ocupado': asiento.ocupado,
              'seleccionado': asientosSeleccionados.includes(asiento.id)
            }"
            @click="toggleAsiento(asiento)"
          >
            {{ asiento.numero_asiento }}
          </div>
        </div>

        <div class="seleccion-resumen">
          <p><strong>Asientos seleccionados:</strong> {{ asientosSeleccionados.length }}</p>
          <p><strong>Total a pagar:</strong> ${{ totalPagar }}</p>
        </div>

        <div class="form-actions">
          <button @click="cerrarSeleccionAsientos" class="btn-secondary">Cancelar</button>
          <button 
            @click="procederPago" 
            :disabled="asientosSeleccionados.length === 0"
            class="btn-primary"
          >
            Proceder al Pago
          </button>
        </div>
      </div>
    </div>

    <!-- Modal de pago (Patrón Account + Contract) -->
    <div v-if="mostrarPago" class="modal-overlay" @click.self="mostrarPago = false">
      <div class="modal-content pago-modal">
        <h2>Confirmación de Pago</h2>
        <div class="pago-detalles">
          <h3>Detalles de la Reserva</h3>
          <p><strong>Ruta:</strong> {{ turnoSeleccionado.ruta_cooperativa_info.ruta_detalle.origen_nombre }} → 
             {{ turnoSeleccionado.ruta_cooperativa_info.ruta_detalle.destino_nombre }}</p>
          <p><strong>Fecha:</strong> {{ formatDate(turnoSeleccionado.fecha_salida) }}</p>
          <p><strong>Hora:</strong> {{ turnoSeleccionado.hora_salida }}</p>
          <p><strong>Asientos:</strong> {{ asientosSeleccionados.length }}</p>
          <p><strong>Total:</strong> ${{ totalPagar }}</p>
          
          <div class="saldo-info">
            <p><strong>Saldo actual:</strong> ${{ saldoUsuario }}</p>
            <p><strong>Saldo después del pago:</strong> ${{ saldoUsuario - totalPagar }}</p>
          </div>
        </div>

        <div class="form-actions">
          <button @click="mostrarPago = false" class="btn-secondary">Cancelar</button>
          <button 
            @click="confirmarPago" 
            :disabled="saldoUsuario < totalPagar || pagando"
            class="btn-primary"
          >
            {{ pagando ? 'Procesando...' : 'Confirmar Pago' }}
          </button>
        </div>

        <div v-if="saldoUsuario < totalPagar" class="alert-warning">
          ⚠️ Saldo insuficiente. Por favor, recargue su billetera.
        </div>
      </div>
    </div>
  </div>
</template>

<script>
import { ciudadesAPI, turnosAPI, reservasAPI, usuariosAPI } from '@/api'

export default {
  name: 'ReservasPage',
  data() {
    return {
      usuarioId: 4, // En producción vendría de autenticación
      ciudades: [],
      busqueda: {
        origen_id: '',
        destino_id: '',
        fecha: ''
      },
      resultados: null,
      climaVisible: false,
      climaData: null,
      turnoSeleccionado: null,
      asientos: [],
      asientosSeleccionados: [],
      mostrarPago: false,
      saldoUsuario: 0,
      pagando: false
    }
  },
  computed: {
    totalPagar() {
      if (!this.turnoSeleccionado) return 0
      return this.asientosSeleccionados.length * parseFloat(this.turnoSeleccionado.ruta_cooperativa_info.precio)
    }
  },
  created() {
    this.cargarCiudades()
    this.cargarSaldo()
  },
  methods: {
    async cargarCiudades() {
      try {
        const res = await ciudadesAPI.getAll()
        this.ciudades = res.data
      } catch (error) {
        console.error(error)
      }
    },
    async cargarSaldo() {
      try {
        const res = await usuariosAPI.getBilletera(this.usuarioId)
        this.saldoUsuario = parseFloat(res.data.saldo)
      } catch (error) {
        console.error(error)
      }
    },
    async buscarTurnos() {
      try {
        const res = await turnosAPI.buscar(this.busqueda)
        this.resultados = res.data
      } catch (error) {
        console.error(error)
        alert('Error al buscar turnos')
      }
    },
    async mostrarClima() {
      try {
        const res = await ciudadesAPI.getClima(this.busqueda.destino_id)
        this.climaData = res.data
        this.climaVisible = true
      } catch (error) {
        console.error(error)
        alert('Error al obtener clima')
      }
    },
    async seleccionarTurno(turno) {
      try {
        const res = await turnosAPI.verAsientos(turno.id)
        this.asientos = res.data.asientos
        this.turnoSeleccionado = turno
        this.asientosSeleccionados = []
      } catch (error) {
        console.error(error)
      }
    },
    toggleAsiento(asiento) {
      if (asiento.ocupado) return
      
      const index = this.asientosSeleccionados.indexOf(asiento.id)
      if (index > -1) {
        this.asientosSeleccionados.splice(index, 1)
      } else {
        if (this.asientosSeleccionados.length < 4) {
          this.asientosSeleccionados.push(asiento.id)
        } else {
          alert('Máximo 4 asientos por reserva')
        }
      }
    },
    procederPago() {
      this.mostrarPago = true
    },
    async confirmarPago() {
      if (this.saldoUsuario < this.totalPagar) {
        alert('Saldo insuficiente')
        return
      }

      this.pagando = true
      try {
        const res = await reservasAPI.crear({
          usuario_id: this.usuarioId,
          turno_id: this.turnoSeleccionado.id,
          asientos_ids: this.asientosSeleccionados
        })

        alert(`✅ Reserva confirmada!\n${res.data.cantidad_pasajes} pasaje(s) confirmado(s)\nTotal: $${res.data.precio_total}`)
        
        // Actualizar saldo
        await this.cargarSaldo()
        this.$emit('actualizar-saldo')
        
        // Cerrar modales
        this.mostrarPago = false
        this.turnoSeleccionado = null
        this.asientosSeleccionados = []
        this.resultados = null
      } catch (error) {
        console.error(error)
        alert(error.response?.data?.error || 'Error al confirmar reserva')
      } finally {
        this.pagando = false
      }
    },
    cerrarSeleccionAsientos() {
      this.turnoSeleccionado = null
      this.asientosSeleccionados = []
    },
    formatDate(dateString) {
      return new Date(dateString).toLocaleDateString()
    }
  }
}
</script>

<style scoped>
.reservas-page {
  max-width: 1200px;
  margin: 0 auto;
}

h1 {
  margin-bottom: 2rem;
  color: #1f2937;
}

.card {
  background: white;
  border-radius: 8px;
  box-shadow: 0 2px 8px rgba(0,0,0,0.1);
  padding: 1.5rem;
  margin-bottom: 2rem;
}

.search-form {
  display: flex;
  gap: 1rem;
  align-items: flex-end;
}

.form-row {
  display: flex;
  gap: 1rem;
  flex-wrap: wrap;
}

.form-group {
  flex: 1;
  min-width: 200px;
}

.btn-clima {
  margin-top: 0.5rem;
  padding: 0.5rem 1rem;
  background: #3b82f6;
  color: white;
  border: none;
  border-radius: 4px;
  cursor: pointer;
  font-size: 0.85rem;
}

.clima-modal {
  max-width: 400px;
}

.clima-info {
  text-align: center;
  padding: 2rem;
}

.temperatura {
  font-size: 3rem;
  font-weight: bold;
  color: #3b82f6;
  margin: 1rem 0;
}

.clima-note {
  margin-top: 1.5rem;
  padding: 1rem;
  background: #f3f4f6;
  border-radius: 4px;
  color: #6b7280;
}

.cooperativa-section {
  margin: 2rem 0;
}

.cooperativa-section h3 {
  color: #1f2937;
  margin-bottom: 1rem;
}

.turnos-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(250px, 1fr));
  gap: 1rem;
}

.turno-card {
  background: white;
  border: 1px solid #e5e7eb;
  border-radius: 8px;
  padding: 1rem;
  transition: all 0.3s;
}

.turno-card:hover {
  box-shadow: 0 4px 12px rgba(0,0,0,0.1);
}

.turno-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 1rem;
  padding-bottom: 1rem;
  border-bottom: 1px solid #e5e7eb;
}

.hora {
  font-size: 1.5rem;
  font-weight: bold;
  color: #667eea;
}

.precio {
  font-size: 1.25rem;
  font-weight: 600;
  color: #10b981;
}

.asientos-modal {
  max-width: 600px;
}

.asientos-grid {
  display: grid;
  grid-template-columns: repeat(10, 1fr);
  gap: 0.5rem;
  margin: 2rem 0;
  padding: 1rem;
  background: #f9fafb;
  border-radius: 8px;
}

.asiento {
  aspect-ratio: 1;
  display: flex;
  align-items: center;
  justify-content: center;
  background: #3b82f6;
  color: white;
  border-radius: 4px;
  cursor: pointer;
  font-weight: 600;
  transition: all 0.2s;
}

.asiento:hover:not(.ocupado) {
  transform: scale(1.1);
  box-shadow: 0 2px 8px rgba(0,0,0,0.2);
}

.asiento.ocupado {
  background: #9ca3af;
  cursor: not-allowed;
}

.asiento.seleccionado {
  background: #10b981;
  transform: scale(1.1);
}

.seleccion-resumen {
  padding: 1rem;
  background: #f3f4f6;
  border-radius: 8px;
  margin-bottom: 1rem;
}

.pago-detalles {
  padding: 1.5rem;
  background: #f9fafb;
  border-radius: 8px;
  margin-bottom: 1rem;
}

.saldo-info {
  margin-top: 1.5rem;
  padding-top: 1.5rem;
  border-top: 2px solid #e5e7eb;
}

.alert-warning {
  padding: 1rem;
  background: #fef3c7;
  color: #92400e;
  border-radius: 4px;
  margin-top: 1rem;
}

/* Estilos compartidos */
.modal-overlay {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: rgba(0,0,0,0.5);
  display: flex;
  align-items: center;
  justify-content: center;
  z-index: 1000;
}

.modal-content {
  background: white;
  border-radius: 12px;
  padding: 2rem;
  max-width: 500px;
  width: 90%;
  max-height: 90vh;
  overflow-y: auto;
}

.form-actions {
  display: flex;
  gap: 1rem;
  justify-content: flex-end;
  margin-top: 1.5rem;
}

.btn-primary, .btn-secondary {
  padding: 0.75rem 1.5rem;
  border: none;
  border-radius: 6px;
  font-weight: 600;
  cursor: pointer;
  transition: all 0.3s;
}

.btn-primary {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: white;
}

.btn-primary:hover:not(:disabled) {
  transform: translateY(-2px);
  box-shadow: 0 4px 12px rgba(102, 126, 234, 0.4);
}

.btn-primary:disabled {
  opacity: 0.5;
  cursor: not-allowed;
}

.btn-secondary {
  background: #e5e7eb;
  color: #374151;
}
</style>
