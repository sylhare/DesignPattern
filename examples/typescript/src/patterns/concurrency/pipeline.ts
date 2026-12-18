export type PipelineStage<TIn, TOut> = (input: TIn) => Promise<TOut> | TOut;

export class AsyncPipeline<TIn, TOut> {
  private readonly stages: Array<(input: unknown) => Promise<unknown> | unknown>;

  private constructor(stages: Array<(input: unknown) => Promise<unknown> | unknown>) {
    this.stages = stages;
  }

  static create<T>(): AsyncPipeline<T, T> {
    return new AsyncPipeline<T, T>([]);
  }

  pipe<TNext>(stage: PipelineStage<TOut, TNext>): AsyncPipeline<TIn, TNext> {
    return new AsyncPipeline<TIn, TNext>([
      ...this.stages,
      stage as (input: unknown) => Promise<unknown> | unknown,
    ]);
  }

  async process(input: TIn): Promise<TOut> {
    let current: unknown = input;
    for (const stage of this.stages) {
      current = await stage(current);
    }
    return current as TOut;
  }

  async processMany(inputs: TIn[]): Promise<TOut[]> {
    const results: TOut[] = [];
    for (const item of inputs) {
      results.push(await this.process(item));
    }
    return results;
  }
}
