import { useState, type FormEvent } from 'react'
import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'
import { LoadError } from '../components/HomeGrid'
import { Photo } from '../components/Photo'
import { useTitle } from '../hooks/useTitle'
import { getPendingListings, moderateListing, type ModerationPayload, type PendingListing } from '../lib/api'
import { formatAddress, formatFeatures, formatMoney, formatPrice, plural, PROPERTY_TYPES } from '../lib/format'

type Decision = { item: PendingListing; payload: ModerationPayload }

export function ModerationPage() {
  useTitle('Analisar anúncios | Morada')
  const queryClient = useQueryClient()
  const pending = useQuery({ queryKey: ['pending'], queryFn: getPendingListings })
  const decide = useMutation({
    mutationFn: ({ item, payload }: Decision) => moderateListing(item.id, payload),
    onSettled: () => {
      for (const key of ['pending', 'home', 'homes']) void queryClient.invalidateQueries({ queryKey: [key] })
    },
  })
  return (
    <div className="wrap page">
      <h1 className="page-title">Analisar anúncios</h1>
      <div aria-live="polite">
        {decide.isSuccess && <p className="message">“{decide.variables.item.title}” foi {decide.variables.payload.status === 'approved' ? 'publicado' : 'recusado'}.</p>}
        {decide.isError && <p className="message error" role="alert">{decide.error.message}</p>}
      </div>
      {pending.isPending && <p role="status">Carregando anúncios…</p>}
      {pending.isError && <LoadError message={pending.error.message} onRetry={() => void pending.refetch()} />}
      {pending.data?.total === 0 && <p className="notice">Nenhum anúncio esperando análise.</p>}
      {pending.data && pending.data.total > 0 && <p>{plural(pending.data.total, 'anúncio espera', 'anúncios esperam')} análise. Os que esperam há mais tempo vêm primeiro.</p>}
      {/* The version in the key resets the choices when the agency changes the listing. */}
      {pending.data?.items.map(item => (
        <Review key={item.id + item.updated_at} item={item} busy={decide.isPending} onDecide={payload => decide.mutate({ item, payload })} />
      ))}
    </div>
  )
}

function Review({ item, busy, onDecide }: { item: PendingListing; busy: boolean; onDecide: (payload: ModerationPayload) => void }) {
  const [separate, setSeparate] = useState(item.keep_separate)
  const [rejecting, setRejecting] = useState(false)
  const base = { reviewed_version: item.updated_at, keep_separate: separate }
  const photos = item.image_urls.length > 0 ? item.image_urls : [item.image_url]
  const fee = (value: string | null) => (value === null ? 'não informado' : formatMoney(value))

  function reject(event: FormEvent<HTMLFormElement>) {
    event.preventDefault()
    const reason = String(new FormData(event.currentTarget).get('reason')).trim()
    onDecide({ ...base, status: 'rejected', rejection_reason: reason })
  }

  return (
    <article className="review" aria-labelledby={`title-${item.id}`}>
      <div className="review-photos">{photos.map((url, index) => <Photo key={index} src={url} alt={`Foto ${index + 1}`} />)}</div>
      <div className="review-main">
        <p className="muted">{item.company_name ?? 'Imobiliária não informada'} · {PROPERTY_TYPES[item.property_type]} {item.listing_type === 'rent' ? 'para alugar' : 'à venda'}</p>
        <h2 id={`title-${item.id}`}>{item.title}</h2>
        <p><strong>{formatPrice(item.price_brl, item.listing_type)}</strong> · Condomínio {fee(item.condo_fee_brl)} · IPTU anual {fee(item.iptu_yearly_brl)}</p>
        <p>{formatAddress(item)}</p>
        <p>{formatFeatures(item).join(' · ')}</p>
        <p className="description">{item.description}</p>
        <p className="review-link">Anúncio original: <a href={item.original_listing_url} target="_blank" rel="noopener noreferrer">{item.original_listing_url}</a></p>

        {(item.matches.length > 0 || item.keep_separate) && (
          <div className="matches">
            {item.matches.length > 0 && (
              <>
                <h3>Será agrupado com {plural(item.matches.length, 'oferta', 'ofertas')}</h3>
                <ul>{item.matches.map(match => <li key={match.id}>{match.company_name ?? 'Imobiliária não informada'}: {match.title}, {formatPrice(match.price_brl, item.listing_type)}</li>)}</ul>
              </>
            )}
            <label><input type="checkbox" checked={separate} onChange={event => setSeparate(event.target.checked)} /> Não é o mesmo imóvel. Manter separado.</label>
          </div>
        )}

        {rejecting ? (
          <form onSubmit={reject} className="reject">
            <div className="field">
              <label htmlFor={`reason-${item.id}`}>Motivo da recusa</label>
              <textarea id={`reason-${item.id}`} name="reason" rows={3} required minLength={5} maxLength={500} autoFocus />
              <small className="muted">A imobiliária vê este texto e pode corrigir o anúncio.</small>
            </div>
            <div className="confirm-actions">
              <button type="button" className="button button-quiet" onClick={() => setRejecting(false)}>Voltar</button>
              <button type="submit" className="button button-danger" disabled={busy}>Recusar anúncio</button>
            </div>
          </form>
        ) : (
          <div className="confirm-actions">
            <button type="button" className="button button-quiet" disabled={busy} onClick={() => setRejecting(true)}>Recusar</button>
            <button type="button" className="button" disabled={busy} onClick={() => onDecide({ ...base, status: 'approved' })}>Aprovar e publicar</button>
          </div>
        )}
      </div>
    </article>
  )
}
