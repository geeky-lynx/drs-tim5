import { Route, Routes } from 'react-router'
import { GuestOnly, RequireAuth } from './auth/RequireAuth'
import { Layout } from './components/Layout'
import { HomePage } from './pages/HomePage'
import { LoginPage } from './pages/LoginPage'
import { NotFoundPage } from './pages/NotFoundPage'
import { RegisterPage } from './pages/RegisterPage'

import {ProfilePage} from './pages/ProfilePage'
import {AdminPage} from './pages/AdminPage'

import{ AuthorProfilePage } from './pages/AuthorProfilePage'

export function App() {
  return (
    <Routes>
      <Route element={<Layout />}>
        <Route element={<GuestOnly />}>
          <Route path="/prijava" element={<LoginPage />} />
          <Route path="/registracija" element={<RegisterPage />} />
        </Route>
        <Route element={<RequireAuth />}>
          <Route path="/" element={<HomePage />} />
          <Route path="/profil" element={<ProfilePage/>} />
          <Route path="/autori/:id" element={<AuthorProfilePage></AuthorProfilePage>}></Route>
        </Route>
        <Route element={<RequireAuth roles={['administrator']} />} >
          <Route path="/admin" element={<AdminPage/>}/>
        </Route>
        <Route path="*" element={<NotFoundPage />} />
      </Route>
    </Routes>
  )
}
