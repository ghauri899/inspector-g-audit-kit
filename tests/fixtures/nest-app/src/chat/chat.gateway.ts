@WebSocketGateway()
export class ChatGateway {
  @SubscribeMessage('message')
  handle(@MessageBody() data: string) { return data; }
}
