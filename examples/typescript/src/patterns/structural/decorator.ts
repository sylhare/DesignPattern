export interface MessageSender {
  send(message: string): string;
}

export class BaseMessageSender implements MessageSender {
  send(message: string): string {
    return message;
  }
}

export abstract class MessageSenderDecorator implements MessageSender {
  constructor(protected readonly wrappee: MessageSender) {}

  abstract send(message: string): string;
}

export class TimestampDecorator extends MessageSenderDecorator {
  send(message: string): string {
    const timestamp = '2026-01-01T00:00:00Z';
    return `[${timestamp}] ${this.wrappee.send(message)}`;
  }
}

export class EncryptionDecorator extends MessageSenderDecorator {
  send(message: string): string {
    const raw = this.wrappee.send(message);
    const encoded = Buffer.from(raw).toString('base64');
    return `ENCRYPTED:${encoded}`;
  }
}
