<template>
  <div class="modal" :class="{ show: showModal }" v-if="showModal">
    <div class="modal-background" @click="handleClose"></div>

    <div class="modal-content" role="dialog" aria-modal="true">
      <!-- Header -->
      <div class="modal-header">
        <h5 class="modal-title">Iniciar sesión</h5>
        <button type="button" class="btn-close" @click="handleClose" aria-label="Close">×</button>
      </div>

      <!-- Body -->
      <div class="modal-body">
        <div class="login-message">
          <svg class="info-icon" xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="currentColor">
            <path d="M12 2C6.48 2 2 6.48 2 12s4.48 10 10 10 10-4.48 10-10S17.52 2 12 2zm1 15h-2v-2h2v2zm0-4h-2V7h2v6z"/>
          </svg>
          
          <p class="message-text">
            {{ currentMessage }}
          </p>

        </div>
      </div>

      <!-- Footer -->
      <div class="modal-footer">
        <button type="button" class="btn btn-secondary" @click="handleClose">
          Cancelar
        </button>
        <button type="button" class="btn btn-primary" @click="handleLogin">
          <svg class="google-icon" xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24">
            <path fill="#4285F4" d="M22.56 12.25c0-.78-.07-1.53-.2-2.25H12v4.26h5.92c-.26 1.37-1.04 2.53-2.21 3.31v2.77h3.57c2.08-1.92 3.28-4.74 3.28-8.09z"/>
            <path fill="#34A853" d="M12 23c2.97 0 5.46-.98 7.28-2.66l-3.57-2.77c-.98.66-2.23 1.06-3.71 1.06-2.86 0-5.29-1.93-6.16-4.53H2.18v2.84C3.99 20.53 7.7 23 12 23z"/>
            <path fill="#FBBC05" d="M5.84 14.09c-.22-.66-.35-1.36-.35-2.09s.13-1.43.35-2.09V7.07H2.18C1.43 8.55 1 10.22 1 12s.43 3.45 1.18 4.93l2.85-2.22.81-.62z"/>
            <path fill="#EA4335" d="M12 5.38c1.62 0 3.06.56 4.21 1.64l3.15-3.15C17.45 2.09 14.97 1 12 1 7.7 1 3.99 3.47 2.18 7.07l3.66 2.84c.87-2.6 3.3-4.53 6.16-4.53z"/>
          </svg>
          Iniciar sesión con Google
        </button>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref } from 'vue'

const props = defineProps({
  message: {
    type: String,
    default: "Para escribir una reseña necesitas iniciar sesión con tu cuenta de Google."
  }
})

const showModal = ref(false)
const currentMessage = ref(props.message)

const handleOpen = (customMessage = null) => {
  if (customMessage) {
    currentMessage.value = customMessage
  } else {
    currentMessage.value = props.message
  }

  showModal.value = true
}


const handleClose = () => {
  showModal.value = false
}

const handleLogin = () => {
  // Guardar la URL actual para redirigir después del login
  localStorage.setItem('redirect_after_login', window.location.pathname + window.location.search)
  
  // Construir URL del backend correctamente
  let backendUrl = import.meta.env.VITE_API_URL || 'http://127.0.0.1:5000/api'
  
  // Remover /api del final si existe
  if (backendUrl.endsWith('/api')) {
    backendUrl = backendUrl.slice(0, -4)
  }
  
  const frontendUrl = window.location.origin
  
  console.log('Backend URL:', backendUrl)
  console.log('Frontend URL:', frontendUrl)
  console.log('Full redirect URL:', `${backendUrl}/api/auth/google/login?frontend_url=${encodeURIComponent(frontendUrl)}`)
  
  // Cerrar modal y redirigir
  showModal.value = false
  window.location.href = `${backendUrl}/api/auth/google/login?frontend_url=${encodeURIComponent(frontendUrl)}`
}

defineExpose({
  handleOpen,
})

</script>

<style scoped>
.modal {
  position: fixed;
  top: 0;
  left: 0;
  width: 100%;
  height: 100%;
  z-index: 10000;
  display: none;
}

.modal.show {
  display: flex;
  justify-content: center;
  align-items: center;
}

.modal-background {
  position: absolute;
  top: 0;
  left: 0;
  width: 100%;
  height: 100%;
  background: rgba(0, 0, 0, 0.5);
  animation: fadeIn 0.2s ease;
}

.modal-content {
  position: relative;
  background: white;
  border-radius: 12px;
  box-shadow: 0 8px 32px rgba(0, 0, 0, 0.2);
  width: 90%;
  max-width: 500px;
  z-index: 1;
  animation: slideUp 0.3s ease;
  overflow: hidden;
}

.modal-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 1.5rem;
  border-bottom: 1px solid #e5e7eb;
}

.modal-title {
  font-size: 1.25rem;
  font-weight: 600;
  color: #1f2937;
  margin: 0;
}

.btn-close {
  background: none;
  border: none;
  font-size: 1.8rem;
  line-height: 1;
  cursor: pointer;
  color: #6b7280;
  padding: 0;
  width: 32px;
  height: 32px;
  display: flex;
  align-items: center;
  justify-content: center;
  border-radius: 6px;
  transition: all 0.2s;
}

.btn-close:hover {
  background: #f3f4f6;
  color: #1f2937;
}

.modal-body {
  padding: 2rem 1.5rem;
}

.login-message {
  display: flex;
  flex-direction: column;
  align-items: center;
  text-align: center;
  gap: 1rem;
}

.info-icon {
  width: 64px;
  height: 64px;
  color: #3b82f6;
}

.message-text {
  font-size: 1.1rem;
  color: #4b5563;
  line-height: 1.6;
  margin: 0;
}

.modal-footer {
  display: flex;
  justify-content: flex-end;
  gap: 0.75rem;
  padding: 1rem 1.5rem;
  border-top: 1px solid #e5e7eb;
  background: #f9fafb;
}

.btn {
  padding: 0.625rem 1.25rem;
  border-radius: 8px;
  font-weight: 500;
  font-size: 0.95rem;
  cursor: pointer;
  transition: all 0.2s;
  border: none;
  display: flex;
  align-items: center;
  gap: 0.5rem;
}

.btn-secondary {
  background: #e5e7eb;
  color: #374151;
}

.btn-secondary:hover {
  background: #d1d5db;
}

.btn-primary {
  background: #3b82f6;
  color: white;
}

.btn-primary:hover {
  background: #2563eb;
}

.google-icon {
  width: 20px;
  height: 20px;
}

.google-login-wrapper {
  display: contents;
}

@keyframes fadeIn {
  from {
    opacity: 0;
  }
  to {
    opacity: 1;
  }
}

@keyframes slideUp {
  from {
    opacity: 0;
    transform: translateY(20px);
  }
  to {
    opacity: 1;
    transform: translateY(0);
  }
}

@media (max-width: 640px) {
  .modal-content {
    width: 95%;
    margin: 1rem;
  }

  .modal-header {
    padding: 1.25rem;
  }

  .modal-body {
    padding: 1.5rem 1.25rem;
  }

  .modal-footer {
    flex-direction: column-reverse;
    padding: 1rem 1.25rem;
  }

  .btn {
    width: 100%;
    justify-content: center;
  }

  .info-icon {
    width: 56px;
    height: 56px;
  }

  .message-text {
    font-size: 1rem;
  }
}
</style>
