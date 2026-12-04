import { Unit } from '@prisma/client';

type Dimension = 'MASS' | 'VOLUME' | 'COUNT';

const UNIT_META: Record<Unit, { dimension: Dimension; factor: number }> = {
  G: { dimension: 'MASS', factor: 1 },
  KG: { dimension: 'MASS', factor: 1000 },
  ML: { dimension: 'VOLUME', factor: 1 },
  L: { dimension: 'VOLUME', factor: 1000 },
  TSP: { dimension: 'VOLUME', factor: 5 },
  TBSP: { dimension: 'VOLUME', factor: 15 },
  PIECE: { dimension: 'COUNT', factor: 1 },
  PACK: { dimension: 'COUNT', factor: 1 },
};

export function convertQuantity(qty: number, from: Unit, to: Unit): number {
  if (from === to) return qty;

  const src = UNIT_META[from];
  const dst = UNIT_META[to];

  if (src.dimension !== dst.dimension) {
    throw new Error(`Incompatible units: cannot convert ${from} (${src.dimension}) to ${to} (${dst.dimension})`);
  }

  const baseValue = qty * src.factor;
  return baseValue / dst.factor;
}

export function safeConvertOrFallback(qty: number, from: Unit, to: Unit): number {
  try {
    return convertQuantity(qty, from, to);
  } catch {
    return qty;
  }
}