<script setup>
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import api, { getApiError } from '../api/client'

const router = useRouter()
const username = ref('')
const email = ref('')
const password = ref('')
const passwordConfirm = ref('')
const errorMessage = ref('')
const isLoading = ref(false)

async function submitRegistration() {
  errorMessage.value = ''

  if (password.value !== passwordConfirm.value) {
    errorMessage.value = 'Пароли не совпадают.'
    return
  }

  if (password.value.length < 6) {
    errorMessage.value = 'Пароль должен состоять минимум из 6 символов.'
    return
  }

  if (password.value.trim() !== password.value) {
    errorMessage.value = 'Пароль не должен начинаться или заканчиваться пробелом.'
    return
  }

  isLoading.value = true

  try {
    await api.post('accounts/register/', {
      username: username.value.trim(),
      email: email.value.trim(),
      password: password.value,
    })

    await router.push({ name: 'login', query: { registered: '1' } })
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
      <h1>Регистрация</h1>
      <p class="auth-description">Создай аккаунт, чтобы сохранять свои результаты.</p>
      <p v-if="errorMessage" class="form-message form-error">{{ errorMessage }}</p>

      <form class="form-grid" @submit.prevent="submitRegistration">
        <label class="field-group">
          <span class="field-label">Имя пользователя</span>
          <input v-model.trim="username" class="field-input" type="text" name="username" placeholder="Имя пользователя" autocomplete="username" required />
        </label>
        <label class="field-group">
          <span class="field-label">Электронная почта</span>
          <input v-model.trim="email" class="field-input" type="email" name="email" placeholder="name@example.com" autocomplete="email" />
        </label>
        <label class="field-group">
          <span class="field-label">Пароль</span>
          <input v-model="password" class="field-input" type="password" name="password" placeholder="Пароль" autocomplete="new-password" required />
        </label>
        <label class="field-group">
          <span class="field-label">Повтори пароль</span>
          <input v-model="passwordConfirm" class="field-input" type="password" name="password-confirm" placeholder="Повтори пароль" autocomplete="new-password" required />
        </label>
        <button class="button button-primary submit-button" type="submit" :disabled="isLoading">
          {{ isLoading ? 'Создаём аккаунт...' : 'Создать аккаунт' }}
        </button>
      </form>

      <p class="auth-switch">Уже есть аккаунт? <RouterLink to="/login">Войти</RouterLink></p>
    </div>
  </section>
</template>

<style scoped>
.auth-page { display: flex; justify-content: center; padding: 25px 0; }
.auth-card { width: min(100%, 460px); padding: 28px; display: grid; gap: 14px; }
.auth-card h1 { margin: 0; font-size: 28px; }
.auth-description { margin: -6px 0 7px; color: var(--muted); font-size: 14px; }
.submit-button { width: 100%; margin-top: 4px; }
.auth-switch { margin: 5px 0 0; color: var(--muted); text-align: center; font-size: 13px; }
.auth-switch a { color: var(--accent-dark); font-weight: 700; }
</style>
