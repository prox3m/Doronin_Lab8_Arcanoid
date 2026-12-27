<script setup>
import { onMounted, ref } from 'vue'
import api, { getApiError, getList } from '../api/client'

const entries = ref([])
const isLoading = ref(true)
const errorMessage = ref('')
const dateFrom = ref('')
const dateTo = ref('')

function formatScore(value) {
  return new Intl.NumberFormat('ru-RU').format(value || 0)
}

function formatDate(value) {
  if (!value) return 'Нет данных'
  return new Intl.DateTimeFormat('ru-RU', { dateStyle: 'medium' }).format(new Date(value))
}

async function loadLeaderboard() {
  isLoading.value = true
  errorMessage.value = ''

  try {
    const params = {}
    if (dateFrom.value) params.date_from = dateFrom.value
    if (dateTo.value) params.date_to = dateTo.value
    const response = await api.get('leaderboard/', { params })
    entries.value = getList(response.data)
  } catch (error) {
    errorMessage.value = getApiError(error)
  } finally {
    isLoading.value = false
  }
}

onMounted(loadLeaderboard)
</script>

<template>
  <div class="page leaderboard-page">
    <div class="page-header">
      <div class="page-title-row">
        <span class="page-title-icon icon-leaderboard" aria-hidden="true">♛</span>
        <h1>Таблица лидеров</h1>
      </div>
      <p>Лучшие результаты игроков за одну игровую сессию.</p>
    </div>

    <form class="leaderboard-filters" @submit.prevent="loadLeaderboard">
      <label class="field-group"><span class="field-label">Дата с</span><input v-model="dateFrom" class="field-input" type="date" /></label>
      <label class="field-group"><span class="field-label">Дата по</span><input v-model="dateTo" class="field-input" type="date" /></label>
      <button class="button button-primary" type="submit">Применить</button>
      <button class="button button-light" type="button" @click="dateFrom = ''; dateTo = ''; loadLeaderboard()">Сбросить</button>
    </form>

    <p v-if="isLoading" class="loading-state">Загружаем таблицу лидеров...</p>
    <p v-else-if="errorMessage" class="form-message form-error">{{ errorMessage }}</p>

    <section v-else class="card table-card">
      <div v-if="entries.length === 0" class="empty-state">Пока нет записей в таблице лидеров.</div>
      <div v-else class="table-scroll">
        <table class="leaderboard-table">
          <thead>
            <tr>
              <th>Место</th>
              <th>Игрок</th>
              <th>Рекорд</th>
              <th>Дата</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="entry in entries" :key="entry.id">
              <td :class="{ 'rank-first': entry.rank === 1 }">{{ entry.rank }}</td>
              <td><RouterLink v-if="entry.username" :to="{ name: 'public-profile', params: { username: entry.username } }">{{ entry.username }}</RouterLink><span v-else>Игрок</span></td>
              <td class="score">{{ formatScore(entry.score) }}</td>
              <td>{{ formatDate(entry.date_achieved) }}</td>
            </tr>
          </tbody>
        </table>
      </div>
    </section>

    <button v-if="!isLoading" class="button button-light refresh-button" type="button" @click="loadLeaderboard">Обновить рейтинг</button>
  </div>
</template>

<style scoped>
.refresh-button { justify-self: start; }
.leaderboard-filters { display: flex; flex-wrap: wrap; align-items: end; gap: 12px; padding: 16px; border-bottom: 1px solid var(--border); }
.leaderboard-filters .field-group { min-width: 150px; }
</style>
