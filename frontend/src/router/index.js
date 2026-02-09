import { createRouter, createWebHistory } from 'vue-router'
import HomePage from '../views/HomePageNew.vue'

// Dashboards
import AdminDashboard from '../views/admin/AdminDashboard.vue'
import PasajeroDashboard from '../views/pasajero/PasajeroDashboard.vue'

// Vistas Admin
import RutasAdmin from '../views/admin/RutasAdmin.vue'
import CooperativasAdmin from '../views/admin/CooperativasAdmin.vue'
import BusesAdmin from '../views/admin/BusesAdmin.vue'
import TurnosAdmin from '../views/admin/TurnosAdmin.vue'

// Vistas Pasajero
import ReservasPage from '../views/pasajero/ReservasPage.vue'
import NotificacionesPage from '../views/pasajero/NotificacionesPage.vue'
import RecargaSaldoPage from '../views/pasajero/RecargaSaldoPage.vue'
import MisPasajesPage from '../views/pasajero/MisPasajesPage.vue'

const routes = [
  {
    path: '/',
    name: 'Home',
    component: HomePage
  },
  {
    path: '/admin',
    component: AdminDashboard,
    children: [
      {
        path: 'rutas',
        name: 'AdminRutas',
        component: RutasAdmin
      },
      {
        path: 'cooperativas',
        name: 'AdminCooperativas',
        component: CooperativasAdmin
      },
      {
        path: 'buses',
        name: 'AdminBuses',
        component: BusesAdmin
      },
      {
        path: 'turnos',
        name: 'AdminTurnos',
        component: TurnosAdmin
      }
    ]
  },
  {
    path: '/pasajero',
    component: PasajeroDashboard,
    children: [
      {
        path: 'reservas',
        name: 'Reservas',
        component: ReservasPage
      },
      {
        path: 'recarga',
        name: 'RecargaSaldo',
        component: RecargaSaldoPage
      },
      {
        path: 'mis-pasajes',
        name: 'MisPasajes',
        component: MisPasajesPage
      },
      {
        path: 'notificaciones',
        name: 'Notificaciones',
        component: NotificacionesPage
      }
    ]
  }
]

const router = createRouter({
  history: createWebHistory(),
  routes
})

export default router

