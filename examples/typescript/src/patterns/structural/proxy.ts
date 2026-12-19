export interface DataFetcher {
  fetchData(query: string): string;
}

export class RealDataFetcher implements DataFetcher {
  public callCount: number = 0;

  fetchData(query: string): string {
    this.callCount++;
    return `result_for_${query}`;
  }
}

export class CachingDataFetcherProxy implements DataFetcher {
  private cache: Map<string, string> = new Map();

  constructor(private readonly realFetcher: RealDataFetcher) {}

  fetchData(query: string): string {
    if (this.cache.has(query)) {
      return this.cache.get(query)!;
    }
    const result = this.realFetcher.fetchData(query);
    this.cache.set(query, result);
    return result;
  }

  getCacheSize(): number {
    return this.cache.size;
  }

  clearCache(): void {
    this.cache.clear();
  }
}
