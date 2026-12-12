import { OrderState, DraftState, OrderStatus, OrderContext } from './order-state.js';

export interface OrderItem {
  id: string;
  name: string;
  price: number;
  quantity: number;
}

export class Order implements OrderContext {
  public totalPrice: number = 0;
  private _state: OrderState = new DraftState();

  constructor(
    public readonly id: string,
    public readonly customerEmail: string,
    public readonly items: OrderItem[]
  ) {}

  public get subtotal(): number {
    return this.items.reduce((sum, item) => sum + item.price * item.quantity, 0);
  }

  public get state(): OrderState {
    return this._state;
  }

  public get status(): OrderStatus {
    return this._state.status;
  }

  public setState(state: OrderState): void {
    this._state = state;
  }

  public getState(): OrderState {
    return this._state;
  }

  public pay(): void {
    this._state.pay(this);
  }

  public ship(): void {
    this._state.ship(this);
  }

  public cancel(): void {
    this._state.cancel(this);
  }
}

export class OrderBuilder {
  private id: string = '';
  private customerEmail: string = '';
  private items: OrderItem[] = [];

  public withId(id: string): this {
    this.id = id;
    return this;
  }

  public withCustomerEmail(email: string): this {
    this.customerEmail = email;
    return this;
  }

  public addItem(item: OrderItem): this;
  public addItem(id: string, name: string, price: number, quantity: number): this;
  public addItem(
    idOrItem: string | OrderItem,
    name?: string,
    price?: number,
    quantity?: number
  ): this {
    if (typeof idOrItem === 'object') {
      this.validateItem(idOrItem);
      this.items.push({ ...idOrItem });
    } else {
      const item: OrderItem = {
        id: idOrItem,
        name: name ?? '',
        price: price ?? 0,
        quantity: quantity ?? 1,
      };
      this.validateItem(item);
      this.items.push(item);
    }
    return this;
  }

  private validateItem(item: OrderItem): void {
    if (!item.id || item.id.trim() === '') {
      throw new Error('Item ID cannot be empty');
    }
    if (!item.name || item.name.trim() === '') {
      throw new Error('Item name cannot be empty');
    }
    if (item.price < 0) {
      throw new Error('Item price cannot be negative');
    }
    if (item.quantity <= 0) {
      throw new Error('Item quantity must be greater than zero');
    }
  }

  public build(): Order {
    if (!this.id || this.id.trim() === '') {
      throw new Error('Order ID cannot be empty');
    }
    if (!this.customerEmail || !this.customerEmail.includes('@')) {
      throw new Error(`Invalid customer email: ${this.customerEmail}`);
    }
    if (this.items.length === 0) {
      throw new Error('Order must contain at least one item');
    }
    return new Order(this.id, this.customerEmail, [...this.items]);
  }
}
