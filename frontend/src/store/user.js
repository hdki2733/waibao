import { defineStore } from 'pinia'
import request from '../utils/request'

export const useUserStore = defineStore('user', {
  state: () => ({
    token: localStorage.getItem('token') || '',
    userInfo: null
  }),
  actions: {
    async login(loginForm) {
      const formData = new FormData()
      formData.append('username', loginForm.username)
      formData.append('password', loginForm.password)
      const res = await request.post('/auth/login', formData)
      this.token = res.access_token
      localStorage.setItem('token', res.access_token)
      await this.getUserInfo()
    },
    async getUserInfo() {
      const res = await request.get('/auth/me')
      this.userInfo = res
    },
    logout() {
      this.token = ''
      this.userInfo = null
      localStorage.removeItem('token')
    }
  }
})
