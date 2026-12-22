import { useCallback, useEffect, useMemo, useState, type ReactNode } from 'react'
import * as authApi from '../api/auth'
import { ApiError, onUnauthorized } from '../api/client'
import type { RegisterData, User } from '../api/types'
import { AuthContext, type AuthState } from './context'

import * as usersApi from '../api/users'
import type {ProfileData} from '../api/users'

const TOKEN_KEY = 'token'

export function AuthProvider({ children }: { children: ReactNode }) {
  const [token, setToken] = useState<string | null>(() => localStorage.getItem(TOKEN_KEY))
  const [user, setUser] = useState<User | null>(null)
  const [checking, setChecking] = useState(() => localStorage.getItem(TOKEN_KEY) !== null)
  const [unreachable, setUnreachable] = useState(false)
  const [sessionExpired, setSessionExpired] = useState(false)

  const clearSession = useCallback(() => {
    localStorage.removeItem(TOKEN_KEY)
    setToken(null)
    setUser(null)
    setUnreachable(false)
  }, [])

  useEffect(() => {
    onUnauthorized(() => {
      clearSession()
      setSessionExpired(true)
    })
    return () => onUnauthorized(null)
  }, [clearSession])

  const checkToken = useCallback(
    (saved: string) =>
      authApi
        .fetchMe(saved)
        .then(
          ({ user }) => {
            setUser(user)
            setUnreachable(false)
          },
          (error: unknown) => {
            if (error instanceof ApiError && error.status === 401) clearSession()
            else setUnreachable(true)
          },
        )
        .finally(() => setChecking(false)),
    [clearSession],
  )

  useEffect(() => {
    const saved = localStorage.getItem(TOKEN_KEY)
    if (saved) void checkToken(saved)
  }, [checkToken])

  const retry = useCallback(async () => {
    const saved = localStorage.getItem(TOKEN_KEY)
    if (!saved) return
    setChecking(true)
    await checkToken(saved)
  }, [checkToken])

  const login = useCallback(async (email: string, password: string) => {
    const result = await authApi.login(email, password)
    localStorage.setItem(TOKEN_KEY, result.token)
    setToken(result.token)
    setUser(result.user)
    setUnreachable(false)
    setSessionExpired(false)
    return result.user
  }, [])

  const register = useCallback(
    async (data: RegisterData) => {
      await authApi.register(data)
      return login(data.email, data.password)
    },
    [login],
  )

  const logout = useCallback(async () => {
    if (token) await authApi.logout(token).catch(() => undefined)
    clearSession()
  }, [token, clearSession])

  const saveProfile = useCallback(async (data: ProfileData) => {
    if(!token) throw new Error('Nisi prijavljen/a!')

    const result = await usersApi.updateProfile(data, token)
    setUser(result.user)
    return result.user
  }, [token])

  const value = useMemo<AuthState>(
    () => ({
      user,
      token,
      checking,
      unreachable,
      sessionExpired,
      login,
      register,
      logout,
      retry,
      saveProfile
    }),
    [user, token, checking, unreachable, sessionExpired, login, register, logout, retry, saveProfile],
  )

  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>
}
