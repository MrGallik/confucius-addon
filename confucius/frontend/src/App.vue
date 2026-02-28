<script setup>
import { ref, onMounted } from 'vue'
import AppHeader from './components/AppHeader.vue'
import SessionPanel from './components/SessionPanel.vue'
import ChatLog from './components/ChatLog.vue'
import MessageBar from './components/MessageBar.vue'
import {
  apiCheckHealth,
  apiLoadSessionList,
  apiCreateSession,
  apiLoadSession,
  apiDeleteSession,
  apiRenameSession,
  apiSendMessage,
  apiSubmitApproval,
  parseSessionMessages,
  pollJob,
  nextMsgId,
} from './composables/useApi.js'

// ─── State ────────────────────────────────────────────────────────────────────
const sessionId = ref(null)
const allSessions = ref([])
const messages = ref([])
const prompt = ref('')
const isSending = ref(false)
const statusConnected = ref(null)
const statusText = ref('Connecting...')
const backendReady = ref(false)
const sidebarOpen = ref(true)

const chatLog = ref(null)
const messageBar = ref(null)

// ─── Session management ───────────────────────────────────────────────────────
async function refreshSessionList() {
  allSessions.value = await apiLoadSessionList()
}

async function loadSession(id) {
  const data = await apiLoadSession(id)
  sessionId.value = id
  messages.value = parseSessionMessages(data.messages || [])
  chatLog.value?.scrollToBottom()
}

async function createSession() {
  const data = await apiCreateSession()
  sessionId.value = data.session_id
  await refreshSessionList()
}

async function onSelectSession(id) {
  if (id === sessionId.value) return
  await loadSession(id)
}

async function onDeleteSession(id) {
  if (!confirm('Are you sure you want to delete this conversation? This cannot be undone.')) return
  try {
    await apiDeleteSession(id)
    if (id === sessionId.value) {
      await refreshSessionList()
      if (allSessions.value.length > 0) {
        await loadSession(allSessions.value[0].session_id)
      } else {
        await createSession()
        messages.value = []
      }
    } else {
      await refreshSessionList()
    }
  } catch (e) {
    alert(`Failed to delete session: ${e.message}`)
  }
}

async function onRenameSession(id, title) {
  try {
    await apiRenameSession(id, title)
    await refreshSessionList()
  } catch (e) {
    alert(`Failed to rename session: ${e.message}`)
  }
}

async function onNewSession() {
  messages.value = []
  await createSession()
}

// ─── Sending messages ─────────────────────────────────────────────────────────
async function onSend() {
  const text = prompt.value.trim()
  if (!text || isSending.value) return

  isSending.value = true
  messages.value.push({ id: nextMsgId(), role: 'user', content: text })
  prompt.value = ''
  messageBar.value?.resize()
  chatLog.value?.scrollToBottom()

  try {
    const { job_id } = await apiSendMessage(text, sessionId.value)
    await pollJob(job_id, handlePollEvent)
    await refreshSessionList()
  } catch (e) {
    messages.value.push({ id: nextMsgId(), role: 'assistant', content: `Error: ${e.message}` })
  } finally {
    isSending.value = false
    messageBar.value?.focus()
  }
}

function handlePollEvent(event) {
  if (event.type === 'add') {
    messages.value.push(event.msg)
    chatLog.value?.scrollToBottom()
  } else if (event.type === 'remove') {
    messages.value = messages.value.filter(m => m.id !== event.id)
  } else if (event.type === 'update_last_tool') {
    const idx = [...messages.value].reverse().findIndex(m => m.role === 'tool' && m.type === 'in-progress')
    if (idx !== -1) {
      const realIdx = messages.value.length - 1 - idx
      messages.value[realIdx] = { ...messages.value[realIdx], type: 'complete', content: event.content, success: event.success }
    }
  } else if (event.type === 'set_session') {
    sessionId.value = event.sessionId
  }
}

// ─── Approval ─────────────────────────────────────────────────────────────────
async function onApprove(approvalId, decision) {
  const msg = messages.value.find(m => m.approvalId === approvalId)
  if (!msg) return
  msg.decision = decision
  try {
    await apiSubmitApproval(approvalId, decision)
  } catch {
    msg.decision = null
    alert('Error submitting approval')
  }
}

// ─── Init ─────────────────────────────────────────────────────────────────────
async function waitForBackend() {
  while (true) {
    try {
      const health = await apiCheckHealth()
      if (health.ai_connected) {
        statusConnected.value = true
        statusText.value = health.ai_provider_name || 'Connected'
      } else {
        statusConnected.value = false
        statusText.value = 'AI not configured'
        messages.value = [{ id: nextMsgId(), role: 'error', content: 'AI provider not configured. Please add your API key in the add-on configuration.' }]
      }
      backendReady.value = true
      return
    } catch {
      await new Promise(r => setTimeout(r, 2000))
    }
  }
}

onMounted(async () => {
  await waitForBackend()
  await refreshSessionList()

  if (allSessions.value.length > 0) {
    await loadSession(allSessions.value[0].session_id)
  } else {
    await createSession()
  }
})
</script>

<template>
  <div v-if="!backendReady" class="startup-overlay">
    <span class="startup-title">CONFUCIUS <span class="startup-ai">AI</span></span>
    <div class="startup-spinner"></div>
    <span class="startup-label">Starting up…</span>
  </div>

  <template v-else>
  <AppHeader :sidebar-open="sidebarOpen" @toggle-sidebar="sidebarOpen = !sidebarOpen" />

  <!-- Mobile backdrop -->
  <div v-if="sidebarOpen" class="sidebar-backdrop" @click="sidebarOpen = false"></div>

  <div class="main-layout">
    <SessionPanel
      :sessions="allSessions"
      :active-session-id="sessionId"
      :open="sidebarOpen"
      @select="id => { onSelectSession(id); if (window.innerWidth < 640) sidebarOpen = false }"
      @delete="onDeleteSession"
      @rename="onRenameSession"
      @new="onNewSession"
    />

    <div class="chat-container">
      <ChatLog
        ref="chatLog"
        :messages="messages"
        @approve="onApprove"
      />
      <MessageBar
        ref="messageBar"
        v-model="prompt"
        :disabled="isSending"
        @send="onSend"
      />
    </div>
  </div>
  </template>
</template>

<style>
@import url('https://fonts.googleapis.com/css2?family=Rem:wght@700&display=swap');

/* Reset */
*, *::before, *::after { box-sizing: border-box; margin: 0; padding: 0; }

/* Startup overlay */
.startup-overlay {
  position: fixed;
  inset: 0;
  background: radial-gradient(ellipse at 66% 33%, #243832 0%, #242424 70%);
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  gap: 24px;
  z-index: 999;
}
.startup-title {
  font-family: 'Rem', system-ui, sans-serif;
  font-size: 22px;
  font-weight: 700;
  letter-spacing: 0.18em;
  color: #ffffff;
  text-transform: uppercase;
}
.startup-ai { color: #4a9a78; }
.startup-spinner {
  width: 28px;
  height: 28px;
  border: 2px solid rgba(255,255,255,0.15);
  border-top-color: #4a9a78;
  border-radius: 50%;
  animation: spin 0.9s linear infinite;
}
.startup-label {
  font-size: 13px;
  color: rgba(255,255,255,0.4);
  letter-spacing: 0.05em;
}

#app {
  height: 100vh;
  display: flex;
  flex-direction: column;
  font-family: 'Rem', system-ui, sans-serif;
  background: radial-gradient(ellipse at 66% 33%, #243832 0%, #242424 70%);
  color: var(--primary-text-color, #212121);
}

/* Main layout */
.main-layout { flex: 1; display: flex; overflow: hidden; min-height: 0; }

/* Mobile sidebar backdrop */
.sidebar-backdrop {
  display: none;
}

@media (max-width: 639px) {
  .sidebar-backdrop {
    display: block;
    position: fixed;
    inset: 0;
    background: rgba(0, 0, 0, 0.5);
    z-index: 199;
  }
}

/* Chat container */
.chat-container { flex: 1; display: flex; flex-direction: column; padding: 24px; overflow: hidden; }

</style>
