import { Link, NavLink } from "react-router";

import { SITE_NAME } from "../config";
import { Container } from "./container";

const NAV_ITEMS = [
  { to: "/", label: "Главная", end: true },
  { to: "/movies", label: "Все фильмы", end: false },
];

function navLinkClass({ isActive }: { isActive: boolean }): string {
  return `text-sm font-medium transition-colors ${
    isActive ? "text-white" : "text-neutral-400 hover:text-white"
  }`;
}

export function Header() {
  return (
    <header className="sticky top-0 z-50 border-b border-white/10 bg-neutral-950/70 backdrop-blur-md">
      <Container className="flex h-16 items-center justify-between">
        <Link to="/" className="text-xl font-bold tracking-tight">
          {SITE_NAME}
        </Link>
        <nav
          aria-label="Основная навигация"
          className="flex items-center gap-6"
        >
          {NAV_ITEMS.map((item) => (
            <NavLink
              key={item.to}
              to={item.to}
              end={item.end}
              className={navLinkClass}
            >
              {item.label}
            </NavLink>
          ))}
        </nav>
      </Container>
    </header>
  );
}
