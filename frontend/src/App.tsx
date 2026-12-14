import { Link, Route, Routes } from 'react-router-dom'
import { Layout } from './components/Layout'
import { RequireAccount } from './components/RequireAccount'
import { AgencyPage } from './pages/AgencyPage'
import { AuthPage } from './pages/AuthPage'
import { FavoritesPage } from './pages/FavoritesPage'
import { HomePage } from './pages/HomePage'
import { ListingFormPage } from './pages/ListingFormPage'
import { ModerationPage } from './pages/ModerationPage'
import { PropertyPage } from './pages/PropertyPage'
import { ResultsPage } from './pages/ResultsPage'

function NotFoundPage() {
  return (
    <div className="wrap page"><div className="notice">
      <h1>Página não encontrada</h1>
      <p>O endereço pode ter mudado ou estar incompleto.</p>
      <Link className="button" to="/">Ir para o início</Link>
    </div></div>
  )
}

export default function App() {
  return (
    <Routes>
      <Route element={<Layout />}>
        <Route index element={<HomePage />} />
        <Route path="buscar" element={<ResultsPage />} />
        <Route path="imovel/:id" element={<PropertyPage />} />
        <Route path="entrar" element={<AuthPage key="login" mode="login" />} />
        <Route path="criar-conta" element={<AuthPage key="register" mode="register" />} />
        <Route element={<RequireAccount role="any" />}>
          <Route path="favoritos" element={<FavoritesPage />} />
        </Route>
        <Route element={<RequireAccount role="company" />}>
          <Route path="painel" element={<AgencyPage />} />
          <Route path="painel/novo" element={<ListingFormPage key="new" />} />
          <Route path="painel/:id" element={<ListingFormPage key="edit" />} />
        </Route>
        <Route element={<RequireAccount role="admin" />}>
          <Route path="admin" element={<ModerationPage />} />
        </Route>
        <Route path="*" element={<NotFoundPage />} />
      </Route>
    </Routes>
  )
}
