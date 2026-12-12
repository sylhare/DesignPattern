export const greeting = "Design Patterns in TypeScript";

export function getGreeting(): string {
  return greeting;
}

export * from './architectures/hexagonal/domain/user.js';
export * from './architectures/hexagonal/ports/user-repository.port.js';
export * from './architectures/hexagonal/ports/notification-service.port.js';
export * from './architectures/hexagonal/application/register-user.usecase.js';
export * from './architectures/hexagonal/adapters/in-memory-user-repository.adapter.js';
export * from './architectures/hexagonal/adapters/mock-notification.adapter.js';

