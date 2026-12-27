<script setup>
import { computed, onBeforeUnmount, onMounted, ref } from 'vue'
import { onBeforeRouteLeave } from 'vue-router'
import api, { getApiError } from '../api/client'

const canvas = ref(null)
const score = ref(0)
const level = ref(1)
const lives = ref(3)
const breakables = ref(0)
const levelsCompleted = ref(0)
const elapsedMs = ref(0)
const isRunning = ref(false)
const isPaused = ref(false)
const isSaving = ref(false)
const isCompleted = ref(false)
const sessionId = ref(null)
const statusMessage = ref('Нажми «Начать игру», чтобы создать игровую сессию.')
const errorMessage = ref('')

const elapsedLabel = computed(() => {
  const seconds = Math.floor(elapsedMs.value / 1000)
  const minutes = Math.floor(seconds / 60)
  const hours = Math.floor(minutes / 60)
  return [hours, minutes % 60, seconds % 60]
    .map((value) => String(value).padStart(2, '0'))
    .join(':')
})

const lifeLabel = computed(() => '● '.repeat(lives.value).trim())

const WIDTH = 900
const HEIGHT = 550
const BRICK_ROWS = 5
const BRICK_COLUMNS = 10
const PADDLE_WIDTH = 126
const PADDLE_HEIGHT = 12
const BALL_RADIUS = 8

let context = null
let animationFrame = 0
let lastFrameTime = 0
let lastAutosaveAt = 0
let autosavePromise = null
let startTimestamp = 0
let elapsedBeforeStart = 0
let paddle = { x: WIDTH / 2, y: HEIGHT - 42, width: PADDLE_WIDTH, height: PADDLE_HEIGHT, speed: 8 }
let ball = { x: WIDTH / 2, y: HEIGHT - 64, vx: 3.4, vy: -4.4, radius: BALL_RADIUS }
let bricks = []
const keys = { left: false, right: false }

const brickColors = ['#c9f36a', '#a78bfa', '#6ed8e8', '#ffb86b', '#ff8b9b']

function createBricks() {
  const gap = 9
  const sidePadding = 32
  const brickWidth = (WIDTH - sidePadding * 2 - gap * (BRICK_COLUMNS - 1)) / BRICK_COLUMNS
  const brickHeight = 21
  const top = 65

  bricks = []

  for (let row = 0; row < BRICK_ROWS; row += 1) {
    for (let column = 0; column < BRICK_COLUMNS; column += 1) {
      bricks.push({
        x: sidePadding + column * (brickWidth + gap),
        y: top + row * (brickHeight + gap),
        width: brickWidth,
        height: brickHeight,
        color: brickColors[row],
        visible: true,
      })
    }
  }
}

function resetBall() {
  paddle.x = WIDTH / 2
  ball.x = WIDTH / 2
  ball.y = HEIGHT - 64
  const speed = 4.1 + (level.value - 1) * 0.35
  ball.vx = (Math.random() > 0.5 ? 1 : -1) * speed * 0.72
  ball.vy = -speed
}

function drawScene() {
  if (!context) return

  context.clearRect(0, 0, WIDTH, HEIGHT)
  context.fillStyle = '#0b121a'
  context.fillRect(0, 0, WIDTH, HEIGHT)

  context.strokeStyle = 'rgba(255,255,255,0.035)'
  context.lineWidth = 1
  for (let x = 25; x < WIDTH; x += 25) {
    context.beginPath()
    context.moveTo(x, 0)
    context.lineTo(x, HEIGHT)
    context.stroke()
  }
  for (let y = 25; y < HEIGHT; y += 25) {
    context.beginPath()
    context.moveTo(0, y)
    context.lineTo(WIDTH, y)
    context.stroke()
  }

  bricks.forEach((brick) => {
    if (!brick.visible) return
    context.fillStyle = brick.color
    context.fillRect(brick.x, brick.y, brick.width, brick.height)
    context.fillStyle = 'rgba(0,0,0,0.16)'
    context.fillRect(brick.x, brick.y + brick.height - 4, brick.width, 4)
  })

  context.fillStyle = '#c9f36a'
  context.fillRect(paddle.x - paddle.width / 2, paddle.y, paddle.width, paddle.height)

  context.beginPath()
  context.arc(ball.x, ball.y, ball.radius, 0, Math.PI * 2)
  context.fillStyle = '#ffffff'
  context.shadowColor = '#ffffff'
  context.shadowBlur = 12
  context.fill()
  context.shadowBlur = 0

  if (!isRunning.value) {
    context.fillStyle = 'rgba(4, 9, 15, 0.62)'
    context.fillRect(0, 0, WIDTH, HEIGHT)
    context.textAlign = 'center'
    context.fillStyle = '#f1f5f8'
    context.font = 'bold 25px Arial'
    context.fillText(isPaused.value ? 'ПАУЗА' : isCompleted.value ? 'СЕССИЯ ЗАВЕРШЕНА' : 'АРКАНОИД', WIDTH / 2, HEIGHT / 2 - 7)
    context.fillStyle = '#b5c1ca'
    context.font = '15px Arial'
    context.fillText(isPaused.value ? 'Нажми «Продолжить»' : 'Нажми «Начать игру»', WIDTH / 2, HEIGHT / 2 + 25)
  }
}

function movePaddle(delta) {
  if (keys.left) paddle.x -= paddle.speed * delta / 16.67
  if (keys.right) paddle.x += paddle.speed * delta / 16.67
  paddle.x = Math.max(paddle.width / 2, Math.min(WIDTH - paddle.width / 2, paddle.x))
}

function updateGame(delta) {
  const scale = delta / 16.67
  movePaddle(delta)

  ball.x += ball.vx * scale
  ball.y += ball.vy * scale

  if (ball.x - ball.radius < 0) {
    ball.x = ball.radius
    ball.vx *= -1
  }
  if (ball.x + ball.radius > WIDTH) {
    ball.x = WIDTH - ball.radius
    ball.vx *= -1
  }
  if (ball.y - ball.radius < 0) {
    ball.y = ball.radius
    ball.vy *= -1
  }

  const paddleLeft = paddle.x - paddle.width / 2
  const paddleRight = paddle.x + paddle.width / 2
  if (
    ball.vy > 0 &&
    ball.y + ball.radius >= paddle.y &&
    ball.y - ball.radius <= paddle.y + paddle.height &&
    ball.x >= paddleLeft &&
    ball.x <= paddleRight
  ) {
    const hitPosition = (ball.x - paddle.x) / (paddle.width / 2)
    ball.vx = hitPosition * 5.2
    ball.vy = -Math.max(3.8, Math.abs(ball.vy))
    ball.y = paddle.y - ball.radius
  }

  for (const brick of bricks) {
    if (!brick.visible) continue

    const hit =
      ball.x + ball.radius > brick.x &&
      ball.x - ball.radius < brick.x + brick.width &&
      ball.y + ball.radius > brick.y &&
      ball.y - ball.radius < brick.y + brick.height

    if (hit) {
      brick.visible = false
      ball.vy *= -1
      score.value += 10
      breakables.value += 1
      break
    }
  }

  if (ball.y - ball.radius > HEIGHT) {
    lives.value -= 1
    if (lives.value <= 0) {
      finishGame('no_lives')
      return
    }
    resetBall()
  }

  if (bricks.every((brick) => !brick.visible)) {
    levelsCompleted.value += 1

    if (levelsCompleted.value >= 5) {
      finishGame('all_levels_completed')
      return
    }

    level.value += 1
    createBricks()
    resetBall()
  }
}

function animate(timestamp) {
  if (!isRunning.value) return

  const delta = lastFrameTime ? Math.min(timestamp - lastFrameTime, 34) : 16.67
  lastFrameTime = timestamp
  elapsedMs.value = elapsedBeforeStart + (Date.now() - startTimestamp)

  updateGame(delta)
  drawScene()

  if (isRunning.value && timestamp - lastAutosaveAt >= 5000) {
    lastAutosaveAt = timestamp
    saveProgress()
  }

  if (isRunning.value) {
    animationFrame = requestAnimationFrame(animate)
  }
}

async function startGame() {
  if (isSaving.value || (sessionId.value && !isCompleted.value)) return

  errorMessage.value = ''
  statusMessage.value = 'Создаём игровую сессию...'
  isSaving.value = true

  try {
    const response = await api.post('session/', {
      game_state: { status: 'started' },
      score: 0,
      level: 1,
      levels_completed: 0,
      breakables: 0,
      time_played: '00:00:00',
      is_completed: false,
    })

    sessionId.value = response.data.id
    score.value = 0
    level.value = 1
    lives.value = 3
    breakables.value = 0
    levelsCompleted.value = 0
    elapsedMs.value = 0
    elapsedBeforeStart = 0
    isCompleted.value = false
    isPaused.value = false
    createBricks()
    resetBall()

    startTimestamp = Date.now()
    lastFrameTime = 0
    lastAutosaveAt = 0
    isRunning.value = true
    statusMessage.value = `Игровая сессия №${sessionId.value}`
    drawScene()
    animationFrame = requestAnimationFrame(animate)
  } catch (error) {
    errorMessage.value = getApiError(error)
    statusMessage.value = 'Не удалось начать игру.'
  } finally {
    isSaving.value = false
  }
}

async function pauseGame() {
  if (!isRunning.value) return
  elapsedBeforeStart += Date.now() - startTimestamp
  elapsedMs.value = elapsedBeforeStart
  isRunning.value = false
  isPaused.value = true
  cancelAnimationFrame(animationFrame)
  drawScene()
  await saveProgress()
}

function resumeGame() {
  if (!isPaused.value || isCompleted.value) return
  isPaused.value = false
  startTimestamp = Date.now()
  lastFrameTime = 0
  isRunning.value = true
  drawScene()
  animationFrame = requestAnimationFrame(animate)
}

function formatDuration(milliseconds) {
  const totalSeconds = Math.floor(milliseconds / 1000)
  const hours = Math.floor(totalSeconds / 3600)
  const minutes = Math.floor((totalSeconds % 3600) / 60)
  const seconds = totalSeconds % 60
  return [hours, minutes, seconds].map((value) => String(value).padStart(2, '0')).join(':')
}

function buildSessionPayload(status = 'in_progress') {
  return {
    game_state: {
      status,
      lives: lives.value,
      elapsed_ms: elapsedMs.value,
      paddle_x: paddle.x,
      ball: { x: ball.x, y: ball.y, vx: ball.vx, vy: ball.vy },
      bricks: bricks.map((brick) => brick.visible),
    },
    score: score.value,
    level: level.value,
    levels_completed: levelsCompleted.value,
    breakables: breakables.value,
    time_played: formatDuration(elapsedMs.value),
  }
}

async function saveProgress() {
  if (!sessionId.value || isCompleted.value) return true
  while (autosavePromise) await autosavePromise
  if (!sessionId.value || isCompleted.value) return true

  autosavePromise = api.patch(`session/${sessionId.value}/save/`, buildSessionPayload())
    .then(() => true)
    .catch((error) => {
      errorMessage.value = getApiError(error)
      return false
    })
    .finally(() => { autosavePromise = null })

  return autosavePromise
}

async function loadLatestSave() {
  try {
    const response = await api.get('session/latest/')
    const saved = response.data
    const state = saved.game_state || {}

    sessionId.value = saved.id
    score.value = saved.score || 0
    level.value = saved.level || 1
    levelsCompleted.value = saved.levels_completed || 0
    breakables.value = saved.breakables || 0
    lives.value = Number(state.lives ?? 3)

    const durationParts = String(saved.time_played || '00:00:00').split(':').map(Number)
    const durationMs = ((durationParts[0] || 0) * 3600 + (durationParts[1] || 0) * 60 + (durationParts[2] || 0)) * 1000
    elapsedBeforeStart = Number(state.elapsed_ms ?? durationMs)
    elapsedMs.value = elapsedBeforeStart

    createBricks()
    if (Array.isArray(state.bricks)) {
      bricks.forEach((brick, index) => { brick.visible = state.bricks[index] ?? true })
    }
    if (Number.isFinite(Number(state.paddle_x))) paddle.x = Number(state.paddle_x)
    if (state.ball && typeof state.ball === 'object') {
      ball.x = Number(state.ball.x ?? ball.x)
      ball.y = Number(state.ball.y ?? ball.y)
      ball.vx = Number(state.ball.vx ?? ball.vx)
      ball.vy = Number(state.ball.vy ?? ball.vy)
    }

    isCompleted.value = false
    isRunning.value = false
    isPaused.value = true
    statusMessage.value = `Загружено последнее сохранение (сессия №${sessionId.value}). Нажми «Продолжить».`
    drawScene()
  } catch (error) {
    if (error.response?.status !== 404) errorMessage.value = getApiError(error)
  }
}

async function finishGame(reason = 'player_finished') {
  if (isCompleted.value) return true
  if (!sessionId.value) return true
  if (isSaving.value) return false

  if (isRunning.value) {
    elapsedBeforeStart += Date.now() - startTimestamp
  }

  isRunning.value = false
  isPaused.value = false
  elapsedMs.value = elapsedBeforeStart
  cancelAnimationFrame(animationFrame)
  isSaving.value = true
  await saveProgress()
  errorMessage.value = ''
  drawScene()

  try {
    const payload = buildSessionPayload('completed')
    payload.game_state.finish_reason = reason
    await api.post(`session/${sessionId.value}/complete/`, payload)

    isCompleted.value = true
    statusMessage.value = `Результат сохранён. Набрано ${score.value} очков.`
    drawScene()
    return true
  } catch (error) {
    errorMessage.value = getApiError(error)
    statusMessage.value = 'Не удалось сохранить результат. Повтори отправку.'
    drawScene()
    return false
  } finally {
    isSaving.value = false
  }
}

function onPointerMove(event) {
  if (!isRunning.value || !canvas.value) return
  const rect = canvas.value.getBoundingClientRect()
  const scaleX = WIDTH / rect.width
  paddle.x = (event.clientX - rect.left) * scaleX
  paddle.x = Math.max(paddle.width / 2, Math.min(WIDTH - paddle.width / 2, paddle.x))
}

function onKeyDown(event) {
  if (['ArrowLeft', 'ArrowRight', ' '].includes(event.key)) event.preventDefault()
  if (event.key === 'ArrowLeft' || event.key.toLowerCase() === 'a') keys.left = true
  if (event.key === 'ArrowRight' || event.key.toLowerCase() === 'd') keys.right = true
  if (event.code === 'Space' && isRunning.value) pauseGame()
  else if (event.code === 'Space' && isPaused.value) resumeGame()
}

function onKeyUp(event) {
  if (event.key === 'ArrowLeft' || event.key.toLowerCase() === 'a') keys.left = false
  if (event.key === 'ArrowRight' || event.key.toLowerCase() === 'd') keys.right = false
}

onMounted(async () => {
  context = canvas.value?.getContext('2d') || null
  createBricks()
  resetBall()
  drawScene()
  window.addEventListener('keydown', onKeyDown)
  window.addEventListener('keyup', onKeyUp)
  await loadLatestSave()
})

onBeforeRouteLeave(async () => {
  if (sessionId.value && !isCompleted.value) {
    if (isRunning.value) {
      elapsedBeforeStart += Date.now() - startTimestamp
      elapsedMs.value = elapsedBeforeStart
      isRunning.value = false
      isPaused.value = true
      cancelAnimationFrame(animationFrame)
      drawScene()
    }
    return await saveProgress()
  }
  return true
})

onBeforeUnmount(() => {
  cancelAnimationFrame(animationFrame)
  window.removeEventListener('keydown', onKeyDown)
  window.removeEventListener('keyup', onKeyUp)
})
</script>

<template>
  <div class="page game-page">
    <div class="page-header">
      <h1>Арканоид</h1>
      <p>Управляй платформой и не дай шару упасть.</p>
    </div>

    <section class="stats-grid game-stats">
      <article class="stat-card"><span class="stat-label">Счёт</span><strong class="stat-value">{{ score }}</strong></article>
      <article class="stat-card"><span class="stat-label">Уровень</span><strong class="stat-value">{{ level }}</strong></article>
      <article class="stat-card"><span class="stat-label">Попытки</span><strong class="stat-value lives">{{ lifeLabel || '0' }}</strong></article>
    </section>

    <section class="game-layout">
      <div class="card game-board-wrap">
        <div class="board-topline"><span>ИГРОВАЯ СЕССИЯ</span><span>{{ elapsedLabel }}</span></div>
        <canvas ref="canvas" class="game-canvas" width="900" height="550" aria-label="Игровое поле Арканоид" @pointermove="onPointerMove"></canvas>
        <div class="board-bottomline"><span>← → ИЛИ A / D: ДВИЖЕНИЕ</span><span>ПРОБЕЛ: ПАУЗА</span></div>
        <p class="game-state">{{ statusMessage }}</p>
        <p v-if="errorMessage" class="form-message form-error game-error">{{ errorMessage }}</p>
      </div>

      <aside class="game-sidebar">
        <div class="card card-padding controls-panel">
          <h2 class="section-title">Управление</h2>
          <div class="control-row"><span class="keycap">←</span><span class="keycap">→</span><span>Движение платформы</span></div>
          <div class="control-row"><span class="keycap wide">SPACE</span><span>Пауза или продолжение</span></div>

          <button v-if="!sessionId || isCompleted" class="button button-primary full-button" type="button" :disabled="isSaving" @click="startGame">
            {{ isSaving ? 'Подключение...' : isCompleted ? 'Новая игра' : 'Начать игру' }}
          </button>
          <button v-else-if="isRunning" class="button button-primary full-button" type="button" @click="pauseGame">Пауза</button>
          <button v-else-if="isPaused" class="button button-primary full-button" type="button" @click="resumeGame">Продолжить</button>

          <button v-if="sessionId && !isCompleted && !isSaving" class="button button-light full-button" type="button" @click="finishGame('player_finished')">Завершить игру</button>
          <button v-if="sessionId && !isCompleted && !isRunning && !isPaused && !isSaving" class="button button-light full-button" type="button" @click="finishGame('save_retry')">Сохранить результат</button>
          <p v-if="isSaving" class="game-state">Сохраняем игровую сессию...</p>
        </div>

        <div class="card game-tip">
          <strong class="tip-icon">✦</strong>
          <div>
            <h3>Совет игроку</h3>
            <p>Старайся направлять шар к краям платформы, чтобы менять угол его отскока.</p>
          </div>
        </div>
      </aside>
    </section>
  </div>
</template>

<style scoped>
.game-stats { margin-top: -5px; }
.lives { color: #c1e181; font-size: 20px; letter-spacing: .12em; }
.game-layout { display: grid; grid-template-columns: minmax(0, 1fr) 260px; align-items: start; gap: 16px; }
.game-board-wrap { padding: 20px; }
.board-topline, .board-bottomline { display: flex; justify-content: space-between; gap: 12px; color: var(--muted); font-size: 10px; font-weight: 700; letter-spacing: .08em; }
.game-canvas { display: block; width: 100%; height: auto; margin: 16px 0; border: 1px solid rgba(201, 243, 106, .17); border-radius: 9px; background: #0b121a; touch-action: none; }
.game-sidebar { display: grid; gap: 12px; }
.control-row { display: flex; align-items: center; gap: 8px; margin-top: 15px; color: var(--muted); font-size: 11px; }
.keycap { min-width: 27px; height: 25px; display: grid; place-items: center; border: 1px solid var(--border); border-radius: 5px; background: var(--input-bg); color: var(--text); font-size: 10px; font-weight: 700; }
.keycap.wide { min-width: 54px; padding: 0 6px; font-size: 8px; }
.full-button { width: 100%; margin-top: 16px; }
.full-button + .full-button { margin-top: 8px; }
.game-tip { display: flex; gap: 11px; padding: 17px; }
.tip-icon { color: #c1e181; font-size: 20px; }
.game-tip h3 { margin: 0; font-size: 13px; }
.game-tip p { margin: 7px 0 0; color: var(--muted); font-size: 11px; line-height: 1.6; }
.game-state { margin: 12px 0 0; color: var(--muted); font-size: 12px; }
.game-error { margin-top: 10px; }
@media (max-width: 850px) { .game-layout { grid-template-columns: 1fr; } .game-sidebar { grid-template-columns: 1fr 1fr; } }
@media (max-width: 600px) { .game-sidebar { grid-template-columns: 1fr; } .game-board-wrap { padding: 12px; } .board-topline, .board-bottomline { font-size: 8px; } }
</style>
