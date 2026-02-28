<script setup>
import { ref, nextTick, onBeforeUnmount } from 'vue'

defineProps({
  sessions: { type: Array, default: () => [] },
  activeSessionId: { type: String, default: null },
  open: { type: Boolean, default: true }
})

const emit = defineEmits(['select', 'delete', 'rename', 'new'])

// ─── Menu state ───────────────────────────────────────────────────────────────
const openMenuId = ref(null)

function toggleMenu(sessionId, event) {
  event.stopPropagation()
  openMenuId.value = openMenuId.value === sessionId ? null : sessionId
}

function closeMenu() {
  openMenuId.value = null
}

function onMenuDelete(sessionId) {
  closeMenu()
  emit('delete', sessionId)
}

// ─── Rename state ─────────────────────────────────────────────────────────────
const renamingId = ref(null)
const renameValue = ref('')
const renameInput = ref(null)

async function startRename(session, event) {
  event.stopPropagation()
  closeMenu()
  renamingId.value = session.session_id
  renameValue.value = session.title || 'New Session'
  await nextTick()
  renameInput.value?.focus()
  renameInput.value?.select()
}

function commitRename(sessionId) {
  const trimmed = renameValue.value.trim()
  if (trimmed) emit('rename', sessionId, trimmed)
  renamingId.value = null
}

function cancelRename() {
  renamingId.value = null
}

// ─── Date formatting ──────────────────────────────────────────────────────────
function formatDate(dateStr) {
  if (!dateStr) return ''
  const date = new Date(dateStr)
  const now = new Date()
  const diff = now - date
  const minutes = Math.floor(diff / 60000)
  const hours = Math.floor(minutes / 60)
  const days = Math.floor(hours / 24)
  if (days > 7) return date.toLocaleDateString(undefined, { month: 'short', day: 'numeric' })
  if (days > 0) return `${days}d ago`
  if (hours > 0) return `${hours}h ago`
  if (minutes > 0) return `${minutes}m ago`
  return 'Just now'
}

// Close menu on outside click
function onDocClick() { closeMenu() }
document.addEventListener('click', onDocClick)
onBeforeUnmount(() => document.removeEventListener('click', onDocClick))
</script>

<template>
  <div class="sidebar" :class="{ closed: !open }">
    <div class="sidebar-header">
      <span class="sidebar-title">Sessions</span>
      <button class="new-btn" @click="emit('new')" title="New conversation">
        <svg width="16" height="16" viewBox="0 0 16 16" fill="none" xmlns="http://www.w3.org/2000/svg">
          <path d="M8 2V14M2 8H14" stroke="currentColor" stroke-width="2" stroke-linecap="round"/>
        </svg>
      </button>
    </div>

    <div class="session-list">
      <div v-if="sessions.length === 0" class="no-sessions">
        No conversations yet
      </div>

      <div
        v-for="session in sessions"
        :key="session.session_id"
        class="session-item"
        :class="{ active: session.session_id === activeSessionId }"
        @click="renamingId !== session.session_id && emit('select', session.session_id)"
      >
        <!-- Label / rename input -->
        <div class="session-info">
          <input
            v-if="renamingId === session.session_id"
            ref="renameInput"
            class="rename-input"
            v-model="renameValue"
            @click.stop
            @keydown.enter.prevent="commitRename(session.session_id)"
            @keydown.escape.prevent="cancelRename"
            @blur="commitRename(session.session_id)"
          />
          <span v-else class="session-label">{{ session.title || 'New Session' }}</span>
          <span class="session-date">{{ formatDate(session.created_at) }}</span>
        </div>

        <!-- 3-dots menu button -->
        <div class="menu-wrap" @click.stop>
          <button
            class="menu-btn"
            :class="{ open: openMenuId === session.session_id }"
            @click="toggleMenu(session.session_id, $event)"
            title="Options"
          >
            <svg width="14" height="14" viewBox="0 0 14 14" fill="currentColor" xmlns="http://www.w3.org/2000/svg">
              <circle cx="7" cy="2" r="1.2"/>
              <circle cx="7" cy="7" r="1.2"/>
              <circle cx="7" cy="12" r="1.2"/>
            </svg>
          </button>

          <div v-if="openMenuId === session.session_id" class="dropdown">
            <button class="dropdown-item" @click="startRename(session, $event)">Rename</button>
            <button class="dropdown-item danger" @click="onMenuDelete(session.session_id)">Delete</button>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<style scoped>
.sidebar {
  width: 220px;
  min-width: 220px;
  margin: 0 0 24px 20px;
  background: rgba(0, 165, 115, 0.15);
  border-radius: 12px;
  display: flex;
  flex-direction: column;
  overflow: hidden;
  transition: width 0.25s ease, min-width 0.25s ease, margin 0.25s ease, opacity 0.25s ease;
}

/* Collapsed on large screens: shrink to nothing */
@media (min-width: 640px) {
  .sidebar.closed {
    width: 0;
    min-width: 0;
    margin-left: 0;
    opacity: 0;
    pointer-events: none;
  }
}

/* Mobile: sidebar overlays as a fixed drawer */
@media (max-width: 639px) {
  .sidebar {
    position: fixed;
    top: 0;
    left: 0;
    bottom: 0;
    width: 260px;
    min-width: 260px;
    margin: 0;
    border-radius: 0 12px 12px 0;
    z-index: 200;
    transform: translateX(0);
    transition: transform 0.25s ease, opacity 0.25s ease;
  }
  .sidebar.closed {
    transform: translateX(-100%);
    opacity: 0;
    pointer-events: none;
  }
}

.sidebar-header {
  padding: 20px 16px 12px;
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.sidebar-title {
  font-size: 11px;
  font-weight: 600;
  letter-spacing: 0.12em;
  text-transform: uppercase;
  color: rgba(255, 255, 255, 0.35);
}

.new-btn {
  width: 32px;
  height: 32px;
  border-radius: 8px;
  background: transparent;
  color: #00A573;
  border: 1.5px solid #00A573;
  line-height: 1;
  display: flex;
  align-items: center;
  justify-content: center;
  cursor: pointer;
  padding: 0;
  transition: background 0.2s, color 0.2s;
  flex-shrink: 0;
}

.new-btn:hover {
  background: #00A573;
  color: white;
}

.session-list {
  flex: 1;
  overflow-y: auto;
  padding: 0px 12px 12px;
}

.no-sessions {
  padding: 16px;
  text-align: center;
  font-size: 12px;
  color: rgba(255, 255, 255, 0.25);
}

.session-item {
  display: flex;
  align-items: center;
  gap: 4px;
  padding: 8px 6px 8px 12px;
  margin-bottom: 2px;
  border-radius: 6px;
  cursor: pointer;
  border-left: 3px solid transparent;
  transition: background 0.15s;
  position: relative;
}

.session-item:hover {
  background: rgba(255, 255, 255, 0.06);
}

.session-item.active {
  background: rgba(0, 165, 115, 0.25);
  border-left-color: #00A573;
}

/* Info column */
.session-info {
  flex: 1;
  min-width: 0;
  display: flex;
  flex-direction: column;
  gap: 3px;
}

.session-label {
  font-size: 12px;
  font-weight: 500;
  letter-spacing: 0.04em;
  color: rgba(255, 255, 255, 0.75);
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.session-date {
  font-size: 10px;
  color: rgba(255, 255, 255, 0.3);
  letter-spacing: 0.02em;
}

.rename-input {
  font-size: 12px;
  font-weight: 500;
  font-family: inherit;
  color: white;
  background: rgba(255, 255, 255, 0.1);
  border: 1px solid #00A573;
  border-radius: 4px;
  padding: 2px 6px;
  outline: none;
  width: 100%;
}

/* Menu */
.menu-wrap {
  position: relative;
  flex-shrink: 0;
}

.menu-btn {
  background: transparent;
  border: none;
  color: rgba(255, 255, 255, 0.25);
  cursor: pointer;
  padding: 4px;
  border-radius: 4px;
  display: flex;
  align-items: center;
  justify-content: center;
  opacity: 0;
  transition: opacity 0.15s, color 0.15s, background 0.15s;
}

.session-item:hover .menu-btn,
.menu-btn.open {
  opacity: 1;
}

.menu-btn:hover,
.menu-btn.open {
  color: rgba(255, 255, 255, 0.8);
  background: rgba(255, 255, 255, 0.08);
}

.dropdown {
  position: absolute;
  right: 0;
  top: calc(100% + 4px);
  background: #1e2a26;
  border: 1px solid rgba(255, 255, 255, 0.1);
  border-radius: 8px;
  padding: 4px;
  min-width: 130px;
  z-index: 100;
  box-shadow: 0 8px 24px rgba(0, 0, 0, 0.4);
}

.dropdown-item {
  display: block;
  width: 100%;
  text-align: left;
  background: transparent;
  border: none;
  color: rgba(255, 255, 255, 0.75);
  font-family: inherit;
  font-size: 13px;
  padding: 8px 12px;
  border-radius: 5px;
  cursor: pointer;
  transition: background 0.15s, color 0.15s;
}

.dropdown-item:hover {
  background: rgba(255, 255, 255, 0.08);
  color: white;
}

.dropdown-item.danger:hover {
  background: rgba(220, 53, 69, 0.2);
  color: #ff6b7a;
}
</style>
