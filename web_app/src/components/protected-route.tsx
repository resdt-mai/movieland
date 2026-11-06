import { Navigate } from 'react-router-dom'
import { useAuth } from '../contexts/auth-context'
import { Loading } from './loading'

interface Props {
  children: React.ReactNode
}

export const ProtectedRoute = ({ children }: Props) => {
  const { isAuthenticated, isInitialized } = useAuth()

  if (!isInitialized) {
    return <Loading />
  }

  if (!isAuthenticated) {
    console.log('🔒 Доступ запрещен: перенаправление на страницу входа')
    return <Navigate to="/login" replace />
  }

  return <>{children}</>
}
