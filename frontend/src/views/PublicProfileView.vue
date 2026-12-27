<script setup>
import { computed, onMounted, ref } from 'vue'
import { useRoute } from 'vue-router'
import api, { getApiError } from '../api/client'

const route = useRoute()
const profile = ref(null)
const isLoading = ref(true)
const errorMessage = ref('')

const avatarUrl = computed(() => {
  const value = profile.value?.avatar
  if (!value) return ''
  if (/^https?:\/\//i.test(value)) return value
  const apiAddress = new URL(import.meta.env.VITE_API_URL || 'http://127.0.0.1:8000/api/')
  return new URL(value.replace(/^\//, ''), `${apiAddress.origin}/`).href
})

async function loadProfile() {
  isLoading.value = true
  errorMessage.value = ''
  profile.value = null
  try {
    const response = await api.get(`accounts/public/${encodeURIComponent(route.params.username)}/`)
    profile.value = response.data
  } catch (error) {
    errorMessage.value = getApiError(error)
  } finally {
    isLoading.value = false
  }
}

onMounted(loadProfile)
</script>

<template>
  <div class="page public-profile-page">
    <div class="page-header">
      <h1>Профиль игрока</h1>
      <p>Публичная информация об игроке и его достижениях.</p>
    </div>
    <p v-if="isLoading" class="loading-state">Загружаем профиль...</p>
    <p v-else-if="errorMessage" class="form-message form-error">{{ errorMessage }}</p>
    <section v-else-if="profile" class="card public-profile-card">
      <div class="avatar">
        <img v-if="avatarUrl" :src="avatarUrl" :alt="`Аватар ${profile.username}`" />
        <span v-else>{{ profile.username.charAt(0).toUpperCase() }}</span>
      </div>
      <h2>{{ profile.username }}</h2>
      <p class="public-bio">{{ profile.bio || 'Игрок пока ничего не рассказал о себе.' }}</p>
      <div class="profile-stats">
        <div><span>Очки профиля</span><strong>{{ profile.total_points }}</strong></div>
        <div><span>В игре с</span><strong>{{ new Date(profile.created_at).toLocaleDateString('ru-RU') }}</strong></div>
      </div>
      <RouterLink class="button button-light" to="/leaderboard">Вернуться к рейтингу</RouterLink>
    </section>
  </div>
</template>

<style scoped>
.public-profile-card { max-width: 620px; padding: 28px; text-align: center; }
.public-profile-card .avatar { margin: 0 auto 14px; }
.public-profile-card h2 { margin: 0; }
.public-bio { color: var(--muted); white-space: pre-wrap; }
.public-profile-card .profile-stats { justify-content: center; margin: 22px 0; }
</style>
