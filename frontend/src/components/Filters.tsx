import { useEffect, useId, useState } from 'react'
import type { PropertyType } from '../lib/api'
import { parseDecimal, PROPERTY_TYPES, toInput } from '../lib/format'
import { countFilters, withoutFilters, type Search } from '../lib/searchParams'

function AmountField({ label, value, onApply }: { label: string; value: string; onApply: (value: string) => void }) {
  const id = useId()
  const [text, setText] = useState(toInput(value))
  const [invalid, setInvalid] = useState(false)
  // The address can change without this field, for example when the filters are cleared.
  useEffect(() => { setText(toInput(value)); setInvalid(false) }, [value])

  function apply() {
    const typed = parseDecimal(text)
    setInvalid(typed === null)
    if (typed !== null && Number(typed) !== Number(value)) onApply(Number(typed) ? typed : '')
  }
  return (
    <div className="field">
      <label htmlFor={id}>{label}</label>
      <input
        id={id} type="text" inputMode="decimal" value={text} aria-invalid={invalid || undefined}
        aria-describedby={invalid ? `${id}-error` : undefined}
        onChange={event => { setText(event.target.value); setInvalid(false) }}
        onBlur={apply} onKeyDown={event => { if (event.key === 'Enter') apply() }}
      />
      {invalid && <small id={`${id}-error`} className="error" role="alert">Use só números, como 450.000.</small>}
    </div>
  )
}

type Props = { search: Search; onChange: (search: Search) => void }

/** Every change applies at once: choices when picked, amounts when the field is left or Enter is pressed. */
export function Filters({ search, onChange }: Props) {
  const id = useId()
  const update = (changes: Partial<Search>) => onChange({ ...search, ...changes, page: 1 })

  const amount = (field: 'minPrice' | 'maxPrice' | 'minArea' | 'maxArea', label: string) =>
    <AmountField label={label} value={search[field]} onApply={value => update({ [field]: value })} />

  function atLeast(field: 'bedrooms' | 'bathrooms' | 'parking', label: string) {
    return (
      <div className="field">
        <label htmlFor={`${id}-${field}`}>{label}</label>
        <select id={`${id}-${field}`} value={search[field]} onChange={event => update({ [field]: event.target.value })}>
          <option value="">Qualquer</option>
          {['1', '2', '3', '4'].map(value => <option key={value} value={value}>{value} ou mais</option>)}
        </select>
      </div>
    )
  }

  return (
    <div className="filters">
      <div className="field">
        <label htmlFor={`${id}-type`}>Tipo</label>
        <select id={`${id}-type`} value={search.propertyType} onChange={event => update({ propertyType: event.target.value as PropertyType | '' })}>
          <option value="">Todos</option>
          {Object.entries(PROPERTY_TYPES).map(([value, label]) => <option key={value} value={value}>{label}</option>)}
        </select>
      </div>
      <fieldset>
        <legend>Preço (R$)</legend>
        <div className="filter-pair">{amount('minPrice', 'De')}{amount('maxPrice', 'Até')}</div>
      </fieldset>
      {atLeast('bedrooms', 'Quartos')}
      {atLeast('bathrooms', 'Banheiros')}
      {atLeast('parking', 'Vagas')}
      <fieldset>
        <legend>Área (m²)</legend>
        <div className="filter-pair">{amount('minArea', 'De')}{amount('maxArea', 'Até')}</div>
      </fieldset>
      {countFilters(search) > 0 && <button type="button" className="button button-quiet" onClick={() => onChange(withoutFilters(search))}>Limpar filtros</button>}
    </div>
  )
}
