import { useEffect, useId, useState, type FormEvent, type KeyboardEvent } from 'react'
import { useQuery } from '@tanstack/react-query'
import { Search as SearchIcon } from 'lucide-react'
import { useNavigate } from 'react-router-dom'
import { suggestPlaces, type ListingType, type Place, type PropertyType } from '../lib/api'
import { PROPERTY_TYPES, plural } from '../lib/format'
import { placeLabel, toPageUrl, type Search } from '../lib/searchParams'

function useDebounced(value: string, delay = 200) {
  const [settled, setSettled] = useState(value)
  useEffect(() => {
    const timer = setTimeout(() => setSettled(value), delay)
    return () => clearTimeout(timer)
  }, [value, delay])
  return settled
}

/** Compact: only purpose and place, for pages that show the other filters beside the results. */
export function SearchBar({ initial, compact = false }: { initial: Search; compact?: boolean }) {
  const navigate = useNavigate()
  const listId = useId()
  const [search, setSearch] = useState<Search>({ ...initial, text: initial.place ? placeLabel(initial.place) : initial.text })
  const [open, setOpen] = useState(false)
  const [active, setActive] = useState(-1)
  const term = useDebounced(search.text.trim())
  const { data: places = [] } = useQuery({
    queryKey: ['places', search.listingType, term],
    queryFn: () => suggestPlaces(term, search.listingType),
    enabled: open && !search.place && term.length >= 2,
  })
  const showList = open && !search.place && term.length >= 2 && places.length > 0
  const update = (changes: Partial<Search>) => setSearch(current => ({ ...current, ...changes, page: 1 }))

  function choose(place: Place) {
    update({ place, text: placeLabel(place) })
    setOpen(false)
    setActive(-1)
  }

  function onKeyDown(event: KeyboardEvent) {
    if (!showList) return
    if (event.key === 'ArrowDown' || event.key === 'ArrowUp') {
      event.preventDefault()
      const step = event.key === 'ArrowDown' ? 1 : -1
      setActive(current => (current + step + places.length + (current < 0 && step < 0 ? 1 : 0)) % places.length)
    } else if (event.key === 'Enter' && places[active]) {
      event.preventDefault()
      choose(places[active])
    } else if (event.key === 'Escape') setOpen(false)
  }

  function submit(event: FormEvent) {
    event.preventDefault()
    setOpen(false)
    navigate(toPageUrl(search))
  }

  return (
    <form className={compact ? 'search search-compact' : 'search'} role="search" onSubmit={submit}>
      <div className="search-top">
        <fieldset className="segmented">
          <legend className="sr-only">O que você quer fazer</legend>
          {([['sale', 'Comprar'], ['rent', 'Alugar']] as [ListingType, string][]).map(([value, label]) => (
            <label key={value}>
              <input type="radio" name="finalidade" checked={search.listingType === value} onChange={() => update({ listingType: value })} />
              <span>{label}</span>
            </label>
          ))}
        </fieldset>
        {!compact && <p className="muted">Compare o que cada imobiliária pede pelo mesmo imóvel.</p>}
      </div>
      <div className="search-fields">
        <div className="field field-place">
          <label htmlFor={`${listId}-place`}>Onde</label>
          <input
            id={`${listId}-place`} type="text" autoComplete="off" placeholder="Cidade ou bairro" maxLength={100}
            role="combobox" aria-autocomplete="list" aria-expanded={showList} aria-controls={listId}
            aria-activedescendant={showList && active >= 0 ? `${listId}-${active}` : undefined}
            value={search.text}
            onChange={event => { update({ text: event.target.value, place: null }); setOpen(true); setActive(-1) }}
            onFocus={() => setOpen(true)} onBlur={() => setOpen(false)} onKeyDown={onKeyDown}
          />
          {showList && (
            <ul className="suggestions" id={listId} role="listbox" aria-label="Locais com imóveis">
              {places.map((place, index) => (
                <li
                  key={placeLabel(place) + place.state} id={`${listId}-${index}`} role="option" aria-selected={index === active}
                  onMouseDown={event => { event.preventDefault(); choose(place) }}
                >
                  <span>{placeLabel(place)}</span><span className="muted">{plural(place.homes, 'imóvel', 'imóveis')}</span>
                </li>
              ))}
            </ul>
          )}
        </div>
        {!compact && <><div className="field">
          <label htmlFor={`${listId}-type`}>Tipo</label>
          <select id={`${listId}-type`} value={search.propertyType} onChange={event => update({ propertyType: event.target.value as PropertyType | '' })}>
            <option value="">Todos</option>
            {Object.entries(PROPERTY_TYPES).map(([value, label]) => <option key={value} value={value}>{label}</option>)}
          </select>
        </div>
        <div className="field">
          <label htmlFor={`${listId}-bedrooms`}>Quartos</label>
          <select id={`${listId}-bedrooms`} value={search.bedrooms} onChange={event => update({ bedrooms: event.target.value })}>
            <option value="">Qualquer</option>
            {['1', '2', '3', '4'].map(value => <option key={value} value={value}>{value} ou mais</option>)}
          </select>
        </div></>}
        <button className="button button-large" type="submit"><SearchIcon size={18} aria-hidden /> Buscar imóveis</button>
      </div>
    </form>
  )
}
