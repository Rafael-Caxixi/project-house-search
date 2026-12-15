import { useState, type FormEvent, type ReactNode } from 'react'
import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'
import { Link, useNavigate, useParams } from 'react-router-dom'
import { LoadError } from '../components/HomeGrid'
import { useTitle } from '../hooks/useTitle'
import { ApiError, createListing, getOwnListing, updateListing, type Listing, type ListingPayload } from '../lib/api'
import { PROPERTY_TYPES, toInput } from '../lib/format'
import { MAX_PHOTOS, readListing, STATES } from '../lib/listing'

type ControlProps = { id: string; name: string; 'aria-invalid'?: true; 'aria-describedby'?: string }

export function ListingFormPage() {
  const { id } = useParams()
  useTitle(`${id ? 'Editar' : 'Cadastrar'} imóvel | Morada`)
  // A refetch would replace what the person is typing, so the listing is read once.
  const listing = useQuery({
    queryKey: ['listing', id], queryFn: () => getOwnListing(id!), enabled: Boolean(id),
    staleTime: Infinity, gcTime: 0, refetchOnWindowFocus: false, refetchOnReconnect: false,
  })
  return (
    <div className="wrap page listing-form">
      <p><Link to="/painel">Voltar para meus anúncios</Link></p>
      <h1>{id ? 'Editar imóvel' : 'Cadastrar imóvel'}</h1>
      <p className="muted">
        {id ? 'Mudar preço, condomínio ou IPTU vale na hora. Qualquer outra mudança volta para análise e tira o anúncio do ar até ser aprovada.'
          : 'O anúncio passa por uma análise antes de aparecer no site.'}
      </p>
      {listing.isError && <LoadError message={listing.error.message} onRetry={() => void listing.refetch()} />}
      {(!id || listing.data) && <ListingForm listing={listing.data} />}
    </div>
  )
}

function ListingForm({ listing }: { listing?: Listing }) {
  const navigate = useNavigate()
  const queryClient = useQueryClient()
  const [errors, setErrors] = useState<Record<string, string>>({})
  const save = useMutation({
    mutationFn: (payload: ListingPayload) => (listing ? updateListing(listing.id, payload) : createListing(payload)),
    onSuccess: saved => {
      void queryClient.invalidateQueries({ queryKey: ['mine'] })
      void queryClient.invalidateQueries({ queryKey: ['home'] })
      void queryClient.invalidateQueries({ queryKey: ['homes'] })
      const message = saved.moderation_status === 'approved' ? 'Mudanças publicadas.' : 'Anúncio enviado para análise.'
      navigate('/painel', { state: { message } })
    },
  })

  const expired = save.error instanceof ApiError && save.error.status === 401

  function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault()
    const form = event.currentTarget
    const result = readListing(new FormData(form))
    setErrors(result.errors)
    const first = [...form.elements].find(element => (element as HTMLInputElement).name in result.errors)
    if (first) (first as HTMLElement).focus()
    else save.mutate(result.payload)
  }

  function field(name: string, label: string, control: (props: ControlProps) => ReactNode, hint?: string) {
    const error = errors[name]
    const props: ControlProps = {
      id: name, name,
      ...(error ? { 'aria-invalid': true } : {}),
      ...(error || hint ? { 'aria-describedby': `${name}-note` } : {}),
    }
    return (
      <div className="field">
        <label htmlFor={name}>{label}</label>
        {control(props)}
        {(error || hint) && <small id={`${name}-note`} className={error ? 'error' : 'muted'}>{error ?? hint}</small>}
      </div>
    )
  }
  const input = (name: keyof ListingPayload, label: string, options: { hint?: string; mode?: 'decimal' | 'numeric' | 'url'; max?: number; value?: string } = {}) =>
    field(name, label, props => (
      <input {...props} type="text" inputMode={options.mode} maxLength={options.max} defaultValue={options.value ?? String(listing?.[name] ?? '')} />
    ), options.hint)
  const count = (name: 'bedrooms' | 'bathrooms' | 'parking_spaces', label: string) =>
    input(name, label, { mode: 'numeric', max: 2, value: String(listing?.[name] ?? 0) })

  return (
    <form onSubmit={submit} noValidate onInput={event => {
      const { name } = event.target as HTMLInputElement
      if (errors[name]) setErrors(({ [name]: _fixed, ...rest }) => rest)
    }}>
      <fieldset>
        <legend>Anúncio</legend>
        <div className="form-row">
          {field('listing_type', 'Finalidade', props => <select {...props} defaultValue={listing?.listing_type ?? 'sale'}><option value="sale">Venda</option><option value="rent">Aluguel</option></select>)}
          {field('property_type', 'Tipo', props => <select {...props} defaultValue={listing?.property_type ?? 'apartment'}>{Object.entries(PROPERTY_TYPES).map(([value, label]) => <option key={value} value={value}>{label}</option>)}</select>)}
        </div>
        {input('title', 'Título', { max: 160, hint: 'Exemplo: Apartamento com varanda perto do metrô' })}
        {field('description', 'Descrição', props => <textarea {...props} rows={6} maxLength={10000} defaultValue={listing?.description} />)}
      </fieldset>

      <fieldset>
        <legend>Valores em reais</legend>
        <div className="form-row">
          {input('price_brl', 'Preço', { mode: 'decimal', value: toInput(listing?.price_brl), hint: 'No aluguel, o valor por mês' })}
          {input('condo_fee_brl', 'Condomínio por mês (opcional)', { mode: 'decimal', value: toInput(listing?.condo_fee_brl) })}
          {input('iptu_yearly_brl', 'IPTU por ano (opcional)', { mode: 'decimal', value: toInput(listing?.iptu_yearly_brl) })}
        </div>
      </fieldset>

      <fieldset>
        <legend>Endereço</legend>
        <p className="muted">O endereço completo aparece no site. É por ele que o Morada reconhece o mesmo imóvel em outras imobiliárias.</p>
        <div className="form-row">
          {input('postal_code', 'CEP', { mode: 'numeric', max: 9 })}
          {input('street', 'Rua', { max: 180 })}
        </div>
        <div className="form-row">
          {input('street_number', 'Número', { max: 20 })}
          {input('complement', 'Complemento', { max: 120, hint: 'Em prédios, informe a unidade. Sem ela, o imóvel não entra na comparação.' })}
        </div>
        <div className="form-row">
          {input('neighborhood', 'Bairro', { max: 100 })}
          {input('city', 'Cidade', { max: 100 })}
          {field('state', 'Estado', props => <select {...props} defaultValue={listing?.state ?? ''}><option value="">Escolha</option>{STATES.map(state => <option key={state}>{state}</option>)}</select>)}
        </div>
      </fieldset>

      <fieldset>
        <legend>Características</legend>
        <div className="form-row">
          {count('bedrooms', 'Quartos')}
          {count('bathrooms', 'Banheiros')}
          {count('parking_spaces', 'Vagas')}
          {input('area_sqm', 'Área em m² (opcional)', { mode: 'decimal', value: toInput(listing?.area_sqm) })}
        </div>
      </fieldset>

      <fieldset>
        <legend>Links</legend>
        {input('original_listing_url', 'Página do imóvel no seu site', { mode: 'url', max: 2048, hint: 'É para lá que o botão “Ver na imobiliária” leva.' })}
        {field('photos', 'Links das fotos (opcional)', props => <textarea {...props} rows={4} defaultValue={listing?.image_urls.join('\n')} />, `Um link por linha, até ${MAX_PHOTOS}. O primeiro vira a capa.`)}
      </fieldset>

      {save.isError && <p className="error" role="alert">{save.error.message} O que você escreveu continua aqui.{expired && <> <Link to="/entrar" target="_blank">Entrar em outra aba</Link></>}</p>}
      <div className="form-actions">
        <button type="submit" className="button button-large" disabled={save.isPending}>{save.isPending ? 'Salvando…' : listing ? 'Salvar mudanças' : 'Enviar para análise'}</button>
        <Link className="button button-large button-quiet" to="/painel">Descartar</Link>
      </div>
    </form>
  )
}
