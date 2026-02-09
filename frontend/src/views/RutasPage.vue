<template>
  <div class="container">
    <header>
      <h1>📍 Gestión de Rutas</h1>
      <router-link to="/" class="back-link">← Volver al inicio</router-link>
    </header>

    <main class="main-content">
      <!-- Formulario de Rutas -->
      <section class="form-section">
        <h2>{{ rutaEnEdicion ? 'Editar Ruta' : 'Crear Nueva Ruta' }}</h2>
        
        <form @submit.prevent="manejarSubmit" class="form-container">
          <div class="form-group">
            <label for="origen">Ciudad de Origen:</label>
            <select id="origen" v-model="formData.origen" required>
              <option value="">-- Seleccionar ciudad --</option>
              <option v-for="ciudad in ciudades" :key="ciudad.id" :value="ciudad.id">
                {{ ciudad.nombre }}
              </option>
            </select>
          </div>

          <div class="form-group">
            <label for="destino">Ciudad de Destino:</label>
            <select id="destino" v-model="formData.destino" required>
              <option value="">-- Seleccionar ciudad --</option>
              <option v-for="ciudad in ciudades" :key="ciudad.id" :value="ciudad.id">
                {{ ciudad.nombre }}
              </option>
            </select>
          </div>

          <div class="form-group">
            <label for="precio">Precio (USD):</label>
            <input type="number" id="precio" v-model="formData.precio" step="0.01" min="0" placeholder="Ej: 12.50" required>
          </div>

          <div class="form-group">
            <label for="duracion">Duración (horas):</label>
            <input type="number" id="duracion" v-model="formData.duracion_horas" step="0.5" min="0" placeholder="Ej: 6.5" required>
          </div>

          <div class="button-group">
            <button type="submit" class="btn btn-primary">Guardar Ruta</button>
            <button type="button" class="btn btn-secondary" @click="limpiarFormulario">Cancelar</button>
          </div>
        </form>

        <div v-if="mensajeAlerta.texto" :class="['alert', mensajeAlerta.tipo]">
          {{ mensajeAlerta.texto }}
        </div>
      </section>

      <!-- Tabla de Rutas -->
      <section class="table-section">
        <h2>Rutas Registradas</h2>
        
        <div class="table-controls">
          <input type="text" v-model="busqueda" placeholder="🔍 Buscar ruta..." class="search-input">
          <span class="counter">Total: {{ rutasFiltradas.length }}</span>
        </div>

        <div class="table-responsive">
          <table class="table">
            <thead>
              <tr>
                <th>Origen</th>
                <th>Destino</th>
                <th>Precio (USD)</th>
                <th>Duración (hrs)</th>
                <th>Acciones</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="ruta in rutasFiltradas" :key="ruta.id">
                <td>{{ ruta.origen_nombre }}</td>
                <td>{{ ruta.destino_nombre }}</td>
                <td>${{ ruta.precio }}</td>
                <td>{{ ruta.duracion_horas }}h</td>
                <td>
                  <div class="action-buttons">
                    <button class="btn btn-info" @click="editarRuta(ruta)">✏️ Editar</button>
                    <button class="btn btn-danger" @click="eliminarRuta(ruta.id)">🗑️ Eliminar</button>
                  </div>
                </td>
              </tr>
            </tbody>
          </table>
          <p v-if="rutas.length === 0" class="sin-datos show">
            No hay rutas registradas. Crea una nueva ruta.
          </p>
        </div>
      </section>
    </main>
  </div>
</template>

<script>
import { ref, computed, onMounted } from 'vue'
import { ciudadesAPI, rutasAPI } from '../api'

export default {
  name: 'RutasPage',
  setup() {
    const ciudades = ref([])
    const rutas = ref([])
    const busqueda = ref('')
    const rutaEnEdicion = ref(null)
    const mensajeAlerta = ref({ texto: '', tipo: '' })
    
    const formData = ref({
      origen: '',
      destino: '',
      precio: '',
      duracion_horas: ''
    })

    // Cargar datos iniciales
    const cargarCiudades = async () => {
      try {
        const response = await ciudadesAPI.getAll()
        ciudades.value = response.data
      } catch (error) {
        console.error('Error al cargar ciudades:', error)
        mostrarAlerta('Error al cargar las ciudades', 'error')
      }
    }

    const cargarRutas = async () => {
      try {
        const response = await rutasAPI.getAll()
        rutas.value = response.data
      } catch (error) {
        console.error('Error al cargar rutas:', error)
        mostrarAlerta('Error al cargar las rutas', 'error')
      }
    }

    // Filtrado de rutas
    const rutasFiltradas = computed(() => {
      if (!busqueda.value) return rutas.value
      
      const termino = busqueda.value.toLowerCase()
      return rutas.value.filter(ruta => 
        ruta.origen_nombre.toLowerCase().includes(termino) ||
        ruta.destino_nombre.toLowerCase().includes(termino)
      )
    })

    // Manejo del formulario
    const manejarSubmit = async () => {
      try {
        const data = {
          origen: parseInt(formData.value.origen),
          destino: parseInt(formData.value.destino),
          precio: parseFloat(formData.value.precio),
          duracion_horas: parseFloat(formData.value.duracion_horas)
        }

        if (rutaEnEdicion.value) {
          await rutasAPI.update(rutaEnEdicion.value, data)
          mostrarAlerta('Ruta actualizada correctamente', 'success')
        } else {
          await rutasAPI.create(data)
          mostrarAlerta('Ruta creada correctamente', 'success')
        }

        limpiarFormulario()
        await cargarRutas()
      } catch (error) {
        const mensaje = error.response?.data?.error || 
                       error.response?.data?.non_field_errors?.[0] ||
                       'Error al guardar la ruta'
        mostrarAlerta(mensaje, 'error')
      }
    }

    const editarRuta = (ruta) => {
      rutaEnEdicion.value = ruta.id
      formData.value = {
        origen: ruta.origen,
        destino: ruta.destino,
        precio: ruta.precio,
        duracion_horas: ruta.duracion_horas
      }
      window.scrollTo({ top: 0, behavior: 'smooth' })
    }

    const eliminarRuta = async (id) => {
      if (!confirm('¿Estás seguro de que deseas eliminar esta ruta?')) return

      try {
        await rutasAPI.delete(id)
        mostrarAlerta('Ruta eliminada correctamente', 'success')
        await cargarRutas()
      } catch (error) {
        const mensaje = error.response?.data?.error || 'Error al eliminar la ruta'
        mostrarAlerta(mensaje, 'error')
      }
    }

    const limpiarFormulario = () => {
      formData.value = {
        origen: '',
        destino: '',
        precio: '',
        duracion_horas: ''
      }
      rutaEnEdicion.value = null
      mensajeAlerta.value = { texto: '', tipo: '' }
    }

    const mostrarAlerta = (texto, tipo) => {
      mensajeAlerta.value = { texto, tipo }
      setTimeout(() => {
        mensajeAlerta.value = { texto: '', tipo: '' }
      }, 5000)
    }

    onMounted(() => {
      cargarCiudades()
      cargarRutas()
    })

    return {
      ciudades,
      rutas,
      busqueda,
      rutaEnEdicion,
      formData,
      mensajeAlerta,
      rutasFiltradas,
      manejarSubmit,
      editarRuta,
      eliminarRuta,
      limpiarFormulario
    }
  }
}
</script>
