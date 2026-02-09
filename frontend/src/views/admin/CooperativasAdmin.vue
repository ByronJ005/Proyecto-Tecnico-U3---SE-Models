<template>
  <div class="cooperativas-admin">
    <div class="page-header">
      <h1>Gestión de Cooperativas</h1>
      <button @click="mostrarFormulario = true" class="btn-primary">
        ➕ Nueva Cooperativa
      </button>
    </div>

    <!-- Formulario -->
    <div v-if="mostrarFormulario" class="modal-overlay" @click.self="cerrarFormulario">
      <div class="modal-content large">
        <h2>{{ cooperativaEditando ? 'Editar Cooperativa' : 'Nueva Cooperativa' }}</h2>
        <form @submit.prevent="guardarCooperativa">
          <div class="form-row">
            <div class="form-group">
              <label>Nombre *</label>
              <input v-model="formulario.nombre" required />
            </div>
            <div class="form-group">
              <label>Teléfono *</label>
              <input v-model="formulario.telefono_contacto" required />
            </div>
          </div>

          <div class="form-group">
            <label>URL Sitio Web *</label>
            <input type="url" v-model="formulario.url_sitio" required />
          </div>

          <div class="form-group">
            <label>
              <input type="checkbox" v-model="formulario.activa" />
              Cooperativa Activa
            </label>
          </div>

          <div class="form-group">
            <label>Rutas y Precios *</label>
            <div class="rutas-selector">
              <div v-for="ruta in rutas" :key="ruta.id" class="ruta-item">
                <label class="ruta-checkbox">
                  <input 
                    type="checkbox" 
                    :value="ruta.id"
                    v-model="rutasSeleccionadas"
                  />
                  {{ ruta.origen_nombre }} → {{ ruta.destino_nombre }}
                </label>
                <input 
                  v-if="rutasSeleccionadas.includes(ruta.id)"
                  type="number"
                  v-model.number="precios[ruta.id]"
                  placeholder="Precio ($)"
                  step="0.50"
                  min="1"
                  class="precio-input"
                />
              </div>
            </div>
          </div>

          <div class="form-actions">
            <button type="button" @click="cerrarFormulario" class="btn-secondary">Cancelar</button>
            <button type="submit" class="btn-primary">Guardar</button>
          </div>
        </form>
      </div>
    </div>

    <!-- Lista -->
    <div class="cooperativas-grid">
      <div v-for="coop in cooperativas" :key="coop.id" class="coop-card">
        <div class="coop-header">
          <h3>{{ coop.nombre }}</h3>
          <span class="badge" :class="coop.activa ? 'badge-success' : 'badge-danger'">
            {{ coop.activa ? 'Activa' : 'Inactiva' }}
          </span>
        </div>
        <div class="coop-body">
          <p><strong>Tel:</strong> {{ coop.telefono_contacto }}</p>
          <p><strong>Web:</strong> <a :href="coop.url_sitio" target="_blank">{{ coop.url_sitio }}</a></p>
          <p><strong>Rutas:</strong> {{ coop.rutas?.length || 0 }}</p>
        </div>
        <div class="coop-actions">
          <button @click="editarCooperativa(coop)" class="btn-icon">✏️</button>
          <button @click="eliminarCooperativa(coop.id)" class="btn-icon btn-danger">🗑️</button>
        </div>
      </div>
    </div>
  </div>
</template>

<script>
import { cooperativasAPI, rutasAPI, rutasCooperativaAPI } from '@/api'

export default {
  name: 'CooperativasAdmin',
  data() {
    return {
      cooperativas: [],
      rutas: [],
      mostrarFormulario: false,
      cooperativaEditando: null,
      formulario: {
        nombre: '',
        url_sitio: '',
        telefono_contacto: '',
        activa: true
      },
      rutasSeleccionadas: [],
      precios: {}
    }
  },
  created() {
    this.cargarDatos()
  },
  methods: {
    async cargarDatos() {
      try {
        const [coopRes, rutasRes] = await Promise.all([
          cooperativasAPI.getAll(),
          rutasAPI.getAll()
        ])
        this.cooperativas = coopRes.data
        this.rutas = rutasRes.data
      } catch (error) {
        console.error('Error:', error)
      }
    },
    async editarCooperativa(coop) {
      this.cooperativaEditando = coop.id
      this.formulario = {
        nombre: coop.nombre,
        url_sitio: coop.url_sitio,
        telefono_contacto: coop.telefono_contacto,
        activa: coop.activa
      }
      
      // Cargar rutas y precios de esta cooperativa
      try {
        const res = await rutasCooperativaAPI.getAll(coop.id)
        this.rutasSeleccionadas = res.data.map(rc => rc.ruta)
        this.precios = {}
        res.data.forEach(rc => {
          this.precios[rc.ruta] = parseFloat(rc.precio)
        })
      } catch (error) {
        console.error('Error al cargar rutas:', error)
      }
      
      this.mostrarFormulario = true
    },
    async guardarCooperativa() {
      try {
        // Preparar datos de cooperativa
        const dataCooperativa = { ...this.formulario }
        
        // Para crear, necesitamos incluir rutas_ids temporalmente
        if (!this.cooperativaEditando) {
          dataCooperativa.rutas_ids = this.rutasSeleccionadas
        }
        
        let coopId
        if (this.cooperativaEditando) {
          await cooperativasAPI.update(this.cooperativaEditando, dataCooperativa)
          coopId = this.cooperativaEditando
        } else {
          const res = await cooperativasAPI.create(dataCooperativa)
          coopId = res.data.id
        }
        
        // Guardar precios de rutas
        if (this.cooperativaEditando) {
          // Eliminar rutas anteriores y crear nuevas
          const rutasActuales = await rutasCooperativaAPI.getAll(coopId)
          for (const rc of rutasActuales.data) {
            await rutasCooperativaAPI.delete(rc.id)
          }
        }
        
        // Crear nuevas relaciones ruta-cooperativa con precios
        for (const rutaId of this.rutasSeleccionadas) {
          await rutasCooperativaAPI.create({
            cooperativa: coopId,
            ruta: rutaId,
            precio: this.precios[rutaId] || 0
          })
        }
        
        alert('Cooperativa guardada correctamente')
        this.cerrarFormulario()
        this.cargarDatos()
      } catch (error) {
        console.error('Error:', error)
        alert('Error al guardar cooperativa')
      }
    },
    async eliminarCooperativa(id) {
      if (!confirm('¿Eliminar cooperativa?')) return
      try {
        await cooperativasAPI.delete(id)
        alert('Cooperativa eliminada')
        this.cargarDatos()
      } catch (error) {
        alert('Error al eliminar')
      }
    },
    cerrarFormulario() {
      this.mostrarFormulario = false
      this.cooperativaEditando = null
      this.formulario = {
        nombre: '',
        url_sitio: '',
        telefono_contacto: '',
        activa: true
      }
      this.rutasSeleccionadas = []
      this.precios = {}
    }
  }
}
</script>

<style scoped>
@import '@/styles/admin-common.css';

.cooperativas-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(350px, 1fr));
  gap: 1.5rem;
  margin-top: 2rem;
}

.coop-card {
  background: white;
  border-radius: 8px;
  box-shadow: 0 2px 8px rgba(0,0,0,0.1);
  padding: 1.5rem;
}

.coop-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 1rem;
  padding-bottom: 1rem;
  border-bottom: 1px solid #eee;
}

.coop-header h3 {
  margin: 0;
  font-size: 1.25rem;
}

.badge {
  padding: 0.25rem 0.75rem;
  border-radius: 12px;
  font-size: 0.75rem;
  font-weight: 600;
}

.badge-success {
  background: #d1fae5;
  color: #065f46;
}

.badge-danger {
  background: #fee2e2;
  color: #991b1b;
}

.coop-body p {
  margin: 0.5rem 0;
  font-size: 0.9rem;
}

.coop-actions {
  display: flex;
  gap: 0.5rem;
  margin-top: 1rem;
  padding-top: 1rem;
  border-top: 1px solid #eee;
}

.rutas-selector {
  max-height: 300px;
  overflow-y: auto;
  border: 1px solid #ddd;
  border-radius: 4px;
  padding: 1rem;
}

.ruta-item {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 0.5rem 0;
  border-bottom: 1px solid #f0f0f0;
}

.ruta-checkbox {
  flex: 1;
}

.precio-input {
  width: 120px;
  margin-left: 1rem;
}

.modal-content.large {
  max-width: 700px;
}
</style>
