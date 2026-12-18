export type Task<T> = () => Promise<T>;

export class WorkerPool {
  private readonly concurrency: number;
  private runningWorkers: number = 0;
  private readonly queue: Array<() => void> = [];

  constructor(concurrency: number) {
    if (concurrency <= 0) {
      throw new Error('Concurrency must be greater than 0');
    }
    this.concurrency = concurrency;
  }

  get activeWorkers(): number {
    return this.runningWorkers;
  }

  get queueSize(): number {
    return this.queue.length;
  }

  async run<T>(task: Task<T>): Promise<T> {
    if (this.runningWorkers >= this.concurrency) {
      await new Promise<void>((resolve) => this.queue.push(resolve));
    }

    this.runningWorkers++;
    try {
      return await task();
    } finally {
      this.runningWorkers--;
      const next = this.queue.shift();
      if (next) {
        next();
      }
    }
  }

  async runAll<T, R>(items: T[], fn: (item: T) => Promise<R>): Promise<R[]> {
    return Promise.all(items.map((item) => this.run(() => fn(item))));
  }
}
