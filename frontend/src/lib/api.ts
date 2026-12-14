export type Property = {
  id: string; title: string; description: string; listing_type: 'sale' | 'rent'; property_type: string;
  price_brl: string; state: string; city: string; neighborhood: string; street?: string | null;
  street_number?: string | null; complement?: string | null; postal_code?: string | null;
  bedrooms: number; bathrooms: number; parking_spaces: number; area_sqm: string | null;
  original_listing_url: string; image_url: string | null;
}
export type SearchFilters = { listingType: 'sale' | 'rent'; city: string; state: string; bedrooms: string }
export type AuthUser = { id: string; full_name: string; email: string; account_type: 'individual' | 'company'; company_id: string | null; is_admin: boolean }
export type AuthPayload = { full_name: string; email: string; password: string; account_type: 'individual' | 'company'; company_name?: string }
const API_URL = import.meta.env.VITE_API_URL ?? 'http://localhost:8000/api/v1'

export async function searchProperties(filters: SearchFilters): Promise<Property[]> {
  const params = new URLSearchParams({ listing_type: filters.listingType })
  if (filters.city) params.set('city', filters.city)
  if (filters.state) params.set('state', filters.state)
  if (filters.bedrooms) params.set('bedrooms', filters.bedrooms)
  const response = await fetch(`${API_URL}/properties?${params}`)
  if (!response.ok) throw new Error('Unable to load properties')
  return response.json() as Promise<Property[]>
}

async function authRequest(path: string, payload?: AuthPayload | { email: string; password: string }, method = 'POST') {
  const response = await fetch(`${API_URL}/auth/${path}`, {
    method,
    credentials: 'include',
    headers: payload ? { 'Content-Type': 'application/json' } : undefined,
    body: payload ? JSON.stringify(payload) : undefined,
  })
  if (!response.ok) {
    const body = await response.json().catch(() => null) as { detail?: string } | null
    throw new Error(body?.detail ?? 'Authentication request failed')
  }
  if (response.status === 204) return null
  return response.json()
}

export async function registerAccount(payload: AuthPayload): Promise<AuthUser> {
  return await authRequest('register', payload) as AuthUser
}
export async function loginAccount(payload: { email: string; password: string }): Promise<AuthUser> {
  return await authRequest('login', payload) as AuthUser
}
export async function getCurrentUser(): Promise<AuthUser | null> {
  const response = await fetch(`${API_URL}/auth/me`, { credentials: 'include' })
  if (response.status === 401) return null
  if (!response.ok) throw new Error('Unable to check the current session')
  return response.json() as Promise<AuthUser>
}
function csrfHeader(): Record<string, string> {
  const token = document.cookie.split('; ').find(item => item.startsWith('morada_csrf='))?.split('=').slice(1).join('=')
  return { 'X-CSRF-Token': decodeURIComponent(token ?? '') }
}
export async function getFavorites(): Promise<string[]> {
  const response = await fetch(`${API_URL}/favorites`, { credentials: 'include' })
  if (!response.ok) throw new Error('Unable to load saved properties')
  return response.json() as Promise<string[]>
}
export async function addFavorite(propertyId: string): Promise<void> {
  const response = await fetch(`${API_URL}/favorites/${propertyId}`, { method: 'POST', credentials: 'include', headers: csrfHeader() })
  if (!response.ok) throw new Error('Unable to save this property')
}
export async function removeFavorite(propertyId: string): Promise<void> {
  const response = await fetch(`${API_URL}/favorites/${propertyId}`, { method: 'DELETE', credentials: 'include', headers: csrfHeader() })
  if (!response.ok) throw new Error('Unable to remove this property')
}
export async function logoutAccount(): Promise<void> {
  const response = await fetch(`${API_URL}/auth/logout`, {
    method: 'POST',
    credentials: 'include',
    headers: csrfHeader(),
  })
  if (!response.ok) throw new Error('Unable to sign out')
}
export function formatPrice(value: string, type: 'sale' | 'rent') {
  const price = Number(value).toLocaleString('pt-BR', { style: 'currency', currency: 'BRL', maximumFractionDigits: 0 })
  return type === 'rent' ? `${price}/mês` : price
}
