<script setup>

import { computed } from "vue";
import { RouterLink, useRoute } from "vue-router";

const route = useRoute();
const props = defineProps({
  site: {
    type: Object,
    required: true,
  },
  showRating: {
    type: Boolean,
    default: false,
  },
});

const limitedTags = computed(() => {
  if (!props.site.tags) return [];
  return props.site.tags.slice(0, 5);
});

// Generar estrellas para la calificación
const stars = computed(() => {
  if (!props.showRating || !props.site.puntuacion_media) return [];
  const rating = Math.round(props.site.puntuacion_media);
  return Array.from({ length: 5 }, (_, i) => i < rating);
});

// Imagen por defecto si no hay portada
const imageUrl = computed(() => {
  return (
    props.site.imagen || // <- viene del schema de la API
    "https://placehold.co/400x300?text=Sin+Imagen"
  );
});
</script>

<template>
  <RouterLink :to="{ name: 'site-detail', params: { id: site.id }, query: route.query }" class="site-card">
    <div class="card h-100">
      <div class="card-content">
        <!-- IMAGEN A LA IZQUIERDA -->
        <img
          :src="imageUrl"
          class="card-img-side"
          :alt="site.name || 'Sitio histórico'"
        />

        <!-- CUERPO / TEXTO -->
        <div class="card-body">
          <!-- TITULO -->
          <h5 class="card-title">{{ site.name }}</h5>

          <!-- UBICACIÓN -->
          <p class="card-text text-muted">
            <small>{{ site.city }} — {{ site.province }}</small>
          </p>

          <!-- ESTADO -->
          <p>
            <strong>Estado:</strong>
            {{ site.state_of_conservation || "Desconocido" }}
          </p>

          <!-- TAGS -->
          <p>
            <strong>Tags: </strong>
            <span v-if="limitedTags.length === 0">Sin tags</span>
            <span v-else>{{ limitedTags.join(" · ") }}</span>
          </p>

          <!-- CALIFICACIÓN -->
          <div v-if="showRating && site.puntuacion_media" class="rating mb-2">
            <span
              v-for="(filled, index) in stars"
              :key="index"
              class="star"
            >
              {{ filled ? "★" : "☆" }}
            </span>
            <span class="rating-value ms-2">
              {{ site.puntuacion_media.toFixed(1) }}
            </span>
          </div>

          <!-- CATEGORÍA -->
          <span v-if="site.category" class="badge bg-secondary">
            {{ site.category }}
          </span>
        </div>
      </div>
    </div>
  </RouterLink>
</template>

<style scoped>
.site-card {
  text-decoration: none;
  color: #000;
  display: block;
  transition: transform 0.2s ease;
}

.site-card:hover {
  transform: translateY(-5px);
}

.card {
  border-radius: 8px;
  overflow: hidden;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
  transition: box-shadow 0.2s ease;
}

.card-content {
  display: flex;
  flex-direction: row; /* imagen izquierda, texto derecha */
  height: 100%;
}

.card-body {
  flex: 1;
  padding: 1rem;
}

.site-card:hover .card {
  box-shadow: 0 4px 16px rgba(0, 0, 0, 0.15);
}

.card-img-side {
  width: 180px;
  height: 100%;
  object-fit: cover;
  flex-shrink: 0;
}

.card-title {
  font-size: 1.1rem;
  font-weight: 600;
  margin-bottom: 0.5rem;
  overflow: hidden;
  text-overflow: ellipsis;
  display: -webkit-box;
  -webkit-line-clamp: 2;
  line-clamp: 2;
  -webkit-box-orient: vertical;
}

.rating {
  display: flex;
  align-items: center;
}

.star {
  color: #ffc107;
  font-size: 1.2rem;
}

.rating-value {
  font-size: 0.9rem;
  color: #666;
  font-weight: 600;
}

.badge {
  font-size: 0.75rem;
  padding: 0.35rem 0.65rem;
}
</style>
