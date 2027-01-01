import { apiRequest } from './client'
import type {Gender, Role, User } from './types'

export interface ProfileData{
    first_name?: string
    last_name?: string
    email?: string
    birth_date?: string
    gender?: Gender 
    country?: string 
    street?: string 
    street_number?: string 
}

export interface AdminUser{
    id: number 
    first_name: string 
    last_name: string 
    email: string 
    role: Role
}

export interface AuthorRequest{
    id: number 
    user_id: number 
    first_name: string 
    last_name: string 
    email: string 
    status: 'pending' | 'approved' | 'rejected'
    rejection_reason: string | null 
}

export function updateProfile(data: ProfileData, token: string): Promise<{user: User}> {
    return apiRequest('/users/me', {method: 'PATCH', body: data, token })
}

export function requestAuthorRole(token: string) : Promise<{id: number; status: string}>{
    return apiRequest('/users/me/author-request', {method: 'POST', token })
}

export function fetchUsers(token: string): Promise<{users: AdminUser[]}> {
    return apiRequest('/admin/users', {token })
}

export function deleteUser(id: number, token: string): Promise<void> {
    return apiRequest(`/admin/users/${id}`, {method: 'DELETE', token })
}

export function fetchAuthorRequests(token: string): Promise<{requests: AuthorRequest[]}> {
    return apiRequest('/admin/author-requests', {token })
}

export function reviewAuthorRequest(id: number, decision: 'approve' | 'reject', token: string, reason?: string): Promise<{id: number; status: string; rejection_reason: string | null}> {
    return apiRequest(`/admin/author-requests/${id}`, {method: 'PATCH', body: {decision, reason}, token, })
}

export function uploadAvatar(file: File, token: string): Promise<{message: string}>{
    const formData = new FormData()
    formData.append('avatar', file)
    return apiRequest('/users/me/avatar', {method: 'POST', body: formData, token,})
}

export function fetchAvatar(userId: number, token: string): Promise<Blob>{
    return apiRequest(`/users/${userId}/avatar`, {token, responseType: 'blob'})
}

export interface AuthorProfile {
    id: number
    first_name: string
    last_name: string
    country: string
    created_at: string
    trail_count: number
    average_rating: number | null
    trails: {
        id: number
        name?: string
        mountain?: string
        kind?: string
    }[]
}

export function fetchAuthorProfile(userId: number, token: string): Promise<{author: AuthorProfile}> {
    return apiRequest(`/users/${userId}/author-profile`, {
        token,
    })
}

export interface AdminStats {
    hikers_count: number
    authors_count: number
    total_users: number
    trail_count: number
}

export function fetchAdminStats(token: string): Promise<{stats: AdminStats}> {
    return apiRequest('/admin/stats', { token })
}