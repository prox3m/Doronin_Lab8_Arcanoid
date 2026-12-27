import { createRouter, createWebHistory } from 'vue-router'
import { isAuthenticated } from '../stores/auth'

import HomeView from '../views/HomeView.vue'
import LoginView from '../views/LoginView.vue'
import RegisterView from '../views/RegisterView.vue'
import GameView from '../views/GameView.vue'
import ProfileView from '../views/ProfileView.vue'
import DailyQuestsView from '../views/DailyQuestsView.vue'
import AchievementsView from '../views/AchievementsView.vue'
import LeaderboardView from '../views/LeaderboardView.vue'
import PublicProfileView from '../views/PublicProfileView.vue'

const routes = [
  { path: '/', name: 'home', component: HomeView },
  { path: '/login', name: 'login', component: LoginView, meta: { guestOnly: true } },
  { path: '/register', name: 'register', component: RegisterView, meta: { guestOnly: true } },
  { path: '/game', name: 'game', component: GameView, meta: { requiresAuth: true } },
  { path: '/profile', name: 'profile', component: ProfileView, meta: { requiresAuth: true } },
  { path: '/daily-quests', name: 'daily-quests', component: DailyQuestsView, meta: { requiresAuth: true } },
  { path: '/achievements', name: 'achievements', component: AchievementsView, meta: { requiresAuth: true } },
  { path: '/leaderboard', name: 'leaderboard', component: LeaderboardView },
  { path: '/players/:username', name: 'public-profile', component: PublicProfileView },
  { path: '/:pathMatch(.*)*', redirect: '/' },
]

const router = createRouter({
  history: createWebHistory(),
  routes,
  scrollBehavior() {
    return { top: 0 }
  },
})

router.beforeEach((to) => {
  if (to.meta.requiresAuth && !isAuthenticated.value) {
    return { name: 'login', query: { redirect: to.fullPath } }
  }

  if (to.meta.guestOnly && isAuthenticated.value) {
    return { name: 'home' }
  }

  return true
})

export default router
