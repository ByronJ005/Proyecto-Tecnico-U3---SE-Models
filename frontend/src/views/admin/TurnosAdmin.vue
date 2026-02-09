<template>
  <div class="turnos-admin">
    <div class="page-header">
      <h1>Gestión de Turnos</h1>
      <button @click="mostrarFormulario = true" class="btn-primary">➕ Nuevo Turno</button>
    </div>

    <div v-if="mostrarFormulario" class="modal-overlay" @click.self="cerrarFormulario">
      <div class="modal-content">
        <h2>{{ turnoEditando ? 'Editar Turno' : 'Nuevo Turno' }}</h2>
        <form @submit.prevent="guardarTurno">
          <div class="form-group">
            <label>Bus *</label>
            <select v-model.number="formulario.bus" required>
              <option value="">Seleccione bus</option>
              <option v-for="bus in buses" :key="bus.id" :value="bus.id">
                {{ bus.cooperativa_nombre }} - Bus {{ bus.numero_bus }}
              </option>
            </select>
          </div>
          <div class="form-group">
            <label>Ruta-Cooperativa *</label>
            <select v-model.number="formulario.ruta_cooperativa" required>
              <option value="">Seleccione ruta</option>
              <option v-for="rc in rutasCooperativa" :key="rc.id" :value="rc.id">
                {{ rc.ruta_detalle?.origen_nombre }} → {{ rc.ruta_detalle?.destino_nombre }} ({{ rc.cooperativa_nombre }}) - ${{ rc.precio }}
              </option>
            </select>
          </div>
          <div class="form-row">
            <div class="form-group">
              <label>Fecha Salida *</label>
              <input type="date" v-model="formulario.fecha_salida" required />
            </div>
            <div class="form-group">
              <label>Hora Salida *</label>
              <input type="time" v-model="formulario.hora_salida" required />
            </div>
          </div>
          <div class="form-group">
            <label><input type="checkbox" v-model="formulario.activo" /> Turno Activo</label>
          </div>
          <div class="form-actions">
            <button type="button" @click="cerrarFormulario" class="btn-secondary">Cancelar</button>
            <button type="submit" class="btn-primary">Guardar</button>
          </div>
        </form>
      </div>
    </div>

    <div class="card">
      <table class="data-table">
        <thead>
          <tr><th>ID</th><th>Bus</th><th>Ruta</th><th>Fecha</th><th>Hora</th><th>Disponibles</th><th>Estado</th><th>Acciones</th></tr>
        </thead>
        <tbody>
          <tr v-for="turno in turnos" :key="turno.id">
            <td>{{ turno.id }}</td>
            <td>{{ turno.bus_info?.numero_bus }}</td>
            <td>{{ turno.ruta_cooperativa_info?.ruta_detalle?.origen_nombre }} → {{ turno.ruta_cooperativa_info?.ruta_detalle?.destino_nombre }}</td>
            <td>{{ formatDate(turno.fecha_salida) }}</td>
            <td>{{ turno.hora_salida }}</td>
            <td>{{ turno.asientos_disponibles_count }}</td>
            <td><span class="badge" :class="turno.activo ? 'badge-success' : 'badge-danger'">
              {{ turno.activo ? 'Activo' : 'Inactivo' }}</span></td>
            <td class="actions">
              <button @click="editarTurno(turno)" class="btn-icon">✏️</button>
              <button @click="eliminarTurno(turno.id)" class="btn-icon btn-danger">🗑️</button>
            </td>
          </tr>
        </tbody>
      </table>
    </div>
  </div>
</template>

<script>
import { turnosAPI, busesAPI, rutasCooperativaAPI } from '@/api'

export default {
  name: 'TurnosAdmin',
  data() {
    return {
      turnos: [],
      buses: [],
      rutasCooperativa: [],
      mostrarFormulario: false,
      turnoEditando: null,
      formulario: { bus: '', ruta_cooperativa: '', fecha_salida: '', hora_salida: '', activo: true }
    }
  },
  created() {
    this.cargarDatos()
  },
  methods: {
    async cargarDatos() {
      try {
        const [turnosRes, busesRes, rutasRes] = await Promise.all([
          turnosAPI.getAll(),
          busesAPI.getAll(),
          rutasCooperativaAPI.getAll()
        ])
        this.turnos = turnosRes.data
        this.buses = busesRes.data
        this.rutasCooperativa = rutasRes.data
      } catch (error) {
        console.error(error)
      }
    },
    editarTurno(turno) {
      this.turnoEditando = turno.id
      const fecha = new Date(turno.fecha_salida)
      this.formulario = {
        bus: turno.bus,
        ruta_cooperativa: turno.ruta_cooperativa,
        fecha_salida: fecha.toISOString().split('T')[0],
        hora_salida: turno.hora_salida,
        activo: turno.activo
      }
      this.mostrarFormulario = true
    },
    async guardarTurno() {
      try {
        const data = {
          ...this.formulario,
          fecha_salida: `${this.formulario.fecha_salida}T${this.formulario.hora_salida}:00`
        }
        if (this.turnoEditando) {
          await turnosAPI.update(this.turnoEditando, data)
        } else {
          await turnosAPI.create(data)
        }
        alert('Turno guardado')
        this.cerrarFormulario()
        this.cargarDatos()
      } catch (error) {
        alert('Error al guardar')
      }
    },
    async eliminarTurno(id) {
      if (!confirm('¿Eliminar turno?')) return
      try {
        await turnosAPI.delete(id)
        this.cargarDatos()
      } catch (error) {
        alert('Error')
      }
    },
    cerrarFormulario() {
      this.mostrarFormulario = false
      this.turnoEditando = null
      this.formulario = { bus: '', ruta_cooperativa: '', fecha_salida: '', hora_salida: '', activo: true }
    },
    formatDate(dateString) {
      return new Date(dateString).toLocaleDateString()
    }
  }
}
</script>

<style scoped>
@import '@/styles/admin-common.css';
</style>
