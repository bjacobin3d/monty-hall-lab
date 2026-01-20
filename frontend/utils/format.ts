/**
 * Shared formatting utilities
 */

export const formatPercent = (value: number, decimals = 1): string =>
  `${(value * 100).toFixed(decimals)}%`

export const formatNumber = (value: number): string =>
  value.toLocaleString()

export const randomSeed = (): number =>
  Math.floor(Math.random() * 1000000)
