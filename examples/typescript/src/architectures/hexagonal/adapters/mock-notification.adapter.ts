import { User } from '../domain/user.js';
import { NotificationService } from '../ports/notification-service.port.js';

export interface SentNotification {
  userId: string;
  email: string;
  timestamp: Date;
}

export class MockNotificationAdapter implements NotificationService {
  public readonly sentNotifications: SentNotification[] = [];

  async sendWelcomeNotification(user: User): Promise<void> {
    this.sentNotifications.push({
      userId: user.id,
      email: user.email,
      timestamp: new Date(),
    });
  }

  clear(): void {
    this.sentNotifications.length = 0;
  }
}
