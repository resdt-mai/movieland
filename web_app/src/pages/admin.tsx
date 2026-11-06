import { useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { MovieService } from '../api/movie-api'

const MAX_POSTER_SIZE = 5 * 1024 * 1024 // 5MB
const ALLOWED_POSTER_TYPES = ['image/jpeg', 'image/png', 'image/jpg']
const ALLOWED_VIDEO_TYPES = ['video/mp4']

export const AdminPage = () => {
  const [title, setTitle] = useState('')
  const [description, setDescription] = useState('')
  const [genres, setGenres] = useState('')
  const [poster, setPoster] = useState<File | null>(null)
  const [video, setVideo] = useState<File | null>(null)
  const [posterPreview, setPosterPreview] = useState<string>('')
  const [error, setError] = useState('')
  const [isLoading, setIsLoading] = useState(false)
  const navigate = useNavigate()

  const validateForm = () => {
    if (!title.trim() || !description.trim() || !genres.trim()) {
      setError('Пожалуйста, заполните все текстовые поля')
      return false
    }
    if (!poster) {
      setError('Загрузите постер фильма')
      return false
    }
    if (!video) {
      setError('Загрузите видеофайл фильма')
      return false
    }

    if (poster.size > MAX_POSTER_SIZE) {
      setError('Размер постера превышает 5MB')
      return false
    }
    if (!ALLOWED_POSTER_TYPES.includes(poster.type)) {
      setError('Постер должен быть JPG или PNG')
      return false
    }
    if (!ALLOWED_VIDEO_TYPES.includes(video.type)) {
      setError('Фильм должен быть в формате MP4')
      return false
    }

    return true
  }

  const CHUNK_SIZE = 10 * 1024 * 1024 // 10 MB

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault()
    setError('')
    setIsLoading(true)

    try {
      if (!validateForm() || !video) {
        setIsLoading(false)
        return
      }

      // 1. Отправляем метаданные + постер
      const formData = new FormData()
      formData.append('title', title.trim())
      formData.append('description', description.trim())
      formData.append('genres', genres.trim())
      if (poster) formData.append('poster', poster)

      const response = await MovieService.addMovie(formData)
      const movieId = response.movie_id

      // 2. Инициализируем multipart upload
      const multipart = await MovieService.initiateMultipartUpload(movieId, video.size)
      const { upload_id, key, presigned_urls } = multipart

      // 3. Разбиваем видео на чанки
      const parts = []
      for (let i = 0; i < presigned_urls.length; i++) {
        const { part_number, url } = presigned_urls[i]
        const start = (part_number - 1) * CHUNK_SIZE
        const end = Math.min(video.size, start + CHUNK_SIZE)
        const chunk = video.slice(start, end)

        const res = await fetch(url, {
          method: 'PUT',
          body: chunk,
        })

        if (!res.ok) {
          throw new Error(`Ошибка при загрузке части ${part_number}`)
        }

        const etag = res.headers.get('ETag')
        if (!etag) {
          throw new Error(`Не удалось получить ETag части ${part_number}`)
        }

        parts.push({ PartNumber: part_number, ETag: etag.replaceAll('"', '') }) // без кавычек
      }

      // 4. Завершаем multipart upload
      await MovieService.completeMultipartUpload({
        upload_id,
        key,
        parts,
      })

      alert('Фильм успешно загружен!')
      navigate(`/`)
    } catch (error: any) {
      console.error('Ошибка загрузки видео:', error)
      setError(error.message || 'Произошла ошибка при загрузке фильма')
    } finally {
      setIsLoading(false)
    }
  }

  const handlePosterChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0]
    if (!file) return

    if (file.size > MAX_POSTER_SIZE || !ALLOWED_POSTER_TYPES.includes(file.type)) {
      setError('Некорректный постер')
      setPoster(null)
      setPosterPreview('')
      return
    }

    const reader = new FileReader()
    reader.onloadend = () => setPosterPreview(reader.result as string)
    reader.readAsDataURL(file)
    setPoster(file)
  }

  const handleVideoChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0]
    if (!file) return

    if (!ALLOWED_VIDEO_TYPES.includes(file.type)) {
      setError('Видео должно быть в формате MP4')
      setVideo(null)
      return
    }

    setVideo(file)
  }

  return (
    <div className="container mx-auto px-4 py-8">
      <h1 className="mb-8 text-3xl font-bold">Добавить новый фильм</h1>

      <form onSubmit={handleSubmit} className="max-w-2xl space-y-6">
        {error && (
          <div className="rounded-lg bg-red-500/10 p-4 text-red-500">
            {error}
          </div>
        )}

        <div>
          <label className="block text-sm font-medium mb-2">Название</label>
          <input
            type="text"
            value={title}
            onChange={(e) => setTitle(e.target.value)}
            className="w-full rounded-lg bg-gray-800 p-3 text-white"
          />
        </div>

        <div>
          <label className="block text-sm font-medium mb-2">Описание</label>
          <textarea
            value={description}
            onChange={(e) => setDescription(e.target.value)}
            className="w-full h-32 rounded-lg bg-gray-800 p-3 text-white"
          />
        </div>

        <div>
          <label className="block text-sm font-medium mb-2">Жанры</label>
          <input
            type="text"
            value={genres}
            onChange={(e) => setGenres(e.target.value)}
            className="w-full rounded-lg bg-gray-800 p-3 text-white"
            placeholder="Пример: Action|Comedy|Thriller"
          />
        </div>

        <div>
          <label className="block text-sm font-medium mb-2">Постер</label>
          <input
            type="file"
            accept={ALLOWED_POSTER_TYPES.join(',')}
            onChange={handlePosterChange}
            className="w-full bg-gray-800 p-3 rounded-lg text-white"
          />
          {posterPreview && (
            <img
              src={posterPreview}
              alt="Preview"
              className="mt-4 h-48 object-cover rounded-lg"
            />
          )}
        </div>

        <div>
          <label className="block text-sm font-medium mb-2">Видео (MP4)</label>
          <input
            type="file"
            accept={ALLOWED_VIDEO_TYPES.join(',')}
            onChange={handleVideoChange}
            className="w-full bg-gray-800 p-3 rounded-lg text-white"
          />
        </div>

        <button
          type="submit"
          disabled={isLoading}
          className="w-full bg-primary p-3 rounded-lg text-white font-medium hover:bg-primary/80 disabled:opacity-50"
        >
          {isLoading ? 'Загрузка...' : 'Добавить фильм'}
        </button>
      </form>
    </div>
  )
}
