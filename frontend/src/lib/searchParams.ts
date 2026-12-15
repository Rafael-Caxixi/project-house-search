import type { ListingType, Place, PropertyType } from './api'
import { PROPERTY_TYPES } from './format'

export const SORTS = {
  recent: 'Mais recentes', price_asc: 'Menor preço', price_desc: 'Maior preço', area_desc: 'Maior área',
}
export type Sort = keyof typeof SORTS

/** The search as the visitor sees it. It lives in the page address, so it can be shared. */
export type Search = {
  listingType: ListingType
  /** Free text, used when no suggestion was chosen. */
  text: string
  place: Pick<Place, 'city' | 'state' | 'neighborhood'> | null
  propertyType: PropertyType | ''
  minPrice: string; maxPrice: string
  bedrooms: string; bathrooms: string; parking: string
  minArea: string; maxArea: string
  sort: Sort
  page: number
}

export const emptySearch: Search = {
  listingType: 'sale', text: '', place: null, propertyType: '', minPrice: '', maxPrice: '',
  bedrooms: '', bathrooms: '', parking: '', minArea: '', maxArea: '', sort: 'recent', page: 1,
}

/** Simple filters: name in the search, in the page address and in the API. */
const FILTERS = [
  ['propertyType', 'tipo', 'property_type'],
  ['minPrice', 'preco_min', 'min_price'], ['maxPrice', 'preco_max', 'max_price'],
  ['bedrooms', 'quartos', 'bedrooms'], ['bathrooms', 'banheiros', 'bathrooms'], ['parking', 'vagas', 'parking_spaces'],
  ['minArea', 'area_min', 'min_area'], ['maxArea', 'area_max', 'max_area'],
] as const

export const countFilters = (search: Search) => FILTERS.filter(([field]) => search[field]).length

/** Keeps purpose, place and order; removes everything else. */
export const withoutFilters = (search: Search): Search =>
  ({ ...emptySearch, listingType: search.listingType, text: search.text, place: search.place, sort: search.sort })

export const placeLabel = (place: NonNullable<Search['place']>) =>
  place.neighborhood ? `${place.neighborhood}, ${place.city}` : `${place.city} - ${place.state}`

export function toPageUrl(search: Search): string {
  const params = new URLSearchParams({ finalidade: search.listingType === 'rent' ? 'alugar' : 'comprar' })
  if (search.place) {
    params.set('cidade', search.place.city)
    params.set('uf', search.place.state)
    if (search.place.neighborhood) params.set('bairro', search.place.neighborhood)
  } else if (search.text.trim()) params.set('onde', search.text.trim())
  for (const [field, name] of FILTERS) if (search[field]) params.set(name, search[field])
  if (search.sort !== 'recent') params.set('ordem', search.sort)
  if (search.page > 1) params.set('pagina', String(search.page))
  return `/buscar?${params}`
}

export function fromPageParams(params: URLSearchParams): Search {
  const read = (name: string, valid: RegExp) => {
    const value = params.get(name) ?? ''
    return valid.test(value) ? value : ''
  }
  const range = (from: string, to: string) => {
    const amount = /^\d{1,10}(\.\d{1,2})?$/
    const limits = [read(from, amount), read(to, amount)]
    return limits[0] && limits[1] && Number(limits[0]) > Number(limits[1]) ? limits.reverse() : limits
  }
  const city = params.get('cidade')
  const state = params.get('uf')
  const type = params.get('tipo') ?? ''
  const sort = params.get('ordem') ?? ''
  const page = Number(params.get('pagina'))
  const [minPrice, maxPrice] = range('preco_min', 'preco_max')
  const [minArea, maxArea] = range('area_min', 'area_max')
  return {
    listingType: params.get('finalidade') === 'alugar' ? 'rent' : 'sale',
    text: params.get('onde') ?? '',
    place: city && state ? { city, state, neighborhood: params.get('bairro') } : null,
    propertyType: Object.hasOwn(PROPERTY_TYPES, type) ? type as PropertyType : '',
    minPrice, maxPrice, minArea, maxArea,
    bedrooms: read('quartos', /^[1-9]$/), bathrooms: read('banheiros', /^[1-9]$/), parking: read('vagas', /^[1-9]$/),
    sort: Object.hasOwn(SORTS, sort) ? sort as Sort : 'recent',
    page: Number.isInteger(page) && page >= 1 && page <= 10000 ? page : 1,
  }
}

export function toApiParams(search: Search): URLSearchParams {
  const params = new URLSearchParams({ listing_type: search.listingType, page: String(search.page) })
  if (search.place) {
    params.set('city', search.place.city)
    params.set('state', search.place.state)
    if (search.place.neighborhood) params.set('neighborhood', search.place.neighborhood)
  } else if (search.text.trim()) params.set('q', search.text.trim())
  for (const [field, , name] of FILTERS) if (search[field]) params.set(name, search[field])
  if (search.sort !== 'recent') params.set('sort', search.sort)
  return params
}
