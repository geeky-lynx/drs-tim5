import '@testing-library/jest-dom/vitest'
import { cleanup } from '@testing-library/react'
import { afterEach, vi } from 'vitest'

afterEach(() => {
  cleanup()
  localStorage.clear()
  vi.unstubAllGlobals()
  vi.restoreAllMocks()
})

vi.mock('socket.io-client', () => ({
  io: () => ({
    on: vi.fn().mockReturnThis(),
    disconnect: vi.fn(),
  }),
}))