<script setup>
import { ref } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { getApiError } from '../api/client'
import { loginUser } from '../stores/auth'

const route = useRoute()
const router = useRouter()
const login = ref('')
const password = ref('')
const errorMessage = ref('')
const isLoading = ref(false)
const registeredMessage = route.query.registered === '1'

async function submitLogin() {
  errorMessage.value = ''
  isLoading.value = true

  try {
    await loginUser(login.value.trim(), password.value)
    const redirect = typeof route.query.redirect === 'string' ? route.query.redirect : '/'
    await router.replace(redirect)
  } catch (error) {
    errorMessage.value = getApiError(error)
  } finally {
    isLoading.value = false
  }
}
</script>

<template>
  <section class="auth-page">
    <div class="card auth-card">
      <h1>Вход</h1>
      <p class="auth-description">Войди в свой аккаунт, чтобы продолжить игру.</p>

      <p v-if="registeredMessage" class="form-message form-success">Аккаунт создан. Теперь можно войти.</p>
      <p v-if="errorMessage" class="form-message form-error">{{ errorMessage }}</p>

      <form class="form-grid" @submit.prevent="submitLogin">
        <label class="field-group">
          <span class="field-label">Имя пользователя</span>
          <input v-model.trim="login" class="field-input" type="text" name="username" placeholder="Имя пользователя" autocomplete="username" required />
        </label>
        <label class="field-group">
          <span class="field-label">Пароль</span>
          <input v-model="password" class="field-input" type="password" name="password" placeholder="Пароль" autocomplete="current-password" required />
        </label>
        <button class="button button-primary submit-button" type="submit" :disabled="isLoading">
          {{ isLoading ? 'Выполняется вход...' : 'Войти' }}
        </button>
      </form>

      <p class="auth-switch">Нет аккаунта? <RouterLink to="/register">Зарегистрироваться</RouterLink></p>
    </div>
  </section>
</template>

<style scoped>
.auth-page { display: flex; justify-content: center; padding: 35px 0; }
.auth-card { width: min(100%, 430px); padding: 28px; display: grid; gap: 14px; }
.auth-card h1 { margin: 0; font-size: 28px; }
.auth-description { margin: -6px 0 7px; color: var(--muted); font-size: 14px; }
.submit-button { width: 100%; margin-top: 4px; }
.auth-switch { margin: 5px 0 0; color: var(--muted); text-align: center; font-size: 13px; }
.auth-switch a { color: var(--accent-dark); font-weight: 700; }
</style>
