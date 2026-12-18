import { describe, it, expect } from 'vitest';
import {
  EmailNotificationCreator,
  SMSNotificationCreator,
  PushNotificationCreator,
  HttpRequestBuilder,
  AppConfig,
  DocumentPrototype,
  LegacyStripeService,
  StripePaymentAdapter,
  FileNode,
  DirectoryNode,
  BaseMessageSender,
  TimestampDecorator,
  EncryptionDecorator,
  MediaConverterFacade,
  RealDataFetcher,
  CachingDataFetcherProxy,
  AuthenticationHandler,
  RateLimitHandler,
  PayloadValidationHandler,
  TextDocument,
  AppendTextCommand,
  CommandHistory,
  ItemCollection,
  Observable,
  TrafficLight,
  StandardShippingStrategy,
  ExpressShippingStrategy,
  OvernightShippingStrategy,
  ShippingCostCalculator,
  WorkerPool,
  AsyncPipeline,
} from '../../src/patterns/index.js';

describe('TypeScript GoF & Concurrency Patterns', () => {
  describe('Creational Patterns', () => {
    it('Factory Method: creates and sends notifications correctly', () => {
      const emailCreator = new EmailNotificationCreator();
      const smsCreator = new SMSNotificationCreator();
      const pushCreator = new PushNotificationCreator();

      expect(emailCreator.notify('Hello Email')).toBe('[Email] Sent: Hello Email');
      expect(smsCreator.notify('Hello SMS')).toBe('[SMS] Sent: Hello SMS');
      expect(pushCreator.notify('Hello Push')).toBe('[Push] Sent: Hello Push');
    });

    it('Builder: constructs HttpRequest with fluent API and validates invariants', () => {
      const request = new HttpRequestBuilder()
        .setUrl('https://api.example.com/v1/resource')
        .setMethod('POST')
        .addHeader('Content-Type', 'application/json')
        .addHeader('Authorization', 'Bearer token123')
        .setBody(JSON.stringify({ name: 'Alice' }))
        .setTimeout(3000)
        .build();

      expect(request.url).toBe('https://api.example.com/v1/resource');
      expect(request.method).toBe('POST');
      expect(request.headers['Content-Type']).toBe('application/json');
      expect(request.headers['Authorization']).toBe('Bearer token123');
      expect(request.body).toBe('{"name":"Alice"}');
      expect(request.timeout).toBe(3000);

      expect(() => new HttpRequestBuilder().build()).toThrow('URL is required to build HttpRequest');
    });

    it('Singleton: provides a single global instance of AppConfig', () => {
      AppConfig.resetInstance();
      const config1 = AppConfig.getInstance();
      const config2 = AppConfig.getInstance();

      expect(config1).toBe(config2);

      config1.set('theme', 'dark');
      expect(config2.get('theme')).toBe('dark');
      expect(config1.has('theme')).toBe(true);

      config2.clear();
      expect(config1.get('theme')).toBeUndefined();
    });

    it('Prototype: performs deep copy of DocumentPrototype', () => {
      const original = new DocumentPrototype(
        'Doc Title',
        'Doc Body',
        ['typescript', 'gof'],
        { author: 'Developer', revision: 1 }
      );

      const clone = original.clone();
      expect(clone.title).toBe(original.title);
      expect(clone.content).toBe(original.content);
      expect(clone.tags).toEqual(original.tags);

      // Verify deep clone isolation
      clone.tags.push('patterns');
      (clone.metadata as { revision: number }).revision = 2;

      expect(original.tags).toEqual(['typescript', 'gof']);
      expect((original.metadata as { revision: number }).revision).toBe(1);
    });
  });

  describe('Structural Patterns', () => {
    it('Adapter: adapts LegacyStripeService to PaymentProcessor interface', () => {
      const stripeService = new LegacyStripeService();
      const adapter = new StripePaymentAdapter(stripeService);

      const result = adapter.pay(49.99);
      expect(result).toBe('Charged 4999 cents via LegacyStripeService');
    });

    it('Composite: computes recursive directory size', () => {
      const root = new DirectoryNode('root');
      const docs = new DirectoryNode('docs');
      const file1 = new FileNode('readme.txt', 120);
      const file2 = new FileNode('manual.pdf', 800);
      const file3 = new FileNode('root.config', 50);

      docs.add(file1).add(file2);
      root.add(docs).add(file3);

      expect(docs.getSize()).toBe(920);
      expect(root.getSize()).toBe(970);

      docs.remove(file1);
      expect(docs.getSize()).toBe(800);
      expect(root.getSize()).toBe(850);
    });

    it('Decorator: dynamically layers timestamp and encryption on message sender', () => {
      const baseSender = new BaseMessageSender();
      const timestamped = new TimestampDecorator(baseSender);
      const encryptedAndTimestamped = new EncryptionDecorator(timestamped);

      const raw = baseSender.send('Hello World');
      expect(raw).toBe('Hello World');

      const tsResult = timestamped.send('Hello World');
      expect(tsResult).toBe('[2026-01-01T00:00:00Z] Hello World');

      const encResult = encryptedAndTimestamped.send('Hello World');
      const expectedEncoded = Buffer.from('[2026-01-01T00:00:00Z] Hello World').toString('base64');
      expect(encResult).toBe(`ENCRYPTED:${expectedEncoded}`);
    });

    it('Facade: simplifies complex media conversion subsystems', () => {
      const facade = new MediaConverterFacade();
      const output = facade.convert('holiday.mov', 'mp4');

      expect(output).toBe('encoded_media[mp4](decoded_frames_from_holiday.mov,audio_stream_from_holiday.mov)');
    });

    it('Proxy: caches expensive data retrieval calls', () => {
      const realFetcher = new RealDataFetcher();
      const proxy = new CachingDataFetcherProxy(realFetcher);

      expect(proxy.fetchData('user:101')).toBe('result_for_user:101');
      expect(realFetcher.callCount).toBe(1);

      // Subsequent call hits cache
      expect(proxy.fetchData('user:101')).toBe('result_for_user:101');
      expect(realFetcher.callCount).toBe(1);

      // Different query triggers real fetch
      expect(proxy.fetchData('user:202')).toBe('result_for_user:202');
      expect(realFetcher.callCount).toBe(2);
      expect(proxy.getCacheSize()).toBe(2);
    });
  });

  describe('Behavioral Patterns', () => {
    it('Chain of Responsibility: passes request down the pipeline or halts', () => {
      const auth = new AuthenticationHandler();
      const rateLimit = new RateLimitHandler(5);
      const validator = new PayloadValidationHandler();

      auth.setNext(rateLimit).setNext(validator);

      // Unauthorized
      expect(auth.handle({ requestCount: 1, body: 'data' })).toBe('FAIL: Unauthorized');

      // Rate limit exceeded
      expect(auth.handle({ token: 'valid-token', requestCount: 10, body: 'data' })).toBe('FAIL: Rate limit exceeded');

      // Missing body
      expect(auth.handle({ token: 'valid-token', requestCount: 2, body: '' })).toBe('FAIL: Missing body');

      // Success
      expect(auth.handle({ token: 'valid-token', requestCount: 2, body: 'good payload' })).toBe('OK: Request processed successfully');
    });

    it('Command: executes actions and supports undo history', () => {
      const doc = new TextDocument();
      const history = new CommandHistory();

      const cmd1 = new AppendTextCommand(doc, 'Hello');
      const cmd2 = new AppendTextCommand(doc, ' World');

      history.executeCommand(cmd1);
      expect(doc.getText()).toBe('Hello');

      history.executeCommand(cmd2);
      expect(doc.getText()).toBe('Hello World');

      expect(history.undo()).toBe(true);
      expect(doc.getText()).toBe('Hello');

      expect(history.undo()).toBe(true);
      expect(doc.getText()).toBe('');

      expect(history.undo()).toBe(false);
    });

    it('Iterator: sequentially traverses item collection', () => {
      const collection = new ItemCollection<string>();
      collection.add('Alpha').add('Beta').add('Gamma');

      const iterator = collection.createIterator();
      const collected: string[] = [];

      while (iterator.hasNext()) {
        const item = iterator.next();
        if (item) collected.push(item);
      }

      expect(collected).toEqual(['Alpha', 'Beta', 'Gamma']);
      expect(iterator.hasNext()).toBe(false);
      expect(iterator.next()).toBeNull();
    });

    it('Observer: notifies multiple listeners on state changes', () => {
      const subject = new Observable<string>();
      const events1: string[] = [];
      const events2: string[] = [];

      const obs1 = { update: (data: string) => events1.push(data) };
      const obs2 = { update: (data: string) => events2.push(data) };

      subject.subscribe(obs1);
      subject.subscribe(obs2);

      subject.notify('Event 1');
      expect(events1).toEqual(['Event 1']);
      expect(events2).toEqual(['Event 1']);

      subject.unsubscribe(obs1);
      subject.notify('Event 2');
      expect(events1).toEqual(['Event 1']);
      expect(events2).toEqual(['Event 1', 'Event 2']);
    });

    it('State: transitions traffic light sequentially', () => {
      const light = new TrafficLight();
      expect(light.getState().name).toBe('RED');

      expect(light.change()).toBe('Changed from RED to GREEN');
      expect(light.getState().name).toBe('GREEN');

      expect(light.change()).toBe('Changed from GREEN to YELLOW');
      expect(light.getState().name).toBe('YELLOW');

      expect(light.change()).toBe('Changed from YELLOW to RED');
      expect(light.getState().name).toBe('RED');
    });

    it('Strategy: selects appropriate shipping calculation at runtime', () => {
      const standard = new StandardShippingStrategy();
      const express = new ExpressShippingStrategy();
      const overnight = new OvernightShippingStrategy();

      const calculator = new ShippingCostCalculator(standard);
      expect(calculator.calculateCost(10)).toBe(15.0);

      calculator.setStrategy(express);
      expect(calculator.calculateCost(10)).toBe(30.0);

      calculator.setStrategy(overnight);
      expect(calculator.calculateCost(10)).toBe(75.0);
    });
  });

  describe('Concurrency Patterns', () => {
    it('Worker Pool: limits concurrent tasks and completes all jobs', async () => {
      const pool = new WorkerPool(2);
      let maxActiveObserved = 0;
      let activeCount = 0;

      const items = [1, 2, 3, 4, 5];
      const results = await pool.runAll(items, async (item) => {
        activeCount++;
        maxActiveObserved = Math.max(maxActiveObserved, activeCount);
        await new Promise((res) => setTimeout(res, 20));
        activeCount--;
        return item * 2;
      });

      expect(results).toEqual([2, 4, 6, 8, 10]);
      expect(maxActiveObserved).toBeLessThanOrEqual(2);
    });

    it('Async Pipeline: chains transformation stages sequentially', async () => {
      const pipeline = AsyncPipeline.create<number>()
        .pipe((n) => n + 1)
        .pipe(async (n) => n * 3)
        .pipe((n) => `Value: ${n}`);

      const singleResult = await pipeline.process(5);
      expect(singleResult).toBe('Value: 18');

      const batchResults = await pipeline.processMany([1, 2, 3]);
      expect(batchResults).toEqual(['Value: 6', 'Value: 9', 'Value: 12']);
    });
  });
});
