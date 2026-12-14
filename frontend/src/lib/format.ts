import type { HomeSummary, ListingType, PropertyType } from './api'

const currency = new Intl.NumberFormat('pt-BR', { style: 'currency', currency: 'BRL', maximumFractionDigits: 0 })
const decimal = new Intl.NumberFormat('pt-BR', { maximumFractionDigits: 0 })

export const formatMoney = (value: string | number) => currency.format(Number(value))
export const formatPrice = (value: string | number, type: ListingType) =>
  type === 'rent' ? `${formatMoney(value)}/mês` : formatMoney(value)
export const plural = (count: number, one: string, many: string) => `${decimal.format(count)} ${count === 1 ? one : many}`

/** Reads a number typed the Brazilian way. Returns '' when empty and null when it is not a number. */
export function parseDecimal(text: string): string | null {
  const typed = text.replace(/R\$|\s/g, '')
  if (!typed) return ''
  const thousands = /^\d{1,3}(\.\d{3})+$/
  const value = typed.includes(',') ? typed.replaceAll('.', '').replace(',', '.')
    : thousands.test(typed) ? typed.replaceAll('.', '') : typed
  return /^\d{1,10}(\.\d{1,2})?$/.test(value) ? value : null
}
/** The reverse of parseDecimal, to fill a field. */
export const toInput = (value: string | null | undefined) =>
  value ? Number(value).toLocaleString('pt-BR', { maximumFractionDigits: 2 }) : value === '0' ? '0' : ''

export const PROPERTY_TYPES: Record<PropertyType, string> = {
  apartment: 'Apartamento', house: 'Casa', studio: 'Estúdio', land: 'Terreno', commercial: 'Comercial',
}

type Address = Pick<HomeSummary, 'street' | 'street_number' | 'complement' | 'neighborhood' | 'city' | 'state' | 'postal_code'>
export function formatAddress(home: Address): string {
  const street = [home.street, home.street_number, home.complement].filter(Boolean).join(', ')
  const place = `${home.neighborhood}, ${home.city}\u00a0-\u00a0${home.state}`
  return [street, place, home.postal_code && `CEP ${home.postal_code}`].filter(Boolean).join(' · ')
}

type Features = Pick<HomeSummary, 'area_sqm' | 'bedrooms' | 'bathrooms' | 'parking_spaces'>
export function formatFeatures(home: Features): string[] {
  return [
    home.area_sqm && `${decimal.format(Number(home.area_sqm))} m²`,
    home.bedrooms > 0 && plural(home.bedrooms, 'quarto', 'quartos'),
    home.bathrooms > 0 && plural(home.bathrooms, 'banheiro', 'banheiros'),
    home.parking_spaces > 0 && plural(home.parking_spaces, 'vaga', 'vagas'),
  ].filter((item): item is string => Boolean(item))
}
