export class AppConfig {
  private static instance: AppConfig | null = null;
  private settings: Map<string, string> = new Map();

  private constructor() {}

  public static getInstance(): AppConfig {
    if (!AppConfig.instance) {
      AppConfig.instance = new AppConfig();
    }
    return AppConfig.instance;
  }

  public static resetInstance(): void {
    AppConfig.instance = null;
  }

  public get(key: string): string | undefined {
    return this.settings.get(key);
  }

  public set(key: string, value: string): void {
    this.settings.set(key, value);
  }

  public has(key: string): boolean {
    return this.settings.has(key);
  }

  public clear(): void {
    this.settings.clear();
  }
}
