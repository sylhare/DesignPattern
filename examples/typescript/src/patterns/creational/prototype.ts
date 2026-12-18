export interface Cloneable<T> {
  clone(): T;
}

export class DocumentPrototype implements Cloneable<DocumentPrototype> {
  constructor(
    public title: string,
    public content: string,
    public tags: string[] = [],
    public metadata: Record<string, unknown> = {}
  ) {}

  clone(): DocumentPrototype {
    return new DocumentPrototype(
      this.title,
      this.content,
      [...this.tags],
      JSON.parse(JSON.stringify(this.metadata))
    );
  }
}
