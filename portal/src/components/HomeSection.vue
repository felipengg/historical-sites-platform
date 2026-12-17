<script setup>
import { ref, onMounted } from 'vue'
import SiteCard from './SiteCard.vue'

const props = defineProps({
  title: {
    type: String,
    required: true
  },
  fetchFunction: {
    type: Function,
    required: true
  },
  showRating: {
    type: Boolean,
    default: false
  },
  viewAllRoute: {
    type: String,
    default: '/sitios'
  }
})

const sites = ref([])
const loading = ref(true)
const error = ref(null)

const loadSites = async () => {
  try {
    loading.value = true
    error.value = null
    const response = await props.fetchFunction()
    sites.value = response.data.data || []
  } catch (err) {
    error.value = 'No se pudieron cargar los sitios'
    console.error('Error loading sites:', err)
  } finally {
    loading.value = false
  }
}

onMounted(() => {
  loadSites()
})
</script>

<template>
  <section class="home-section">
    <div class="section-header">
      <h2 class="section-title">{{ title }}</h2>
      <RouterLink :to="viewAllRoute" class="btn btn-outline-primary btn-sm">
        Ver todos →
      </RouterLink>
    </div>

    <!-- Loading -->
    <div v-if="loading" class="loading-container">
      <div class="spinner-border text-primary" role="status">
        <span class="visually-hidden">Cargando...</span>
      </div>
    </div>

    <!-- Error -->
    <div v-else-if="error" class="alert alert-warning" role="alert">
      {{ error }}
    </div>

    <!-- Empty state -->
    <div v-else-if="sites.length === 0" class="empty-state">
      <p class="text-muted">No hay sitios para mostrar en esta sección</p>
    </div>

    <!-- Sites grid -->
    <div v-else class="sites-grid">
      <SiteCard
        v-for="site in sites"
        :key="site.id"
        :site="site"
        :show-rating="showRating"
      />
    </div>
  </section>
</template>

<style scoped>
.home-section {
  margin-bottom: 3rem;
}

.section-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 1.5rem;
}

.section-title {
  font-size: 1.75rem;
  font-weight: 600;
  color: #2c3e50;
  margin: 0;
}

.sites-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(280px, 1fr));
  gap: 1.5rem;
}

.loading-container {
  display: flex;
  justify-content: center;
  align-items: center;
  min-height: 200px;
}

.empty-state {
  text-align: center;
  padding: 3rem 1rem;
  background-color: #f8f9fa;
  border-radius: 8px;
}

@media (max-width: 768px) {
  .section-header {
    flex-direction: column;
    align-items: flex-start;
    gap: 1rem;
  }

  .sites-grid {
    grid-template-columns: 1fr;
  }
}
</style>
