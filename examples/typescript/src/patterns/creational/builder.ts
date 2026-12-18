export interface HttpRequest {
  url: string;
  method: string;
  headers: Record<string, string>;
  body?: string;
  timeout: number;
}

export class HttpRequestBuilder {
  private url?: string;
  private method: string = 'GET';
  private headers: Record<string, string> = {};
  private body?: string;
  private timeout: number = 5000;

  setUrl(url: string): this {
    this.url = url;
    return this;
  }

  setMethod(method: 'GET' | 'POST' | 'PUT' | 'DELETE' | 'PATCH'): this {
    this.method = method;
    return this;
  }

  addHeader(key: string, value: string): this {
    this.headers[key] = value;
    return this;
  }

  setBody(body: string): this {
    this.body = body;
    return this;
  }

  setTimeout(timeout: number): this {
    this.timeout = timeout;
    return this;
  }

  build(): HttpRequest {
    if (!this.url || this.url.trim() === '') {
      throw new Error('URL is required to build HttpRequest');
    }
    return {
      url: this.url,
      method: this.method,
      headers: { ...this.headers },
      body: this.body,
      timeout: this.timeout,
    };
  }
}
