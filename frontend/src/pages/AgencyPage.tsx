import { useRef, useState } from 'react'
import { keepPreviousData, useMutation, useQuery, useQueryClient } from '@tanstack/react-query'
import { Link, useLocation } from 'react-router-dom'
import { LoadError } from '../components/HomeGrid'
import { Photo } from '../components/Photo'
import { useTitle } from '../hooks/useTitle'
import { deleteListing, getOwnListings, type OwnListing } from '../lib/api'
import { formatAddress, formatPrice, plural } from '../lib/format'
import { STATUS_LABELS } from '../lib/listing'

export function AgencyPage() {
  useTitle('Meus anúncios | Morada')
  const queryClient = useQueryClient()
  const message = (useLocation().state as { message?: string } | null)?.message
  const confirm = useRef<HTMLDialogElement>(null)
  const [page, setPage] = useState(1)
  const [target, setTarget] = useState<OwnListing | null>(null)
  const listings = useQuery({ queryKey: ['mine', page], queryFn: () => getOwnListings(page), placeholderData: keepPreviousData })
  const remove = useMutation({
    mutationFn: deleteListing,
    onSuccess: () => {
      confirm.current?.close()
      if (listings.data?.items.length === 1 && page > 1) setPage(page - 1)
      void queryClient.invalidateQueries()
    },
  })
  const pages = listings.data ? Math.max(1, Math.ceil(listings.data.total / listings.data.page_size)) : 1

  function askToDelete(item: OwnListing) {
    remove.reset()
    setTarget(item)
    confirm.current?.showModal()
  }

  return (
    <div className="wrap page">
      <div className="page-head">
        <div>
          <h1>Meus anúncios</h1>
          <p className="muted">Os cliques contam quem foi do Morada para o seu site nos últimos 30 dias.</p>
        </div>
        <Link className="button" to="/painel/novo">Cadastrar imóvel</Link>
      </div>
      {message && <p className="message" role="status">{message}</p>}
      {listings.isPending && <p role="status">Carregando anúncios…</p>}
      {listings.isError && <LoadError message={listings.error.message} onRetry={() => void listings.refetch()} />}
      {listings.data?.total === 0 && (
        <div className="notice">
          <p>Você ainda não tem anúncios. Cadastre o primeiro imóvel e ele passará por uma análise antes de aparecer no site.</p>
          <Link className="button" to="/painel/novo">Cadastrar imóvel</Link>
        </div>
      )}
      <ul className="listings">
        {listings.data?.items.map(item => (
          <li key={item.id}>
            <Photo src={item.image_url} alt="" />
            <div className="listing-main">
              <p className="status" data-status={item.moderation_status}>{STATUS_LABELS[item.moderation_status]}</p>
              <h2>{item.title}</h2>
              <p className="muted">{formatAddress({ ...item, postal_code: null })}</p>
              {item.rejection_reason && <p className="error">Motivo da recusa: {item.rejection_reason}</p>}
            </div>
            <p className="listing-numbers">
              <strong>{formatPrice(item.price_brl, item.listing_type)}</strong>
              <span className="muted">{plural(item.clicks_30d, 'clique', 'cliques')}</span>
            </p>
            <div className="listing-actions">
              <Link className="button button-quiet" to={`/painel/${item.id}`} aria-label={`Editar ${item.title}`}>Editar</Link>
              {item.moderation_status === 'approved' && <Link className="button button-quiet" to={`/imovel/${item.id}`} aria-label={`Ver ${item.title} no site`}>Ver no site</Link>}
              <button type="button" className="button button-quiet" aria-label={`Excluir ${item.title}`} onClick={() => askToDelete(item)}>Excluir</button>
            </div>
          </li>
        ))}
      </ul>
      {pages > 1 && (
        <nav className="pagination" aria-label="Páginas de anúncios">
          {page > 1 && <button type="button" className="button button-quiet" onClick={() => setPage(page - 1)}>Página anterior</button>}
          <span>Página {page} de {pages}</span>
          {page < pages && <button type="button" className="button button-quiet" onClick={() => setPage(page + 1)}>Próxima página</button>}
        </nav>
      )}
      <dialog ref={confirm} className="confirm" aria-labelledby="confirm-title">
        <h2 id="confirm-title">Excluir “{target?.title}”?</h2>
        <p>O anúncio sai do site e não pode ser recuperado.</p>
        {remove.isError && <p className="error" role="alert">{remove.error.message}</p>}
        <div className="confirm-actions">
          <button type="button" className="button button-quiet" onClick={() => confirm.current?.close()}>Manter anúncio</button>
          <button type="button" className="button button-danger" disabled={remove.isPending} onClick={() => target && remove.mutate(target.id)}>Excluir anúncio</button>
        </div>
      </dialog>
    </div>
  )
}
