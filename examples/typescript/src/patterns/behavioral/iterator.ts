export interface CustomIterator<T> {
  hasNext(): boolean;
  next(): T | null;
  current(): T | null;
}

export interface Aggregate<T> {
  createIterator(): CustomIterator<T>;
}

export class ArrayIterator<T> implements CustomIterator<T> {
  private index: number = 0;

  constructor(private readonly items: T[]) {}

  hasNext(): boolean {
    return this.index < this.items.length;
  }

  next(): T | null {
    if (this.hasNext()) {
      const item = this.items[this.index];
      this.index++;
      return item;
    }
    return null;
  }

  current(): T | null {
    if (this.index >= 0 && this.index < this.items.length) {
      return this.items[this.index];
    }
    return null;
  }
}

export class ItemCollection<T> implements Aggregate<T> {
  private readonly items: T[] = [];

  add(item: T): this {
    this.items.push(item);
    return this;
  }

  get count(): number {
    return this.items.length;
  }

  createIterator(): CustomIterator<T> {
    return new ArrayIterator([...this.items]);
  }
}
