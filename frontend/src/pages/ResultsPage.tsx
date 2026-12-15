import { useRef } from 'react'
import { keepPreviousData, useQuery } from '@tanstack/react-query'
import { SlidersHorizontal } from 'lucide-react'
import { Link, useNavigate, useSearchParams } from 'react-router-dom'
import { Filters } from '../components/Filters'
import { GridSkeleton, HomeGrid, LoadError } from '../components/HomeGrid'
import { SearchBar } from '../components/SearchBar'
import { useTitle } from '../hooks/useTitle'
import { searchHomes } from '../lib/api'
import { plural } from '../lib/format'
import {
  countFilters, emptySearch, fromPageParams, placeLabel, SORTS, toApiParams, toPageUrl, withoutFilters,
  type Search, type Sort,
} from '../lib/searchParams'

export function ResultsPage() {
  const [params] = useSearchParams()
  const navigate = useNavigate()
  const panel = useRef<HTMLDialogElement>(null)
  const search = fromPageParams(params)
  const apiParams = toApiParams(search)
  const homes = useQuery({
    queryKey: ['homes', apiParams.toString()],
    queryFn: () => searchHomes(apiParams),
    placeholderData: keepPreviousData,
  })
  const where = search.place ? placeLabel(search.place) : search.text
  const purpose = search.listingType === 'rent' ? 'para alugar' : 'à venda'
  useTitle(`Imóveis ${purpose}${where ? ` em ${where}` : ''} | Morada`)

  const apply = (next: Search) => navigate(toPageUrl(next), { preventScrollReset: true })
  const pages = homes.data ? Math.max(1, Math.ceil(homes.data.total / homes.data.page_size)) : 1
  const filterCount = countFilters(search)
  const beyond = search.page > pages

  return (
    <div className="wrap page">
      <SearchBar key={`${search.listingType}/${where}`} initial={search} compact />
      <div className="results">
        <aside aria-label="Filtros"><Filters search={search} onChange={apply} /></aside>
        <div>
          <div className="results-head">
            <h1 aria-live="polite">
              {homes.data ? `${plural(homes.data.total, 'imóvel', 'imóveis')} ${purpose}` : `Imóveis ${purpose}`}{where && ` em ${where}`}
            </h1>
            <div className="results-tools">
              <button type="button" className="button button-quiet filters-open" onClick={() => panel.current?.showModal()}>
                <SlidersHorizontal size={17} aria-hidden /> Filtros{filterCount > 0 && ` (${filterCount})`}
              </button>
              <div className="field sort">
                <label htmlFor="sort">Ordenar por</label>
                <select id="sort" value={search.sort} onChange={event => apply({ ...search, sort: event.target.value as Sort, page: 1 })}>
                  {Object.entries(SORTS).map(([value, label]) => <option key={value} value={value}>{label}</option>)}
                </select>
              </div>
            </div>
          </div>
          {homes.isPending && <GridSkeleton />}
          {homes.isError && <LoadError message={homes.error.message} onRetry={() => void homes.refetch()} />}
          {homes.data && homes.data.items.length > 0 && <HomeGrid homes={homes.data.items} rows />}
          {homes.data?.items.length === 0 && (
            <div className="notice">
              {beyond ? (
                <>
                  <p>Esta página de resultados não existe mais.</p>
                  <Link className="button button-quiet" to={toPageUrl({ ...search, page: 1 })}>Voltar à primeira página</Link>
                </>
              ) : filterCount > 0 ? (
                <>
                  <p>Nenhum imóvel atende a todos os filtros. Retire um deles ou comece de novo.</p>
                  <button type="button" className="button button-quiet" onClick={() => apply(withoutFilters(search))}>Limpar filtros</button>
                </>
              ) : (
                <>
                  <p>Ainda não há imóveis {purpose}{where && ` em ${where}`}.</p>
                  {where && <Link className="button button-quiet" to={toPageUrl({ ...emptySearch, listingType: search.listingType })}>Ver em todo o Brasil</Link>}
                </>
              )}
            </div>
          )}
          {pages > 1 && !beyond && (
            <nav className="pagination" aria-label="Páginas de resultados">
              {search.page > 1 && <Link className="button button-quiet" to={toPageUrl({ ...search, page: search.page - 1 })}>Página anterior</Link>}
              <span>Página {search.page} de {pages}</span>
              {search.page < pages && <Link className="button button-quiet" to={toPageUrl({ ...search, page: search.page + 1 })}>Próxima página</Link>}
            </nav>
          )}
        </div>
      </div>
      <dialog ref={panel} className="panel" aria-label="Filtros">
        <h2>Filtros</h2>
        <Filters search={search} onChange={apply} />
        <button type="button" className="button button-large" onClick={() => panel.current?.close()}>
          {homes.data ? `Ver ${plural(homes.data.total, 'imóvel', 'imóveis')}` : 'Ver imóveis'}
        </button>
      </dialog>
    </div>
  )
}
