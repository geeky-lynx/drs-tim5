import { useEffect, useState } from 'react'
import { io } from 'socket.io-client'
import { useAuth } from '../auth/context'

export function RealtimeNotifications() {
  const { token, retry } = useAuth()
  const [messages, setMessages] = useState<string[]>([])

  useEffect(() => {
    if (!token) return

    const socket = io({
      auth: { token },
    })

    socket.on('connect', () => {
      console.log('Socket povezan!')
    })

    socket.on('connect_error', (error) => {
      console.error('Socket greška:', error.message)
    })

    socket.on('notification', (notification: { type: string; message: string }) => {
      setMessages((current) => [notification.message, ...current])

      if (notification.type === 'author_request_reviewed' || notification.type === 'account_deleted') 
    {
        void retry()
    }
    })

    socket.on('admin_event', (event: { type: string }) => {
      if (event.type === 'author_request_created') {
        setMessages((current) => ['Stigao je novi zahtev za autora.', ...current])
      }

      window.dispatchEvent(new Event('admin-data-changed'))
    })

    return () => {
      socket.disconnect()
    }
  }, [token, retry])

  if (messages.length === 0) return null

  return (
    <section className="card">
      <h2>Obaveštenja</h2>

      {messages.map((message, index) => (
        <p key={index} role="status">{message}</p>
      ))}

      <button type="button" onClick={() => setMessages([])}>
        Očisti obaveštenja
      </button>
    </section>
  )
}