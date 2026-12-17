<template>
  <div class="viewer-overlay" v-if="visible">
    <div class="viewer-background" @click="close"></div>

    <div class="viewer-content">
      <button class="nav-btn left" @click.stop="prevImage">←</button>

      <img :src="images[currentIndex].src" class="viewer-img" />

      <button class="nav-btn right" @click.stop="nextImage">→</button>

      <button class="close-btn" @click="close">×</button>
    </div>
  </div>
</template>

<script setup>
import { ref } from "vue"

const visible = ref(false)
const images = ref([])
const currentIndex = ref(0)

const open = (imgs, startIndex = 0) => {
  images.value = imgs
  currentIndex.value = startIndex
  visible.value = true
}

const close = () => {
  visible.value = false
}

const nextImage = () => {
  currentIndex.value = (currentIndex.value + 1) % images.value.length
}

const prevImage = () => {
  currentIndex.value =
    (currentIndex.value - 1 + images.value.length) % images.value.length
}

defineExpose({ open })
</script>

<style scoped>
.viewer-overlay {
  position: fixed;
  inset: 0;
  background: rgba(0,0,0,.85);
  display: flex;
  justify-content: center;
  align-items: center;
  z-index: 99999;
}

.viewer-content {
  position: relative;
}

.viewer-img {
  max-width: 90vw;
  max-height: 85vh;
  border-radius: 10px;
}

.nav-btn {
  position: absolute;
  top: 50%;
  font-size: 2rem;
  background: rgba(255,255,255,0.3);
  border: none;
  padding: 0.3rem 1rem;
  cursor: pointer;
  transform: translateY(-50%);
  border-radius: 8px;
  color: white;
}

.left { left: -60px; }
.right { right: -60px; }

.close-btn {
  position: absolute;
  top: -40px;
  right: -40px;
  font-size: 3rem;
  background: none;
  border: none;
  color: white;
  cursor: pointer;
}
</style>
