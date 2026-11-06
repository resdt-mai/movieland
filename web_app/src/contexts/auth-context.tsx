import { createContext, ReactNode, useContext, useEffect, useState } from 'react'
import { MovieService } from '../api/movie-api'

interface User {
  id: number
  login: string
  role: string
}

interface AuthContextType {
  user: User | null
  isAuthenticated: boolean
  isInitialized: boolean
  login: (token: string, userData?: any) => void
  logout: () => void
}

const AuthContext = createContext<AuthContextType>({
  user: null,
  isAuthenticated: false,
  isInitialized: false,
  login: () => { },
  logout: () => { },
})

export const AuthProvider = ({ children }: { children: ReactNode }) => {
  const [user, setUser] = useState<User | null>(null)
  const [isAuthenticated, setIsAuthenticated] = useState(false)
  const [isInitialized, setIsInitialized] = useState(false)

  const login = (token: string, userData?: any) => {
    const decodedToken = decodeJWT(token)
    const newUser: User = {
      id: userData?.user_id || decodedToken?.id,
      role: userData?.role || decodedToken?.role || '',
      login: userData?.username || decodedToken?.username || '',
    }
    setUser(newUser)
    setIsAuthenticated(true)
    localStorage.setItem('token', token)
    localStorage.setItem('user_role', newUser.role)
    localStorage.setItem('user_id', String(newUser.id))
  }

  const logout = async () => {
    const userId = localStorage.getItem('user_id')
    if (userId) {
      try {
        await MovieService.logout(Number(userId))
      } catch (error) {
        console.error('Ошибка при выходе:', error)
      }
    }

    setUser(null)
    setIsAuthenticated(false)
    localStorage.removeItem('token')
    localStorage.removeItem('user_role')
    localStorage.removeItem('user_id')
  }

  useEffect(() => {
    const token = localStorage.getItem('token')
    if (token) {
      const decoded = decodeJWT(token)
      if (decoded?.id) {
        setUser({
          id: decoded.id,
          login: decoded.username || decoded.login || '',
          role: decoded.role || '',
        })
        setIsAuthenticated(true)
      }
    }
    setIsInitialized(true)
  }, [])



  return (
    <AuthContext.Provider
      value={{
        user,
        isAuthenticated,
        isInitialized,
        login,
        logout,
      }}
    >
      {children}
    </AuthContext.Provider>
  )
}

export const useAuth = () => useContext(AuthContext)

const decodeJWT = (token: string) => {
  try {
    const base64Url = token.split('.')[1]
    const base64 = base64Url.replace(/-/g, '+').replace(/_/g, '/')
    const jsonPayload = decodeURIComponent(
      atob(base64)
        .split('')
        .map((c) => '%' + ('00' + c.charCodeAt(0).toString(16)).slice(-2))
        .join(''),
    )
    return JSON.parse(jsonPayload)
  } catch (error) {
    console.error('Error decoding JWT:', error)
    return null
  }
}
