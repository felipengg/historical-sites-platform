<script setup>
import { ref, computed, onMounted, watch, nextTick } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { useAuthStore } from '@/stores/auth'
import ReviewModal from '@/components/ReviewModal.vue'
import LoginRequiredModal from '@/components/LoginRequiredModal.vue'
import {
  getSitioById,
  getReviews,
  createReview,
  editReview,
  addFavorito,
  removeFavorito,
  isFavorite,
  canReview,
  apiClient,
} from '@/api/api'
import L from 'leaflet'
import "leaflet/dist/leaflet.css";
import ImageViewer from '@/components/ImageViewer.vue'

import { useToast } from '@/composables/toast'

const { showToast } = useToast()

delete L.Icon.Default.prototype._getIconUrl;

L.Icon.Default.mergeOptions({
  iconRetinaUrl: 'https://cdnjs.cloudflare.com/ajax/libs/leaflet/1.7.1/images/marker-icon-2x.png',
  iconUrl: 'https://cdnjs.cloudflare.com/ajax/libs/leaflet/1.7.1/images/marker-icon.png',
  shadowUrl: 'https://cdnjs.cloudflare.com/ajax/libs/leaflet/1.7.1/images/marker-shadow.png',
});

const imageViewerRef = ref(null)

const route = useRoute()
const router = useRouter()
const authStore = useAuthStore()

const site = ref(null)
const loadingSite = ref(true)
const siteError = ref(null)

const reviews = ref([])
const reviewsMeta = ref({
  page: 1,
  per_page: 25,
  total: 0,
  pages: 1,
})
const loadingReviews = ref(false)

const averageRating = ref(0)
const totalReviews = computed(() => reviewsMeta.value.total || 0)

const showFullDescription = ref(false)
const isFavoriteSite = ref(false)
const loadingFavorite = ref(false)

const reviewModalRef = ref(null)
const loginRequiredModalRef = ref(null)
const showReviewModal = ref(false)
const newReviewRating = ref(0)
const newReviewComment = ref('')
const submittingReview = ref(false)

const canUserReview = ref(true)
const canUserReviewMsg = ref('')

// Feature flag: reviews enabled
const reviewsEnabled = ref(true)
const reviewsDisabledMessage = ref('Las reseñas están temporalmente deshabilitadas.')

// Toast notifications
const toast = ref({
  show: false,
  message: '',
  type: 'success', // 'success' | 'error' | 'info'
})

// Alert modal for reviews disabled
const showReviewsDisabledAlert = ref(false)

const isAuthenticated = computed(() => authStore.isAuthenticated)

// ---- Imagen principal + galería ----
const mainImage = computed(() => {
  if (!site.value) return null

  // 1) si hay campo "imagen" en el sitio (portada)
  if (site.value.imagen) {
    return {
      src: site.value.imagen,
      alt: site.value.nombre,
      descripcion: site.value.descripcion_breve,
    }
  }

  // 2) si hay imágenes marcadas como portada
  const imagenes = site.value.imagenes || site.value.imagenes_sitio || site.value.imagenes
  if (imagenes && imagenes.length) {
    const portada =
      imagenes.find((img) => img.es_portada) ||
      [...imagenes].sort((a, b) => (a.orden || 0) - (b.orden || 0))[0]

    if (portada) {
      return {
        src: portada.image_path,
        alt: portada.titulo || site.value.nombre,
        descripcion: portada.descripcion,
      }
    }
  }

  return null
})

const galleryImages = computed(() => {
  if (!site.value) return []

  // Si la galería viene como array de STRINGS
  if (Array.isArray(site.value.gallery)) {
    return site.value.gallery
      .filter(url => url !== mainImage.value?.src)
      .map(url => ({ src: url }))   // convertir a objetos
  }

  // Si en otro sitio vienen como objetos
  const imagenes = site.value.imagenes || site.value.imagenes_sitio
  if (!imagenes) return []

  return imagenes.map(img => ({
    src: img.image_path
  }))
})


// ---- Map (Leaflet) ----
const mapContainer = ref(null)
let mapInstance = null
let markerInstance = null

const initMap = async () => {
  if (!site.value) return;

  await nextTick();
  if (!mapContainer.value) return;

  const lat = site.value.latitud || site.value.lat;
  const lon = site.value.longitud || site.value.long;

  if (!lat || !lon) return;

  if (!mapInstance) {
    mapInstance = L.map(mapContainer.value, {
      zoomControl: true,
    }).setView([lat, lon], 14);

    L.tileLayer("https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png", {
      maxZoom: 19,
      attribution: "&copy; OpenStreetMap contributors",
    }).addTo(mapInstance);

    setTimeout(() => {
      mapInstance.invalidateSize(true);
    }, 300);

  } else {
    mapInstance.setView([lat, lon], 14);
    setTimeout(() => mapInstance.invalidateSize(true), 300);
  }

  if (markerInstance) markerInstance.remove();
  markerInstance = L.marker([lat, lon]).addTo(mapInstance);
};

// ---- Carga de datos ----
const loadSite = async () => {
  loadingSite.value = true
  siteError.value = null
  try {
    const id = Number(route.params.id)
    if (!id || isNaN(id)) {
      throw new Error('ID de sitio inválido')
    }
    const response = await getSitioById(id)
    site.value = response.data || response
  } catch (err) {
    console.error('Error loading site:', err)
    siteError.value = err.response?.data?.message || 'No se pudo cargar el sitio.'
  } finally {
    loadingSite.value = false
  }
}

const loadReviews = async (page = 1) => {
  if (!site.value) return
  loadingReviews.value = true
  try {
    const response = await getReviews(site.value.id, { page, per_page: 25 })
    const data = response.data || response
    reviews.value = data.data || []
    reviewsMeta.value = data.meta || {
      page,
      per_page: 25,
      total: 0,
      pages: 1,
    }
  } catch (err) {
    console.error(err)
  } finally {
    loadingReviews.value = false
  }
}

// Cargar TODAS las reseñas sólo para calcular promedio real
const calculateAverageRating = async () => {
  if (!site.value) return
  try {
    let page = 1
    let totalRating = 0
    let totalCount = 0
    let pages = 1

    do {
      const response = await getReviews(site.value.id, { page, per_page: 50 })
      const data = response.data || response
      const pageReviews = data.data || []
      pages = data.meta?.pages || 1

      pageReviews.forEach((r) => {
        if (typeof r.rating === 'number') {
          totalRating += r.rating
          totalCount += 1
        }
      })

      page += 1
    } while (page <= pages)

    if (totalCount === 0) {
      averageRating.value = 0
    } else {
      averageRating.value = totalRating / totalCount
    }
    reviewsMeta.value.total = totalCount
  } catch (err) {
    console.error('Error calculando promedio de rating', err)
  }
}

// ---- Favoritos ----
const loadFavorite = async () => {
  if (!isAuthenticated.value || !site.value) return
  try {
    const resp = await isFavorite(site.value.id)
    const data = resp.data || resp
    isFavoriteSite.value = !!data.is_favorite
  } catch (err) {
    console.error('Error comprobando favorito', err)
  }
}

const redirectToLogin = () => {
  const currentUrl = window.location.href
  const loginUrl =
    import.meta.env.VITE_OAUTH_LOGIN_URL ||
    `/oauth/google/login?next=${encodeURIComponent(currentUrl)}`
  window.location.href = loginUrl
}

const toggleFavorite = async () => {
  if (!isAuthenticated.value) {
    loginRequiredModalRef.value?.handleOpen(
  "Para agregar este sitio a favoritos necesitas iniciar sesión con tu cuenta de Google."
)

    return
  }

  if (!site.value) return

  loadingFavorite.value = true

  try {
    if (isFavoriteSite.value) {
      await removeFavorito(site.value.id)
      isFavoriteSite.value = false
    } else {
      await addFavorito(site.value.id)
      isFavoriteSite.value = true
    }
  } catch (err) {
    console.error('Error al cambiar favorito:', err)
  } finally {
    loadingFavorite.value = false
  }
}


// ---- Reseñas: crear ----
const checkCanReview = async () => {
  try {
    const resp = await canReview(site.value.id)
    const data = resp.data?.response ?? resp.response

    canUserReview.value = data.result
    canUserReviewMsg.value = data.reason || ''

  } catch (err) {
    console.error("Error checking canReview:", err)
    // If the user is logged but the backend denies for some other reason
    canUserReview.value = false
    cannotReviewMsg.value = "No puedes reseñar este sitio."
  }
}

const openReviewModal = async (rev) => {
  // Verificar si hay sesión iniciada
  if (!isAuthenticated.value) {
    await loginRequiredModalRef.value.handleOpen()
    return
  }
  if (!canUserReview.value && !rev) {
    showToast(`No puedes reseñar este sitio: ${canUserReviewMsg.value}`, 'error')
    return
  }

  const titleString = rev ? 'Editar reseña' : 'Escribir reseña'
  const initialRating = rev ? rev.rating : 0
  const initialComments = rev ? rev.comment : ''
  // Si hay sesión, abrir el modal de reseña
  const result = await reviewModalRef.value.handleOpenModal(
    titleString,
    initialRating,
    initialComments
  )

  if (!result) return
  if (!rev) { await submitReview(result.rating, result.comment) }
  else {
    await submitEditReview(rev, result.rating, result.comment)
  }
  await checkCanReview()
}

const closeReviewModal = () => {
  showReviewModal.value = false
}

const submitEditReview = async (rev, rating, comment) => {
  if (!site.value) return
  if (!rating || !comment.trim()) return

  submittingReview.value = true
  try {
    await editReview(site.value.id, rev.id, {
      rating,
      comment: comment.trim(),
    })

    showReviewModal.value = false
    showToast('¡Reseña editada exitosamente! Será revisada por moderadores antes de publicarse.', 'success')

    // Recargar reseñas y promedio
    await loadReviews(1)
    await calculateAverageRating()

  } catch (err) {
    console.error('Error editando reseña', err)
    
    // Si es un 403, mostrar modal de reseñas deshabilitadas
    if (err.response?.status === 403) {
      showReviewModal.value = false
      showReviewsDisabledAlert.value = true
      // Actualizar el estado local
      reviewsEnabled.value = false
      const errorMessage = err.response?.data?.message || 'Las reseñas han sido deshabilitadas.'
      reviewsDisabledMessage.value = errorMessage
    } else {
      const errorMsg = err.response?.data?.message || err.message || 'No se pudo editar la reseña'
      showToast(`Error: ${errorMsg}`, 'error')
    }
  } finally {
    submittingReview.value = false
  }
}

const submitReview = async (rating, comment) => {
  if (!site.value) return
  if (!rating || !comment.trim()) return

  submittingReview.value = true
  try {
    await createReview(site.value.id, {
      rating,
      comment: comment.trim(),
    })

    showReviewModal.value = false
    
    showToast('¡Reseña enviada exitosamente! Será revisada por moderadores antes de publicarse.', 'success')

    // Recargar reseñas y promedio
    await loadReviews(1)
    await calculateAverageRating()

  } catch (err) {
    console.error('Error creando reseña', err)
    
    // Si es un 403, mostrar modal de reseñas deshabilitadas
    if (err.response?.status === 403) {
      showReviewModal.value = false
      showReviewsDisabledAlert.value = true
      // Actualizar el estado local
      reviewsEnabled.value = false
      const errorMessage = err.response?.data?.message || 'Las reseñas han sido deshabilitadas.'
      reviewsDisabledMessage.value = errorMessage
    } else {
      const errorMsg = err.response?.data?.message || err.message || 'No se pudo enviar la reseña'
      showToast(`Error: ${errorMsg}`, 'error')
    }
  } finally {
    submittingReview.value = false
  }
}

// ---- Navegación: volver con filtros ----
const goBack = () => {
  // si hay historial, intentar volver
  if (window.history.length > 1) {
    router.back()
  } else {
    // fallback: ir a home preservando query (filtros)
    router.push({ name: 'home', query: route.query })
  }
}

// ---- Helpers UI ----
const formatDate = (isoString) => {
  if (!isoString) return ''
  const d = new Date(isoString)
  return d.toLocaleDateString()
}

const roundedAverage = computed(() => Math.round(averageRating.value * 10) / 10)

const starsArray = computed(() => {
  const value = averageRating.value || 0
  const full = Math.floor(value)
  const hasHalf = value - full >= 0.5
  const empty = 5 - full - (hasHalf ? 1 : 0)
  return {
    full: Array(full).fill(1),
    half: hasHalf,
    empty: Array(empty).fill(1),
  }
})

const viewerImages = computed(() => {
  return [
    { src: mainImage.value?.src },
    ...galleryImages.value.map(img => ({
      src: img.src || img.image_path
    }))
  ].filter(Boolean)
})

// ---- Check if reviews are enabled (feature flag) ----
const checkReviewsEnabled = async () => {
  try {
    const response = await apiClient.get('/feature-flags/reviews-enabled')
    const data = response.data
    reviewsEnabled.value = data.enabled
    if (data.message) {
      reviewsDisabledMessage.value = data.message
    }
  } catch (err) {
    console.error('Error checking reviews enabled flag:', err)
    // Default to enabled if check fails
    reviewsEnabled.value = true
  }
}

onMounted(async () => {
  await loadSite()
  await checkReviewsEnabled()

  await nextTick()   // esperar a que exista el div

  if (site.value) {
    initMap()
    await loadReviews(1)
    await calculateAverageRating()
    await loadFavorite()

    if (isAuthenticated.value) {
      await checkCanReview()
    }
  }
})

watch(
  () => site.value,
  async (value) => {
    if (value) {
      await nextTick()
      initMap()
    }
  }
)


</script>

<template>
  <!-- ESTADO DE CARGA -->
  <div v-if="loadingSite" class="loading-container">
    <div class="spinner-border text-primary" role="status">
      <span class="visually-hidden">Cargando sitio...</span>
    </div>
    <p>Cargando sitio...</p>
  </div>

  <!-- ERROR -->
  <div v-else-if="siteError" class="error-container">
    <div class="alert alert-danger" role="alert">
      {{ siteError }}
    </div>
    <button class="btn btn-primary" @click="goBack">← Volver</button>
  </div>

  <!-- CONTENIDO PRINCIPAL -->
  <div v-else-if="site" class="detail-page">

    <!-- ENCABEZADO -->
    <section class="detail-header">
      <button class="back-btn" @click="goBack">← Volver</button>

      <h1 class="site-title">{{ site.name }}</h1>

      <p class="site-location">
        {{ site.city }}, {{ site.province }}
      </p>

      <div class="header-chips">
        <span class="chip estado">
          {{ site.state_of_conservation }}
        </span>

        <button class="favorite-btn" @click="toggleFavorite">
          <span v-if="isFavoriteSite">★</span>
          <span v-else>☆</span>
        </button>
      </div>
    </section>


    <!-- IMAGEN PRINCIPAL -->
    <section class="hero-section">
    <img
        v-if="site.imagen"
        :src="site.imagen"
        :alt="site.name"
        class="hero-image"
        @click="imageViewerRef.open(viewerImages, 0)"

    />
    <div v-else class="no-image">
        <p>Sin imagen disponible</p>
    </div>
    </section>

  

    <!-- DESCRIPCIÓN -->
    <section class="description-section">
      <h2>Descripción</h2>

      <p class="desc-breve">
        {{ site.short_description }}
      </p>

      <p
        class="desc-completa"
        :class="{ collapsed: !showFullDescription }"
      >
        {{ site.description }}
      </p>

      <button
        class="ver-mas-btn"
        @click="showFullDescription = !showFullDescription"
      >
        {{ showFullDescription ? "Ver menos" : "Ver más" }}
      </button>
    </section>


    <!-- TAGS -->
    <section v-if="site.tags?.length" class="tags-section">
      <h2>Etiquetas</h2>

      <div class="tags-list">
        <button
          v-for="tag in site.tags"
          :key="tag"
          class="chip tag-chip"
          @click="router.push({ name: 'home', query: { tags: tag } })"
        >
          #{{ tag }}
        </button>
      </div>
    </section>


    <!-- MAPA -->
    <section class="map-section">
      <h2>Ubicación</h2>
      <div ref="mapContainer" class="map-container"></div>
    </section>


    <!-- RESEÑAS -->
    <section class="reviews-section">
      <div class="reviews-header">
        <h2>Reseñas</h2>

        <button 
          v-if="reviewsEnabled"
          class="review-btn" 
          @click="openReviewModal(rev=null)"
        >
          Escribir reseña
        </button>
      </div>

      <!-- Alert when reviews are disabled -->
      <div 
        v-if="!reviewsEnabled" 
        class="alert alert-warning" 
        role="alert"
      >
        {{ reviewsDisabledMessage }}
      </div>

      <!-- PROMEDIO -->
      <div class="rating-summary">
        <div class="rating-number">
          {{ roundedAverage }}/5
        </div>

        <div class="stars">
          <span v-for="(_, i) in starsArray.full" :key="'f'+i">★</span>
          <span v-if="starsArray.half">☆</span>
          <span v-for="(_, i) in starsArray.empty" :key="'e'+i">☆</span>
        </div>

        <small>{{ totalReviews }} reseñas</small>
      </div>

      <!-- LISTA -->
      <ul class="reviews-list">
        <li
          v-for="rev in reviews"
          :key="rev.id"
          class="review-item"
        >
          <div class="review-head">
            <strong>{{ rev.user_alias || 'Usuario' }} <span v-if="isAuthenticated && rev.user_email === authStore.user.email">(usted)</span> </strong>
            <span>{{ rev.rating }}★</span>
          </div>

          <small class="review-date">
            {{ formatDate(rev.creado) }}
          </small>

          <p class="review-text">{{ rev.comment }}</p>
          <div style="display:flex; justify-content:flex-end; margin-top:0.5rem;">
            <button
              v-if="isAuthenticated && reviewsEnabled && rev.user_email === authStore.user.email"
              class="review-btn"
              @click="openReviewModal(rev)"
            >
              Editar reseña
            </button>
          </div>
        </li>
      </ul>

      <!-- PAGINACIÓN -->
      <div class="pagination" v-if="reviewsMeta.pages > 1">
        <button
          :disabled="reviewsMeta.page <= 1"
          @click="loadReviews(reviewsMeta.page - 1)"
        >
          ← Anterior
        </button>

        <span>
          Página {{ reviewsMeta.page }} de {{ reviewsMeta.pages }}
        </span>

        <button
          :disabled="reviewsMeta.page >= reviewsMeta.pages"
          @click="loadReviews(reviewsMeta.page + 1)"
        >
          Siguiente →
        </button>
      </div>

    </section>


    <!-- MODAL DE RESEÑA -->
    <ReviewModal ref="reviewModalRef"/>
    
    <!-- MODAL DE LOGIN REQUERIDO -->
    <LoginRequiredModal ref="loginRequiredModalRef"/>

    <!-- IMAGE VIEWER -->
    <ImageViewer ref="imageViewerRef" />
    
    <!-- MODAL DE RESEÑAS DESHABILITADAS -->
    <div v-if="showReviewsDisabledAlert" class="modal-overlay" @click="showReviewsDisabledAlert = false">
      <div class="modal-alert" @click.stop>
        <div class="modal-alert-icon">
          <svg xmlns="http://www.w3.org/2000/svg" width="48" height="48" fill="currentColor" viewBox="0 0 16 16">
            <path d="M8 15A7 7 0 1 1 8 1a7 7 0 0 1 0 14zm0 1A8 8 0 1 0 8 0a8 8 0 0 0 0 16z"/>
            <path d="M7.002 11a1 1 0 1 1 2 0 1 1 0 0 1-2 0zM7.1 4.995a.905.905 0 1 1 1.8 0l-.35 3.507a.552.552 0 0 1-1.1 0L7.1 4.995z"/>
          </svg>
        </div>
        <h3 class="modal-alert-title">Reseñas Deshabilitadas</h3>
        <p class="modal-alert-message">{{ reviewsDisabledMessage }}</p>
        <button class="modal-alert-button" @click="showReviewsDisabledAlert = false">
          Entendido
        </button>
      </div>
    </div>
    
    <!-- TOAST NOTIFICATIONS -->
    <Transition name="toast">
      <div v-if="toast.show" :class="['toast-notification', `toast-${toast.type}`]">
        {{ toast.message }}
      </div>
    </Transition>
  </div>
</template>

<style scoped>
.detail-page {
  max-width: 850px;
  margin: auto;
  padding: 1.2rem;
  font-family: system-ui, sans-serif;
}

/* HEADER */
.detail-header {
  margin-bottom: 1rem;
}
.back-btn {
  background: none;
  border: none;
  color: #444;
  margin-bottom: 0.5rem;
  cursor: pointer;
}
.site-title {
  font-size: 1.9rem;
  margin: 0;
}
.site-location {
  color: #666;
  margin-bottom: 0.5rem;
}
.header-chips {
  display: flex;
  gap: 0.5rem;
  align-items: center;
}
.chip {
  padding: 0.35rem 0.7rem;
  border-radius: 12px;
  background: #eee;
}
.favorite-btn {
  background: none;
  border: none;
  font-size: 1.5rem;
  cursor: pointer;
}

/* HERO */
.hero-section {
  margin: 1rem 0;
}
.hero-image {
  width: 100%;
  border-radius: 10px;
  object-fit: cover;
  max-height: 380px;
}

/* GALERÍA */
.gallery-section h2 {
  margin-bottom: 0.5rem;
}
.gallery-list {
  display: flex;
  overflow-x: auto;
  gap: 0.5rem;
  padding-bottom: 0.5rem;
}
.gallery-item img {
  height: 120px;
  border-radius: 8px;
}

/* DESCRIPCIÓN */
.description-section {
  margin-top: 1.2rem;
}
.desc-breve {
  font-weight: 600;
}
.desc-completa {
  margin-top: 0.5rem;
}
.desc-completa.collapsed {
  max-height: 70px;
  overflow: hidden;
}
.ver-mas-btn {
  margin-top: 0.3rem;
  background: none;
  border: none;
  text-decoration: underline;
  cursor: pointer;
}

/* TAGS */
.tags-list {
  display: flex;
  gap: 0.5rem;
  flex-wrap: wrap;
}

/* MAPA */
.map-container {
  position: relative;
  width: 100%;
  height: 160px;        /* más chico todavía */
  max-height: 160px;
  border-radius: 12px;
  overflow: hidden;
  margin-top: 1rem;
  box-shadow: 0 2px 8px rgba(0,0,0,0.15);
}

@media (min-width: 768px) {
  .map-container {
    height: 200px;      /* PC */
    max-height: 200px;
  }
}


.leaflet-container {
  height: 100% !important;
  width: 100% !important;
}



/* REVIEWS */
.reviews-section {
  margin-top: 2rem;
}
.reviews-header {
  display: flex;
  justify-content: space-between;
  margin-bottom: 0.5rem;
}
.review-btn {
  padding: 0.4rem 1rem;
  background: black;
  color: white;
  border-radius: 8px;
  cursor: pointer;
}
.review-btn.disabled {
  background: #888;   /* grey */
  cursor: not-allowed;
}
.rating-summary {
  text-align: center;
  margin: 0.8rem 0;
}
.rating-number {
  font-size: 1.6rem;
  font-weight: bold;
}
.stars {
  font-size: 1.3rem;
  color: gold;
}
.reviews-list {
  list-style: none;
  padding: 0;
}
.review-item {
  padding: 0.8rem;
  border: 1px solid #ddd;
  border-radius: 8px;
  margin-bottom: 0.8rem;
}
.review-head {
  display: flex;
  justify-content: space-between;
}
.review-date {
  font-size: 0.8rem;
  color: #666;
}
.review-text {
  margin-top: 0.5rem;
}

/* PAGINACIÓN */
.pagination {
  display: flex;
  justify-content: space-between;
  margin-top: 1rem;
}

/* LOADING & ERROR */
.loading-container {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  min-height: 50vh;
  padding: 2rem;
  gap: 1rem;
}

.loading-container p {
  color: #666;
  font-size: 1.1rem;
}

.error-container {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  min-height: 50vh;
  padding: 2rem;
  gap: 1rem;
}

.no-image {
  display: flex;
  align-items: center;
  justify-content: center;
  min-height: 250px;
  background: #f5f5f5;
  border-radius: 10px;
  color: #999;
  font-size: 1rem;
}

.map-container {
  width: 100%;
  height: 160px !important;
  min-height: 160px !important;
}

@media (min-width: 768px) {
  .map-container {
    height: 200px !important;
    min-height: 200px !important;
  }
}

.leaflet-container {
  height: 100% !important;
  width: 100% !important;
}

/* TOAST NOTIFICATIONS */
.toast-notification {
  position: fixed;
  top: 20px;
  right: 20px;
  min-width: 300px;
  max-width: 500px;
  padding: 1rem 1.5rem;
  border-radius: 8px;
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.15);
  z-index: 9999;
  font-weight: 500;
  line-height: 1.5;
}

.toast-success {
  background: #10b981;
  color: white;
}

.toast-error {
  background: #ef4444;
  color: white;
}

.toast-info {
  background: #3b82f6;
  color: white;
}

.toast-enter-active,
.toast-leave-active {
  transition: all 0.3s ease;
}

.toast-enter-from {
  opacity: 0;
  transform: translateY(-20px);
}

.toast-leave-to {
  opacity: 0;
  transform: translateX(100px);
}

@media (max-width: 768px) {
  .toast-notification {
    right: 10px;
    left: 10px;
    min-width: auto;
  }
}

/* MODAL ALERT FOR REVIEWS DISABLED */
.modal-overlay {
  position: fixed;
  top: 0;
  left: 0;
  width: 100%;
  height: 100%;
  background: rgba(0, 0, 0, 0.5);
  display: flex;
  align-items: center;
  justify-content: center;
  z-index: 10000;
  animation: fadeIn 0.2s ease;
}

.modal-alert {
  background: white;
  border-radius: 16px;
  padding: 2rem;
  max-width: 400px;
  width: 90%;
  box-shadow: 0 20px 60px rgba(0, 0, 0, 0.3);
  text-align: center;
  animation: slideUp 0.3s ease;
}

.modal-alert-icon {
  color: #f59e0b;
  margin-bottom: 1rem;
  animation: pulse 2s ease infinite;
}

.modal-alert-title {
  font-size: 1.5rem;
  font-weight: 600;
  margin: 0 0 1rem 0;
  color: #1f2937;
}

.modal-alert-message {
  font-size: 1rem;
  color: #6b7280;
  margin: 0 0 1.5rem 0;
  line-height: 1.6;
}

.modal-alert-button {
  background: #3b82f6;
  color: white;
  border: none;
  padding: 0.75rem 2rem;
  border-radius: 8px;
  font-size: 1rem;
  font-weight: 500;
  cursor: pointer;
  transition: background 0.2s ease;
}

.modal-alert-button:hover {
  background: #2563eb;
}

@keyframes fadeIn {
  from { opacity: 0; }
  to { opacity: 1; }
}

@keyframes slideUp {
  from {
    transform: translateY(20px);
    opacity: 0;
  }
  to {
    transform: translateY(0);
    opacity: 1;
  }
}

@keyframes pulse {
  0%, 100% { transform: scale(1); }
  50% { transform: scale(1.05); }
}
</style>/* MODAL ALERT FOR REVIEWS DISABLED */
.modal-overlay {
  position: fixed;
  top: 0;
  left: 0;
  width: 100%;
  height: 100%;
  background: rgba(0, 0, 0, 0.5);
  display: flex;
  align-items: center;
  justify-content: center;
  z-index: 10000;
  animation: fadeIn 0.2s ease;
}

.modal-alert {
  background: white;
  border-radius: 16px;
  padding: 2rem;
  max-width: 400px;
  width: 90%;
  box-shadow: 0 20px 60px rgba(0, 0, 0, 0.3);
  text-align: center;
  animation: slideUp 0.3s ease;
}

.modal-alert-icon {
  color: #f59e0b;
  margin-bottom: 1rem;
  animation: pulse 2s ease infinite;
}

.modal-alert-title {
  font-size: 1.5rem;
  font-weight: 600;
  margin: 0 0 1rem 0;
  color: #1f2937;
}

.modal-alert-message {
  font-size: 1rem;
  color: #6b7280;
  margin: 0 0 1.5rem 0;
  line-height: 1.6;
}

.modal-alert-button {
  background: #3b82f6;
  color: white;
  border: none;
  padding: 0.75rem 2rem;
  border-radius: 8px;
  font-size: 1rem;
  font-weight: 500;
  cursor: pointer;
  transition: background 0.2s ease;
}

.modal-alert-button:hover {
  background: #2563eb;
}

@keyframes fadeIn {
  from { opacity: 0; }
  to { opacity: 1; }
}

@keyframes slideUp {
  from {
    transform: translateY(20px);
    opacity: 0;
  }
  to {
    transform: translateY(0);
    opacity: 1;
  }
}

@keyframes pulse {
  0%, 100% { transform: scale(1); }
  50% { transform: scale(1.05); }
}

