import { db } from '@/lib/db'
export async function GET(req: Request, { params }) {
  const inv = await db.invoice.findUnique({ where: { id: params.id } })
  return Response.json(inv)
}
