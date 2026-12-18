import asyncio
import base64

import pytest
from design_patterns.patterns.behavioral import (
    AppendTextCommand,
    AuthenticationHandler,
    CommandHistory,
    ExpressShippingStrategy,
    HttpRequestContext,
    ItemCollection,
    Observable,
    Observer,
    OvernightShippingStrategy,
    PayloadValidationHandler,
    RateLimitHandler,
    ShippingCostCalculator,
    StandardShippingStrategy,
    TextDocument,
    TrafficLight,
)
from design_patterns.patterns.concurrency import AsyncPipeline, WorkerPool
from design_patterns.patterns.creational import (
    AppConfig,
    DocumentPrototype,
    EmailNotificationCreator,
    HttpRequestBuilder,
    PushNotificationCreator,
    SMSNotificationCreator,
)
from design_patterns.patterns.structural import (
    BaseMessageSender,
    CachingDataFetcherProxy,
    DirectoryNode,
    EncryptionDecorator,
    FileNode,
    LegacyStripeService,
    MediaConverterFacade,
    RealDataFetcher,
    StripePaymentAdapter,
    TimestampDecorator,
)


class TestCreationalPatterns:
    def test_factory_method(self) -> None:
        email_creator = EmailNotificationCreator()
        sms_creator = SMSNotificationCreator()
        push_creator = PushNotificationCreator()

        assert email_creator.notify("Hello") == "[Email] Sent: Hello"
        assert sms_creator.notify("Hello") == "[SMS] Sent: Hello"
        assert push_creator.notify("Hello") == "[Push] Sent: Hello"

    def test_builder(self) -> None:
        request = (
            HttpRequestBuilder()
            .set_url("https://api.example.com/data")
            .set_method("post")
            .add_header("Authorization", "Bearer xyz")
            .set_body('{"key": "value"}')
            .set_timeout(10.0)
            .build()
        )

        assert request.url == "https://api.example.com/data"
        assert request.method == "POST"
        assert request.headers == {"Authorization": "Bearer xyz"}
        assert request.body == '{"key": "value"}'
        assert request.timeout == 10.0

        with pytest.raises(ValueError, match="URL is required"):
            HttpRequestBuilder().build()

    def test_singleton(self) -> None:
        AppConfig.reset_instance()
        config1 = AppConfig.get_instance()
        config2 = AppConfig.get_instance()

        assert config1 is config2

        config1.set("env", "production")
        assert config2.get("env") == "production"
        assert config1.has("env") is True

        config2.clear()
        assert config1.get("env") is None

    def test_prototype(self) -> None:
        original = DocumentPrototype(
            title="Design Patterns",
            content="GoF in Python",
            tags=["python", "oop"],
            metadata={"version": 1, "published": False},
        )
        cloned = original.clone()

        assert cloned.title == original.title
        assert cloned.content == original.content
        assert cloned.tags == original.tags
        assert cloned.metadata == original.metadata

        # Modify clone to ensure deep copy isolation
        cloned.tags.append("concurrency")
        cloned.metadata["version"] = 2

        assert original.tags == ["python", "oop"]
        assert original.metadata["version"] == 1


class TestStructuralPatterns:
    def test_adapter(self) -> None:
        stripe = LegacyStripeService()
        adapter = StripePaymentAdapter(stripe)

        result = adapter.pay(25.50)
        assert result == "Charged 2550 cents via LegacyStripeService"

    def test_composite(self) -> None:
        root = DirectoryNode("root")
        sub_dir = DirectoryNode("subdir")
        file1 = FileNode("file1.txt", 100)
        file2 = FileNode("file2.txt", 300)
        file3 = FileNode("file3.txt", 50)

        sub_dir.add(file1).add(file2)
        root.add(sub_dir).add(file3)

        assert sub_dir.get_size() == 400
        assert root.get_size() == 450

        sub_dir.remove(file1)
        assert sub_dir.get_size() == 300
        assert root.get_size() == 350

    def test_decorator(self) -> None:
        base = BaseMessageSender()
        timestamped = TimestampDecorator(base)
        encrypted = EncryptionDecorator(timestamped)

        assert base.send("Hello") == "Hello"
        assert timestamped.send("Hello") == "[2026-01-01T00:00:00Z] Hello"

        expected_b64 = base64.b64encode(b"[2026-01-01T00:00:00Z] Hello").decode("utf-8")
        assert encrypted.send("Hello") == f"ENCRYPTED:{expected_b64}"

    def test_facade(self) -> None:
        facade = MediaConverterFacade()
        result = facade.convert("video.avi", "mp4")
        assert result == "encoded_media[mp4](decoded_frames_from_video.avi,audio_stream_from_video.avi)"

    def test_proxy(self) -> None:
        real = RealDataFetcher()
        proxy = CachingDataFetcherProxy(real)

        assert proxy.fetch_data("q1") == "result_for_q1"
        assert real.call_count == 1

        # Cache hit
        assert proxy.fetch_data("q1") == "result_for_q1"
        assert real.call_count == 1

        # Cache miss
        assert proxy.fetch_data("q2") == "result_for_q2"
        assert real.call_count == 2
        assert proxy.get_cache_size() == 2


class TestBehavioralPatterns:
    def test_chain_of_responsibility(self) -> None:
        auth = AuthenticationHandler()
        rate_limit = RateLimitHandler(max_requests=5)
        validator = PayloadValidationHandler()

        auth.set_next(rate_limit).set_next(validator)

        # Unauthorized
        assert auth.handle(HttpRequestContext(request_count=1, body="data")) == "FAIL: Unauthorized"

        # Rate limit exceeded
        assert auth.handle(HttpRequestContext(token="valid-token", request_count=6, body="data")) == "FAIL: Rate limit exceeded"

        # Missing body
        assert auth.handle(HttpRequestContext(token="valid-token", request_count=2, body="")) == "FAIL: Missing body"

        # Success
        assert auth.handle(HttpRequestContext(token="valid-token", request_count=2, body="payload")) == "OK: Request processed successfully"

    def test_command(self) -> None:
        doc = TextDocument()
        history = CommandHistory()

        cmd1 = AppendTextCommand(doc, "First")
        cmd2 = AppendTextCommand(doc, " Second")

        history.execute_command(cmd1)
        assert doc.get_text() == "First"

        history.execute_command(cmd2)
        assert doc.get_text() == "First Second"

        assert history.undo() is True
        assert doc.get_text() == "First"

        assert history.undo() is True
        assert doc.get_text() == ""

        assert history.undo() is False

    def test_iterator(self) -> None:
        collection: ItemCollection[str] = ItemCollection()
        collection.add("A").add("B").add("C")

        it = collection.create_iterator()
        items = []
        while it.has_next():
            val = it.next()
            if val is not None:
                items.append(val)

        assert items == ["A", "B", "C"]
        assert it.has_next() is False
        assert it.next() is None

    def test_observer(self) -> None:
        subject: Observable[str] = Observable()
        events_1: list[str] = []
        events_2: list[str] = []

        class ListObserver(Observer[str]):
            def __init__(self, target_list: list[str]) -> None:
                self.target_list = target_list

            def update(self, data: str) -> None:
                self.target_list.append(data)

        obs1 = ListObserver(events_1)
        obs2 = ListObserver(events_2)

        subject.subscribe(obs1)
        subject.subscribe(obs2)
        assert subject.observer_count == 2

        subject.notify("msg1")
        assert events_1 == ["msg1"]
        assert events_2 == ["msg1"]

        subject.unsubscribe(obs1)
        assert subject.observer_count == 1

        subject.notify("msg2")
        assert events_1 == ["msg1"]
        assert events_2 == ["msg1", "msg2"]

    def test_state(self) -> None:
        light = TrafficLight()
        assert light.get_state().name == "RED"

        assert light.change() == "Changed from RED to GREEN"
        assert light.get_state().name == "GREEN"

        assert light.change() == "Changed from GREEN to YELLOW"
        assert light.get_state().name == "YELLOW"

        assert light.change() == "Changed from YELLOW to RED"
        assert light.get_state().name == "RED"

    def test_strategy(self) -> None:
        standard = StandardShippingStrategy()
        express = ExpressShippingStrategy()
        overnight = OvernightShippingStrategy()

        calc = ShippingCostCalculator(standard)
        assert calc.calculate_cost(10.0) == 15.0

        calc.set_strategy(express)
        assert calc.calculate_cost(10.0) == 30.0

        calc.set_strategy(overnight)
        assert calc.calculate_cost(10.0) == 75.0


class TestConcurrencyPatterns:
    @pytest.mark.anyio
    async def test_worker_pool(self) -> None:
        pool = WorkerPool(concurrency=2)
        active_counts: list[int] = []

        async def worker_task(item: int) -> int:
            active_counts.append(pool.active_workers)
            await asyncio.sleep(0.01)
            return item * 3

        items = [1, 2, 3, 4]
        results = await pool.run_all(items, worker_task)

        assert results == [3, 6, 9, 12]
        assert all(count <= 2 for count in active_counts)

    @pytest.mark.anyio
    async def test_async_pipeline(self) -> None:
        pipeline = (
            AsyncPipeline.create()
            .pipe(lambda x: x + 10)
            .pipe(lambda x: x * 2)
            .pipe(lambda x: f"Result: {x}")
        )

        single = await pipeline.process(5)
        assert single == "Result: 30"

        batch = await pipeline.process_many([1, 2, 3])
        assert batch == ["Result: 22", "Result: 24", "Result: 26"]
