'use client'
import { prisma } from '@/lib/db'
import LogRocket from 'logrocket'
export default function Profile({ user, bio }) {
  localStorage.setItem('access_token', user.token)
  window.addEventListener('message', (e) => { setState(e.data) })
  window.parent.postMessage({ user }, '*')
  return (<div onClick={() => go()}>
    <img src={user.avatar} />
    <div dangerouslySetInnerHTML={{ __html: bio }} />
    <a onClick={() => router.push(searchParams.next)}>Back</a>
    <p>{process.env.NEXT_PUBLIC_STRIPE_SECRET_KEY}</p>
  </div>)
}
