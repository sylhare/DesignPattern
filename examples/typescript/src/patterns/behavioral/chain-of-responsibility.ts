export interface HttpRequestContext {
  token?: string;
  requestCount: number;
  body?: string;
}

export interface RequestHandler {
  setNext(handler: RequestHandler): RequestHandler;
  handle(request: HttpRequestContext): string;
}

export abstract class BaseRequestHandler implements RequestHandler {
  private nextHandler: RequestHandler | null = null;

  setNext(handler: RequestHandler): RequestHandler {
    this.nextHandler = handler;
    return handler;
  }

  handle(request: HttpRequestContext): string {
    if (this.nextHandler) {
      return this.nextHandler.handle(request);
    }
    return 'OK: Request processed successfully';
  }
}

export class AuthenticationHandler extends BaseRequestHandler {
  handle(request: HttpRequestContext): string {
    if (!request.token || request.token !== 'valid-token') {
      return 'FAIL: Unauthorized';
    }
    return super.handle(request);
  }
}

export class RateLimitHandler extends BaseRequestHandler {
  private maxRequests: number;

  constructor(maxRequests: number = 10) {
    super();
    this.maxRequests = maxRequests;
  }

  handle(request: HttpRequestContext): string {
    if (request.requestCount > this.maxRequests) {
      return 'FAIL: Rate limit exceeded';
    }
    return super.handle(request);
  }
}

export class PayloadValidationHandler extends BaseRequestHandler {
  handle(request: HttpRequestContext): string {
    if (!request.body || request.body.trim() === '') {
      return 'FAIL: Missing body';
    }
    return super.handle(request);
  }
}
