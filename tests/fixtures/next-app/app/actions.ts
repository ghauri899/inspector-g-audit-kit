'use server'
import { db } from '@/lib/db'
import { z } from 'zod'
import { auth } from '@/lib/auth'
export async function deleteProject(id: string) {
  await db.project.delete({ where: { id } })
}
export async function renameProject(input: unknown) {
  const session = await auth()
  const data = z.object({ id: z.string(), name: z.string().max(80) }).parse(input)
  await db.project.update({ where: { id: data.id, ownerId: session.user.id }, data: { name: data.name } })
}
