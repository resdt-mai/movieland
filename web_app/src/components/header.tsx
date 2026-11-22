import type { ComponentType } from "react";
import { Link, NavLink } from "react-router";

import { SITE_NAME } from "../config";
import { Container } from "./container";
import { SearchIcon } from "./search-icon";

interface NavItem {
  to: string;
  label: string;
  end: boolean;
  icon?: ComponentType<{ className?: string }>;
}

const NAV_ITEMS: NavItem[] = [
  { to: "/", label: "Главная", end: true },
  { to: "/movies", label: "Все фильмы", end: false },
  { to: "/search", label: "Поиск", end: false, icon: SearchIcon },
];

function navLinkClass({ isActive }: { isActive: boolean }): string {
  return `inline-flex items-center gap-1.5 text-sm font-medium transition-colors ${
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
          {NAV_ITEMS.map(({ to, label, end, icon: Icon }) => (
            <NavLink key={to} to={to} end={end} className={navLinkClass}>
              {Icon && <Icon className="size-4" />}
              {label}
            </NavLink>
          ))}
        </nav>
      </Container>
    </header>
  );
}
