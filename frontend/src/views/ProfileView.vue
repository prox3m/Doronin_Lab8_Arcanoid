<script setup>
import { computed, onMounted, ref } from 'vue'
import api, { getApiError, getList } from '../api/client'
import { username } from '../stores/auth'

const profile = ref(null)
const unlockedCount = ref(0)
const bestScore = ref(0)
const bio = ref('')
const dateOfBirth = ref('')
const selectedAvatar = ref(null)
const avatarInput = ref(null)
const isLoading = ref(true)
const isSaving = ref(false)
const errorMessage = ref('')
const successMessage = ref('')

const displayName = computed(() => profile.value?.username || username.value || 'Игрок')
const totalPoints = computed(() => profile.value?.total_points ?? 0)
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

  try {
    const [profileResponse, achievementsResponse, leaderboardResponse] = await Promise.all([
      api.get('accounts/profile/'),
      api.get('user-achievements/'),
      api.get('leaderboard/'),
    ])

    profile.value = profileResponse.data
    bio.value = profile.value.bio || ''
    dateOfBirth.value = profile.value.date_of_birth || ''
    unlockedCount.value = getList(achievementsResponse.data).length

    const ownRecord = getList(leaderboardResponse.data).find((entry) => entry.username === username.value)
    bestScore.value = ownRecord?.score || 0
  } catch (error) {
    errorMessage.value = getApiError(error)
  } finally {
    isLoading.value = false
  }
}

function chooseAvatar(event) {
  selectedAvatar.value = event.target.files?.[0] || null
}

async function saveProfile() {
  isSaving.value = true
  errorMessage.value = ''
  successMessage.value = ''

  try {
    let payload

    if (selectedAvatar.value) {
      payload = new FormData()
      payload.append('bio', bio.value)
      payload.append('date_of_birth', dateOfBirth.value)
      payload.append('avatar', selectedAvatar.value)
    } else {
      payload = {
        bio: bio.value,
        date_of_birth: dateOfBirth.value || null,
      }
    }

    const response = await api.patch(
      'accounts/profile/',
      payload
    )
    
    profile.value = response.data
    bio.value = profile.value.bio || ''
    dateOfBirth.value = profile.value.date_of_birth || ''
    selectedAvatar.value = null
    if (avatarInput.value) avatarInput.value.value = ''
    successMessage.value = 'Профиль сохранён.'
  } catch (error) {
    errorMessage.value = getApiError(error)
  } finally {
    isSaving.value = false
  }
}

onMounted(loadProfile)
</script>

<template>
  <div class="page profile-page">
    <div class="page-header">
      <h1>Мой профиль</h1>
      <p>Личная информация и игровые результаты.</p>
    </div>

    <p v-if="isLoading" class="loading-state">Загружаем профиль...</p>
    <p v-else-if="errorMessage && !profile" class="form-message form-error">{{ errorMessage }}</p>

    <section v-else class="profile-layout">
      <div class="card profile-summary">
        <div class="avatar">
          <img v-if="avatarUrl" :src="avatarUrl" alt="Аватар пользователя" />
          <span v-else>{{ displayName.charAt(0).toUpperCase() }}</span>
        </div>
        <h2>{{ displayName }}</h2>
        <p>@{{ displayName }}</p>
        <div class="profile-stats">
          <div><span>Всего очков</span><strong>{{ totalPoints }}</strong></div>
          <div><span>Достижения</span><strong>{{ unlockedCount }}</strong></div>
          <div><span>Рекорд</span><strong>{{ bestScore }}</strong></div>
        </div>
      </div>

      <div class="card profile-form card-padding">
        <h2 class="section-title">Информация о профиле</h2>
        <form class="form-grid profile-fields" @submit.prevent="saveProfile">
          <label class="field-group">
            <span class="field-label">Имя пользователя</span>
            <input class="field-input" type="text" :value="displayName" readonly />
          </label>
          <label class="field-group">
            <span class="field-label">Дата рождения</span>
            <input v-model="dateOfBirth" class="field-input" type="date" />
          </label>
          <label class="field-group">
            <span class="field-label">О себе</span>
            <textarea v-model="bio" class="field-textarea" maxlength="500" placeholder="Расскажи немного о себе"></textarea>
          </label>
          <label class="field-group">
            <span class="field-label">Аватар</span>
            <input ref="avatarInput" class="field-input file-input" type="file" accept="image/*" @change="chooseAvatar" />
          </label>
          <p v-if="errorMessage" class="form-message form-error">{{ errorMessage }}</p>
          <p v-if="successMessage" class="form-message form-success">{{ successMessage }}</p>
          <button class="button button-primary" type="submit" :disabled="isSaving">{{ isSaving ? 'Сохраняем...' : 'Сохранить' }}</button>
        </form>
      </div>
    </section>
  </div>
</template>

<style scoped>
.profile-fields { max-width: 600px; }
.file-input { padding: 7px; }
</style>
