<template>
  <div class="buses-admin">
    <div class="page-header">
      <h1>Gestión de Buses</h1>
      <button @click="mostrarFormulario = true" class="btn-primary">➕ Nuevo Bus</button>
    </div>

    <div v-if="mostrarFormulario" class="modal-overlay" @click.self="cerrarFormulario">
      <div class="modal-content">
        <h2>{{ busEditando ? 'Editar Bus' : 'Nuevo Bus' }}</h2>
        <form @submit.prevent="guardarBus">
          <div class="form-group">
            <label>Cooperativa *</label>
            <select v-model.number="formulario.cooperativa" required>
              <option value="">Seleccione</option>
              <option v-for="coop in cooperativas" :key="coop.id" :value="coop.id">
                {{ coop.nombre }}
              </option>
            </select>
          </div>
          <div class="form-row">
            <div class="form-group">
              <label>Número de Bus *</label>
              <input v-model="formulario.numero_bus" required />
            </div>
            <div class="form-group">
              <label>Placa *</label>
              <input v-model="formulario.placa" required />
            </div>
          </div>
          <div class="form-group">
            <label>Capacidad de Asientos *</label>
            <input type="number" v-model.number="formulario.capacidad_asientos" min="20" max="60" required />
          </div>
          <div class="form-group">
            <label><input type="checkbox" v-model="formulario.activo" /> Bus Activo</label>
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
          <tr><th>ID</th><th>Cooperativa</th><th>Número</th><th>Placa</th><th>Capacidad</th><th>Estado</th><th>Acciones</th></tr>
        </thead>
        <tbody>
          <tr v-for="bus in buses" :key="bus.id">
            <td>{{ bus.id }}</td>
            <td>{{ bus.cooperativa_nombre }}</td>
            <td>{{ bus.numero_bus }}</td>
            <td>{{ bus.placa }}</td>
            <td>{{ bus.capacidad_asientos }}</td>
            <td><span class="badge" :class="bus.activo ? 'badge-success' : 'badge-danger'">
              {{ bus.activo ? 'Activo' : 'Inactivo' }}</span></td>
            <td class="actions">
              <button @click="editarBus(bus)" class="btn-icon">✏️</button>
              <button @click="eliminarBus(bus.id)" class="btn-icon btn-danger">🗑️</button>
            </td>
          </tr>
        </tbody>
      </table>
    </div>
  </div>
</template>

<script>
import { busesAPI, cooperativasAPI } from '@/api'

export default {
  name: 'BusesAdmin',
  data() {
    return {
      buses: [],
      cooperativas: [],
      mostrarFormulario: false,
      busEditando: null,
      formulario: { cooperativa: '', numero_bus: '', placa: '', capacidad_asientos: 40, activo: true }
    }
  },
  created() {
    this.cargarDatos()
  },
  methods: {
    async cargarDatos() {
      try {
        const [busesRes, coopRes] = await Promise.all([busesAPI.getAll(), cooperativasAPI.getAll()])
        this.buses = busesRes.data
        this.cooperativas = coopRes.data
      } catch (error) {
        console.error(error)
      }
    },
    editarBus(bus) {
      this.busEditando = bus.id
      this.formulario = { ...bus }
      this.mostrarFormulario = true
    },
    async guardarBus() {
      try {
        if (this.busEditando) {
          await busesAPI.update(this.busEditando, this.formulario)
        } else {
          await busesAPI.create(this.formulario)
        }
        alert('Bus guardado')
        this.cerrarFormulario()
        this.cargarDatos()
      } catch (error) {
        alert('Error al guardar')
      }
    },
    async eliminarBus(id) {
      if (!confirm('¿Eliminar bus?')) return
      try {
        await busesAPI.delete(id)
        this.cargarDatos()
      } catch (error) {
        alert('Error')
      }
    },
    cerrarFormulario() {
      this.mostrarFormulario = false
      this.busEditando = null
      this.formulario = { cooperativa: '', numero_bus: '', placa: '', capacidad_asientos: 40, activo: true }
    }
  }
}
</script>

<style scoped>
@import '@/styles/admin-common.css';
</style>
