import { computed, ref } from 'vue'
import api from '../api/client'

export const accessToken = ref(localStorage.getItem('arkanoid_access') || '')
export const refreshToken = ref(localStorage.getItem('arkanoid_refresh') || '')
export const username = ref(localStorage.getItem('arkanoid_username') || '')
export const isAuthenticated = computed(() => Boolean(accessToken.value))

export async function loginUser(login, password) {
  const response = await api.post('token/', {
    username: login,
    password,
  })

  accessToken.value = response.data.access
  refreshToken.value = response.data.refresh
  username.value = login

  localStorage.setItem('arkanoid_access', response.data.access)
  localStorage.setItem('arkanoid_refresh', response.data.refresh)
  localStorage.setItem('arkanoid_username', login)

  return response.data
}

export function logoutUser() {
  accessToken.value = ''
  refreshToken.value = ''
  username.value = ''

  localStorage.removeItem('arkanoid_access')
  localStorage.removeItem('arkanoid_refresh')
  localStorage.removeItem('arkanoid_username')
}
