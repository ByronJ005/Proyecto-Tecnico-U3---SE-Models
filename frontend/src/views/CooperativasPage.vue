<template>
  <div class="container">
    <header>
      <h1>🏢 Gestión de Cooperativas</h1>
      <router-link to="/" class="back-link">← Volver al inicio</router-link>
    </header>

    <main class="main-content">
      <!-- Formulario de Cooperativas -->
      <section class="form-section">
        <h2>{{ coopEnEdicion ? 'Editar Cooperativa' : 'Crear Nueva Cooperativa' }}</h2>
        
        <form @submit.prevent="manejarSubmit" class="form-container">
          <div class="form-group">
            <label for="nombre">Nombre:</label>
            <input type="text" id="nombre" v-model="formData.nombre" placeholder="Ej: Coop Trans Loja" required>
          </div>

          <div class="form-group">
            <label for="url">URL Sitio Web (En caso de existir):</label>
            <input type="url" id="url" v-model="formData.url_sitio" placeholder="Ej: https://cooperativa.com" required>
          </div>

          <div class="form-group">
            <label for="telefono">Teléfono de Contacto:</label>
            <input type="tel" id="telefono" v-model="formData.telefono_contacto" placeholder="Ej: 0993385138" required>
          </div>

          <div class="form-group">
            <label for="activa" class="checkbox-label">
              <input type="checkbox" id="activa" v-model="formData.activa">
              <span>Cooperativa Activa</span>
            </label>
          </div>

          <div class="form-group">
            <label>Seleccionar Rutas:</label>
            <div class="rutas-selector">
              <div class="rutas-list">
                <h4>Rutas Disponibles:</h4>
                <div v-if="rutas.length === 0" style="color: #7f8c8d; font-size: 0.9em;">
                  No hay rutas disponibles. Crea rutas primero.
                </div>
                <div v-for="ruta in rutas" :key="ruta.id" class="ruta-item">
                  <input 
                    type="checkbox" 
                    :value="ruta.id" 
                    v-model="rutasSeleccionadas"
                    class="ruta-checkbox">
                  <label>
                    <strong>{{ ruta.origen_nombre }}</strong> → <strong>{{ ruta.destino_nombre }}</strong>
                    <br><small>${{ ruta.precio }} | {{ ruta.duracion_horas }}h</small>
                  </label>
                </div>
              </div>
              <div class="rutas-seleccionadas">
                <h4>Rutas Seleccionadas:</h4>
                <ul>
                  <li v-for="rutaId in rutasSeleccionadas" :key="rutaId">
                    {{ obtenerNombreRuta(rutaId) }}
                  </li>
                  <li v-if="rutasSeleccionadas.length === 0" style="color: #7f8c8d;">
                    Ninguna ruta seleccionada
                  </li>
                </ul>
              </div>
            </div>
          </div>

          <div class="button-group">
            <button type="submit" class="btn btn-primary">Guardar Cooperativa</button>
            <button type="button" class="btn btn-secondary" @click="limpiarFormulario">Cancelar</button>
          </div>
        </form>

        <div v-if="mensajeAlerta.texto" :class="['alert', mensajeAlerta.tipo]">
          {{ mensajeAlerta.texto }}
        </div>
      </section>

      <!-- Tabla de Cooperativas -->
      <section class="table-section">
        <h2>Cooperativas Registradas</h2>
        
        <div class="table-controls">
          <input type="text" v-model="busqueda" placeholder="🔍 Buscar cooperativa..." class="search-input">
          <span class="counter">Total: {{ cooperativasFiltradas.length }}</span>
        </div>

        <div class="table-responsive">
          <table class="table">
            <thead>
              <tr>
                <th>Nombre</th>
                <th>URL</th>
                <th>Teléfono</th>
                <th>Estado</th>
                <th>Rutas</th>
                <th>Acciones</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="coop in cooperativasFiltradas" :key="coop.id">
                <td>{{ coop.nombre }}</td>
                <td><a :href="coop.url_sitio" target="_blank" rel="noopener">{{ coop.url_sitio }}</a></td>
                <td>{{ coop.telefono_contacto }}</td>
                <td>
                  <span :class="['badge', coop.activa ? 'activa' : 'inactiva']">
                    {{ coop.activa ? '✓ Activa' : '✗ Inactiva' }}
                  </span>
                </td>
                <td>
                  <button class="btn btn-sm" @click="mostrarRutas(coop)">
                    Ver {{ coop.rutas.length }} ruta(s)
                  </button>
                </td>
                <td>
                  <div class="action-buttons">
                    <button class="btn btn-info" @click="editarCooperativa(coop)">✏️ Editar</button>
                    <button class="btn btn-danger" @click="eliminarCooperativa(coop.id)">🗑️ Eliminar</button>
                  </div>
                </td>
              </tr>
            </tbody>
          </table>
          <p v-if="cooperativas.length === 0" class="sin-datos show">
            No hay cooperativas registradas. Crea una nueva cooperativa.
          </p>
        </div>
      </section>
    </main>

    <!-- Modal para ver detalles -->
    <div v-if="modalVisible" class="modal show" @click.self="cerrarModal">
      <div class="modal-content">
        <span class="close" @click="cerrarModal">&times;</span>
        <h2>Rutas de {{ cooperativaSeleccionada?.nombre }}</h2>
        <ul>
          <li v-for="ruta in cooperativaSeleccionada?.rutas" :key="ruta.id">
            <strong>{{ ruta.origen_nombre }}</strong> → <strong>{{ ruta.destino_nombre }}</strong>
            <br><small>Precio: ${{ ruta.precio }} | Duración: {{ ruta.duracion_horas }}h</small>
          </li>
        </ul>
      </div>
    </div>
  </div>
</template>

<script>
import { ref, computed, onMounted } from 'vue'
import { rutasAPI, cooperativasAPI } from '../api'

export default {
  name: 'CooperativasPage',
  setup() {
    const rutas = ref([])
    const cooperativas = ref([])
    const busqueda = ref('')
    const coopEnEdicion = ref(null)
    const mensajeAlerta = ref({ texto: '', tipo: '' })
    const rutasSeleccionadas = ref([])
    const modalVisible = ref(false)
    const cooperativaSeleccionada = ref(null)
    
    const formData = ref({
      nombre: '',
      url_sitio: '',
      telefono_contacto: '',
      activa: true
    })

    // Cargar datos iniciales
    const cargarRutas = async () => {
      try {
        const response = await rutasAPI.getAll()
        rutas.value = response.data
      } catch (error) {
        console.error('Error al cargar rutas:', error)
        mostrarAlerta('Error al cargar las rutas', 'error')
      }
    }

    const cargarCooperativas = async () => {
      try {
        const response = await cooperativasAPI.getAll()
        cooperativas.value = response.data
      } catch (error) {
        console.error('Error al cargar cooperativas:', error)
        mostrarAlerta('Error al cargar las cooperativas', 'error')
      }
    }

    // Filtrado de cooperativas
    const cooperativasFiltradas = computed(() => {
      if (!busqueda.value) return cooperativas.value
      
      const termino = busqueda.value.toLowerCase()
      return cooperativas.value.filter(coop => 
        coop.nombre.toLowerCase().includes(termino) ||
        coop.telefono_contacto.includes(termino)
      )
    })

    // Funciones auxiliares
    const obtenerNombreRuta = (rutaId) => {
      const ruta = rutas.value.find(r => r.id === rutaId)
      return ruta ? `${ruta.origen_nombre} → ${ruta.destino_nombre}` : ''
    }

    // Manejo del formulario
    const manejarSubmit = async () => {
      if (rutasSeleccionadas.value.length === 0) {
        mostrarAlerta('Debe seleccionar al menos una ruta', 'error')
        return
      }

      try {
        const data = {
          nombre: formData.value.nombre,
          url_sitio: formData.value.url_sitio,
          telefono_contacto: formData.value.telefono_contacto,
          activa: formData.value.activa,
          rutas_ids: rutasSeleccionadas.value
        }

        if (coopEnEdicion.value) {
          await cooperativasAPI.update(coopEnEdicion.value, data)
          mostrarAlerta('Cooperativa actualizada correctamente', 'success')
        } else {
          await cooperativasAPI.create(data)
          mostrarAlerta('Cooperativa creada correctamente', 'success')
        }

        limpiarFormulario()
        await cargarCooperativas()
      } catch (error) {
        const mensaje = error.response?.data?.error || 
                       error.response?.data?.nombre?.[0] ||
                       error.response?.data?.rutas_ids?.[0] ||
                       'Error al guardar la cooperativa'
        mostrarAlerta(mensaje, 'error')
      }
    }

    const editarCooperativa = (coop) => {
      coopEnEdicion.value = coop.id
      formData.value = {
        nombre: coop.nombre,
        url_sitio: coop.url_sitio,
        telefono_contacto: coop.telefono_contacto,
        activa: coop.activa
      }
      rutasSeleccionadas.value = coop.rutas.map(r => r.id)
      window.scrollTo({ top: 0, behavior: 'smooth' })
    }

    const eliminarCooperativa = async (id) => {
      if (!confirm('¿Estás seguro de que deseas eliminar esta cooperativa?')) return

      try {
        await cooperativasAPI.delete(id)
        mostrarAlerta('Cooperativa eliminada correctamente', 'success')
        await cargarCooperativas()
      } catch (error) {
        const mensaje = error.response?.data?.error || 'Error al eliminar la cooperativa'
        mostrarAlerta(mensaje, 'error')
      }
    }

    const limpiarFormulario = () => {
      formData.value = {
        nombre: '',
        url_sitio: '',
        telefono_contacto: '',
        activa: true
      }
      rutasSeleccionadas.value = []
      coopEnEdicion.value = null
      mensajeAlerta.value = { texto: '', tipo: '' }
    }

    const mostrarAlerta = (texto, tipo) => {
      mensajeAlerta.value = { texto, tipo }
      setTimeout(() => {
        mensajeAlerta.value = { texto: '', tipo: '' }
      }, 5000)
    }

    const mostrarRutas = (coop) => {
      cooperativaSeleccionada.value = coop
      modalVisible.value = true
    }

    const cerrarModal = () => {
      modalVisible.value = false
      cooperativaSeleccionada.value = null
    }

    onMounted(() => {
      cargarRutas()
      cargarCooperativas()
    })

    return {
      rutas,
      cooperativas,
      busqueda,
      coopEnEdicion,
      formData,
      mensajeAlerta,
      rutasSeleccionadas,
      modalVisible,
      cooperativaSeleccionada,
      cooperativasFiltradas,
      obtenerNombreRuta,
      manejarSubmit,
      editarCooperativa,
      eliminarCooperativa,
      limpiarFormulario,
      mostrarRutas,
      cerrarModal
    }
  }
}
</script>
