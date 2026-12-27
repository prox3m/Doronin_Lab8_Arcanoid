<script setup>
import { onMounted, ref, watch } from 'vue'
import { useRouter } from 'vue-router'
import { isAuthenticated, username, logoutUser } from './stores/auth'

const router = useRouter()
const isLightTheme = ref(localStorage.getItem('arkanoid_theme') === 'light')

function applyTheme() {
  const theme = isLightTheme.value ? 'light' : 'dark'
  document.documentElement.dataset.theme = theme
  localStorage.setItem('arkanoid_theme', theme)
}

function logout() {
  logoutUser()
  router.push({ name: 'home' })
}

onMounted(applyTheme)
watch(isLightTheme, applyTheme)
</script>

<template>
  <div class="app-shell">
    <header class="topbar">
      <nav class="main-nav" aria-label="Основная навигация">
        <RouterLink to="/" class="nav-link"><span aria-hidden="true">⌂</span> Главная</RouterLink>
        <template v-if="isAuthenticated">
          <RouterLink to="/game" class="nav-link"><span aria-hidden="true">▣</span> Игра</RouterLink>
          <RouterLink to="/daily-quests" class="nav-link"><span aria-hidden="true">✓</span> Задания</RouterLink>
          <RouterLink to="/achievements" class="nav-link"><span aria-hidden="true">✦</span> Достижения</RouterLink>
        </template>
        <RouterLink to="/leaderboard" class="nav-link"><span aria-hidden="true">♛</span> Рейтинг</RouterLink>
      </nav>

      <div class="account-nav">
        <label class="theme-switch" for="theme-toggle">
          <input id="theme-toggle" v-model="isLightTheme" class="theme-switch-input" type="checkbox" aria-label="Включить светлую тему" />
          <span class="theme-switch-track" aria-hidden="true"></span>
          <span>Светлая тема</span>
        </label>

        <template v-if="isAuthenticated">
          <span class="user-greeting">{{ username }}</span>
          <RouterLink class="button button-light" to="/profile">Профиль</RouterLink>
          <button class="button button-light" type="button" @click="logout">Выйти</button>
        </template>
        <template v-else>
          <RouterLink class="button button-light" to="/login">Войти</RouterLink>
          <RouterLink class="button button-primary" to="/register">Регистрация</RouterLink>
        </template>
      </div>
    </header>

    <main class="main-content">
      <RouterView />
    </main>

    <footer class="app-footer">
      <span>Арканоид</span>
      <span>Играй, улучшай рекорд, открывай достижения.</span>
    </footer>
  </div>
</template>
