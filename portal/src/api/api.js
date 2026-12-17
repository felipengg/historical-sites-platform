import axios from 'axios'

// Configurar la URL base de la API
const API_URL = import.meta.env.VITE_API_URL || 'http://127.0.0.1:5000/api'

// Crear instancia de axios
const apiClient = axios.create({
  baseURL: API_URL,
  headers: {
    'Content-Type': 'application/json'
  }
})

// Interceptor para agregar token JWT automáticamente
apiClient.interceptors.request.use(
  (config) => {
    const token = localStorage.getItem('jwt_token')
    if (token) {
      config.headers.Authorization = `Bearer ${token}`
    }
    return config
  },
  (error) => {
    return Promise.reject(error)
  }
)

// Interceptor para manejar errores globalmente
apiClient.interceptors.response.use(
  (response) => response,
  (error) => {
    console.error('API Error:', error.response?.data || error.message)
    
    // Si el token expiró o es inválido, redirigir a logout
    if (error.response?.status === 401) {
      localStorage.removeItem('jwt_token')
      // Opcionalmente podrías redirigir o mostrar un mensaje
    }
    
    return Promise.reject(error)
  }
)

// ==================== HELLO ====================

export const getHello = () => {
  return apiClient.get('')
}

// ==================== SITIOS ====================

/**
 * Obtiene todos los sitios con filtros y paginación
 */
export const getSitios = (params = {}) => {
  return apiClient.get('/sites', { params }) 
}

/**
 * Obtiene un sitio por ID
 */
export const getSitioById = (id) => {
  return apiClient.get(`/sites/${id}`)
}

/**
 * Obtiene los sitios más visitados
 */
export const getSitiosMasVisitados = (limit = 5) => {
  return apiClient.get('/sites/visits', { params: { limit } })
}

/**
 * Obtiene los sitios mejor puntuados
 */
export const getSitiosMejorPuntuados = (limit = 5) => {
  return apiClient.get('/sites/stars', { params: { limit } })
}

// ==================== RESEÑAS ====================

/**
 * Obtiene las reseñas de un sitio
 */
export const getReviews = (siteId, params = {}) => {
  return apiClient.get(`/sites/${siteId}/reviews`, { params })
}

/**
 * Crea una nueva reseña
 */
export const createReview = (siteId, data) => {
  return apiClient.post(`/sites/${siteId}/reviews`, data)
}

/**
 * Edita una reseña
 */
export const editReview = (siteId, reviewId, data) => {
  return apiClient.put(`/sites/${siteId}/reviews/${reviewId}`, data)
}

/**
 * Elimina una reseña
 */
export const deleteReview = (siteId, reviewId) => {
  return apiClient.delete(`/sites/${siteId}/reviews/${reviewId}`)
}

// ==================== TAGS ====================

/**
 * Obtiene todos los tags
 */
export const getTags = () => {
  return apiClient.get('/tags')
}

// ==================== PROVINCIAS ====================

export async function getProvincias() {
  const res = await apiClient.get('/provincias');
  return await res.data;
}


// ==================== FAVORITOS ====================

/**
 * Agrega un sitio a favoritos
 */
export const addFavorito = (siteId) => {
  return apiClient.post(`/sites/${siteId}/favorite`)
}

/**
 * Remueve un sitio de favoritos
 */
export const removeFavorito = (siteId) => {
  return apiClient.delete(`/sites/${siteId}/favorite`)
}

/**
 * Obtiene los sitios favoritos del usuario
 */
export const getFavoritos = () => {
  return apiClient.get('/me/favorites')
}

/**
 * Obtiene las reseñas del usuario
 */
export const getMyReviews = (params = {}) => {
  return apiClient.get('/me/reviews', { params })
}

/**
 * Verifica si un sitio está en favoritos
 */
export const isFavorite = (siteId) => {
  return apiClient.get(`/sites/${siteId}/is-favorite`)
}

/**
 * Verifica si el usuario puede reseñar un sitio, incluye el motivo si no puede
 */
export const canReview = (siteId) => {
  return apiClient.get(`/sites/${siteId}/reviews/me`)
}

// Export both named and default
export { apiClient }
export default apiClient
