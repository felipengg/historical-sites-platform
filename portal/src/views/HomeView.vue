<script setup>
import { computed } from 'vue'
import HeroSection from '@/components/HeroSection.vue'
import HomeSection from '@/components/HomeSection.vue'
import FavoritesSection from '@/components/FavoritesSection.vue'
import { 
  getSitiosMasVisitados, 
  getSitiosMejorPuntuados,
  getFavoritos,
  getSitios
} from '@/api/api'
import { useAuthStore } from '@/stores/auth'

const authStore = useAuthStore()
const isAuthenticated = computed(() => authStore.isAuthenticated)

// Función para obtener sitios recientes
const getSitiosRecientes = () => {
  return getSitios({ 
    page: 1, 
    per_page: 5
  })
}
</script>

<template>
  <div class="home-view">
    <div class="container">
      <!-- Hero Section -->
      <HeroSection />

      <!-- Sección: Más Visitados -->
      <HomeSection
        title="🔥 Sitios Más Visitados"
        :fetch-function="getSitiosMasVisitados"
        :show-rating="false"
        view-all-route="/sitios?order_by=visits"
      />

      <!-- Sección: Mejor Puntuados -->
      <HomeSection
        title="⭐ Mejor Puntuados"
        :fetch-function="getSitiosMejorPuntuados"
        :show-rating="true"
        view-all-route="/sitios?order_by=rating"
      />

      <!-- Sección: Favoritos -->
      <FavoritesSection />

      <!-- Sección: Recientemente Agregados -->
      <HomeSection
        title="🆕 Recientemente Agregados"
        :fetch-function="getSitiosRecientes"
        :show-rating="false"
        view-all-route="/sitios?order_by=creado"
      />
    </div>
  </div>
</template>

<style scoped>
.home-view {
  width: 100%;
  min-height: 100vh;
  background-color: #f8f9fa;
}

.container {
  width: 100%;
  max-width: 1200px;
  margin: 0 auto;
  padding: 1rem;
}

@media (min-width: 768px) {
  .container {
    padding: 2rem;
  }
}
</style>
