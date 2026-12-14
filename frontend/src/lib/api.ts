export type Property = { id: string; title: string; description: string; listing_type: 'sale' | 'rent'; property_type: string; price_brl: string; state: string; city: string; neighborhood: string; street?: string | null; street_number?: string | null; complement?: string | null; postal_code?: string | null; bedrooms: number; bathrooms: number; parking_spaces: number; area_sqm: string | null; original_listing_url: string; image_url: string | null }
export type SearchFilters = { listingType: 'sale' | 'rent'; city: string; state: string; bedrooms: string }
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
export function formatPrice(value: string, type: 'sale' | 'rent') { const price = Number(value).toLocaleString('pt-BR', { style: 'currency', currency: 'BRL', maximumFractionDigits: 0 }); return type === 'rent' ? `${price}/mês` : price }
