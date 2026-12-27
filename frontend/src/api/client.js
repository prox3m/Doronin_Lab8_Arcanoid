import axios from 'axios'

const baseURL = import.meta.env.VITE_API_URL || 'http://127.0.0.1:8000/api/'

const api = axios.create({
    baseURL: baseURL
})

function isPublicApiRequest(url = '') {
  return url.includes('leaderboard/') || url.includes('accounts/public/')
}

api.interceptors.request.use((config) => {
  const accessToken = localStorage.getItem('arkanoid_access')

  if (accessToken && !isPublicApiRequest(config.url)) {
    config.headers.Authorization = `Bearer ${accessToken}`
  }

  return config
})

let refreshRequest = null

api.interceptors.response.use(
  (response) => response,
  async (error) => {
    const originalRequest = error.config
    const requestUrl = originalRequest?.url || ''
    const isTokenRequest = requestUrl.includes('token/')
    const isPublicRequest = isPublicApiRequest(requestUrl)

    if (
      error.response?.status !== 401 ||
      isPublicRequest ||
      !originalRequest ||
      originalRequest._retry ||
      isTokenRequest
    ) {
      return Promise.reject(error)
    }

    const refreshToken = localStorage.getItem('arkanoid_refresh')

    if (!refreshToken) {
      return Promise.reject(error)
    }

    originalRequest._retry = true

    try {
      if (!refreshRequest) {
        refreshRequest = axios.post(`${baseURL}token/refresh/`, {
          refresh: refreshToken,
        })
      }

      const response = await refreshRequest
      const newAccessToken = response.data.access
      localStorage.setItem('arkanoid_access', newAccessToken)
      refreshRequest = null

      originalRequest.headers.Authorization = `Bearer ${newAccessToken}`
      return api(originalRequest)
    } catch (refreshError) {
      refreshRequest = null
      localStorage.removeItem('arkanoid_access')
      localStorage.removeItem('arkanoid_refresh')
      localStorage.removeItem('arkanoid_username')

      if (window.location.pathname !== '/login') {
        window.location.assign('/login')
      }

      return Promise.reject(refreshError)
    }
  },
)

export function getApiError(error) {
  const data = error.response?.data

  if (!data) {
    return 'Не удалось связаться с сервером. Проверь, запущен ли Django.'
  }

  if (typeof data.detail === 'string') {
    return data.detail
  }

  const messages = []

  for (const [field, value] of Object.entries(data)) {
    const text = Array.isArray(value) ? value.join(' ') : String(value)
    messages.push(field === 'non_field_errors' ? text : `${field}: ${text}`)
  }

  return messages.join(' ') || 'Произошла ошибка при выполнении запроса.'
}

export function getList(data) {
  if (Array.isArray(data)) {
    return data
  }

  if (Array.isArray(data?.results)) {
    return data.results
  }

  return []
}

export default api
