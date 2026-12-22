import { apiRequest } from './client'
import type { RegisterData, User } from './types'

export function register(data: RegisterData): Promise<{ user: User }> {
  return apiRequest('/auth/register', { method: 'POST', body: data })
}

export function login(email: string, password: string): Promise<{ token: string; user: User }> {
  return apiRequest('/auth/login', { method: 'POST', body: { email, password } })
}

export function logout(token: string): Promise<void> {
  return apiRequest('/auth/logout', { method: 'POST', token })
}

export function fetchMe(token: string): Promise<{ user: User }> {
  return apiRequest('/auth/me', { token })
}
