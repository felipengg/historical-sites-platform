<template>
  <div class="auth-callback">
    <div class="loading-container">
      <div class="spinner"></div>
      <p>{{ message }}</p>
    </div>
  </div>
</template>

<script setup>
import { onMounted, ref } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import { useAuthStore } from '@/stores/auth'

const router = useRouter()
const route = useRoute()
const authStore = useAuthStore()
const message = ref('Completando autenticación...')

onMounted(async () => {
  const token = route.query.token
  
  if (!token) {
    message.value = 'Error: No se recibió token de autenticación'
    setTimeout(() => {
      router.push('/')
    }, 2000)
    return
  }
  
  const success = await authStore.handleAuthCallback(token)
  
  if (success) {
    message.value = '¡Autenticación exitosa! Redirigiendo...'
    
    // Obtener la URL guardada antes del login
    const redirectUrl = localStorage.getItem('redirect_after_login')
    localStorage.removeItem('redirect_after_login')
    
    setTimeout(() => {
      router.push(redirectUrl || '/')
    }, 1000)
  } else {
    message.value = 'Error al autenticar. Redirigiendo...'
    setTimeout(() => {
      router.push('/')
    }, 2000)
  }
})
</script>

<style scoped>
.auth-callback {
  min-height: 100vh;
  display: flex;
  align-items: center;
  justify-content: center;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
}

.loading-container {
  text-align: center;
  color: white;
}

.spinner {
  width: 50px;
  height: 50px;
  border: 4px solid rgba(255, 255, 255, 0.3);
  border-top-color: white;
  border-radius: 50%;
  animation: spin 1s linear infinite;
  margin: 0 auto 20px;
}

@keyframes spin {
  to { transform: rotate(360deg); }
}

.loading-container p {
  font-size: 18px;
  font-weight: 500;
  margin: 0;
}
</style>
