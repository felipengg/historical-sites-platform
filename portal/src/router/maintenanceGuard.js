import axios from 'axios'

const API_URL = import.meta.env.VITE_API_URL || 'http://127.0.0.1:5000/api'

/**
 * Verifica si el portal está en modo mantenimiento
 * @returns {Promise<{isMaintenanceMode: boolean, message: string}>}
 */
export async function checkMaintenanceMode() {
  try {
    const response = await axios.get(`${API_URL}/feature-flags/portal-maintenance`)
    return {
      isMaintenanceMode: response.data.enabled,
      message: response.data.message || 'El portal está en mantenimiento. Vuelve pronto.'
    }
  } catch (error) {
    console.error('Error checking maintenance mode:', error)
    return {
      isMaintenanceMode: false,
      message: ''
    }
  }
}

/**
 * Guard para proteger rutas cuando está en modo mantenimiento
 */
export async function maintenanceGuard(to, from, next) {
  const { isMaintenanceMode, message } = await checkMaintenanceMode()
  
  if (isMaintenanceMode && to.name !== 'maintenance') {
    next({ 
      name: 'maintenance', 
      query: { message: encodeURIComponent(message) }
    })
  } else if (!isMaintenanceMode && to.name === 'maintenance') {
    next({ name: 'home' })
  } else {
    next()
  }
}
