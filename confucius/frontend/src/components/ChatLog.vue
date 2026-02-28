<script setup>
import { ref, watch, nextTick } from 'vue'
import MessageItem from './MessageItem.vue'

const props = defineProps({
  messages: { type: Array, default: () => [] }
})

const emit = defineEmits(['approve'])

const container = ref(null)
const atTop = ref(true)
const atBottom = ref(true)

function onScroll() {
  const el = container.value
  if (!el) return
  atTop.value = el.scrollTop <= 2
  atBottom.value = el.scrollTop + el.clientHeight >= el.scrollHeight - 2
}

watch(
  () => props.messages,
  () => scrollToBottom(),
  { deep: true }
)

function scrollToBottom() {
  nextTick(() => {
    if (container.value) container.value.scrollTop = container.value.scrollHeight
  })
}

defineExpose({ scrollToBottom })
</script>

<style scoped>
.messages-wrap {
  flex: 1;
  min-height: 0;
  margin-bottom: 24px;
  position: relative;
}

.messages-wrap.fade-top {
  -webkit-mask-image: linear-gradient(to bottom, transparent 0%, black 5%, black 100%);
  mask-image: linear-gradient(to bottom, transparent 0%, black 5%, black 100%);
}

.messages-wrap.fade-bottom {
  -webkit-mask-image: linear-gradient(to bottom, black 0%, black 95%, transparent 100%);
  mask-image: linear-gradient(to bottom, black 0%, black 95%, transparent 100%);
}

.messages-wrap.fade-top.fade-bottom {
  -webkit-mask-image: linear-gradient(to bottom, transparent 0%, black 5%, black 95%, transparent 100%);
  mask-image: linear-gradient(to bottom, transparent 0%, black 5%, black 95%, transparent 100%);
}

.messages {
  height: 100%;
  overflow-y: auto;
  scrollbar-width: thin;
  scrollbar-color: rgba(0, 165, 115, 0.3) transparent;
}

.messages::-webkit-scrollbar { width: 4px; }
.messages::-webkit-scrollbar-track { background: transparent; }
.messages::-webkit-scrollbar-thumb {
  background: rgba(0, 165, 115, 0.3);
  border-radius: 2px;
}
.messages::-webkit-scrollbar-thumb:hover {
  background: rgba(0, 165, 115, 0.6);
}

.messages-inner {
  display: flex;
  flex-direction: column;
  justify-content: flex-end;
  gap: 16px;
  min-height: 100%;
}

.empty-state {
  text-align: center;
  padding: 60px 20px;
  color: rgba(255, 255, 255, 0.3);
}

.empty-state h2 { font-size: 20px; font-weight: 400; margin-bottom: 8px; }
.empty-state p { font-size: 14px; }
</style>

<template>
  <div class="messages-wrap" :class="{ 'fade-top': !atTop, 'fade-bottom': !atBottom }">
    <div class="messages" ref="container" @scroll="onScroll">
      <div class="messages-inner">
        <div v-if="messages.length === 0" class="empty-state">
          <h2>Welcome to Confucius</h2>
          <p>Your AI assistant for Home Assistant</p>
          <p style="margin-top: 20px; font-size: 13px;">Start a conversation below!</p>
        </div>
        <MessageItem
          v-for="msg in messages"
          :key="msg.id"
          :msg="msg"
          @approve="(id, decision) => emit('approve', id, decision)"
        />
      </div>
    </div>
  </div>
</template>
