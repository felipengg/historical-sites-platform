<script setup>
import { ref, onMounted } from 'vue'
import { RouterLink, RouterView } from 'vue-router'
import { useAuthStore } from '@/stores/auth'
import GoogleLoginButton from '@/components/GoogleLoginButton.vue'
import UserMenu from '@/components/UserMenu.vue'
import Toast from '@/components/Toast.vue'

const authStore = useAuthStore()
const mobileMenuOpen = ref(false)

onMounted(async () => {
  // Inicializar autenticación si hay token guardado
  await authStore.initAuth()
})

const toggleMobileMenu = () => {
  mobileMenuOpen.value = !mobileMenuOpen.value
}

const closeMobileMenu = () => {
  mobileMenuOpen.value = false
}
</script>

<template>
  <div class="app-layout">
    <!-- Header / Navbar -->
    <header class="app-header">
      <div class="header-container">
        <!-- Logo -->
        <div class="logo-section">
          <RouterLink to="/" class="logo-link" @click="closeMobileMenu">
            <span class="logo-icon">SH</span>
            <h1 class="logo-text">Sitios Históricos</h1>
          </RouterLink>
        </div>

        <!-- Toast Notifications -->
        <Toast />

        <!-- Desktop Navigation -->
        <nav class="desktop-nav">
          <RouterLink to="/" class="nav-link">Inicio</RouterLink>
        </nav>

        <!-- Auth Section (Desktop) -->
        <div class="auth-section desktop-auth">
          <UserMenu v-if="authStore.isAuthenticated" />
          <GoogleLoginButton v-else />
        </div>

        <!-- Mobile Menu Button -->
        <button 
          class="mobile-menu-btn" 
          @click="toggleMobileMenu"
          aria-label="Menú"
        >
          <svg v-if="!mobileMenuOpen" width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
            <line x1="3" y1="6" x2="21" y2="6"/>
            <line x1="3" y1="12" x2="21" y2="12"/>
            <line x1="3" y1="18" x2="21" y2="18"/>
          </svg>
          <svg v-else width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
            <line x1="18" y1="6" x2="6" y2="18"/>
            <line x1="6" y1="6" x2="18" y2="18"/>
          </svg>
        </button>
      </div>

      <!-- Mobile Navigation -->
      <div class="mobile-nav" :class="{ 'open': mobileMenuOpen }">
        <RouterLink to="/" class="mobile-nav-link" @click="closeMobileMenu">
          Inicio
        </RouterLink>
        
        <div class="mobile-auth">
          <UserMenu v-if="authStore.isAuthenticated" />
          <GoogleLoginButton v-else />
        </div>
      </div>
    </header>

    <!-- Main Content -->
    <main class="app-main">
      <RouterView />
    </main>

    <!-- Footer -->
    <footer class="app-footer">
      <div class="footer-container">
        <div class="footer-section">
          <h3>Sitios Históricos</h3>
          <p>Descubre y explora el patrimonio histórico de tu región.</p>
        </div>
        <div class="footer-section">
          <h4>Enlaces</h4>
          <RouterLink to="/" class="footer-link">Inicio</RouterLink>
          <RouterLink to="/about" class="footer-link">Acerca de</RouterLink>
        </div>
        <div class="footer-section">
          <h4>Legal</h4>
          <a href="#" class="footer-link">Términos de uso</a>
          <a href="#" class="footer-link">Política de privacidad</a>
        </div>
      </div>
      <div class="footer-bottom">
        <p>&copy; 2025 Sitios Históricos. Todos los derechos reservados.</p>
      </div>
    </footer>
  </div>
</template>

<style scoped>
/* Layout Principal */
.app-layout {
  min-height: 100vh;
  display: flex;
  flex-direction: column;
}

/* Header / Navbar */
.app-header {
  background: white;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
  position: sticky;
  top: 0;
  z-index: 1000;
}

.header-container {
  max-width: 1200px;
  margin: 0 auto;
  padding: 1rem;
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 1rem;
}

/* Logo */
.logo-section {
  flex-shrink: 0;
}

.logo-link {
  display: flex;
  align-items: center;
  gap: 0.75rem;
  text-decoration: none;
  color: inherit;
}

.logo-icon {
  display: flex;
  align-items: center;
  justify-content: center;
  width: 40px;
  height: 40px;
  border-radius: 8px;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: white;
  font-weight: 700;
  font-size: 1.1rem;
  flex-shrink: 0;
}

.logo-text {
  margin: 0;
  font-size: 1.25rem;
  font-weight: 600;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  background-clip: text;
  white-space: nowrap;
}

/* Desktop Navigation */
.desktop-nav {
  display: none;
  gap: 2rem;
  flex: 1;
  margin-left: 2rem;
}

.nav-link {
  text-decoration: none;
  color: #4a5568;
  font-weight: 500;
  font-size: 0.95rem;
  transition: color 0.2s;
  padding: 0.5rem 0;
  border-bottom: 2px solid transparent;
  position: relative;
}

.nav-link:hover {
  color: #667eea;
}

.nav-link.router-link-exact-active {
  color: #667eea;
  border-bottom-color: #667eea;
}

/* Auth Section */
.desktop-auth {
  display: none;
}

/* Mobile Menu Button */
.mobile-menu-btn {
  display: flex;
  align-items: center;
  justify-content: center;
  background: none;
  border: none;
  color: #4a5568;
  cursor: pointer;
  padding: 0.5rem;
  border-radius: 6px;
  transition: background-color 0.2s;
}

.mobile-menu-btn:hover {
  background-color: #f7fafc;
}

/* Mobile Navigation */
.mobile-nav {
  max-height: 0;
  overflow: hidden;
  transition: max-height 0.3s ease-out;
  background: white;
  border-top: 1px solid #e2e8f0;
}

.mobile-nav.open {
  max-height: 400px;
}

.mobile-nav-link {
  display: block;
  padding: 1rem;
  text-decoration: none;
  color: #4a5568;
  font-weight: 500;
  border-bottom: 1px solid #f7fafc;
  transition: background-color 0.2s;
}

.mobile-nav-link:hover {
  background-color: #f7fafc;
  color: #667eea;
}

.mobile-nav-link.router-link-exact-active {
  color: #667eea;
  background-color: #f7fafc;
  border-left: 3px solid #667eea;
}

.mobile-auth {
  padding: 1rem;
  border-top: 1px solid #e2e8f0;
}

/* Main Content */
.app-main {
  flex: 1;
  width: 100%;
  min-height: calc(100vh - 200px);
}

/* Footer */
.app-footer {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: white;
  padding: 2rem 1rem 1rem;
  margin-top: 4rem;
}

.footer-container {
  max-width: 1200px;
  margin: 0 auto;
  display: grid;
  grid-template-columns: 1fr;
  gap: 2rem;
  margin-bottom: 2rem;
}

.footer-section h3 {
  font-size: 1.25rem;
  margin: 0 0 0.5rem 0;
  font-weight: 600;
}

.footer-section h4 {
  font-size: 1rem;
  margin: 0 0 0.75rem 0;
  font-weight: 600;
}

.footer-section p {
  margin: 0;
  opacity: 0.9;
  font-size: 0.9rem;
}

.footer-link {
  display: block;
  color: white;
  text-decoration: none;
  opacity: 0.9;
  margin-bottom: 0.5rem;
  font-size: 0.9rem;
  transition: opacity 0.2s;
}

.footer-link:hover {
  opacity: 1;
  text-decoration: underline;
}

.footer-bottom {
  max-width: 1200px;
  margin: 0 auto;
  padding-top: 1.5rem;
  border-top: 1px solid rgba(255, 255, 255, 0.2);
  text-align: center;
}

.footer-bottom p {
  margin: 0;
  opacity: 0.8;
  font-size: 0.85rem;
}

/* Tablet and Desktop */
@media (min-width: 768px) {
  .header-container {
    padding: 1rem 2rem;
  }

  .logo-text {
    font-size: 1.5rem;
  }

  .desktop-nav {
    display: flex;
  }

  .desktop-auth {
    display: block;
  }

  .mobile-menu-btn {
    display: none;
  }

  .mobile-nav {
    display: none;
  }

  .footer-container {
    grid-template-columns: 2fr 1fr 1fr;
    gap: 3rem;
  }

  .app-footer {
    padding: 3rem 2rem 1.5rem;
  }
}

@media (min-width: 1024px) {
  .nav-link {
    font-size: 1rem;
  }
}
</style>
