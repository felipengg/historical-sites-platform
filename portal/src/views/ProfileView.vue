<template>
  <main class="profile-page">
    <ReviewModal ref="reviewModalRef" />
    <!-- Cabecera -->
    <section class="profile-header">
      <img
        v-if="authStore.user?.picture"
        :src="authStore.user.picture"
        :alt="authStore.user.name"
        class="avatar"
        referrerpolicy="no-referrer"
      />
      <div v-else class="avatar-placeholder">
        {{ initials }}
      </div>
      <h1 class="name">{{ authStore.user?.name }}</h1>
      <p class="email">{{ authStore.user?.email }}</p>
    </section>

    <!-- Tabs -->
    <section class="tabs">
      <button
        class="tab"
        :class="{ active: activeTab === 'reviews' }"
        @click="activeTab = 'reviews'"
      >
        Mis reseñas
      </button>
      <button
        class="tab"
        :class="{ active: activeTab === 'favorites' }"
        @click="activeTab = 'favorites'"
      >
        Mis sitios favoritos
      </button>
    </section>

    <!-- Contenido de tabs -->
    <section v-if="activeTab === 'reviews'" class="tab-content">
      <header class="list-header">
        <h2>Mis reseñas</h2>
        <button class="order-btn" @click="toggleReviewsOrder">
          Orden por fecha:
          {{ reviews.order === 'desc' ? 'más recientes primero' : 'más antiguas primero' }}
        </button>
      </header>

      <!-- Estado de carga -->
      <p v-if="reviews.loading">Cargando reseñas...</p>

      <!-- Vacío -->
      <p v-else-if="reviews.items.length === 0">
        Aún no escribiste reseñas.
      </p>

      <!-- Listado -->
      <li v-for="review in reviews.items" :key="review.id" class="card">
          <div class="card-header">
            <h3 class="card-title"><RouterLink :to="`/sitios/${review.site_id}`"class="card-link">{{ review.site_name }}</RouterLink></h3>

            <span
              class="status-pill"
              :class="`status-${(review.status || '').toLowerCase()}`"
            >
              {{ statusLabel(review.status) }}
            </span>
          </div>

          <div class="card-meta">
            <span class="rating">⭐ {{ review.rating }}/5</span>
            <span class="date">{{ formatDate(review.date) }}</span>
          </div>

          <p class="excerpt">{{ review.excerpt }}</p>

          <p
            v-if="review.status === 'Rechazada' && review.rejection_reason"
            class="rejection-reason"
          >
            Motivo del rechazo: {{ review.rejection_reason }}
          </p>
        <div class="card-actions">
          <template v-if="confirmingDeleteId === review.id">
            <span class="confirm-text">¿Confirmar?</span>
            <button class="action-btn delete-btn" @click="confirmDelete(review)">Sí</button>
            <button class="action-btn cancel-btn" @click="cancelDelete()">No</button>
          </template>

          <template v-else>
            <button class="action-btn edit-btn" @click="onEdit(review)">Editar</button>
            <button class="action-btn delete-btn" @click="askDelete(review)">Eliminar</button>
          </template>
        </div>
      </li>

      <!-- Paginación -->
      <div v-if="reviews.pages > 1" class="pagination">
        <button
          :disabled="reviews.page === 1"
          @click="changeReviewsPage(reviews.page - 1)"
        >
          Anterior
        </button>
        <span>Página {{ reviews.page }} de {{ reviews.pages }}</span>
        <button
          :disabled="reviews.page === reviews.pages"
          @click="changeReviewsPage(reviews.page + 1)"
        >
          Siguiente
        </button>
      </div>
    </section>

    <section v-else class="tab-content">
      <header class="list-header">
        <h2>Mis sitios favoritos</h2>
        <button class="order-btn" @click="toggleFavoritesOrder">
          Orden por fecha:
          {{ favorites.order === 'desc' ? 'más recientes primero' : 'más antiguos primero' }}
        </button>
      </header>

      <p v-if="favorites.loading">Cargando favoritos...</p>

      <p v-else-if="favorites.items.length === 0">
        Aún no marcaste ningún sitio como favorito.
      </p>

      <div v-else class="sites-grid">
        <SiteCard
          v-for="site in favorites.items"
          :key="site.id"
          :site="site"
          :show-rating="false"
        />
      </div>


      <div v-if="favorites.pages > 1" class="pagination">
        <button
          :disabled="favorites.page === 1"
          @click="changeFavoritesPage(favorites.page - 1)"
        >
          Anterior
        </button>
        <span>Página {{ favorites.page }} de {{ favorites.pages }}</span>
        <button
          :disabled="favorites.page === favorites.pages"
          @click="changeFavoritesPage(favorites.page + 1)"
        >
          Siguiente
        </button>
      </div>
    </section>
  </main>
</template>

<script setup>
import ReviewModal from '@/components/ReviewModal.vue'
import SiteCard from '@/components/SiteCard.vue' // ajustá la ruta si es otra
import { computed, reactive, ref, onMounted, watch } from 'vue'
import axios from 'axios'
import { useAuthStore } from '@/stores/auth'
import { getFavoritos, getMyReviews, editReview, deleteReview } from '@/api/api'
import { useToast } from '@/composables/toast'

const authStore = useAuthStore()
const { showToast } = useToast()

const initials = computed(() => {
  const name = authStore.user?.name
  if (!name) return '?'
  const parts = name.split(' ')
  return (parts[0][0] + (parts[1]?.[0] || '')).toUpperCase()
})

const activeTab = ref('reviews')

// estado de reseñas
const reviews = reactive({
  items: [],
  page: 1,
  pages: 1,
  total: 0,
  order: 'desc', // 'asc' | 'desc'
  loading: false,
})

const statusLabel = (status) => {
  if (!status) return 'Pendiente'
  switch (status) {
    case 'Aprobada':
      return 'Aprobada'
    case 'Rechazada':
      return 'Rechazada'
    case 'Pendiente':
    default:
      return 'Pendiente'
  }
}

// estado de favoritos
const favorites = reactive({
  items: [],
  page: 1,
  pages: 1,
  total: 0,
  order: 'desc',
  loading: false,
})

const API_BASE = import.meta.env.VITE_API_URL // ajustá si usás VITE_API_URL distinta

const reviewModalRef = ref(null)
const onEdit = async (review) => {
  const result = await reviewModalRef.value.handleOpenModal(
    "Editar reseña",
    review.rating,
    review.comment || review.excerpt || ""
  )

  if (!result) return

  await editReview(review.site_id, review.id, {
    rating: result.rating,
    comment: result.comment
  })

  showToast('Reseña editada correctamente. Será revisada por moderadores antes de publicarse.', "success")
  await fetchReviews()
}
const confirmingDeleteId = ref(null);

  const askDelete = (rev) => {
    confirmingDeleteId.value = rev.id;
  };

  const cancelDelete = () => {
    confirmingDeleteId.value = null;
  };

  const confirmDelete = async (rev) => {
    await deleteReview(rev.site_id,rev.id);
    confirmingDeleteId.value = null;
    showToast('Reseña eliminada correctamente', "info");
    await fetchReviews();
  };

const fetchReviews = async () => {
  reviews.loading = true
  try {
    const res = await getMyReviews({
        params: { page: reviews.page, order: reviews.order }
    })
    reviews.items = res.data.items
    reviews.page = res.data.page
    reviews.pages = res.data.pages
    reviews.total = res.data.total
    
  } finally {
    reviews.loading = false
  }
}

const fetchFavorites = async () => {
  favorites.loading = true
  try {
    const res = await getFavoritos({
      params: {
        page: favorites.page,
        per_page: 25,
        order: favorites.order,
      },
    })

    favorites.items = res.data.data || []
    favorites.page = res.data.meta.page
    favorites.pages = res.data.meta.pages
    favorites.total = res.data.meta.total
  } finally {
    favorites.loading = false
  }
}

const changeReviewsPage = (page) => {
  reviews.page = page
  fetchReviews()
}

const changeFavoritesPage = (page) => {
  favorites.page = page
  fetchFavorites()
}

const toggleReviewsOrder = () => {
  reviews.order = reviews.order === 'desc' ? 'asc' : 'desc'
  reviews.page = 1
  fetchReviews()
}

const toggleFavoritesOrder = () => {
  favorites.order = favorites.order === 'desc' ? 'asc' : 'desc'
  favorites.page = 1
  fetchFavorites()
}

const formatDate = (iso) => {
  if (!iso) return ''
  return new Date(iso).toLocaleDateString('es-AR')
}

// cargar cosas al entrar
onMounted(() => {
  if (!authStore.user && authStore.token) {
    authStore.fetchUser()
  }
  fetchReviews() // arrancamos con reseñas
})

// si cambiás de tab por primera vez a favoritos, los cargamos
watch(activeTab, (val) => {
  if (val === 'favorites' && favorites.items.length === 0) {
    fetchFavorites()
  }
})
</script>

<style scoped>
.profile-page {
  padding: 16px;
  max-width: 800px;
  margin: 0 auto;
}

.profile-header {
  display: flex;
  flex-direction: column;
  align-items: center;
  text-align: center;
  margin-bottom: 24px;
}

.avatar,
.avatar-placeholder {
  width: 90px;
  height: 90px;
  border-radius: 50%;
  object-fit: cover;
}

.card {
  border-radius: 8px;
  border: 1px solid #eee;
  padding: 0;
  background: white;
  overflow: hidden;
}

.card-link {
  display: block;
  padding: 12px;
  text-decoration: none;
  color: inherit;
}

.card:hover {
  box-shadow: 0 2px 8px rgba(0,0,0,0.08);
  cursor: pointer;
}

.card-title a {
  color: inherit;
  text-decoration: none;
  padding: 2px 6px;
  border-radius: 6px;
  transition:
    background-color 0.2s ease,
    color 0.2s ease,
    text-decoration-color 0.2s ease;
}

.card-title a:hover {
  background-color: rgba(0, 123, 255, 0.12); /* subtle blue highlight */
  color: #007bff;
}
.card-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-bottom: 4px;
}

.card-actions {
  display: flex;
  justify-content: flex-end;
  gap: 0.5rem;
  margin-top: 1rem;
}

.action-btn {
  padding: 0.3rem 0.8rem;
  border-radius: 6px;
  cursor: pointer;
  border: none;
}

.edit-btn {
  background: #007bff;
  color: white;
}

.delete-btn {
  background: #dc3545;
  color: white;
}

/* Pill de estado */
.status-pill {
  padding: 2px 8px;
  border-radius: 999px;
  font-size: 11px;
  font-weight: 600;
  border: 1px solid transparent;
}

/* Ajustá colores a tu paleta */
.status-pendiente {
  background: #fff7e6;
  color: #b36b00;
  border-color: #ffe0b2;
}

.status-aprobada {
  background: #e6f4ea;
  color: #1b873a;
  border-color: #b7e1c5;
}

.status-rechazada {
  background: #ffebee;
  color: #c62828;
  border-color: #ffcdd2;
}

.rejection-reason {
  margin-top: 6px;
  font-size: 12px;
  color: #c62828;
}

.card:hover {
  box-shadow: 0 2px 8px rgba(0,0,0,0.08);
  cursor: pointer;
}

.avatar-placeholder {
  background: linear-gradient(135deg, #667eea, #764ba2);
  display: flex;
  justify-content: center;
  align-items: center;
  color: white;
  font-size: 32px;
  font-weight: bold;
}

.name {
  margin-top: 12px;
  font-size: 20px;
  font-weight: 600;
}

.email {
  font-size: 14px;
  color: #777;
}

.tabs {
  display: flex;
  margin-bottom: 16px;
  border-bottom: 1px solid #eee;
}

.tab {
  flex: 1;
  padding: 8px 12px;
  background: none;
  border: none;
  border-bottom: 2px solid transparent;
  font-size: 14px;
  cursor: pointer;
}

.tab.active {
  border-bottom-color: #667eea;
  font-weight: 600;
}

.tab-content {
  min-height: 120px;
}

.list-header {
  display: flex;
  flex-direction: column;
  gap: 8px;
  margin-bottom: 12px;
}

@media (min-width: 600px) {
  .list-header {
    flex-direction: row;
    align-items: center;
    justify-content: space-between;
  }
}

.order-btn {
  border: 1px solid #ddd;
  background: white;
  border-radius: 999px;
  padding: 6px 12px;
  font-size: 12px;
  cursor: pointer;
}

.card-list {
  list-style: none;
  padding: 0;
  margin: 0;
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.card {
  border-radius: 8px;
  border: 1px solid #eee;
  padding: 12px;
  background: white;
}

.card-title {
  margin: 0 0 4px 0;
  font-size: 15px;
  font-weight: 600;
}

.card-meta {
  display: flex;
  gap: 8px;
  font-size: 12px;
  color: #777;
  margin-bottom: 6px;
}

.excerpt {
  font-size: 14px;
  margin: 0;
}

.rating {
  font-weight: 500;
}

.date {
  margin-left: auto;
}

.pagination {
  margin-top: 12px;
  display: flex;
  gap: 8px;
  align-items: center;
  justify-content: center;
}

.pagination button {
  padding: 4px 8px;
  font-size: 13px;
}

.sites-grid {
  display: grid;
  grid-template-columns: 1fr;
  gap: 1.25rem;
}

@media (min-width: 640px) {
  .sites-grid {
    grid-template-columns: repeat(2, 1fr);
  }
}
</style>
