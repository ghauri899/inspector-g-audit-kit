import { revalidateTag } from 'next/cache'
import Profile from '@/components/Profile'
export default async function Page({ searchParams }) {
  'use cache'
  const user = await getUser()
  return <Profile user={user} />
}
