import { createContext, useContext } from 'react'
import type { RegisterData, User } from '../api/types'

import type{ProfileData} from '../api/users'

export interface AuthState {
  user: User | null
  token: string | null
  checking: boolean
  unreachable: boolean
  sessionExpired: boolean
  login: (email: string, password: string) => Promise<User>
  register: (data: RegisterData) => Promise<User>
  logout: () => Promise<void>
  retry: () => Promise<void>
  saveProfile: (data: ProfileData) => Promise<User>
}

export const AuthContext = createContext<AuthState | null>(null)

export function useAuth(): AuthState {
  const value = useContext(AuthContext)
  if (!value) throw new Error('useAuth mora biti unutar AuthProvider')
  return value
}
