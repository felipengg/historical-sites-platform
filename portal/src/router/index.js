import { createRouter, createWebHistory } from 'vue-router'
import HomeView from '../views/HomeView.vue'
import AuthCallback from '../views/AuthCallback.vue'
import SiteDetailView from '../views/SiteDetailView.vue'
import SitesListView from '../views/SitesListView.vue'
import ProfileView from '../views/ProfileView.vue'
import MaintenanceView from '../views/MaintenanceView.vue'
import { maintenanceGuard } from './maintenanceGuard'


const router = createRouter({
  history: createWebHistory(import.meta.env.BASE_URL),
  routes: [
    {
      path: '/',
      name: 'home',
      component: HomeView,
    },
    {
      path: '/sitios/:id',
      name: 'site-detail',
      component: () => import('../views/SiteDetailView.vue'),
      props: true,
    },
    {
      path: '/about',
      name: 'about',
      component: () => import('../views/AboutView.vue'),
    },
    {
      path:'/sitios',
      name: 'site-list',
      component: SitesListView
    },
    {
      path: '/auth/callback',
      name: 'auth-callback',
      component: AuthCallback,
    },
    {
      path: '/perfil',
      name: 'Profile',
      component: ProfileView,
      meta: { requiresAuth: true }
    },
    {
      path: '/maintenance',
      name: 'maintenance',
      component: MaintenanceView,
    },
  ],
})

// Aplicar el guard de mantenimiento a todas las rutas
router.beforeEach(maintenanceGuard)

export default router
