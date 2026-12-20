export type Role = 'planinar' | 'autor' | 'administrator'

export type Gender = 'muski' | 'zenski' | 'drugo'

export interface User {
  id: number
  first_name: string
  last_name: string
  email: string
  birth_date: string
  gender: Gender
  country: string
  street: string
  street_number: string
  role: Role
  created_at: string
}

export interface RegisterData {
  first_name: string
  last_name: string
  email: string
  password: string
  birth_date: string
  gender: Gender | ''
  country: string
  street: string
  street_number: string
}

export type FieldErrors = Partial<Record<string, string>>
