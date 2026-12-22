export async function POST(req: Request) {
  const body = await req.json()
  // TODO verify stripe-signature
  return new Response('ok')
}
