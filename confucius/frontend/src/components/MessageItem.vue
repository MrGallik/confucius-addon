<script setup>
import { marked } from 'marked'

defineProps({
  msg: { type: Object, required: true }
})

const emit = defineEmits(['approve'])

function dotClass(msg) {
  if (msg.type === 'complete') return msg.success ? 'dot-success' : 'dot-error'
  return 'dot-progress'
}

function renderMarkdown(text) {
  return marked.parse(text || '')
}
</script>

<template>
  <!-- User bubble -->
  <div v-if="msg.role === 'user'" class="message user">
    <div class="message-content">{{ msg.content }}</div>
  </div>

  <!-- Assistant / error -->
  <div
    v-else-if="msg.role === 'assistant' || msg.role === 'error'"
    class="message"
    :class="msg.role"
  >
    <div class="message-avatar">
      {{ msg.role === 'error' ? '⚠️' : '🤖' }}
    </div>
    <div class="message-content markdown" v-html="renderMarkdown(msg.content)"></div>
  </div>

  <!-- Tool status message -->
  <div v-else-if="msg.role === 'tool'" class="tool-row">
    <span class="tool-dot" :class="dotClass(msg)"></span>
    <span class="tool-label">{{ msg.content }}</span>
  </div>

  <!-- Approval card -->
  <div v-else-if="msg.role === 'approval'" class="message assistant">
    <div class="message-avatar">⚠️</div>
    <div class="message-content" style="background: transparent; padding: 0; box-shadow: none;">
      <div class="approval-card" :style="msg.decision !== null ? { borderColor: msg.decision ? '#4caf50' : '#f44336' } : {}">
        <div class="approval-header">Approval Required</div>
        <div style="margin-bottom: 8px;"><strong>Action:</strong> {{ msg.toolName }}</div>
        <pre class="approval-content">{{ msg.argsJson }}</pre>
        <div class="approval-actions">
          <template v-if="msg.decision === null">
            <button class="btn btn-reject" @click="emit('approve', msg.approvalId, false)">Reject</button>
            <button class="btn btn-approve" @click="emit('approve', msg.approvalId, true)">Approve</button>
          </template>
          <span
            v-else
            :style="{ color: msg.decision ? '#4caf50' : '#f44336', fontWeight: 500, fontSize: '13px' }"
          >
            {{ msg.decision ? '✓ Approved' : '✗ Rejected' }}
          </span>
        </div>
      </div>
    </div>
  </div>
</template>

<style scoped>
.message {
  display: flex;
  gap: 12px;
  animation: fadeIn 0.3s ease-in;
}

@keyframes fadeIn {
  from { opacity: 0; transform: translateY(10px); }
  to { opacity: 1; transform: translateY(0); }
}

.message-avatar {
  width: 36px;
  height: 36px;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 18px;
  flex-shrink: 0;
}

.message.assistant .message-avatar { background: var(--accent-color, #ff9800); color: white; }

.message.user { justify-content: flex-end; }

.message.user .message-content {
  background: #00A573;
  color: white;
  max-width: 70%;
  flex: none;
}

.message-content {
  flex: 1;
  background: rgba(255, 255, 255, 0.08);
  color: rgba(255, 255, 255, 0.9);
  border-radius: 8px;
  padding: 12px 16px;
  word-wrap: break-word;
}

.message-content.markdown :deep(p) { margin: 0 0 8px; }
.message-content.markdown :deep(p:last-child) { margin-bottom: 0; }
.message-content.markdown :deep(ol),
.message-content.markdown :deep(ul) { padding-left: 20px; margin: 4px 0 8px; }
.message-content.markdown :deep(li) { margin-bottom: 4px; }
.message-content.markdown :deep(strong) { color: #ffffff; font-weight: 600; }
.message-content.markdown :deep(em) { font-style: italic; }
.message-content.markdown :deep(code) {
  background: rgba(0, 0, 0, 0.3);
  padding: 1px 5px;
  border-radius: 3px;
  font-family: monospace;
  font-size: 0.9em;
}
.message-content.markdown :deep(pre) {
  background: rgba(0, 0, 0, 0.3);
  padding: 10px 12px;
  border-radius: 6px;
  overflow-x: auto;
  margin: 8px 0;
}
.message-content.markdown :deep(pre code) { background: none; padding: 0; }

/* Tool messages */
.tool-row {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 1px 0;
  animation: fadeIn 0.2s ease-in;
}

.tool-dot {
  width: 8px;
  height: 8px;
  border-radius: 50%;
  flex-shrink: 0;
}

.dot-progress {
  background: rgba(255, 255, 255, 0.25);
  animation: pulse 1.2s ease-in-out infinite;
}

.dot-success { background: #00A573; }
.dot-error   { background: #dc3545; }

.tool-label {
  font-size: 12px;
  color: rgba(255, 255, 255, 0.4);
  letter-spacing: 0.02em;
}

@keyframes pulse {
  0%, 100% { opacity: 0.3; }
  50%       { opacity: 1; }
}

/* Approval card */
.approval-card {
  background: rgba(255, 255, 255, 0.06);
  border: 1px solid #ff9800;
  border-radius: 8px;
  padding: 16px;
  margin: 12px 0;
  box-shadow: 0 2px 8px rgba(255, 152, 0, 0.2);
}

.approval-header { font-weight: 500; color: #f57c00; margin-bottom: 8px; }

.approval-content {
  font-size: 14px;
  color: rgba(255, 255, 255, 0.7);
  margin-bottom: 16px;
  background: rgba(0, 0, 0, 0.2);
  padding: 8px;
  border-radius: 4px;
  font-family: monospace;
  white-space: pre-wrap;
  word-break: break-all;
}

.approval-actions { display: flex; gap: 12px; justify-content: flex-end; }

.btn { padding: 8px 16px; border-radius: 4px; font-size: 13px; font-weight: 500; cursor: pointer; border: none; transition: background 0.2s; }
.btn-approve { background: #4caf50; color: white; }
.btn-approve:hover { background: #43a047; }
.btn-reject { background: rgba(255, 255, 255, 0.12); color: rgba(255, 255, 255, 0.8); }
.btn-reject:hover { background: rgba(255, 255, 255, 0.2); }
</style>
