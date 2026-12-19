import { User } from '../domain/user.js';

export interface NotificationService {
  sendWelcomeNotification(user: User): Promise<void>;
}
