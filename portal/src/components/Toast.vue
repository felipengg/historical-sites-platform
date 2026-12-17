<template>
  <Transition name="toast">
    <div
      v-if="toast.show"
      :class="['toast-notification', `toast-${toast.type}`]"
      @click="dismissToast"
    >
      {{ toast.message }}
    </div>
  </Transition>
</template>

<script setup>
import { useToast } from '@/composables/toast'

const { toast } = useToast()

const dismissToast = () => {
  toast.show = false
}
</script>

<style scoped>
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
  cursor: pointer; /* indicate it’s clickable */
}

.toast-success { background: #10b981; color: white; }
.toast-error { background: #ef4444; color: white; }
.toast-info { background: #3b82f6; color: white; }

.toast-enter-active,
.toast-leave-active { transition: all 0.3s ease; }
.toast-enter-from { opacity: 0; transform: translateY(-20px); }
.toast-leave-to { opacity: 0; transform: translateX(100px); }

@media (max-width: 768px) {
  .toast-notification { right: 10px; left: 10px; min-width: auto; }
}
</style>