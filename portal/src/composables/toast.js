import { reactive } from 'vue'

const state = reactive({
  show: false,
  message: '',
  type: 'success',
})

let timeoutId = null

export function useToast() {
  const showToast = (message, type = 'success', duration = 5000) => {
    state.show = true
    state.message = message
    state.type = type

    if (timeoutId) clearTimeout(timeoutId)
    timeoutId = setTimeout(() => {
      state.show = false
    }, duration)
  }

  return { toast: state, showToast }
}