export type ListingType = 'sale' | 'rent'
export type PropertyType = 'apartment' | 'house' | 'studio' | 'land' | 'commercial'

type HomeBase = {
  id: string; title: string; listing_type: ListingType; property_type: PropertyType
  state: string; city: string; neighborhood: string
  street: string | null; street_number: string | null; complement: string | null; postal_code: string | null
  bedrooms: number; bathrooms: number; parking_spaces: number; area_sqm: string | null
  image_url: string | null; image_urls: string[]
}
export type HomeSummary = HomeBase & {
  /** Equal for every offer of the same home. */
  home_key: string
  min_price_brl: string; max_price_brl: string
  offer_count: number; company_count: number; company_name: string | null
}
export type Offer = {
  id: string; company_name: string | null; price_brl: string
  condo_fee_brl: string | null; iptu_yearly_brl: string | null
}
export type HomeDetail = HomeBase & { home_key: string; description: string; offers: Offer[] }
export type HomePage = { items: HomeSummary[]; total: number; page: number; page_size: number }
export type Place = { city: string; state: string; neighborhood: string | null; homes: number }

export type Favorite = { id: string; title: string; home: HomeSummary | null }

export type ListingPayload = Omit<HomeBase, 'id' | 'street' | 'street_number' | 'postal_code'> & {
  street: string; street_number: string; postal_code: string
  description: string; price_brl: string; condo_fee_brl: string | null; iptu_yearly_brl: string | null
  original_listing_url: string
}
export type ModerationStatus = 'pending' | 'approved' | 'rejected'
export type Listing = ListingPayload & {
  id: string; moderation_status: ModerationStatus; rejection_reason: string | null; updated_at: string
}
export type OwnListing = Listing & { clicks_30d: number }
export type OwnListingPage = { items: OwnListing[]; total: number; page: number; page_size: number }
export type PendingListing = Listing & {
  company_name: string | null; keep_separate: boolean
  matches: { id: string; title: string; company_name: string | null; price_brl: string }[]
}
export type ModerationPayload = {
  status: 'approved' | 'rejected'; reviewed_version: string; rejection_reason?: string; keep_separate: boolean
}

export type AuthUser = {
  id: string; full_name: string; email: string
  account_type: 'individual' | 'company'; company_id: string | null; is_admin: boolean
}
export type LoginPayload = { email: string; password: string }
export type RegisterPayload = LoginPayload & {
  full_name: string; account_type: 'individual' | 'company'; company_name?: string
}

const API_URL = import.meta.env.VITE_API_URL ?? 'http://localhost:8000/api/v1'

export class ApiError extends Error {
  constructor(readonly status: number, message: string) { super(message) }
}

const MESSAGES: Record<number, string> = {
  401: 'Sua sessão terminou. Entre de novo para continuar.',
  403: 'Sua conta não tem acesso a esta ação.',
  404: 'Este imóvel não está mais disponível.',
  422: 'Algum dado não foi aceito. Confira os campos e tente de novo.',
}

function csrfHeader(): Record<string, string> {
  const token = document.cookie.split('; ').find(item => item.startsWith('morada_csrf='))?.split('=').slice(1).join('=')
  return token ? { 'X-CSRF-Token': decodeURIComponent(token) } : {}
}

async function request<T>(path: string, method = 'GET', body?: unknown, messages: Record<number, string> = {}): Promise<T> {
  let response: Response
  try {
    response = await fetch(`${API_URL}${path}`, {
      method,
      credentials: 'include',
      headers: {
        ...(method === 'GET' ? {} : csrfHeader()),
        ...(body ? { 'Content-Type': 'application/json' } : {}),
      },
      body: body ? JSON.stringify(body) : undefined,
    })
  } catch {
    throw new ApiError(0, 'Não conseguimos falar com o Morada. Verifique sua conexão e tente de novo.')
  }
  if (!response.ok) {
    throw new ApiError(response.status, messages[response.status] ?? MESSAGES[response.status] ?? 'Algo falhou do nosso lado. Tente de novo em instantes.')
  }
  return (response.status === 204 ? undefined : await response.json()) as T
}

export const searchHomes = (params: URLSearchParams) => request<HomePage>(`/homes?${params}`)
export const getHome = (id: string) => request<HomeDetail>(`/homes/${encodeURIComponent(id)}`)
export const suggestPlaces = (q: string, listingType: ListingType) =>
  request<Place[]>(`/places?${new URLSearchParams({ q, listing_type: listingType })}`)
export const visitUrl = (offerId: string) => `${API_URL}/properties/${encodeURIComponent(offerId)}/visit`

export const register = (payload: RegisterPayload) => request<AuthUser>('/auth/register', 'POST', payload, {
  409: 'Já existe uma conta com este e-mail. Entre com ela ou use outro e-mail.',
})
export const login = (payload: LoginPayload) => request<AuthUser>('/auth/login', 'POST', payload, {
  401: 'E-mail ou senha não conferem. Confira os dados e tente de novo.',
})
export const logout = () => request<void>('/auth/logout', 'POST')
export async function getCurrentUser(): Promise<AuthUser | null> {
  try {
    return await request<AuthUser>('/auth/me')
  } catch (error) {
    if (error instanceof ApiError && error.status === 401) return null
    throw error
  }
}

export const getFavorites = () => request<Favorite[]>('/favorites')
export const addFavorite = (id: string) => request<void>(`/favorites/${id}`, 'POST')
export const removeFavorite = (id: string) => request<void>(`/favorites/${id}`, 'DELETE')
export const removeFavoriteEntry = (id: string) => request<void>(`/favorites/entries/${id}`, 'DELETE')

export const getOwnListings = (page: number) => request<OwnListingPage>(`/properties/mine?page=${page}`)
export const getOwnListing = (id: string) => request<Listing>(`/properties/mine/${encodeURIComponent(id)}`)
export const createListing = (payload: ListingPayload) => request<Listing>('/properties', 'POST', payload)
export const updateListing = (id: string, payload: ListingPayload) => request<Listing>(`/properties/${id}`, 'PUT', payload)
export const deleteListing = (id: string) => request<void>(`/properties/${id}`, 'DELETE')

export const getPendingListings = () => request<{ items: PendingListing[]; total: number }>('/properties/moderation/pending')
export const moderateListing = (id: string, payload: ModerationPayload) =>
  request<Listing>(`/properties/${id}/moderation`, 'PATCH', payload, {
    404: 'A imobiliária excluiu este anúncio.',
    409: 'O anúncio mudou enquanto você analisava. Confira a versão atual antes de decidir.',
  })
