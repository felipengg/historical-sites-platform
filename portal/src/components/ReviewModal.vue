<template>
  <div class="modal" :class="{ show: showModal }" v-if="showModal">
    <div class="modal-background" @click="handleBackdropClick"></div>

    <div class="modal-content" role="dialog" aria-modal="true">
      <!-- Header -->
      <div class="modal-header">
        <h5 class="modal-title">{{ title }}</h5>
        <button type="button" class="btn-close" @click="handleCancel" aria-label="Close">×</button>
      </div>

      <!-- Body -->
      <div class="modal-body">
        <!-- Rating -->
        <div class="rating-section">
          <label class="rating-label">
            Puntaje <span class="required">*</span>
          </label>

          <div class="star-rating">
            <button
              v-for="star in 5"
              :key="star"
              type="button"
              class="star-btn"
              :class="{
                active: star <= internalRating,
                hovered: star <= hoverRating
              }"
              @click="setRating(star)"
              @mouseenter="hoverRating = star"
              @mouseleave="hoverRating = 0"
            >
              ★
            </button>
          </div>

          <div v-if="showRatingError" class="error-message">
            Seleccionar un puntaje.
          </div>
        </div>

        <!-- Comment (now REQUIRED) -->
        <div class="text-section">
          <label for="commentInput" class="text-label">
            Comentario <span class="required">*</span>
          </label>

          <textarea
            id="commentInput"
            v-model="internalComments"
            class="text-input"
            :class="{ error: showTextError }"
            placeholder="Escribe tu comentario..."
            rows="3"
            ref="textInputRef"
            @input="validateComment"
          ></textarea>

          <div class="character-count" :class="{ error: showTextError }">
            {{ internalComments.length }}/{{ maxCharacters }}
            <span v-if="showTextError" class="error-text"> - entre {{ minCharacters }} y {{ maxCharacters }} caracteres</span>
          </div>
        </div>
      </div>

      <!-- Footer -->
      <div class="modal-footer">
        <button type="button" @click="handleCancel" class="btn-cancel">Cancelar</button>
        <button
          type="button"
          @click="handleAccept"
          class="btn-accept"
          :disabled="isAcceptDisabled"
        >
          Aceptar
        </button>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, nextTick, computed, onUnmounted } from 'vue'

const showModal = ref(false)
const title = ref('')
const internalRating = ref(0)
const hoverRating = ref(0)
const internalComments = ref('')
const minCharacters = 20
const maxCharacters = 1000

const showRatingError = ref(false)
const showTextError = ref(false)

const textInputRef = ref(null)

let resolvePromise = null

const validateComment = () => {
  const text = internalComments.value

  if (text.trim().length < minCharacters || text.length > maxCharacters) {
    showTextError.value = true
  } else {
    showTextError.value = false
  }
}

const isAcceptDisabled = computed(() => {
  return (
    internalRating.value === 0 ||
    internalComments.value.trim().length < minCharacters ||
    internalComments.value.length > maxCharacters
  )
})

/* ========== OPEN/CLOSE ========== */

const handleOpenModal = (incomingTitle, initialRating = 0, initialComments = '') => {
  title.value = incomingTitle || ''
  internalRating.value = initialRating
  internalComments.value = initialComments.slice(0, maxCharacters)
  
  showRatingError.value = false
  validateComment()

  showModal.value = true

  nextTick(() => {
    textInputRef.value?.focus()
  })

  return new Promise((resolve) => {
    resolvePromise = resolve
  })
}

const closeAndResolve = (value) => {
  if (resolvePromise) {
    resolvePromise(value)
    resolvePromise = null
  }
}

const handleCancel = () => {
  showModal.value = false
  closeAndResolve(null)
}

const handleAccept = () => {
  if (internalRating.value === 0) {
    showRatingError.value = true
    return
  }
  if (isAcceptDisabled.value) return

  const result = {
    rating: internalRating.value,
    comment: internalComments.value.trim(),
  }

  closeAndResolve(result)
  showModal.value = false
}

/* ========== EVENTS ========== */

const setRating = (value) => {
  internalRating.value = value
  showRatingError.value = false
}

const handleBackdropClick = (event) => {
  if (event.target === event.currentTarget) {
    handleCancel()
  }
}

const handleEscape = (event) => {
  if (event.key === 'Escape' && showModal.value) {
    handleCancel()
  }
}

window.addEventListener('keydown', handleEscape)

onUnmounted(() => {
  window.removeEventListener('keydown', handleEscape)
})

/* EXPOSE */
defineExpose({
  handleOpenModal,
  handleCancel,
  showModal,
})
</script>

<style scoped>
.modal {
  position: fixed !important;
  top: 0; left: 0; right: 0; bottom: 0;
  width: 100vw !important;
  height: 100vh !important;
  background-color: rgba(0,0,0,0.5);
  display: flex !important;
  justify-content: center !important;
  align-items: center !important;
  opacity: 0;
  visibility: hidden;
  transition: opacity 0.3s ease, visibility 0.3s ease;
  z-index: 1000;
}

.modal.show {
  opacity: 1;
  visibility: visible;
}

.modal-background {
  position: absolute;
  inset: 0;
}

.modal-content {
  position: relative;
  background: #fefefe;
  border-radius: 12px;
  padding: 20px;
  box-sizing: border-box;
  width: 100%;
  max-width: 420px;
  margin: 0;
  height: auto !important;
  max-height: 85vh !important;
  overflow-y: auto;
  z-index: 1001;
}

.modal-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 10px;
}

.modal-title {
  margin: 0;
  font-size: 1.25rem;
  color: #000;
}

.btn-close {
  border: none;
  background: transparent;
  font-size: 1.5rem;
  cursor: pointer;
}

.modal-body {
  padding: 0;
}

.rating-section {
  margin-bottom: 20px;
}

.star-rating {
  display: flex;
  gap: 8px;
}

.star-btn {
  background: none;
  border: none;
  font-size: 32px;
  color: #ddd;
  cursor: pointer;
  padding: 4px;
  transition: color 0.2s ease;
}

.star-btn.active {
  color: #ffc107;
}

.star-btn.hovered {
  color: #ffeb3b;
}

.text-input {
  width: 100%;
  padding: 10px;
  border: 1px solid #ddd;
  border-radius: 4px;
}

.text-input.error {
  border-color: #e74c3c;
  background: #fdf2f2;
}

.character-count {
  text-align: right;
  font-size: 12px;
  margin-top: 4px;
}

.character-count.error {
  color: #e74c3c;
  font-weight: bold;
}

.error-message {
  color: #e74c3c;
  margin-top: 5px;
}

.modal-footer {
  display: flex;
  justify-content: flex-end;
  gap: 10px;
  margin-top: 20px;
}

.btn-cancel,
.btn-accept {
  padding: 10px 20px;
  border: none;
  border-radius: 4px;
  cursor: pointer;
}

.btn-cancel {
  background: #f8f9fa;
}

.btn-cancel:hover {
  background: #e9ecef;
}

.btn-accept {
  background: #0066cc;
  color: white;
}

.btn-accept:hover:not(:disabled) {
  background: #0052a3;
}

.btn-accept:disabled {
  background: #ccc;
  cursor: not-allowed;
}
</style>

