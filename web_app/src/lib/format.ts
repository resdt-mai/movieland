export function formatRuntime(minutes: number): string {
  const hours = Math.floor(minutes / 60);
  const rest = minutes % 60;

  if (hours === 0) {
    return `${rest} мин`;
  }
  return rest === 0 ? `${hours} ч` : `${hours} ч ${rest} мин`;
}

export function formatRating(value: number): string {
  return value.toLocaleString("ru-RU", {
    minimumFractionDigits: 1,
    maximumFractionDigits: 1,
  });
}

export function formatDate(isoDate: string): string {
  const date = new Date(isoDate);
  if (Number.isNaN(date.getTime())) {
    return isoDate;
  }
  return date.toLocaleDateString("ru-RU", {
    day: "numeric",
    month: "long",
    year: "numeric",
    timeZone: "UTC",
  });
}

export function capitalize(value: string): string {
  return value.charAt(0).toUpperCase() + value.slice(1);
}

export function pluralize(
  count: number,
  forms: [one: string, few: string, many: string],
): string {
  const mod10 = count % 10;
  const mod100 = count % 100;

  if (mod10 === 1 && mod100 !== 11) {
    return forms[0];
  }
  if (mod10 >= 2 && mod10 <= 4 && (mod100 < 12 || mod100 > 14)) {
    return forms[1];
  }
  return forms[2];
}

const GENERIC_SEASON_NAME = /^(сезон|season)\s*\d+$/i;

export function seasonLabel(number: number): string {
  return number === 0 ? "Спецвыпуски" : `Сезон ${number}`;
}

export function seasonCustomName(name: string | null): string | null {
  const trimmed = name?.trim() ?? "";
  return trimmed !== "" && !GENERIC_SEASON_NAME.test(trimmed) ? trimmed : null;
}
