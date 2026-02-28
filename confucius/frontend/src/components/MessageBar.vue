<script setup>
import { ref, nextTick } from 'vue'

defineProps({
  modelValue: { type: String, default: '' },
  disabled: { type: Boolean, default: false }
})

const emit = defineEmits(['update:modelValue', 'send'])

const textarea = ref(null)

function onInput(e) {
  emit('update:modelValue', e.target.value)
  resize()
}

function onKeyDown(e) {
  if (e.key === 'Enter' && !e.shiftKey) {
    e.preventDefault()
    emit('send')
  }
}

function resize() {
  nextTick(() => {
    const el = textarea.value
    if (!el) return
    el.style.height = 'auto'
    el.style.height = Math.min(el.scrollHeight, 150) + 'px'
  })
}

function focus() {
  nextTick(() => textarea.value?.focus())
}

defineExpose({ focus, resize })
</script>

<template>
  <div class="input-area">
    <textarea
      ref="textarea"
      :value="modelValue"
      placeholder="Create an automation..."
      rows="1"
      :disabled="disabled"
      @input="onInput"
      @keydown="onKeyDown"
    ></textarea>
    <button class="send-btn" @click="emit('send')" :disabled="disabled" title="Send">
      <svg width="18" height="18" viewBox="0 0 18 18" fill="none" xmlns="http://www.w3.org/2000/svg">
        <path d="M16 2L9 9M16 2L11 16L9 9M16 2L2 7L9 9" stroke="white" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round"/>
      </svg>
    </button>
  </div>
</template>

<style scoped>
.input-area {
  display: flex;
  align-items: flex-end;
  gap: 10px;
  background: rgba(255, 255, 255, 0.06);
  border: 1px solid transparent;
  border-radius: 12px;
  padding: 10px 10px 10px 16px;
  transition: border-color 0.2s;
}

.input-area:focus-within {
  border-color: #00A573;
}

.input-area textarea {
  flex: 1;
  border: none;
  outline: none;
  resize: none;
  font-family: inherit;
  font-size: 14px;
  background: transparent;
  color: rgba(255, 255, 255, 0.85);
  min-height: 22px;
  max-height: 150px;
  line-height: 1.5;
}

.input-area textarea::placeholder {
  color: rgba(255, 255, 255, 0.3);
}

.send-btn {
  width: 36px;
  height: 36px;
  border-radius: 8px;
  background: #00A573;
  border: none;
  cursor: pointer;
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
  transition: background 0.2s;
  padding: 0;
}

.send-btn:hover:not(:disabled) {
  background: #00c98a;
}

.send-btn:disabled {
  background: rgba(0, 165, 115, 0.3);
  cursor: not-allowed;
}
</style>
