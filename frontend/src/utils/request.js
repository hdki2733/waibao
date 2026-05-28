import axios from 'axios'
import { ElMessage } from 'element-plus'

const service = axios.create({
  baseURL: '/api',
  timeout: 5000
})

service.interceptors.request.use(
  config => {
    const token = localStorage.getItem('token')
    if (token) {
      config.headers['Authorization'] = 'Bearer ' + token
    }
    return config
  },
  error => {
    return Promise.reject(error)
  }
)

service.interceptors.response.use(
  response => {
    return response.data
  },
  error => {
    let errorMsg = '网络请求错误'
    if (error.response && error.response.data && error.response.data.detail) {
      const detail = error.response.data.detail
      if (Array.isArray(detail)) {
        errorMsg = detail.map(d => `${d.loc.join('.')}: ${d.msg}`).join(', ')
      } else {
        errorMsg = detail
      }
    }
    ElMessage.error(errorMsg)
    if (error.response && error.response.status === 401) {
      localStorage.removeItem('token')
      window.location.href = '/login'
    }
    return Promise.reject(error)
  }
)

export default service
