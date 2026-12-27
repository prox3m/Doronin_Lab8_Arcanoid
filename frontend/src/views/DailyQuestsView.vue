<script setup>
import { computed, onMounted, ref } from 'vue'
import api, { getApiError, getList } from '../api/client'

const quests = ref([])
const catalogue = ref([])
const isLoading = ref(true)
const errorMessage = ref('')

const completedCount = computed(() => quests.value.filter((item) => item.is_completed).length)
const totalPoints = computed(() => quests.value.reduce((sum, item) => sum + Number(item.questData?.points || 0), 0))
const earnedPoints = computed(() => quests.value.filter((item) => item.is_completed).reduce((sum, item) => sum + Number(item.questData?.points || 0), 0))

function questData(item) {
  if (item.quest && typeof item.quest === 'object') return item.quest
  return catalogue.value.find((quest) => String(quest.id) === String(item.quest)) || {}
}

function questTypeLabel(type) {
  const labels = { score: 'ОЧКИ', levels: 'УРОВНИ', breakables: 'БЛОКИ' }
  return labels[type] || 'ЗАДАНИЕ'
}

function questIcon(type) {
  const icons = { score: '★', levels: '▦', breakables: '✧' }
  return icons[type] || '✓'
}

function questClass(type) {
  const classes = { score: 'score', levels: 'levels', breakables: 'blocks' }
  return classes[type] || 'score'
}

function progressPercent(item) {
  const target = Number(item.questData?.target_value || 0)
  if (!target) return 0
  return Math.min(100, (Number(item.progress || 0) / target) * 100)
}

function formatProgress(item) {
  return `${item.progress || 0} / ${item.questData?.target_value || 0}`
}

async function loadQuests() {
  isLoading.value = true
  errorMessage.value = ''

  try {
    const [catalogueResponse, assignedResponse] = await Promise.all([
      api.get('daily-quest/'),
      api.post('daily-quest/assign/'),
    ])

    catalogue.value = getList(catalogueResponse.data)
    quests.value = getList(assignedResponse.data).map((item) => ({
      ...item,
      questData: item.quest && typeof item.quest === 'object'
        ? item.quest
        : catalogue.value.find((quest) => String(quest.id) === String(item.quest)) || {},
    }))
  } catch (error) {
    errorMessage.value = getApiError(error)
  } finally {
    isLoading.value = false
  }
}

onMounted(loadQuests)
</script>

<template>
  <div class="page quests-page">
    <div class="page-header">
      <div class="page-title-row">
        <span class="page-title-icon icon-quests" aria-hidden="true">✓</span>
        <h1>Ежедневные задания</h1>
      </div>
      <p>Выполняй задания и получай дополнительные очки.</p>
    </div>

    <section class="stats-grid">
      <article class="stat-card">
        <span class="stat-label">Заданий на сегодня</span>
        <strong class="stat-value">{{ quests.length }}</strong>
      </article>
      <article class="stat-card">
        <span class="stat-label">Выполнено</span>
        <strong class="stat-value">{{ completedCount }} / {{ quests.length }}</strong>
      </article>
      <article class="stat-card">
        <span class="stat-label">Получено очков</span>
        <strong class="stat-value">{{ earnedPoints }} / {{ totalPoints }}</strong>
      </article>
    </section>

    <p v-if="isLoading" class="loading-state">Загружаем задания...</p>
    <p v-else-if="errorMessage" class="form-message form-error">{{ errorMessage }}</p>
    <div v-else-if="quests.length === 0" class="card empty-state">На сегодня заданий пока нет.</div>

    <section v-else class="quest-list">
      <article v-for="item in quests" :key="item.id" class="card quest-card" :class="`quest-${questClass(item.questData.quest_type)}`">
        <div class="quest-icon" :class="`quest-${questClass(item.questData.quest_type) === 'score' ? 'green' : questClass(item.questData.quest_type) === 'levels' ? 'purple' : 'cyan'}`">
          {{ questIcon(item.questData.quest_type) }}
        </div>
        <div class="quest-main">
          <div class="quest-heading">
            <div>
              <span class="quest-type">{{ questTypeLabel(item.questData.quest_type) }}</span>
              <h2>{{ item.questData.title || 'Ежедневное задание' }}</h2>
            </div>
            <span class="reward" :class="`reward-${questClass(item.questData.quest_type) === 'score' ? 'green' : questClass(item.questData.quest_type) === 'levels' ? 'purple' : 'cyan'}`">
              +{{ item.questData.points || 0 }} очков
            </span>
          </div>
          <p>{{ item.questData.description || 'Выполни цель задания во время игры.' }}</p>
          <div class="progress-info">
            <span>{{ item.is_completed ? 'Выполнено' : 'Прогресс' }}</span>
            <strong>{{ formatProgress(item) }}</strong>
          </div>
          <div class="progress-track">
            <div class="progress-fill" :class="`progress-${questClass(item.questData.quest_type) === 'score' ? 'green' : questClass(item.questData.quest_type) === 'levels' ? 'purple' : 'cyan'}`" :style="{ width: `${progressPercent(item)}%` }"></div>
          </div>
        </div>
      </article>
    </section>

    <button v-if="!isLoading" class="button button-light refresh-button" type="button" @click="loadQuests">Обновить задания</button>
  </div>
</template>

<style scoped>
.refresh-button { justify-self: start; }
.progress-green { background: #9dc85e; }
:root[data-theme='light'] .progress-green { background: #527d24; }
</style>
