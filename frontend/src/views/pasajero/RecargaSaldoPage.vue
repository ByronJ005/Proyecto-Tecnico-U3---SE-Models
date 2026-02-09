<template>
  <div class="recarga-saldo-page">
    <div class="recarga-card">
      <h1>💳 Recargar Saldo</h1>
      <p class="subtitle">Ingresa el monto que deseas recargar a tu billetera</p>

      <div class="saldo-actual">
        <span class="label">Saldo Actual:</span>
        <span class="monto">${{ saldoActual }}</span>
      </div>

      <form @submit.prevent="realizarRecarga" class="recarga-form">
        <div class="form-group">
          <label for="monto">Monto a Recargar ($)</label>
          <input
            type="number"
            id="monto"
            v-model.number="montoRecarga"
            min="1"
            step="0.01"
            placeholder="Ej: 50.00"
            required
          />
        </div>

        <div class="montos-rapidos">
          <p class="label-rapido">Montos rápidos:</p>
          <button
            type="button"
            v-for="monto in montosRapidos"
            :key="monto"
            @click="seleccionarMontoRapido(monto)"
            class="btn-monto-rapido"
          >
            ${{ monto }}
          </button>
        </div>

        <div class="resumen" v-if="montoRecarga > 0">
          <div class="resumen-item">
            <span>Saldo Actual:</span>
            <span>${{ saldoActual.toFixed(2) }}</span>
          </div>
          <div class="resumen-item">
            <span>Monto a Recargar:</span>
            <span class="positivo">+${{ montoRecarga.toFixed(2) }}</span>
          </div>
          <div class="resumen-item total">
            <span>Nuevo Saldo:</span>
            <span>${{ (saldoActual + montoRecarga).toFixed(2) }}</span>
          </div>
        </div>

        <div class="form-actions">
          <button type="submit" class="btn-recarga" :disabled="montoRecarga <= 0 || cargando">
            <span v-if="!cargando">✓ Confirmar Recarga</span>
            <span v-else>⏳ Procesando...</span>
          </button>
          <button type="button" @click="cancelar" class="btn-cancelar" :disabled="cargando">
            Cancelar
          </button>
        </div>
      </form>

      <div v-if="mensaje" :class="['mensaje', mensaje.tipo]">
        {{ mensaje.texto }}
      </div>
    </div>
  </div>
</template>

<script>
import { billeterasAPI, usuariosAPI } from '@/api'

export default {
  name: 'RecargaSaldoPage',
  data() {
    return {
      usuarioId: 4, // En producción vendría de autenticación
      billeteraId: 4,
      saldoActual: 0,
      montoRecarga: 0,
      montosRapidos: [10, 20, 50, 100, 200],
      cargando: false,
      mensaje: null
    }
  },
  created() {
    this.cargarSaldo()
  },
  methods: {
    async cargarSaldo() {
      try {
        const res = await usuariosAPI.getBilletera(this.usuarioId)
        this.saldoActual = parseFloat(res.data.saldo)
      } catch (error) {
        console.error('Error al cargar saldo:', error)
        this.mostrarMensaje('Error al cargar el saldo actual', 'error')
      }
    },
    seleccionarMontoRapido(monto) {
      this.montoRecarga = monto
    },
    async realizarRecarga() {
      if (this.montoRecarga <= 0) {
        this.mostrarMensaje('El monto debe ser mayor a 0', 'error')
        return
      }

      this.cargando = true
      this.mensaje = null

      try {
        await billeterasAPI.acreditar(this.billeteraId, {
          monto: this.montoRecarga,
          concepto: 'Recarga de saldo'
        })

        this.mostrarMensaje(
          `¡Recarga exitosa! Se han acreditado $${this.montoRecarga.toFixed(2)} a tu cuenta`,
          'success'
        )

        // Actualizar saldo y limpiar formulario
        await this.cargarSaldo()
        this.montoRecarga = 0

        // Emitir evento para actualizar saldo en el dashboard
        this.$emit('actualizar-saldo')

        // Redirigir después de 2 segundos
        setTimeout(() => {
          this.$router.push('/pasajero/reservas')
        }, 2000)

      } catch (error) {
        console.error('Error al realizar recarga:', error)
        this.mostrarMensaje(
          error.response?.data?.error || 'Error al procesar la recarga',
          'error'
        )
      } finally {
        this.cargando = false
      }
    },
    cancelar() {
      this.$router.push('/pasajero/reservas')
    },
    mostrarMensaje(texto, tipo) {
      this.mensaje = { texto, tipo }
      setTimeout(() => {
        this.mensaje = null
      }, 5000)
    }
  }
}
</script>

<style scoped>
.recarga-saldo-page {
  max-width: 600px;
  margin: 0 auto;
  padding: 2rem;
}

.recarga-card {
  background: white;
  border-radius: 12px;
  padding: 2rem;
  box-shadow: 0 4px 12px rgba(74, 144, 226, 0.1);
}

.recarga-card h1 {
  font-size: 2rem;
  color: #2C3E50;
  margin: 0 0 0.5rem 0;
  text-align: center;
}

.subtitle {
  text-align: center;
  color: #6B7C93;
  margin: 0 0 2rem 0;
}

.saldo-actual {
  background: linear-gradient(135deg, #F0F8FF 0%, #E0F2FF 100%);
  padding: 1.5rem;
  border-radius: 8px;
  margin-bottom: 2rem;
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.saldo-actual .label {
  color: #6B7C93;
  font-weight: 600;
}

.saldo-actual .monto {
  font-size: 1.5rem;
  font-weight: bold;
  color: #4A90E2;
}

.recarga-form {
  margin-top: 1.5rem;
}

.form-group {
  margin-bottom: 1.5rem;
}

.form-group label {
  display: block;
  margin-bottom: 0.5rem;
  color: #2C3E50;
  font-weight: 600;
}

.form-group input {
  width: 100%;
  padding: 0.75rem;
  border: 2px solid #D4E8F5;
  border-radius: 8px;
  font-size: 1rem;
  font-family: Georgia, serif;
  transition: border-color 0.3s;
}

.form-group input:focus {
  outline: none;
  border-color: #4A90E2;
}

.montos-rapidos {
  margin-bottom: 1.5rem;
}

.label-rapido {
  color: #6B7C93;
  margin-bottom: 0.75rem;
  font-weight: 600;
}

.btn-monto-rapido {
  padding: 0.5rem 1rem;
  margin: 0.25rem;
  background: #F0F8FF;
  border: 2px solid #D4E8F5;
  border-radius: 20px;
  cursor: pointer;
  transition: all 0.3s;
  font-family: Georgia, serif;
  color: #4A90E2;
  font-weight: 600;
}

.btn-monto-rapido:hover {
  background: #4A90E2;
  color: white;
  border-color: #4A90E2;
}

.resumen {
  background: #F0F8FF;
  padding: 1.5rem;
  border-radius: 8px;
  margin-bottom: 1.5rem;
}

.resumen-item {
  display: flex;
  justify-content: space-between;
  padding: 0.5rem 0;
  color: #2C3E50;
}

.resumen-item.total {
  margin-top: 0.75rem;
  padding-top: 0.75rem;
  border-top: 2px solid #D4E8F5;
  font-weight: bold;
  font-size: 1.1rem;
  color: #4A90E2;
}

.positivo {
  color: #5FCF80;
  font-weight: 600;
}

.form-actions {
  display: flex;
  gap: 1rem;
  margin-top: 1.5rem;
}

.btn-recarga,
.btn-cancelar {
  flex: 1;
  padding: 0.875rem 1.5rem;
  border: none;
  border-radius: 8px;
  font-size: 1rem;
  font-weight: 600;
  cursor: pointer;
  transition: all 0.3s;
  font-family: Georgia, serif;
}

.btn-recarga {
  background: linear-gradient(135deg, #87CEEB 0%, #4A90E2 100%);
  color: white;
}

.btn-recarga:hover:not(:disabled) {
  transform: translateY(-2px);
  box-shadow: 0 4px 12px rgba(74, 144, 226, 0.3);
}

.btn-recarga:disabled {
  opacity: 0.6;
  cursor: not-allowed;
}

.btn-cancelar {
  background: white;
  border: 2px solid #D4E8F5;
  color: #6B7C93;
}

.btn-cancelar:hover:not(:disabled) {
  background: #F0F8FF;
}

.mensaje {
  margin-top: 1.5rem;
  padding: 1rem;
  border-radius: 8px;
  text-align: center;
  animation: slideIn 0.3s ease;
}

.mensaje.success {
  background: #E8F8EF;
  color: #5FCF80;
  border: 2px solid #5FCF80;
}

.mensaje.error {
  background: #FFE8E8;
  color: #FF6B6B;
  border: 2px solid #FF6B6B;
}

@keyframes slideIn {
  from {
    opacity: 0;
    transform: translateY(-10px);
  }
  to {
    opacity: 1;
    transform: translateY(0);
  }
}

@media (max-width: 768px) {
  .recarga-saldo-page {
    padding: 1rem;
  }

  .recarga-card {
    padding: 1.5rem;
  }

  .recarga-card h1 {
    font-size: 1.5rem;
  }

  .form-actions {
    flex-direction: column;
  }
}
</style>
