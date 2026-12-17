<script setup>
import { ref, computed, onMounted } from 'vue'
import { useAuthStore } from '@/stores/auth'
import SiteCard from './SiteCard.vue'
import GoogleLoginButton from './GoogleLoginButton.vue'
import { getFavoritos } from '@/api/api'

const authStore = useAuthStore()
const isAuthenticated = computed(() => authStore.isAuthenticated)

const favorites = ref([])
const loading = ref(false)
const error = ref(null)

const loadFavorites = async () => {
  if (!isAuthenticated.value) return
  
  try {
    loading.value = true
    error.value = null
    const response = await getFavoritos()
    favorites.value = response.data.data || []
  } catch (err) {
    error.value = 'No se pudieron cargar tus favoritos'
    console.error('Error loading favorites:', err)
  } finally {
    loading.value = false
  }
}

onMounted(() => {
  if (isAuthenticated.value) {
    loadFavorites()
  }
})
</script>

<template>
  <section class="favorites-section">
    <div class="section-header">
      <h2 class="section-title">❤️ Mis Favoritos</h2>
      <RouterLink 
        v-if="isAuthenticated" 
        to="/favoritos" 
        class="btn btn-outline-primary btn-sm"
      >
        Ver todos →
      </RouterLink>
    </div>

    <!-- Usuario NO autenticado -->
    <div v-if="!isAuthenticated" class="auth-prompt">
      <div class="auth-card">
        <div class="auth-icon">❤️</div>
        <h3 class="auth-title">Guarda tus sitios favoritos</h3>
        <p class="auth-description">
          Inicia sesión para guardar tus sitios históricos favoritos y acceder a ellos desde cualquier dispositivo
        </p>
        <GoogleLoginButton />
        <p class="auth-note">
          También podrás dejar reseñas y calificaciones
        </p>
      </div>
    </div>

    <!-- Usuario autenticado -->
    <template v-else>
      <!-- Loading -->
      <div v-if="loading" class="loading-container">
        <div class="spinner-border text-primary" role="status">
          <span class="visually-hidden">Cargando favoritos...</span>
        </div>
      </div>

      <!-- Error -->
      <div v-else-if="error" class="alert alert-warning" role="alert">
        {{ error }}
      </div>

      <!-- Sin favoritos -->
      <div v-else-if="favorites.length === 0" class="empty-favorites">
        <div class="empty-icon">📍</div>
        <h3 class="empty-title">Aún no tienes favoritos</h3>
        <p class="empty-description">
          Explora sitios históricos y guárdalos como favoritos haciendo clic en el ícono de corazón
        </p>
        <RouterLink to="/sitios" class="btn btn-primary">
          Explorar sitios
        </RouterLink>
      </div>

      <!-- Lista de favoritos -->
      <div v-else class="sites-grid">
        <SiteCard
          v-for="site in favorites"
          :key="site.id"
          :site="site"
          :show-rating="false"
        />
      </div>
    </template>
  </section>
</template>

<style scoped>
.favorites-section {
  margin-bottom: 3rem;
}

.section-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 1.5rem;
}

.section-title {
  font-size: 1.5rem;
  font-weight: 600;
  color: #2c3e50;
  margin: 0;
}

/* Auth Prompt (no autenticado) */
.auth-prompt {
  width: 100%;
}

.auth-card {
  background: white;
  border-radius: 12px;
  padding: 2rem;
  text-align: center;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
  max-width: 500px;
  margin: 0 auto;
}

.auth-icon {
  font-size: 3rem;
  margin-bottom: 1rem;
}

.auth-title {
  font-size: 1.5rem;
  font-weight: 600;
  color: #2c3e50;
  margin-bottom: 0.75rem;
}

.auth-description {
  color: #64748b;
  margin-bottom: 1.5rem;
  line-height: 1.6;
}

.auth-note {
  margin-top: 1rem;
  font-size: 0.875rem;
  color: #94a3b8;
}

/* Loading */
.loading-container {
  display: flex;
  justify-content: center;
  align-items: center;
  padding: 3rem;
}

/* Empty Favorites */
.empty-favorites {
  background: white;
  border-radius: 12px;
  padding: 3rem 2rem;
  text-align: center;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
}

.empty-icon {
  font-size: 3rem;
  margin-bottom: 1rem;
}

.empty-title {
  font-size: 1.5rem;
  font-weight: 600;
  color: #2c3e50;
  margin-bottom: 0.75rem;
}

.empty-description {
  color: #64748b;
  margin-bottom: 1.5rem;
  max-width: 500px;
  margin-left: auto;
  margin-right: auto;
  line-height: 1.6;
}

/* Sites Grid */
.sites-grid {
  display: grid;
  grid-template-columns: 1fr;
  gap: 1.25rem;
}

/* Responsive */
@media (min-width: 640px) {
  .sites-grid {
    grid-template-columns: repeat(2, 1fr);
  }
  
  .section-title {
    font-size: 1.75rem;
  }
}

@media (min-width: 768px) {
  .auth-card,
  .empty-favorites {
    padding: 3rem;
  }
}

@media (min-width: 1024px) {
  .sites-grid {
    grid-template-columns: repeat(3, 1fr);
  }
}
</style>
