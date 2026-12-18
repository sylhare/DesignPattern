import { User } from '../domain/user.js';
import { UserRepository } from '../ports/user-repository.port.js';
import { NotificationService } from '../ports/notification-service.port.js';

export interface RegisterUserCommand {
  id: string;
  name: string;
  email: string;
}

export class RegisterUserUseCase {
  constructor(
    private readonly userRepository: UserRepository,
    private readonly notificationService: NotificationService
  ) {}

  async execute(command: RegisterUserCommand): Promise<User> {
    const existing = await this.userRepository.findByEmail(command.email);
    if (existing) {
      throw new Error(`User with email ${command.email} already exists`);
    }

    const user = new User({
      id: command.id,
      name: command.name,
      email: command.email,
    });

    await this.userRepository.save(user);
    await this.notificationService.sendWelcomeNotification(user);

    return user;
  }
}
