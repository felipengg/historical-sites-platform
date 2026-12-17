import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import axios from 'axios'

const API_URL = import.meta.env.VITE_API_URL || 'http://127.0.0.1:5000/api'

export const useAuthStore = defineStore('auth', () => {
  // State
  const user = ref(null)
  const token = ref(localStorage.getItem('jwt_token') || null)
  const loading = ref(false)
  const error = ref(null)

  // Getters
  const isAuthenticated = computed(() => !!token.value && !!user.value)

  // Actions
  const setToken = (newToken) => {
    token.value = newToken
    if (newToken) {
      localStorage.setItem('jwt_token', newToken)
      // Configurar axios para incluir el token en todas las peticiones
      axios.defaults.headers.common['Authorization'] = `Bearer ${newToken}`
    } else {
      localStorage.removeItem('jwt_token')
      delete axios.defaults.headers.common['Authorization']
    }
  }

  const fetchUser = async () => {
    if (!token.value) return

    try {
      loading.value = true
      error.value = null
      
      const response = await axios.get(`${API_URL}/auth/me`, {
        headers: {
          Authorization: `Bearer ${token.value}`
        }
      })
      
      user.value = response.data.data
      console.log('User fetched:', user.value)
    } catch (err) {
      console.error('Error al obtener usuario:', err)
      error.value = err.response?.data?.error || 'Error al obtener usuario'
      // Si el token es inválido, limpiar
      if (err.response?.status === 401) {
        logout()
      }
    } finally {
      loading.value = false
    }
  }

  const handleAuthCallback = async (tokenFromUrl) => {
    try {
      loading.value = true
      error.value = null
      
      setToken(tokenFromUrl)
      await fetchUser()
      
      return true
    } catch (err) {
      console.error('Error en callback de autenticación:', err)
      error.value = 'Error al completar autenticación'
      return false
    } finally {
      loading.value = false
    }
  }

  const logout = () => {
    user.value = null
    setToken(null)
    error.value = null
  }

  const initAuth = async () => {
    if (token.value) {
      await fetchUser()
    }
  }

  // Inicializar si hay token guardado
  if (token.value) {
    axios.defaults.headers.common['Authorization'] = `Bearer ${token.value}`
  }

  return {
    // State
    user,
    token,
    loading,
    error,
    // Getters
    isAuthenticated,
    // Actions
    setToken,
    fetchUser,
    handleAuthCallback,
    logout,
    initAuth
  }
})
