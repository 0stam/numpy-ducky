export function levelFromHash(hash: string, count: number): number {
  const level = /^#\d+$/.test(hash) ? Number(hash.slice(1)) : 0
  return level < count ? level : 0
}

export function hashForLevel(level: number): string {
  return `#${level}`
}
