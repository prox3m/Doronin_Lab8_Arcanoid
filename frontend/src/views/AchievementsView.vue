<script setup>
import { computed, onMounted, ref } from 'vue'
import api, { getApiError, getList } from '../api/client'

const achievements = ref([])
const unlocked = ref([])
const isLoading = ref(true)
const errorMessage = ref('')

const unlockedIds = computed(() => new Set(unlocked.value.map((item) => item.achievement?.id ?? item.achievement)))
const earnedPoints = computed(() => unlocked.value.reduce((sum, item) => sum + Number(item.achievement?.points || 0), 0))
const nextAchievement = computed(() => achievements.value.find((item) => !unlockedIds.value.has(item.id)))

function typeLabel(type) {
  const labels = {
    score: 'Набрать очки',
    levels: 'Пройти уровни',
    breakables: 'Разбить блоки',
    sessions: 'Завершить игровые сессии',
  }
  return labels[type] || 'Игровое достижение'
}

function iconClass(type) {
  const classes = { score: 'art-green', levels: 'art-purple', breakables: 'art-cyan', sessions: 'art-orange' }
  return classes[type] || 'art-blue'
}

function iconText(type) {
  const icons = { score: '✦', levels: '▦', breakables: '◇', sessions: '↗' }
  return icons[type] || '★'
}

async function loadAchievements() {
  isLoading.value = true
  errorMessage.value = ''

  try {
    const [allResponse, userResponse] = await Promise.all([
      api.get('achievements/'),
      api.get('user-achievements/'),
    ])
    achievements.value = getList(allResponse.data)
    unlocked.value = getList(userResponse.data)
  } catch (error) {
    errorMessage.value = getApiError(error)
  } finally {
    isLoading.value = false
  }
}

onMounted(loadAchievements)
</script>

<template>
  <div class="page achievements-page">
    <div class="page-header">
      <div class="page-title-row">
        <span class="page-title-icon icon-achievements" aria-hidden="true">✦</span>
        <h1>Достижения</h1>
      </div>
      <p>Получай награды за игровые результаты.</p>
    </div>

    <section class="stats-grid">
      <article class="stat-card">
        <span class="stat-label">Открыто достижений</span>
        <strong class="stat-value">{{ unlocked.length }} / {{ achievements.length }}</strong>
      </article>
      <article class="stat-card">
        <span class="stat-label">Очки за награды</span>
        <strong class="stat-value">{{ earnedPoints }}</strong>
      </article>
      <article class="stat-card">
        <span class="stat-label">Следующая цель</span>
        <strong class="stat-value">{{ nextAchievement?.target_value ?? 'Все открыты' }}</strong>
      </article>
    </section>

    <p v-if="isLoading" class="loading-state">Загружаем достижения...</p>
    <p v-else-if="errorMessage" class="form-message form-error">{{ errorMessage }}</p>
    <div v-else-if="achievements.length === 0" class="card empty-state">Активных достижений пока нет.</div>

    <section v-else class="achievement-grid">
      <article v-for="item in achievements" :key="item.id" class="card achievement-card">
        <div class="achievement-icon" :class="iconClass(item.achievement_type)">{{ iconText(item.achievement_type) }}</div>
        <span class="achievement-status" :class="{ unlocked: unlockedIds.has(item.id) }">
          {{ unlockedIds.has(item.id) ? 'ПОЛУЧЕНО' : 'НЕ ПОЛУЧЕНО' }}
        </span>
        <h2>{{ item.title }}</h2>
        <p>{{ item.description || typeLabel(item.achievement_type) }}</p>
        <div class="achievement-footer">
          <span>{{ typeLabel(item.achievement_type) }}: {{ item.target_value }}</span>
          <strong>+{{ item.points }} очков</strong>
        </div>
      </article>
    </section>

    <button v-if="!isLoading" class="button button-light refresh-button" type="button" @click="loadAchievements">Обновить достижения</button>
  </div>
</template>

<style scoped>
.refresh-button { justify-self: start; }
</style>
