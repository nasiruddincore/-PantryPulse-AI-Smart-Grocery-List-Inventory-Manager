import { Queue, Worker } from 'bullmq';
import { PrismaClient } from '@prisma/client';

const prisma = new PrismaClient();
const connection = {
  host: process.env.REDIS_HOST || 'localhost',
  port: Number(process.env.REDIS_PORT || 6379),
};

export const digestQueue = new Queue('digest', { connection });

export const digestWorker = new Worker(
  'digest',
  async (job) => {
    const { householdId } = job.data as { householdId: string };
    const threeDaysFromNow = new Date(Date.now() + 3 * 24 * 60 * 60 * 1000);

    const expiringLots = await prisma.inventoryLot.findMany({
      where: {
        item: { householdId },
        expiryAt: { lte: threeDaysFromNow },
      },
      include: { item: true },
    });

    const activeLots = expiringLots.filter((lot) => lot.qty - lot.consumedQty > 0);

    if (activeLots.length > 0) {
      const names = activeLots.map((l) => l.item.name).join(', ');
      await prisma.notification.create({
        data: {
          householdId,
          type: 'EXPIRY_SOON',
          message: `Items expiring within 3 days: ${names}`,
        },
      });
    }
  },
  { connection },
);

export async function scheduleDaily(householdId: string) {
  await digestQueue.add(
    'daily',
    { householdId },
    {
      jobId: `daily-digest-${householdId}`,
      repeat: { pattern: '0 7 * * *' },
      removeOnComplete: true,
    },
  );
}