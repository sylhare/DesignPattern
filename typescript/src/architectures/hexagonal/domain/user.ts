export interface UserProps {
  id: string;
  name: string;
  email: string;
  createdAt?: Date;
}

export class User {
  readonly id: string;
  readonly name: string;
  readonly email: string;
  readonly createdAt: Date;

  constructor(props: UserProps) {
    if (!props.id || props.id.trim() === '') {
      throw new Error('User ID cannot be empty');
    }
    if (!props.name || props.name.trim() === '') {
      throw new Error('User name cannot be empty');
    }
    if (!props.email || !User.isValidEmail(props.email)) {
      throw new Error(`Invalid email address: ${props.email}`);
    }

    this.id = props.id.trim();
    this.name = props.name.trim();
    this.email = props.email.trim().toLowerCase();
    this.createdAt = props.createdAt ?? new Date();
  }

  private static isValidEmail(email: string): boolean {
    const emailRegex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
    return emailRegex.test(email);
  }
}
