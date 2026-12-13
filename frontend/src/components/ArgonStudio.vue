<script setup lang="ts">
import { computed, onMounted, onUnmounted, ref } from 'vue'
import { t } from '@/i18n'

const prompt = ref('')
const MAX_POLLS = 1800
const negativePrompt = ref('')
const duration = ref(5)
const fps = ref(24)
const seed = ref(-1)
const resolution = ref('1280x704')
const workflow = ref<Record<string, unknown> | null>(null)
const workflowName = ref('')
const backend = ref<{ connected: boolean; url?: string; error?: string; devices?: Array<{name: string; vram_total: number; vram_free: number}> } | null>(null)
const loadingStatus = ref(false)
const generating = ref(false)
const statusText = ref('')
const errorText = ref('')
const promptId = ref('')
const outputs = ref<Array<{media_type: string; url: string}>>([])
let cancelled = false

const dimensions = computed(() => resolution.value.split('x').map(Number))
const canGenerate = computed(() => !!workflow.value && !!prompt.value.trim() && !generating.value && !!backend.value?.connected)

async function refreshBackend() {
  loadingStatus.value = true
  try {
    const response = await fetch('/api/argon/status')
    backend.value = await response.json()
  } catch (error) {
    backend.value = { connected: false, error: error instanceof Error ? error.message : String(error) }
  } finally {
    loadingStatus.value = false
  }
}

async function loadWorkflow(event: Event) {
  const file = (event.target as HTMLInputElement).files?.[0]
  workflow.value = null
  workflowName.value = ''
  errorText.value = ''
  if (!file) return
  if (file.size > 2_000_000) {
    errorText.value = t('argonWorkflowTooLarge')
    return
  }
  try {
    const parsed: unknown = JSON.parse(await file.text())
    if (!parsed || typeof parsed !== 'object' || Array.isArray(parsed)) throw new Error(t('argonWorkflowInvalid'))
    workflow.value = parsed as Record<string, unknown>
    workflowName.value = file.name
  } catch (error) {
    errorText.value = error instanceof Error ? error.message : t('argonWorkflowInvalid')
  }
}

async function generate() {
  if (!canGenerate.value || !workflow.value) return
  generating.value = true
  cancelled = false
  outputs.value = []
  errorText.value = ''
  statusText.value = t('argonSubmitting')
  try {
    const [width, height] = dimensions.value
    const response = await fetch('/api/argon/jobs', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        workflow: workflow.value,
        prompt: prompt.value.trim(),
        negative_prompt: negativePrompt.value.trim(),
        width, height, duration: duration.value, fps: fps.value, seed: seed.value,
      }),
    })
    const submitted = await response.json()
    if (!response.ok) throw new Error(submitted.detail || `Request failed (${response.status})`)
    promptId.value = submitted.prompt_id
    statusText.value = `${t('argonQueued')} · ${submitted.prompt_id}`

    let pollCount = 0
    while (!cancelled && pollCount < MAX_POLLS) {
      pollCount += 1
      await new Promise((resolve) => window.setTimeout(resolve, 3500))
      if (cancelled) break
      const poll = await fetch(`/api/argon/jobs/${encodeURIComponent(promptId.value)}`)
      const state = await poll.json()
      if (!poll.ok) throw new Error(state.detail || 'Could not read generation status.')
      if (state.state === 'failed') throw new Error(state.error || 'ComfyUI generation failed.')
      if (state.state === 'completed') {
        outputs.value = (state.outputs || []).map((item: {media_type: string}, index: number) => ({
          media_type: item.media_type,
          url: `/api/argon/jobs/${encodeURIComponent(promptId.value)}/output/${index}`,
        }))
        statusText.value = outputs.value.length ? t('argonCompleted') : t('argonNoOutput')
        break
      }
      statusText.value = state.state === 'queued' ? t('argonQueued') : t('argonRunning')
    }
    if (!cancelled && pollCount >= MAX_POLLS) throw new Error('Local generation exceeded the 105-minute polling window.')
  } catch (error) {
    errorText.value = error instanceof Error ? error.message : String(error)
    statusText.value = ''
  } finally {
    generating.value = false
  }
}

function stopPolling() {
  cancelled = true
  generating.value = false
  statusText.value = t('argonPollingStopped')
}

onMounted(refreshBackend)
onUnmounted(() => { cancelled = true })
</script>

<template>
  <div class="argon-studio space-y-5">
    <section class="argon-hero panel">
      <div class="argon-hero-copy">
        <p class="eyebrow">ARGON / LOCAL INFERENCE</p>
        <h2>{{ t('argonStudioTitle') }}</h2>
        <p>{{ t('argonDescription') }}</p>
        <div class="argon-status-line">
          <span class="argon-status-dot" :class="backend?.connected ? 'is-online' : 'is-offline'"></span>
          <span>{{ loadingStatus ? t('argonChecking') : backend?.connected ? `${t('argonBackendConnected')} · ${backend.url}` : t('argonBackendOffline') }}</span>
          <button class="btn btn-quiet btn-xs" type="button" @click="refreshBackend">{{ t('argonRefresh') }}</button>
        </div>
      </div>
      <img class="argon-hero-mark" src="@/assets/argon/argon-mark.png" alt="Argon atom play mark" />
    </section>

    <section class="argon-toolchain" aria-hidden="true">
      <div class="argon-tool-tile"><img src="@/assets/argon/video-preview.png" alt="" /></div>
      <div class="argon-tool-tile"><img src="@/assets/argon/storyboard.png" alt="" /></div>
      <div class="argon-tool-tile"><img src="@/assets/argon/media-stack.png" alt="" /></div>
      <div class="argon-tool-tile"><img src="@/assets/argon/timeline.png" alt="" /></div>
      <div class="argon-tool-tile"><img src="@/assets/argon/crop-tool.png" alt="" /></div>
      <div class="argon-tool-tile"><img src="@/assets/argon/cutout-mask.png" alt="" /></div>
      <div class="argon-tool-tile"><img src="@/assets/argon/argon-chip.png" alt="" /></div>
      <div class="argon-tool-tile"><img src="@/assets/argon/export-package.png" alt="" /></div>
    </section>

    <section class="panel">
      <header class="panel-head">
        <h3 class="panel-title">{{ t('argonLocalEngine') }}</h3>
        <span class="chip">OPEN WEIGHTS · COMFYUI</span>
      </header>
      <div class="panel-body space-y-4">
        <div v-if="!backend?.connected" class="argon-notice">
          <strong>{{ t('argonConnectComfy') }}</strong>
          <span>{{ t('argonOfflineHelp') }}</span>
          <span v-if="backend?.error" class="argon-error">{{ backend.error }}</span>
        </div>
        <div class="grid gap-3 sm:grid-cols-2">
          <label class="argon-upload">
            <span class="label">{{ t('argonWorkflowLabel') }}</span>
            <input type="file" accept="application/json,.json" class="field" @change="loadWorkflow" />
            <small>{{ workflowName || t('argonWorkflowHelp') }}</small>
          </label>
          <div class="argon-workflow-help">
            <span class="label">{{ t('argonWorkflowLabel') }}</span>
            <code>{{'{{PROMPT}}'}} · {{'{{NEGATIVE_PROMPT}}'}}</code>
            <code>{{'{{WIDTH}}'}} · {{'{{HEIGHT}}'}} · {{'{{FRAMES}}'}} · {{'{{FPS}}'}}</code>
            <code>{{'{{DURATION}}'}} · {{'{{SEED}}'}}</code>
            <a href="https://github.com/Wan-Video/Wan2.2" target="_blank" rel="noopener noreferrer">Wan 2.2 · official model and workflow reference</a>
          </div>
        </div>
        <div>
          <label class="label">{{ t('simpleIdea') }}</label>
          <textarea v-model="prompt" class="field min-h-28" maxlength="6000" :placeholder="t('argonPromptPlaceholder')"></textarea>
          <div class="mt-1 text-end text-[10px] text-muted">{{ prompt.length }} / 6000</div>
        </div>
        <div>
          <label class="label">{{ t('argonNegativePrompt') }}</label>
          <textarea v-model="negativePrompt" class="field min-h-16" maxlength="2000" :placeholder="t('argonNegativePrompt')"></textarea>
        </div>
        <div class="grid grid-cols-2 gap-3 md:grid-cols-4">
          <label><span class="label">{{ t('argonDuration') }}</span><select v-model.number="duration" class="field"><option :value="5">5s</option><option :value="8">8s</option><option :value="10">10s</option><option :value="15">15s</option><option :value="20">20s</option><option :value="30">30s</option></select></label>
          <label><span class="label">{{ t('resolution') }}</span><select v-model="resolution" class="field"><option value="1280x704">Wan 2.2 · 720p (1280×704)</option><option value="1280x720">720p · 16:9</option><option value="720x1280">720p · 9:16</option><option value="1024x1024">Square</option><option value="1920x1080">1080p · 16:9</option></select></label>
          <label><span class="label">{{ t('argonFps') }}</span><select v-model.number="fps" class="field"><option :value="16">16 fps</option><option :value="24">24 fps</option><option :value="30">30 fps</option><option :value="48">48 fps</option><option :value="60">60 fps</option></select></label>
          <label><span class="label">{{ t('argonSeed') }}</span><input v-model.number="seed" class="field" type="number" min="-1" max="9007199254740991" /></label>
        </div>
        <div class="flex flex-wrap items-center gap-2 border-t border-rule pt-4">
          <button class="btn btn-primary" type="button" :disabled="!canGenerate" @click="generate">{{ generating ? t('argonRendering') : t('argonGenerate') }}</button>
          <button v-if="generating" class="btn btn-secondary" type="button" @click="stopPolling">{{ t('argonStop') }}</button>
          <span v-if="!workflow" class="text-[11px] text-muted">{{ t('argonNoWorkflow') }}</span>
        </div>
        <p v-if="statusText" class="argon-status-text" aria-live="polite">{{ statusText }}</p>
        <p v-if="errorText" class="argon-error" role="alert">{{ errorText }}</p>
      </div>
    </section>

    <section v-if="outputs.length" class="panel">
      <header class="panel-head"><h3 class="panel-title">{{ t('argonOutput') }}</h3><span class="chip chip-success">{{ t('argonCompleted') }}</span></header>
      <div class="panel-body grid gap-4 sm:grid-cols-2">
        <template v-for="(item, index) in outputs" :key="item.url">
          <video v-if="item.media_type === 'video'" :src="item.url" controls playsinline class="w-full rounded border border-rule bg-black"></video>
          <img v-else :src="item.url" :alt="`Argon output ${index + 1}`" class="w-full rounded border border-rule" />
        </template>
      </div>
    </section>
  </div>
</template>
