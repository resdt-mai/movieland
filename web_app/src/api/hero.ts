import { HERO_SLIDES_COUNT } from "../config";
import type { HeroSlide } from "../types/movie";
import { getMovieCards } from "./movies";

interface HeroSlideDto {
  id: string;
  title: string;
  overview: string | null;
  poster_path: string | null;
}

function toHeroSlide(dto: HeroSlideDto): HeroSlide {
  return {
    movie_id: dto.id,
    title: dto.title,
    overview: dto.overview,
    posterPath: dto.poster_path,
  };
}

export async function getHeroSlides(
  signal?: AbortSignal,
): Promise<HeroSlide[]> {
  // ЗАГЛУШКА: ручки для слайдера пока нет, слайды собираются из первых
  // карточек каталога (описания в них нет). Когда ручка появится, заменить
  // тело функции на:
  //   const data = await getJson<{ slides: HeroSlideDto[] }>("/movies/hero", { signal });
  //   return data.slides.map(toHeroSlide);
  // (getJson импортируется из "./http", а импорт getMovieCards и
  // HERO_SLIDES_COUNT удаляется.)
  const page = await getMovieCards({
    page: 1,
    pageSize: HERO_SLIDES_COUNT,
    signal,
  });

  return page.cards.map((card) =>
    toHeroSlide({
      id: card.movie_id,
      title: card.title,
      overview: null,
      poster_path: card.posterPath,
    }),
  );
}
