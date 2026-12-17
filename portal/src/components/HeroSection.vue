<script setup>
import { ref } from 'vue'
import { useRouter } from 'vue-router'

const router = useRouter()
const searchQuery = ref('')

const handleSearch = () => {
  if (searchQuery.value.trim()) {
    router.push({
      path: '/sitios',
      query: { text: searchQuery.value.trim() }
    })
  }
}
</script>

<template>
  <section class="hero">
    <div class="hero-content">
      <h1 class="hero-title">Sitios Históricos de Argentina</h1>
      <p class="hero-subtitle">
        Descubre y explora el patrimonio cultural e histórico de nuestro país
      </p>

      <!-- Buscador rápido -->
      <form @submit.prevent="handleSearch" class="search-form">
        <div class="input-group input-group-lg">
          <input
            v-model="searchQuery"
            type="text"
            maxlength="50"
            class="form-control"
            placeholder="Buscar sitios históricos..."
            aria-label="Buscar sitios"
          />
          <button class="btn btn-primary" type="submit">
            <span class="search-icon">🔍</span>
            Buscar
          </button>
        </div>
      </form>
    </div>
  </section>
</template>

<style scoped>
.hero {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: white;
  padding: 2rem 1rem;
  border-radius: 0;
  margin-bottom: 2rem;
  box-shadow: 0 4px 20px rgba(0, 0, 0, 0.1);
}

.hero-content {
  max-width: 800px;
  margin: 0 auto;
  text-align: center;
}

.hero-title {
  font-size: 1.75rem;
  font-weight: 700;
  margin-bottom: 1rem;
  text-shadow: 2px 2px 4px rgba(0, 0, 0, 0.2);
}

.hero-subtitle {
  font-size: 1rem;
  margin-bottom: 1.5rem;
  opacity: 0.95;
}

.search-form {
  width: 100%;
  margin: 0 auto;
}

.input-group-lg .form-control {
  border-radius: 50px 0 0 50px;
  border: none;
  padding: 0.875rem 1rem;
  font-size: 0.95rem;
}

.input-group-lg .btn {
  border-radius: 0 50px 50px 0;
  padding: 0.875rem 1.25rem;
  font-weight: 600;
  font-size: 0.95rem;
}

.search-icon {
  margin-right: 0.5rem;
}

@media (min-width: 768px) {
  .hero {
    padding: 3rem 2rem;
    border-radius: 12px;
    margin-bottom: 3rem;
  }

  .hero-title {
    font-size: 2.5rem;
  }

  .hero-subtitle {
    font-size: 1.2rem;
    margin-bottom: 2rem;
  }

  .search-form {
    max-width: 600px;
  }

  .input-group-lg .form-control {
    padding: 1rem 1.5rem;
    font-size: 1rem;
  }

  .input-group-lg .btn {
    padding: 1rem 2rem;
    font-size: 1rem;
  }
}
</style>
