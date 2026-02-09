<template>
  <div class="rutas-admin">
    <div class="page-header">
      <h1>Gestión de Rutas</h1>
      <button @click="mostrarFormulario = true" class="btn-primary">
        ➕ Nueva Ruta
      </button>
    </div>

    <!-- Formulario de crear/editar ruta -->
    <div v-if="mostrarFormulario" class="modal-overlay" @click.self="cerrarFormulario">
      <div class="modal-content">
        <h2>{{ rutaEditando ? 'Editar Ruta' : 'Nueva Ruta' }}</h2>
        <form @submit.prevent="guardarRuta">
          <div class="form-group">
            <label>Ciudad Origen</label>
            <select v-model="formulario.origen" required>
              <option value="">Seleccione origen</option>
              <option v-for="ciudad in ciudades" :key="ciudad.id" :value="ciudad.id">
                {{ ciudad.nombre }}
              </option>
            </select>
          </div>

          <div class="form-group">
            <label>Ciudad Destino</label>
            <select v-model="formulario.destino" required>
              <option value="">Seleccione destino</option>
              <option v-for="ciudad in ciudades" :key="ciudad.id" :value="ciudad.id">
                {{ ciudad.nombre }}
              </option>
            </select>
          </div>

          <div class="form-group">
            <label>Duración (horas)</label>
            <input 
              type="number" 
              v-model.number="formulario.duracion_horas" 
              step="0.5"
              min="0.5"
              required
            />
          </div>

          <div class="form-actions">
            <button type="button" @click="cerrarFormulario" class="btn-secondary">
              Cancelar
            </button>
            <button type="submit" class="btn-primary">
              Guardar
            </button>
          </div>
        </form>
      </div>
    </div>

    <!-- Lista de rutas -->
    <div class="card">
      <table class="data-table">
        <thead>
          <tr>
            <th>ID</th>
            <th>Origen</th>
            <th>Destino</th>
            <th>Duración (hrs)</th>
            <th>Acciones</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="ruta in rutas" :key="ruta.id">
            <td>{{ ruta.id }}</td>
            <td>{{ ruta.origen_nombre }}</td>
            <td>{{ ruta.destino_nombre }}</td>
            <td>{{ ruta.duracion_horas }}</td>
            <td class="actions">
              <button @click="editarRuta(ruta)" class="btn-icon" title="Editar">
                ✏️
              </button>
              <button @click="eliminarRuta(ruta.id)" class="btn-icon btn-danger" title="Eliminar">
                🗑️
              </button>
            </td>
          </tr>
        </tbody>
      </table>
    </div>
  </div>
</template>

<script>
import { rutasAPI, ciudadesAPI } from '@/api'

export default {
  name: 'RutasAdmin',
  data() {
    return {
      rutas: [],
      ciudades: [],
      mostrarFormulario: false,
      rutaEditando: null,
      formulario: {
        origen: '',
        destino: '',
        duracion_horas: 1
      }
    }
  },
  created() {
    this.cargarDatos()
  },
  methods: {
    async cargarDatos() {
      try {
        const [rutasRes, ciudadesRes] = await Promise.all([
          rutasAPI.getAll(),
          ciudadesAPI.getAll()
        ])
        this.rutas = rutasRes.data
        this.ciudades = ciudadesRes.data
      } catch (error) {
        console.error('Error al cargar datos:', error)
        alert('Error al cargar datos')
      }
    },
    editarRuta(ruta) {
      this.rutaEditando = ruta.id
      this.formulario = {
        origen: ruta.origen,
        destino: ruta.destino,
        duracion_horas: parseFloat(ruta.duracion_horas)
      }
      this.mostrarFormulario = true
    },
    async guardarRuta() {
      try {
        if (this.rutaEditando) {
          await rutasAPI.update(this.rutaEditando, this.formulario)
          alert('Ruta actualizada correctamente')
        } else {
          await rutasAPI.create(this.formulario)
          alert('Ruta creada correctamente')
        }
        this.cerrarFormulario()
        this.cargarDatos()
      } catch (error) {
        console.error('Error al guardar ruta:', error)
        alert(error.response?.data?.error || 'Error al guardar ruta')
      }
    },
    async eliminarRuta(id) {
      if (!confirm('¿Está seguro de eliminar esta ruta?')) return
      
      try {
        await rutasAPI.delete(id)
        alert('Ruta eliminada correctamente')
        this.cargarDatos()
      } catch (error) {
        console.error('Error al eliminar ruta:', error)
        alert(error.response?.data?.error || 'Error al eliminar ruta')
      }
    },
    cerrarFormulario() {
      this.mostrarFormulario = false
      this.rutaEditando = null
      this.formulario = {
        origen: '',
        destino: '',
        duracion_horas: 1
      }
    }
  }
}
</script>

<style scoped>
@import '@/styles/admin-common.css';
</style>
