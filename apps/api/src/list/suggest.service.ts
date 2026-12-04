import { Injectable, NotFoundException } from '@nestjs/common';
import { PrismaService } from '../prisma/prisma.service';
import { safeConvertOrFallback } from '../common/units';

@Injectable()
export class SuggestService {
  constructor(private readonly prisma: PrismaService) {}

  async suggestRestocks(householdId: string, expiryDays = 3) {
    const items = await this.prisma.item.findMany({
      where: { householdId },
      include: { inventory: true },
    });

    const expiryWindowMs = expiryDays * 24 * 60 * 60 * 1000;
    const now = Date.now();
    const suggestions: Array<{
      itemId: string;
      itemName: string;
      reason: 'lowstock' | 'expiry';
      qty: number;
      unit: string;
      remainingStock: number;
    }> = [];

    for (const item of items) {
      let totalInDefaultUnit = 0;
      let hasExpiringLot = false;

      for (const lot of item.inventory) {
        const remaining = Math.max(0, lot.qty - lot.consumedQty);
        totalInDefaultUnit += safeConvertOrFallback(remaining, lot.unit, item.defaultUnit);

        if (lot.expiryAt && remaining > 0) {
          const diff = new Date(lot.expiryAt).getTime() - now;
          if (diff <= expiryWindowMs) {
            hasExpiringLot = true;
          }
        }
      }

      if (totalInDefaultUnit < item.minQty) {
        const deficit = Math.max(1, Number((item.minQty - totalInDefaultUnit).toFixed(2)));
        suggestions.push({
          itemId: item.id,
          itemName: item.name,
          reason: 'lowstock',
          qty: deficit,
          unit: item.defaultUnit,
          remainingStock: Number(totalInDefaultUnit.toFixed(2)),
        });
      }

      if (hasExpiringLot) {
        suggestions.push({
          itemId: item.id,
          itemName: item.name,
          reason: 'expiry',
          qty: 1,
          unit: item.defaultUnit,
          remainingStock: Number(totalInDefaultUnit.toFixed(2)),
        });
      }
    }

    return suggestions;
  }

  async addRecipeToList(listId: string, recipeId: string) {
    const recipe = await this.prisma.recipe.findUnique({
      where: { id: recipeId },
      include: { ingredients: true },
    });

    if (!recipe) {
      throw new NotFoundException(`Recipe ${recipeId} not found`);
    }

    if (recipe.ingredients.length === 0) {
      return { addedCount: 0 };
    }

    await this.prisma.groceryEntry.createMany({
      data: recipe.ingredients.map((ing) => ({
        listId,
        itemId: ing.itemId ?? null,
        customText: ing.name,
        qty: ing.qty,
        unit: ing.unit,
        source: 'recipe',
      })),
    });

    return { addedCount: recipe.ingredients.length };
  }
}