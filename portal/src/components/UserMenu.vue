<template>
  <div class="user-menu" v-if="authStore.isAuthenticated">
    <div class="user-info" @click.stop="toggleMenu">
      <img 
        v-if="authStore.user?.picture" 
        :src="authStore.user.picture" 
        :alt="authStore.user.name"
        class="user-avatar"
        referrerpolicy="no-referrer"
      />
      <div v-else class="user-avatar-placeholder">
        {{ userInitials }}
      </div>
      <span class="user-name">{{ authStore.user?.name || authStore.user?.email }}</span>
      <svg class="dropdown-icon" :class="{ 'open': showMenu }" width="16" height="16" viewBox="0 0 16 16">
        <path fill="currentColor" d="M8 11L3 6h10z"/>
      </svg>
    </div>
    
    <div v-if="showMenu" class="dropdown-menu">
      <div class="menu-header">
        <div class="user-email">{{ authStore.user?.email }}</div>
      </div>
      <div class="menu-divider"></div>
      <button @click="goToProfile" class="menu-item">
        <svg width="16" height="16" viewBox="0 0 16 16" fill="currentColor">
          <path d="M8 8a3 3 0 1 0-3-3 3 3 0 0 0 3 3zm0 1c-2.33 0-7 1.17-7 3.5V14h14v-1.5C15 10.17 10.33 9 8 9z"/>
        </svg>
        Mi perfil
      </button>
      <div class="menu-divider"></div>
      <button @click="handleLogout" class="menu-item logout">
        <svg width="16" height="16" viewBox="0 0 16 16" fill="currentColor">
          <path d="M5 1a1 1 0 0 0-1 1v4a1 1 0 0 0 2 0V2h6v12H6v-4a1 1 0 0 0-2 0v4a1 1 0 0 0 1 1h8a1 1 0 0 0 1-1V2a1 1 0 0 0-1-1H5z"/>
          <path d="M1 8a1 1 0 0 0 1 1h5.5l-2 2a1 1 0 0 0 1.4 1.4l3.6-3.6a1 1 0 0 0 0-1.4L6.9 3.8a1 1 0 0 0-1.4 1.4l2 2H2a1 1 0 0 0-1 1z"/>
        </svg>
        Cerrar sesión
      </button>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, onUnmounted } from 'vue'
import { useAuthStore } from '@/stores/auth'
import { useRouter } from 'vue-router'

const authStore = useAuthStore()
const router = useRouter()
const showMenu = ref(false)

const userInitials = computed(() => {
  if (!authStore.user?.name) return '?'
  const names = authStore.user.name.split(' ')
  if (names.length >= 2) {
    return `${names[0][0]}${names[1][0]}`.toUpperCase()
  }
  return authStore.user.name[0].toUpperCase()
})

const toggleMenu = () => {
  showMenu.value = !showMenu.value
}

const handleLogout = () => {
  authStore.logout()
  showMenu.value = false
  router.push('/')
}

// Cerrar menú al hacer click fuera
const handleClickOutside = (event) => {
  const userMenu = event.target.closest('.user-menu')
  if (!userMenu && showMenu.value) {
    showMenu.value = false
  }
}

const goToProfile = () => {
  showMenu.value = false
  router.push('/perfil')  
}


onMounted(() => {
  document.addEventListener('click', handleClickOutside)
})

onUnmounted(() => {
  document.removeEventListener('click', handleClickOutside)
})
</script>

<style scoped>
.user-menu {
  position: relative;
  display: inline-block;
}

.user-info {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 8px 12px;
  cursor: pointer;
  border-radius: 8px;
  transition: background-color 0.2s;
}

.user-info:hover {
  background-color: rgba(0, 0, 0, 0.05);
}

.user-avatar {
  width: 32px;
  height: 32px;
  border-radius: 50%;
  object-fit: cover;
}

.user-avatar-placeholder {
  width: 32px;
  height: 32px;
  border-radius: 50%;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: white;
  display: flex;
  align-items: center;
  justify-content: center;
  font-weight: 600;
  font-size: 14px;
}

.user-name {
  font-size: 14px;
  font-weight: 500;
  color: #333;
  max-width: 150px;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.dropdown-icon {
  transition: transform 0.2s;
}

.dropdown-icon.open {
  transform: rotate(180deg);
}

.dropdown-menu {
  position: absolute;
  top: calc(100% + 8px);
  right: 0;
  min-width: 220px;
  background: white;
  border-radius: 8px;
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.15);
  z-index: 1000;
  overflow: hidden;
}

.menu-header {
  padding: 12px 16px;
}

.user-email {
  font-size: 13px;
  color: #666;
  word-break: break-word;
}

.menu-divider {
  height: 1px;
  background-color: #e0e0e0;
  margin: 0;
}

.menu-item {
  width: 100%;
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 12px 16px;
  border: none;
  background: none;
  cursor: pointer;
  font-size: 14px;
  color: #333;
  transition: background-color 0.2s;
  text-align: left;
}

.menu-item:hover {
  background-color: #f5f5f5;
}

.menu-item.logout {
  color: #d32f2f;
}

.menu-item.logout:hover {
  background-color: #ffebee;
}

@media (max-width: 768px) {
  .dropdown-menu {
    position: fixed;
    top: 64px;      /* ajustá según tu header */
    right: 16px;
    z-index: 2000;
  }
}
</style>
