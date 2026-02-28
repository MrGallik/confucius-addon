<script setup>
import { ref, onMounted, onUnmounted } from 'vue'

defineProps({
  sidebarOpen: { type: Boolean, default: true }
})

const emit = defineEmits(['toggle-sidebar'])

const menuOpen = ref(false)
const menuRef = ref(null)

function toggleMenu() {
  menuOpen.value = !menuOpen.value
}

function closeMenu(e) {
  if (menuRef.value && !menuRef.value.contains(e.target)) {
    menuOpen.value = false
  }
}

function reload() {
  menuOpen.value = false
  window.location.reload()
}

onMounted(() => document.addEventListener('click', closeMenu))
onUnmounted(() => document.removeEventListener('click', closeMenu))
</script>

<template>
  <header>
    <div class="header-left">
      <button class="burger-btn" @click.stop="emit('toggle-sidebar')" aria-label="Toggle sidebar">
        <svg width="18" height="14" viewBox="0 0 18 14" fill="none" xmlns="http://www.w3.org/2000/svg">
          <path d="M1 1H17M1 7H17M1 13H17" stroke="currentColor" stroke-width="2" stroke-linecap="round"/>
        </svg>
      </button>
      <span class="title">CONFUCIUS <span class="title-ai">AI</span></span>
    </div>
    <div class="menu-wrapper" ref="menuRef">
      <button class="dots-btn" @click.stop="toggleMenu" aria-label="Open menu">⋮</button>
      <div v-if="menuOpen" class="dropdown">
        <button class="dropdown-item" disabled>About</button>
        <button class="dropdown-item" disabled>Settings</button>
        <div class="dropdown-divider"></div>
        <button class="dropdown-item" @click="reload">Reload</button>
      </div>
    </div>
  </header>
</template>

<style scoped>
@import url('https://fonts.googleapis.com/css2?family=Rem:wght@400;700&display=swap');

header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 20px 24px;
  background: transparent;
  position: relative;
}

.header-left {
  display: flex;
  align-items: center;
  gap: 12px;
}

.burger-btn {
  background: none;
  border: none;
  color: rgba(255, 255, 255, 0.6);
  cursor: pointer;
  padding: 4px;
  border-radius: 4px;
  display: flex;
  align-items: center;
  justify-content: center;
  transition: color 0.15s;
  flex-shrink: 0;
}

.burger-btn:hover {
  color: #ffffff;
}

/* Hide burger on large screens when sidebar is open */
@media (min-width: 640px) {
  .burger-btn {
    opacity: 0.4;
  }
  .burger-btn:hover {
    opacity: 1;
  }
}

.title {
  font-family: 'Rem', system-ui, sans-serif;
  font-size: 18px;
  font-weight: 900;
  letter-spacing: 0.18em;
  color: #ffffff;
  text-transform: uppercase;
  user-select: none;
}

.title-ai {
  font-weight: 300;
}

.menu-wrapper {
  position: relative;
}

.dots-btn {
  background: none;
  border: none;
  color: #ffffff;
  font-size: 22px;
  line-height: 1;
  cursor: pointer;
  padding: 4px 8px;
  border-radius: 4px;
  opacity: 0.7;
  transition: opacity 0.15s;
}

.dots-btn:hover {
  opacity: 1;
}

.dropdown {
  position: absolute;
  top: calc(100% + 8px);
  right: 0;
  background: #1a1a1a;
  border: 1px solid rgba(255, 255, 255, 0.08);
  border-radius: 6px;
  min-width: 150px;
  padding: 4px 0;
  box-shadow: 0 8px 24px rgba(0, 0, 0, 0.4);
  z-index: 100;
}

.dropdown-item {
  display: block;
  width: 100%;
  background: none;
  border: none;
  color: #e0e0e0;
  font-size: 13px;
  text-align: left;
  padding: 9px 16px;
  cursor: pointer;
  transition: background 0.1s;
  font-family: inherit;
}

.dropdown-item:hover:not(:disabled) {
  background: rgba(255, 255, 255, 0.07);
}

.dropdown-item:disabled {
  opacity: 0.4;
  cursor: default;
}

.dropdown-divider {
  height: 1px;
  background: rgba(255, 255, 255, 0.08);
  margin: 4px 0;
}
</style>
