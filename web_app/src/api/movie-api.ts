import axios from 'axios'
import { Film } from '../interfaces'

const POSTER_CACHE_PREFIX = 'movie_poster_'
const POSTER_CACHE_EXPIRY = 24 * 60 * 60 * 1000 // 24 часа

// --- Кеш постеров ---
const getPosterFromCache = (url: string): string | null => {
  try {
    const cacheKey = POSTER_CACHE_PREFIX + btoa(url)
    const cached = localStorage.getItem(cacheKey)
    if (!cached) return null

    const { data, timestamp } = JSON.parse(cached)
    if (Date.now() - timestamp > POSTER_CACHE_EXPIRY) {
      localStorage.removeItem(cacheKey)
      return null
    }
    return data
  } catch (error) {
    console.error('Error reading from poster cache:', error)
    return null
  }
}

const api = axios.create({
  baseURL: '/api/v1',
})

const preloadImage = (url: string) => {
  if (url.includes('s3.timeweb.cloud')) {
    const img = new Image()
    img.src = url
  }
}

const convertMovieToFilm = async (movie: any): Promise<Film | null> => {
  if (!movie.title || movie.title === 'Без названия') return null

  let posterUrl = movie.poster_url || ''

  return {
    movie_id: movie.movie_id || movie.id,
    title: movie.title || '',
    description: movie.description || 'Описание отсутствует',
    release_date: movie.release_date || '',
    rating: movie.rating || 0,
    poster_url: posterUrl,
    video_url: movie.video_url || '',
    duration: movie.duration || 0,
    genres: movie.genres?.split('|') || [],
  }
}

async function processMovies(movies: any[]): Promise<Film[]> {
  if (!movies || !Array.isArray(movies)) return []
  return movies
    .filter((movie) => movie && movie.title)
    .map((movie) => ({
      movie_id: movie.movie_id || movie.id || 0,
      title: movie.title || 'Без названия',
      description: movie.description || 'Описание отсутствует',
      release_date: movie.release_date || '',
      rating: typeof movie.rating === 'number' ? movie.rating : 0,
      poster_url: movie.poster_url || '',
      video_url: movie.video_url || '',
      duration: typeof movie.duration === 'number' ? movie.duration : 0,
      genres: movie.genres?.split('|') || [],
    }))
}

const decodeJWT = (token: string): any => {
  try {
    const base64Url = token.split('.')[1]
    const base64 = base64Url.replace(/-/g, '+').replace(/_/g, '/')
    const jsonPayload = decodeURIComponent(
      atob(base64)
        .split('')
        .map((c) => '%' + ('00' + c.charCodeAt(0).toString(16)).slice(-2))
        .join('')
    )
    return JSON.parse(jsonPayload)
  } catch (error) {
    console.error('Ошибка при декодировании JWT:', error)
    return null
  }
}

interface LoginResponse {
  access_token: string
  user_type: string
  username: string
  user_id: number
}

export const MovieService = {
  getPosterFromCache,
  preloadImage,
  convertMovieToFilm,
  processMovies,
  decodeJWT,

  async getMovies(page = 1, size = 50) {
    const response = await api.get('/movies', { params: { page, size } })
    return await processMovies(response.data)
  },

  async getMovie(movieId: number): Promise<Film | null> {
    const fakeMovie = localStorage.getItem(`fake_movie_${movieId}`)
    if (fakeMovie) return JSON.parse(fakeMovie)

    const response = await api.get(`/movies/${movieId}/show_page`)
    return await convertMovieToFilm(response.data)
  },

  async getUserRating(userId: string, movieId: number) {
    const res = await api.get(`/movie/rating/${userId}/${movieId}`)
    return res.data.rating
  },

  async setUserRating(userId: string, movieId: number, rating: number) {
    return api.post('/movie/rating', {
      user_id: userId,
      movie_id: movieId,
      rating,
    })
  },

  async addView(userId: number, movieId: number) {
    return api.post(`/movies/view/${userId}/${movieId}`)
  },

  async getTopRated() {
    const response = await api.get('/movies/top_rated', { params: { limit: 20 } })
    const movies = await processMovies(response.data)
    return movies.slice(0, 12)
  },

  async searchMovies(query: string) {
    if (!query || typeof query !== 'string') return []
    const trimmedQuery = query.trim().toLowerCase()
    if (!trimmedQuery) return []

    const response = await api.get('/movies/search', {
      params: { movie: trimmedQuery, limit: 100 },
    })
    const movies = await processMovies(response.data)

    return movies.sort((a, b) => (b.rating || 0) - (a.rating || 0))
  },

  async getSimilarMovies(movieId: number) {
    const response = await api.get('/movies/may_be_interesting', {
      params: { movie_id: movieId },
    })
    return await processMovies(response.data)
  },

  getStreamUrl(movieId: string): string {
    return `/api/v1/movies/${movieId}/stream`
  },

  async preloadTopMovies() {
    const response = await api.get('/movies/top_rated')
    processMovies(response.data).catch(console.error)
  },

  async getVideoUploadUrl(movieId: number) {
    const response = await api.get('/movies/upload_url', {
      params: { movie_id: movieId },
    })
    return response.data
  },

  async addMovie(formData: FormData) {
    const response = await api.post('/movies/add', formData)
    return response.data
  },

  async initiateMultipartUpload(movieId: number, fileSize: number) {
    const res = await api.post('/movies/initiate_multipart', null, {
      params: { movie_id: movieId, file_size: fileSize },
    })
    return res.data
  },

  async completeMultipartUpload(data: {
    upload_id: string
    key: string
    parts: { PartNumber: number; ETag: string }[]
  }) {
    const res = await api.post('/movies/complete_multipart', data)
    return res.data
  },

  async getAllMovies(page = 1, size = 24) {
    const response = await api.get('/movies', { params: { page, size } })
    const movies = await processMovies(response.data)
    const total = parseInt(response.headers['x-total-count'] || '0', 10)
    return { movies, total: total || movies.length }
  },

  async login(username: string, password: string): Promise<LoginResponse> {
    const response = await api.post('/users/login', {
      username,
      password,
    })
    return response.data
  },

  async logout(user_id: number) {
    console.log(user_id)
    await api.post(`/users/logout?user_id=${user_id}`)
  }
}
