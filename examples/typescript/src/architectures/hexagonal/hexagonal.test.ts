import { describe, it, expect, beforeEach } from 'vitest';
import { User } from './domain/user.js';
import { RegisterUserUseCase } from './application/register-user.usecase.js';
import { InMemoryUserRepository } from './adapters/in-memory-user-repository.adapter.js';
import { MockNotificationAdapter } from './adapters/mock-notification.adapter.js';

describe('Hexagonal Architecture - RegisterUserUseCase', () => {
  let repository: InMemoryUserRepository;
  let notificationService: MockNotificationAdapter;
  let useCase: RegisterUserUseCase;

  beforeEach(() => {
    repository = new InMemoryUserRepository();
    notificationService = new MockNotificationAdapter();
    useCase = new RegisterUserUseCase(repository, notificationService);
  });

  it('registers a user successfully through ports and adapters', async () => {
    const user = await useCase.execute({
      id: 'usr-1',
      name: 'Alice Smith',
      email: 'alice@example.com',
    });

    expect(user.id).toBe('usr-1');
    expect(user.name).toBe('Alice Smith');
    expect(user.email).toBe('alice@example.com');

    const saved = await repository.findById('usr-1');
    expect(saved).not.toBeNull();
    expect(saved?.email).toBe('alice@example.com');

    expect(notificationService.sentNotifications).toHaveLength(1);
    expect(notificationService.sentNotifications[0].email).toBe('alice@example.com');
  });

  it('fails registration when email is already registered', async () => {
    await repository.save(
      new User({
        id: 'usr-existing',
        name: 'Existing User',
        email: 'alice@example.com',
      })
    );

    await expect(
      useCase.execute({
        id: 'usr-2',
        name: 'Duplicate Alice',
        email: 'alice@example.com',
      })
    ).rejects.toThrow('User with email alice@example.com already exists');

    expect(notificationService.sentNotifications).toHaveLength(0);
    expect(repository.count).toBe(1);
  });

  it('rejects invalid domain user data', () => {
    expect(() => new User({ id: '', name: 'Bob', email: 'bob@example.com' })).toThrow(
      'User ID cannot be empty'
    );
    expect(() => new User({ id: '1', name: '', email: 'bob@example.com' })).toThrow(
      'User name cannot be empty'
    );
    expect(() => new User({ id: '1', name: 'Bob', email: 'not-an-email' })).toThrow(
      'Invalid email address: not-an-email'
    );
  });
});
