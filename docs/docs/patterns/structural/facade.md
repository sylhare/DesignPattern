---
id: facade
title: Facade Pattern
sidebar_label: Facade
description: Structural pattern providing a simplified interface to a complex subsystem.
---

import Tabs from '@theme/Tabs';
import TabItem from '@theme/TabItem';

# Facade Pattern

The **Facade Pattern** is a structural design pattern that provides a simplified, higher-level interface to a complex set of classes, a framework, or a library subsystem.

---

## Problem Solved & Intent

### Real-World Analogy

Calling a hotel concierge to book a restaurant and airport taxi is a facade: you make one request to a single point of contact instead of coordinating separately with the restaurant, shuttle company, and billing desk. The underlying services remain independent, but you only deal with one simple interface.

Complex subsystems with dozens of interdependent classes (such as video encoders, payment orchestrators, or rendering engines) overwhelm client code. If clients must directly instantiate, configure, and sequence calls across multiple subsystem components, any internal refactoring breaks clients across the application.

The Facade pattern solves this by:
- Presenting a clean, minimal public entry point for common use cases.
- Encapsulating initialization orders, codec negotiation, and data conversions behind the facade.
- Allowing advanced clients to bypass the facade and access the underlying subsystems directly when necessary.

---

## Structural Diagram

```mermaid
classDiagram
    class MediaConverterFacade {
        -audioExtractor: AudioExtractor
        -videoDecoder: VideoDecoder
        -encoder: MediaEncoder
        +convert(filename: string, format: string) string
    }

    class AudioExtractor {
        +extractAudio(file: string) string
    }

    class VideoDecoder {
        +decodeVideo(file: string) string
    }

    class MediaEncoder {
        +encode(video: string, audio: string, format: string) string
    }

    MediaConverterFacade --> AudioExtractor : orchestrates
    MediaConverterFacade --> VideoDecoder : orchestrates
    MediaConverterFacade --> MediaEncoder : orchestrates
```

---

## When to Use & When NOT to Use

### When to Use
- When you need to provide a straightforward, easy-to-use interface to a complex subsystem.
- When structuring subsystems into layers; facades serve as the entry points for each subsystem level.
- When you want to decouple clients from numerous subsystem dependencies.

### When NOT to Use
- When the facade degenerates into an unmaintainable God Object that tries to anticipate every rare edge case.
- When the subsystem is already small, simple, and self-contained.

---

## Polyglot Reference Implementations

<Tabs groupId="language">
<TabItem value="typescript" label="TypeScript" default>

```typescript
export class MediaConverterFacade {
  constructor(
    private readonly audio = new AudioExtractor(),
    private readonly video = new VideoDecoder(),
    private readonly encoder = new MediaEncoder(),
  ) {}

  convert(filename: string, targetFormat: string): string {
    const a = this.audio.extractAudio(filename);
    const v = this.video.decodeVideo(filename);
    return this.encoder.encode(v, a, targetFormat);
  }
}
// ... AudioExtractor, VideoDecoder, and MediaEncoder subsystem classes
```

</TabItem>
<TabItem value="go" label="Go">

```go
type MediaConverterFacade struct {
	audio   *AudioExtractor
	video   *VideoDecoder
	encoder *MediaEncoder
}

func (m *MediaConverterFacade) Convert(filename, format string) string {
	a := m.audio.ExtractAudio(filename)
	v := m.video.DecodeVideo(filename)
	return m.encoder.Encode(v, a, format)
}
// ... NewMediaConverterFacade and subsystem types
```

</TabItem>
<TabItem value="python" label="Python">

```python
class MediaConverterFacade:
    def __init__(self) -> None:
        self._audio = AudioExtractor()
        self._video = VideoDecoder()
        self._encoder = MediaEncoder()

    def convert(self, filename: str, target_format: str) -> str:
        a = self._audio.extract_audio(filename)
        v = self._video.decode_video(filename)
        return self._encoder.encode(v, a, target_format)
# ... AudioExtractor, VideoDecoder, and MediaEncoder subsystem classes
```

</TabItem>
<TabItem value="rust" label="Rust">

```rust
pub struct MediaConverterFacade {
    audio: AudioExtractor,
    video: VideoDecoder,
    encoder: MediaEncoder,
}

impl MediaConverterFacade {
    pub fn convert(&self, filename: &str, format: &str) -> String {
        let a = self.audio.extract(filename);
        let v = self.video.decode(filename);
        self.encoder.encode(&v, &a, format)
    }
}
// ... MediaConverterFacade::new() and subsystem structs
```

</TabItem>
<TabItem value="java" label="Java">

```java
public class MediaConverterFacade {
    private final AudioExtractor audio = new AudioExtractor();
    private final VideoDecoder video = new VideoDecoder();
    private final MediaEncoder encoder = new MediaEncoder();

    public String convert(String filename, String format) {
        String a = audio.extractAudio(filename);
        String v = video.decodeVideo(filename);
        return encoder.encode(v, a, format);
    }
}
// ... AudioExtractor, VideoDecoder, and MediaEncoder subsystem classes
```

</TabItem>
<TabItem value="kotlin" label="Kotlin">

```kotlin
class MediaConverterFacade(
    private val audio: AudioExtractor = AudioExtractor(),
    private val video: VideoDecoder = VideoDecoder(),
    private val encoder: MediaEncoder = MediaEncoder(),
) {
    fun convert(filename: String, format: String): String {
        val a = audio.extractAudio(filename)
        val v = video.decodeVideo(filename)
        return encoder.encode(v, a, format)
    }
}
// ... AudioExtractor, VideoDecoder, and MediaEncoder subsystem classes
```

</TabItem>
</Tabs>

### Full Runnable Code

- **TypeScript**: [`typescript/src/patterns/structural/facade.ts`](https://github.com/sylhare/DesignPattern/blob/master/typescript/src/patterns/structural/facade.ts)
- **Go**: [`go/pkg/patterns/structural/facade.go`](https://github.com/sylhare/DesignPattern/blob/master/go/pkg/patterns/structural/facade.go)
- **Python**: [`python/src/design_patterns/patterns/structural/facade.py`](https://github.com/sylhare/DesignPattern/blob/master/python/src/design_patterns/patterns/structural/facade.py)
- **Rust**: [`rust/src/patterns/structural/facade.rs`](https://github.com/sylhare/DesignPattern/blob/master/rust/src/patterns/structural/facade.rs)
- **Java**: [`DrawMaker.java`](https://github.com/sylhare/DesignPattern/blob/master/Pattern/src/pattern/structural/facade/DrawMaker.java), [`OrderFulfillmentFacade.java`](https://github.com/sylhare/DesignPattern/blob/master/java/src/main/java/com/designpattern/synergies/order_fulfillment/OrderFulfillmentFacade.java)
- **Kotlin**: [`OrderFulfillmentFacade.kt`](https://github.com/sylhare/DesignPattern/blob/master/kotlin/src/main/kotlin/com/designpattern/synergies/order_fulfillment/OrderFulfillmentFacade.kt)

---

## Further Reading & References

- [Refactoring.Guru: Facade](https://refactoring.guru/design-patterns/facade)
- Gamma, Helm, Johnson, Vlissides (1994), *Design Patterns*, pp. 185-193.
- [SLF4J Manual](https://www.slf4j.org/manual.html) (a logging facade over multiple backend frameworks)
