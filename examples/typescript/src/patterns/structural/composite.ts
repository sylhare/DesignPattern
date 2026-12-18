export interface FileSystemNode {
  getName(): string;
  getSize(): number;
}

export class FileNode implements FileSystemNode {
  constructor(
    private readonly name: string,
    private readonly size: number
  ) {}

  getName(): string {
    return this.name;
  }

  getSize(): number {
    return this.size;
  }
}

export class DirectoryNode implements FileSystemNode {
  private readonly children: FileSystemNode[] = [];

  constructor(private readonly name: string) {}

  getName(): string {
    return this.name;
  }

  add(child: FileSystemNode): this {
    this.children.push(child);
    return this;
  }

  remove(child: FileSystemNode): this {
    const index = this.children.indexOf(child);
    if (index !== -1) {
      this.children.splice(index, 1);
    }
    return this;
  }

  getChildren(): readonly FileSystemNode[] {
    return this.children;
  }

  getSize(): number {
    return this.children.reduce((total, child) => total + child.getSize(), 0);
  }
}
