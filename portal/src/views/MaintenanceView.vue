<template>
  <div class="maintenance-container">
    <div class="maintenance-content">
      <div class="maintenance-icon">
        <svg xmlns="http://www.w3.org/2000/svg" width="120" height="120" fill="currentColor" viewBox="0 0 16 16">
          <path d="M8 15A7 7 0 1 1 8 1a7 7 0 0 1 0 14zm0 1A8 8 0 1 0 8 0a8 8 0 0 0 0 16z"/>
          <path d="M7.002 11a1 1 0 1 1 2 0 1 1 0 0 1-2 0zM7.1 4.995a.905.905 0 1 1 1.8 0l-.35 3.507a.552.552 0 0 1-1.1 0L7.1 4.995z"/>
        </svg>
      </div>
      
      <h1 class="maintenance-title">Modo Mantenimiento</h1>
      
      <p class="maintenance-message">
        {{ maintenanceMessage }}
      </p>
      
      <div class="maintenance-info">
        <p>Estamos trabajando para mejorar tu experiencia.</p>
        <p>Por favor, vuelve más tarde.</p>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRoute } from 'vue-router'

const route = useRoute()
const maintenanceMessage = ref('El portal está en mantenimiento. Vuelve pronto.')

onMounted(() => {
  const messageFromQuery = route.query.message
  if (messageFromQuery) {
    maintenanceMessage.value = decodeURIComponent(messageFromQuery)
  }
})
</script>

<style scoped>
.maintenance-container {
  min-height: 100vh;
  display: flex;
  align-items: center;
  justify-content: center;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  padding: 2rem;
}

.maintenance-content {
  background: white;
  border-radius: 20px;
  padding: 3rem;
  max-width: 600px;
  text-align: center;
  box-shadow: 0 20px 60px rgba(0, 0, 0, 0.3);
}

.maintenance-icon {
  color: #667eea;
  margin-bottom: 2rem;
  animation: pulse 2s infinite;
}

@keyframes pulse {
  0%, 100% {
    opacity: 1;
  }
  50% {
    opacity: 0.5;
  }
}

.maintenance-title {
  font-size: 2.5rem;
  font-weight: 700;
  color: #2d3748;
  margin-bottom: 1.5rem;
}

.maintenance-message {
  font-size: 1.25rem;
  color: #4a5568;
  margin-bottom: 2rem;
  font-weight: 500;
}

.maintenance-info {
  color: #718096;
  font-size: 1rem;
  line-height: 1.6;
}

.maintenance-info p {
  margin: 0.5rem 0;
}

/* Mobile */
@media (max-width: 768px) {
  .maintenance-content {
    padding: 2rem 1.5rem;
  }
  
  .maintenance-title {
    font-size: 2rem;
  }
  
  .maintenance-message {
    font-size: 1.1rem;
  }
  
  .maintenance-icon svg {
    width: 80px;
    height: 80px;
  }
}
</style>
