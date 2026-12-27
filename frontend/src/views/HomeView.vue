<script setup>
import { computed, onMounted, ref } from 'vue'
import api, { getApiError } from '../api/client'
import { isAuthenticated, username } from '../stores/auth'

const profile = ref(null)
const errorMessage = ref('')
const totalPoints = computed(() => profile.value?.total_points ?? 0)

onMounted(async () => {
  if (!isAuthenticated.value) return

  try {
    const response = await api.get('accounts/profile/')
    profile.value = response.data
  } catch (error) {
    errorMessage.value = getApiError(error)
  }
})
</script>

<template>
  <div class="page home-page">
    <section class="hero">
      <div class="hero-copy">
        <div class="page-title-row">
          <span class="page-title-icon icon-home" aria-hidden="true">⌂</span>
          <h1 class="hero-title">Арканоид</h1>
        </div>
        <p class="page-description">Управляй платформой, отбивай шар и разбивай блоки. Набирай очки, проходи уровни и улучшай свой рекорд.</p>
        <div v-if="isAuthenticated" class="welcome-line">
          Привет, <strong>{{ username }}</strong>. Твои очки профиля: <strong>{{ totalPoints }}</strong>
        </div>
        <p v-if="errorMessage" class="form-message form-error home-error">{{ errorMessage }}</p>
        <div class="hero-actions">
          <RouterLink class="button button-primary" :to="isAuthenticated ? '/game' : '/login'">Играть</RouterLink>
          <RouterLink v-if="!isAuthenticated" class="button button-light" to="/register">Создать аккаунт</RouterLink>
          <RouterLink v-else class="button button-light" to="/profile">Мой профиль</RouterLink>
        </div>
      </div>

      <div class="arcade-board" aria-label="Игровое поле Арканоид">
        <div class="brick-row"><span v-for="n in 8" :key="n"></span></div>
        <div class="brick-row second-row"><span v-for="n in 8" :key="n"></span></div>
        <div class="brick-row third-row"><span v-for="n in 8" :key="n"></span></div>
        <div class="brick-row fourth-row"><span v-for="n in 8" :key="n"></span></div>
        <div class="ball"></div>
        <div class="paddle"></div>
      </div>
    </section>

    <section class="home-links">
      <RouterLink class="card home-link" to="/daily-quests">
        <span class="home-link-icon icon-quests" aria-hidden="true">✓</span>
        <h2>Ежедневные задания</h2>
        <p>Выполняй задания и получай очки.</p>
      </RouterLink>
      <RouterLink class="card home-link" to="/achievements">
        <span class="home-link-icon icon-achievements" aria-hidden="true">✦</span>
        <h2>Достижения</h2>
        <p>Собирай награды за игровые успехи.</p>
      </RouterLink>
      <RouterLink class="card home-link" to="/leaderboard">
        <span class="home-link-icon icon-leaderboard" aria-hidden="true">♛</span>
        <h2>Таблица лидеров</h2>
        <p>Сравнивай свои рекорды с другими игроками.</p>
      </RouterLink>
    </section>
  </div>
</template>

<style scoped>
.hero { display: grid; grid-template-columns: 1fr 1fr; align-items: center; gap: 36px; padding: 20px 0 30px; }
.hero-copy { max-width: 500px; }
.hero-actions { display: flex; flex-wrap: wrap; gap: 10px; margin-top: 22px; }
.welcome-line { margin-top: 16px; color: var(--muted); font-size: 13px; }
.welcome-line strong { color: var(--text); }
.home-error { margin-top: 12px; }
.arcade-board { position: relative; min-height: 270px; padding: 36px 25px; border: 1px solid var(--border); border-radius: 10px; background: #0b121a; overflow: hidden; }
.brick-row { display: grid; grid-template-columns: repeat(8, 1fr); gap: 7px; margin-bottom: 9px; }
.brick-row span { height: 14px; border-radius: 3px; background: #c9f36a; }
.brick-row.second-row span { background: #a78bfa; }
.brick-row.third-row span { background: #6ed8e8; }
.brick-row.fourth-row span { background: #ffb86b; }
.ball { position: absolute; left: 58%; bottom: 76px; width: 11px; height: 11px; border-radius: 50%; background: #f3f5ef; }
.paddle { position: absolute; bottom: 40px; left: 50%; width: 100px; height: 9px; border-radius: 8px; background: #c9f36a; transform: translateX(-50%); }
.home-links { display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 14px; }
.home-link { display: block; padding: 19px; }
.home-link:hover { border-color: var(--accent); }
.home-link-icon { width: 40px; height: 40px; display: grid; place-items: center; margin-bottom: 13px; border-radius: 9px; font-size: 20px; }
.home-link h2 { margin: 0; font-size: 17px; }
.home-link p { margin: 9px 0 0; color: var(--muted); font-size: 13px; line-height: 1.5; }
@media (max-width: 750px) { .hero { grid-template-columns: 1fr; gap: 22px; } .home-links { grid-template-columns: 1fr; } }
</style>
