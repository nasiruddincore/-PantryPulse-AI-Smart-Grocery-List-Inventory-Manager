// apps/web/app/page.tsx
import Link from 'next/link';

export default function HomePage() {
  return (
    <main className="mx-auto max-w-4xl p-6">
      <h1 className="text-2xl font-bold">Smart Grocery List &amp; Inventory Manager</h1>
      <p className="mt-2 text-sm text-slate-600">
        Manage pantry lots, track item expiry dates, and sync your shared grocery list.
      </p>
      <div className="mt-6 flex flex-wrap gap-3">
        <Link href="/list" className="rounded-lg bg-teal-700 px-4 py-2 text-sm font-medium text-white">
          Open Grocery List
        </Link>
        <Link href="/pantry" className="rounded-lg border border-slate-300 bg-white px-4 py-2 text-sm font-medium">
          View Pantry Lots
        </Link>
      </div>
    </main>
  );
}