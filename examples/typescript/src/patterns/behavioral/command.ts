export interface Command {
  execute(): void;
  undo(): void;
}

export class TextDocument {
  private content: string = '';

  append(text: string): void {
    this.content += text;
  }

  deleteEnd(length: number): void {
    this.content = this.content.slice(0, Math.max(0, this.content.length - length));
  }

  getText(): string {
    return this.content;
  }

  clear(): void {
    this.content = '';
  }
}

export class AppendTextCommand implements Command {
  constructor(
    private readonly document: TextDocument,
    private readonly textToAppend: string
  ) {}

  execute(): void {
    this.document.append(this.textToAppend);
  }

  undo(): void {
    this.document.deleteEnd(this.textToAppend.length);
  }
}

export class CommandHistory {
  private executedCommands: Command[] = [];

  executeCommand(command: Command): void {
    command.execute();
    this.executedCommands.push(command);
  }

  undo(): boolean {
    const cmd = this.executedCommands.pop();
    if (!cmd) {
      return false;
    }
    cmd.undo();
    return true;
  }

  get historyLength(): number {
    return this.executedCommands.length;
  }
}
