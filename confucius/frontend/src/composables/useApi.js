import { getToolStartMessage, getToolCompleteMessage } from './useToolMessages.js'

let msgIdCounter = 0
export function nextMsgId() {
  return ++msgIdCounter
}

function sleep(ms) {
  return new Promise(r => setTimeout(r, ms))
}

export async function apiCheckHealth() {
  const res = await fetch('./api/health')
  return res.json()
}

export async function apiLoadSessionList() {
  const res = await fetch('./api/sessions')
  const data = await res.json()
  return data.sessions || []
}

export async function apiCreateSession() {
  const res = await fetch('./api/sessions', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' }
  })
  return res.json()
}

export async function apiLoadSession(sessionId) {
  const res = await fetch(`./api/sessions/${sessionId}`)
  return res.json()
}

export async function apiRenameSession(sessionId, title) {
  const res = await fetch(`./api/sessions/${sessionId}`, {
    method: 'PATCH',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ title })
  })
  if (!res.ok) {
    const data = await res.json()
    throw new Error(data.error || 'Unknown error')
  }
}

export async function apiDeleteSession(sessionId) {
  const res = await fetch(`./api/sessions/${sessionId}`, { method: 'DELETE' })
  if (!res.ok) {
    const data = await res.json()
    throw new Error(data.error || 'Unknown error')
  }
}

export async function apiSendMessage(prompt, sessionId) {
  const res = await fetch('./api/command/async', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ prompt, session_id: sessionId })
  })
  if (!res.ok) throw new Error(`HTTP ${res.status}`)
  return res.json()
}

export async function apiSubmitApproval(approvalId, approved) {
  const res = await fetch('./api/command/approve', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ approval_id: approvalId, approved })
  })
  if (!res.ok) throw new Error('Failed to submit approval')
}

// Converts raw session message history into the app's message objects
export function parseSessionMessages(rawMessages) {
  const result = []
  for (const msg of rawMessages) {
    if (msg.role === 'user') {
      result.push({ id: nextMsgId(), role: 'user', content: msg.content })
    } else if (msg.role === 'assistant') {
      if (msg.action?.tool_calls?.length) {
        for (const tc of msg.action.tool_calls) {
          result.push({
            id: nextMsgId(),
            role: 'tool',
            type: 'complete',
            content: getToolCompleteMessage(tc.function, tc.result),
            success: tc.result?.success
          })
        }
      }
      result.push({ id: nextMsgId(), role: 'assistant', content: msg.content })
    }
  }
  return result
}

// Polls a job and calls onEvent(messageObject) for each new message to add/update.
// Returns when the job is complete.
export async function pollJob(jobId, onEvent) {
  let nextIndex = 0
  let lastThinkingId = null

  while (true) {
    try {
      const res = await fetch(`./api/command/poll/${jobId}?start_index=${nextIndex}`)
      if (!res.ok) { await sleep(1000); continue }

      const data = await res.json()

      if (data.events?.length) {
        for (const event of data.events) {
          lastThinkingId = handleStreamEvent(event, lastThinkingId, onEvent)
        }
        nextIndex = data.next_index
      }

      if (data.status === 'completed' || data.status === 'error') break
      await sleep(500)
    } catch {
      await sleep(1000)
    }
  }
}

function handleStreamEvent(event, lastThinkingId, onEvent) {
  const { type } = event

  if (type === 'tool_start') {
    if (lastThinkingId !== null) {
      onEvent({ type: 'remove', id: lastThinkingId })
      lastThinkingId = null
    }
    const id = nextMsgId()
    onEvent({ type: 'add', msg: { id, role: 'tool', type: 'in-progress', content: event.display_message } })

  } else if (type === 'tool_complete') {
    onEvent({ type: 'update_last_tool', content: event.display_message, success: event.success })

  } else if (type === 'ai_thinking') {
    const id = nextMsgId()
    onEvent({ type: 'add', msg: { id, role: 'tool', type: 'thinking', content: event.message || 'Thinking...' } })
    lastThinkingId = id

  } else if (type === 'message') {
    if (lastThinkingId !== null) {
      onEvent({ type: 'remove', id: lastThinkingId })
      lastThinkingId = null
    }
    onEvent({ type: 'add', msg: { id: nextMsgId(), role: 'assistant', content: event.response } })
    if (event.session_id) onEvent({ type: 'set_session', sessionId: event.session_id })

  } else if (type === 'error') {
    onEvent({ type: 'add', msg: { id: nextMsgId(), role: 'assistant', content: `Error: ${event.error || 'Unknown error'}` } })

  } else if (type === 'approval_request') {
    onEvent({
      type: 'add',
      msg: {
        id: nextMsgId(),
        role: 'approval',
        approvalId: event.approval_id,
        toolName: event.tool_name,
        argsJson: JSON.stringify(event.arguments, null, 2),
        decision: null
      }
    })
  }

  return lastThinkingId
}
