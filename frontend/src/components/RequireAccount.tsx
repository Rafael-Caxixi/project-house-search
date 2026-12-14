import { Link, Navigate, Outlet, useLocation } from 'react-router-dom'
import { useCurrentUser } from '../hooks/account'
import { LoadError } from './HomeGrid'

/** Decides only what to show. The API checks the account again on every request. */
export function RequireAccount({ role }: { role: 'any' | 'company' | 'admin' }) {
  const location = useLocation()
  const account = useCurrentUser()
  if (account.isPending) return <div className="wrap page" role="status" aria-label="Carregando" />
  if (account.isError) return <div className="wrap page"><LoadError message={account.error.message} onRetry={() => void account.refetch()} /></div>
  const user = account.data
  if (!user) return <Navigate to="/entrar" replace state={{ from: location.pathname + location.search }} />
  const allowed = role === 'any' || (role === 'admin' ? user.is_admin : user.account_type === 'company')
  if (allowed) return <Outlet />
  return (
    <div className="wrap page">
      <div className="notice">
        <h1>Esta área é {role === 'admin' ? 'da administração' : 'das imobiliárias'}</h1>
        <p>Você entrou com uma conta que não tem acesso a ela.</p>
        <Link className="button" to="/">Ir para o início</Link>
      </div>
    </div>
  )
}
