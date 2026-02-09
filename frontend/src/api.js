import axios from 'axios'

const API_URL = 'http://localhost:8000/api'

const api = axios.create({
  baseURL: API_URL,
  headers: {
    'Content-Type': 'application/json',
  }
})

// ========== CIUDADES ==========
export const ciudadesAPI = {
  getAll: () => api.get('/ciudades/'),
  get: (id) => api.get(`/ciudades/${id}/`),
  getClima: (id) => api.get(`/ciudades/${id}/clima/`)
}

// ========== RUTAS ==========
export const rutasAPI = {
  getAll: () => api.get('/rutas/'),
  get: (id) => api.get(`/rutas/${id}/`),
  create: (data) => api.post('/rutas/', data),
  update: (id, data) => api.put(`/rutas/${id}/`, data),
  delete: (id) => api.delete(`/rutas/${id}/`)
}

// ========== COOPERATIVAS ==========
export const cooperativasAPI = {
  getAll: () => api.get('/cooperativas/'),
  get: (id) => api.get(`/cooperativas/${id}/`),
  create: (data) => api.post('/cooperativas/', data),
  update: (id, data) => api.put(`/cooperativas/${id}/`, data),
  delete: (id) => api.delete(`/cooperativas/${id}/`)
}

// ========== RUTAS COOPERATIVA ==========
export const rutasCooperativaAPI = {
  getAll: (cooperativaId = null) => {
    const params = cooperativaId ? { cooperativa_id: cooperativaId } : {}
    return api.get('/rutas-cooperativa/', { params })
  },
  create: (data) => api.post('/rutas-cooperativa/', data),
  update: (id, data) => api.put(`/rutas-cooperativa/${id}/`, data),
  delete: (id) => api.delete(`/rutas-cooperativa/${id}/`)
}

// ========== USUARIOS ==========
export const usuariosAPI = {
  getAll: () => api.get('/usuarios/'),
  get: (id) => api.get(`/usuarios/${id}/`),
  create: (data) => api.post('/usuarios/', data),
  getBilletera: (id) => api.get(`/usuarios/${id}/billetera/`),
  getNotificaciones: (id) => api.get(`/usuarios/${id}/notificaciones/`),
  getMisPasajes: (id) => api.get(`/usuarios/${id}/mis_pasajes/`)
}

// ========== BILLETERAS ==========
export const billeterasAPI = {
  getAll: () => api.get('/billeteras/'),
  acreditar: (id, data) => api.post(`/billeteras/${id}/acreditar/`, data),
  debitar: (id, data) => api.post(`/billeteras/${id}/debitar/`, data)
}

// ========== BUSES ==========
export const busesAPI = {
  getAll: (cooperativaId = null, activo = null) => {
    const params = {}
    if (cooperativaId) params.cooperativa_id = cooperativaId
    if (activo !== null) params.activo = activo
    return api.get('/buses/', { params })
  },
  get: (id) => api.get(`/buses/${id}/`),
  create: (data) => api.post('/buses/', data),
  update: (id, data) => api.put(`/buses/${id}/`, data),
  delete: (id) => api.delete(`/buses/${id}/`)
}

// ========== TURNOS ==========
export const turnosAPI = {
  getAll: (params = {}) => api.get('/turnos/', { params }),
  get: (id) => api.get(`/turnos/${id}/`),
  create: (data) => api.post('/turnos/', data),
  update: (id, data) => api.put(`/turnos/${id}/`, data),
  delete: (id) => api.delete(`/turnos/${id}/`),
  buscar: (data) => api.post('/turnos/buscar/', data),
  verAsientos: (id) => api.get(`/turnos/${id}/asientos/`)
}

// ========== RESERVAS ==========
export const reservasAPI = {
  crear: (data) => api.post('/reservas/crear/', data)
}

// ========== PASAJES ==========
export const pasajesAPI = {
  getSolicitados: () => api.get('/pasajes-solicitados/'),
  getConfirmados: () => api.get('/pasajes-confirmados/'),
  confirmar: (id) => api.post(`/pasajes-solicitados/${id}/confirmar/`)
}

// ========== CONTRATOS ==========
export const contratosAPI = {
  getAll: () => api.get('/contratos/'),
  get: (id) => api.get(`/contratos/${id}/`)
}

// ========== NOTIFICACIONES ==========
export const notificacionesAPI = {
  getAll: (usuarioId = null, leida = null) => {
    const params = {}
    if (usuarioId) params.usuario_id = usuarioId
    if (leida !== null) params.leida = leida
    return api.get('/notificaciones/', { params })
  },
  marcarLeida: (id) => api.post(`/notificaciones/${id}/marcar-leida/`),
  marcarTodasLeidas: (usuarioId) => api.post('/notificaciones/marcar-todas-leidas/', { usuario_id: usuarioId })
}

// ========== CONFIGURACIÓN ==========
export const configAPI = {
  getDatabaseConfig: () => api.get('/config/database/')
}

export default api

