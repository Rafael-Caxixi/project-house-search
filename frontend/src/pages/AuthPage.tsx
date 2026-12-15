import { useState, type FormEvent } from 'react'
import { useMutation, useQueryClient } from '@tanstack/react-query'
import { Link, useLocation, useNavigate, useSearchParams } from 'react-router-dom'
import { homeFor } from '../hooks/account'
import { useTitle } from '../hooks/useTitle'
import { login, register } from '../lib/api'

export function AuthPage({ mode }: { mode: 'login' | 'register' }) {
  const registering = mode === 'register'
  const navigate = useNavigate()
  const location = useLocation()
  const queryClient = useQueryClient()
  const [params] = useSearchParams()
  const [agency, setAgency] = useState(params.get('tipo') === 'imobiliaria')
  useTitle(registering ? 'Criar conta | Morada' : 'Entrar | Morada')

  const from = (location.state as { from?: string } | null)?.from
  const submit = useMutation({
    mutationFn: (form: FormData) => {
      const text = (name: string) => String(form.get(name) ?? '')
      const access = { email: text('email').trim(), password: text('password') }
      if (!registering) return login(access)
      return register({
        ...access, full_name: text('full_name').trim(),
        account_type: agency ? 'company' : 'individual',
        ...(agency ? { company_name: text('company_name').trim() } : {}),
      })
    },
    onSuccess: async user => {
      // Nothing from an account used before in this window may remain.
      queryClient.removeQueries({ predicate: query => query.queryKey[0] !== 'me' })
      queryClient.setQueryData(['me'], user)
      navigate(from ?? homeFor(user), { replace: true })
    },
  })

  function onSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault()
    submit.mutate(new FormData(event.currentTarget))
  }

  return (
    <div className="wrap page auth">
      <h1>{registering ? 'Criar conta' : 'Entrar'}</h1>
      <p className="muted">{registering ? 'Salve imóveis ou cadastre os da sua imobiliária.' : 'Veja os imóveis que você salvou ou cuide dos seus anúncios.'}</p>
      <form onSubmit={onSubmit}>
        {registering && (
          <>
            <fieldset className="segmented">
              <legend className="sr-only">Tipo de conta</legend>
              <label><input type="radio" name="account" checked={!agency} onChange={() => setAgency(false)} /><span>Procuro imóvel</span></label>
              <label><input type="radio" name="account" checked={agency} onChange={() => setAgency(true)} /><span>Sou imobiliária</span></label>
            </fieldset>
            <div className="field"><label htmlFor="full_name">Nome completo</label><input id="full_name" name="full_name" required minLength={2} maxLength={160} autoComplete="name" /></div>
            {agency && <div className="field"><label htmlFor="company_name">Nome da imobiliária</label><input id="company_name" name="company_name" required minLength={2} maxLength={160} autoComplete="organization" /></div>}
          </>
        )}
        <div className="field"><label htmlFor="email">E-mail</label><input id="email" name="email" type="email" required autoComplete="email" /></div>
        <div className="field">
          <label htmlFor="password">Senha</label>
          <input id="password" name="password" type="password" required minLength={registering ? 12 : 1} maxLength={128} autoComplete={registering ? 'new-password' : 'current-password'} aria-describedby={registering ? 'password-hint' : undefined} />
          {registering && <small id="password-hint" className="muted">Use pelo menos 12 caracteres.</small>}
        </div>
        {submit.isError && <p className="error" role="alert">{submit.error.message}</p>}
        <button className="button button-large" type="submit" disabled={submit.isPending}>
          {submit.isPending ? 'Enviando…' : registering ? 'Criar conta' : 'Entrar'}
        </button>
      </form>
      <p>
        {registering ? 'Já tem conta? ' : 'Ainda não tem conta? '}
        <Link to={registering ? '/entrar' : '/criar-conta'} state={location.state}>{registering ? 'Entrar' : 'Criar conta'}</Link>
      </p>
    </div>
  )
}
