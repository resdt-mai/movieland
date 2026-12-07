import { Route, Routes } from "react-router";

import { Container } from "./components/container";
import { Header } from "./components/header";
import { CatalogPage } from "./pages/catalog-page";
import { HomePage } from "./pages/home-page";
import { EpisodePage } from "./pages/episode-page";
import { MoviePage } from "./pages/movie-page";
import { SearchPage } from "./pages/search-page";
import { SeriesPage } from "./pages/series-page";
import { GenrePage } from "./pages/genre-page";

export default function App() {
  return (
    <div className="min-h-screen bg-neutral-950 text-neutral-100">
      <Header />
      <main>
        <Routes>
          <Route path="/" element={<HomePage />} />
          <Route path="/movies" element={<CatalogPage />} />
          <Route
            path="*"
            element={
              <Container className="py-8">
                <p className="text-neutral-400">Страница не найдена</p>
              </Container>
            }
          />
          <Route path="/movie/:titleId" element={<MoviePage />} />
          <Route path="/series/:titleId" element={<SeriesPage />} />
          <Route
            path="/series/:titleId/seasons/:season/episodes/:episode"
            element={<EpisodePage />}
          />
          <Route path="/search" element={<SearchPage />} />
          <Route path="/genres/:genreId" element={<GenrePage />} />
        </Routes>
      </main>
    </div>
  );
}
