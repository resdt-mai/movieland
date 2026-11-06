import { useEffect, useState } from 'react'
import axios from 'axios'

interface StarRatingProps {
    movieId: number
    userId: number
}

export const StarRating = ({ movieId, userId }: StarRatingProps) => {
    const [rating, setRating] = useState<number | null>(null)
    const [hoverRating, setHoverRating] = useState<number | null>(null)

    useEffect(() => {
        axios
            .get(`/api/v1/movies/rating/${userId}/${movieId}`)
            .then((res) => {
                if (res.data.rating) setRating(res.data.rating)
            })
            .catch(() => setRating(null))
    }, [movieId, userId])

    const handleClick = (value: number) => {
        setRating(value)
        axios.post('/api/v1/movies/rating', {
            user_id: userId,
            movie_id: movieId,
            rating: value,
        })
    }

    const renderStars = () => {
        const stars = []
        for (let i = 1; i <= 5; i++) {
            const value = i
            stars.push(
                <span
                    key={i}
                    onClick={() => handleClick(value)}
                    onMouseEnter={() => setHoverRating(value)}
                    onMouseLeave={() => setHoverRating(null)}
                    style={{
                        color: (hoverRating ?? rating ?? 0) >= value ? 'gold' : 'gray',
                        fontSize: '24px',
                        cursor: 'pointer',
                    }}
                >
                    ★
                </span>
            )
        }
        return stars
    }

    return (
        <div className="flex gap-1 mt-2">
            {renderStars()}
            {rating && <span className="ml-2 text-sm text-gray-400">Ваша оценка: {rating}</span>}
        </div>
    )
}
