export interface Notification {
  send(message: string): string;
}

export class EmailNotification implements Notification {
  send(message: string): string {
    return `[Email] Sent: ${message}`;
  }
}

export class SMSNotification implements Notification {
  send(message: string): string {
    return `[SMS] Sent: ${message}`;
  }
}

export class PushNotification implements Notification {
  send(message: string): string {
    return `[Push] Sent: ${message}`;
  }
}

export abstract class NotificationCreator {
  abstract createNotification(): Notification;

  notify(message: string): string {
    const notification = this.createNotification();
    return notification.send(message);
  }
}

export class EmailNotificationCreator extends NotificationCreator {
  createNotification(): Notification {
    return new EmailNotification();
  }
}

export class SMSNotificationCreator extends NotificationCreator {
  createNotification(): Notification {
    return new SMSNotification();
  }
}

export class PushNotificationCreator extends NotificationCreator {
  createNotification(): Notification {
    return new PushNotification();
  }
}
