const GOLDEN_ANGLE = 137.508;
const ANGLES = [150, 165, 135, 175, 120];

export function getGenreGradient(index: number): string {
  const hue = (index * GOLDEN_ANGLE) % 360;
  const second = (hue + (index % 2 === 0 ? 45 : 315)) % 360;
  const angle = ANGLES[index % ANGLES.length];

  return `linear-gradient(${angle}deg, hsl(${hue} 75% 48%) 0%, hsl(${second} 70% 30%) 55%, hsl(${second} 65% 14%) 100%)`;
}
