import type {SidebarsConfig} from '@docusaurus/plugin-content-docs';

const sidebars: SidebarsConfig = {
  tutorialSidebar: [
    {
      type: 'doc',
      id: 'intro',
      label: 'Introduction',
    },
    {
      type: 'category',
      label: '1. Core Principles',
      link: {
        type: 'generated-index',
        title: 'Core Principles',
        description: 'Foundational design principles: SOLID, Law of Demeter, and Code Reduction.',
        slug: '/category/core-principles',
      },
      items: [
        {
          type: 'category',
          label: 'SOLID Principles',
          link: {
            type: 'generated-index',
            title: 'SOLID Principles',
            slug: '/category/solid-principles',
          },
          items: ['principles/solid'],
        },
        {
          type: 'category',
          label: 'Law of Demeter',
          link: {
            type: 'generated-index',
            title: 'Law of Demeter',
            slug: '/category/law-of-demeter',
          },
          items: ['principles/law-of-demeter'],
        },
        {
          type: 'category',
          label: 'Code Reduction',
          link: {
            type: 'generated-index',
            title: 'Code Reduction',
            slug: '/category/code-reduction',
          },
          items: ['principles/code-reduction-yagni'],
        },
      ],
    },
    {
      type: 'category',
      label: '2. GoF Design Patterns',
      link: {
        type: 'generated-index',
        title: 'GoF Design Patterns',
        description: 'Classic Gang of Four (GoF) patterns categorized by Creational, Structural, and Behavioral scopes.',
        slug: '/category/gof-design-patterns',
      },
      items: [
        {
          type: 'category',
          label: 'Creational Patterns',
          link: {
            type: 'generated-index',
            title: 'Creational Patterns',
            slug: '/category/creational-patterns',
          },
          items: [
            'patterns/creational/abstract-factory',
            'patterns/creational/builder',
            'patterns/creational/factory-method',
            'patterns/creational/prototype',
            'patterns/creational/singleton',
          ],
        },
        {
          type: 'category',
          label: 'Structural Patterns',
          link: {
            type: 'generated-index',
            title: 'Structural Patterns',
            slug: '/category/structural-patterns',
          },
          items: [
            'patterns/structural/adapter',
            'patterns/structural/bridge',
            'patterns/structural/composite',
            'patterns/structural/decorator',
            'patterns/structural/facade',
            'patterns/structural/flyweight',
            'patterns/structural/proxy',
          ],
        },
        {
          type: 'category',
          label: 'Behavioral Patterns',
          link: {
            type: 'generated-index',
            title: 'Behavioral Patterns',
            slug: '/category/behavioral-patterns',
          },
          items: [
            'patterns/behavioral/chain-of-responsibility',
            'patterns/behavioral/command',
            'patterns/behavioral/interpreter',
            'patterns/behavioral/iterator',
            'patterns/behavioral/mediator',
            'patterns/behavioral/memento',
            'patterns/behavioral/observer',
            'patterns/behavioral/state',
            'patterns/behavioral/strategy',
            'patterns/behavioral/template-method',
            'patterns/behavioral/visitor',
          ],
        },
      ],
    },
    {
      type: 'category',
      label: '3. Concurrency Patterns',
      link: {
        type: 'generated-index',
        title: 'Concurrency Patterns',
        description: 'Thread safety, async/await, worker pools, reactive streams, and actors across polyglot runtimes.',
        slug: '/category/concurrency-patterns',
      },
      items: [
        'patterns/concurrency/active-object',
        'patterns/concurrency/pipeline',
        'patterns/concurrency/producer-consumer',
        'patterns/concurrency/read-write-lock',
        'patterns/concurrency/worker-pool',
      ],
    },
    {
      type: 'category',
      label: '4. Idiomatic Language Patterns',
      link: {
        type: 'generated-index',
        title: 'Idiomatic Language Patterns',
        description: 'Language-specific idioms and paradigms across TypeScript, React, Go, Java, Kotlin, Rust, and Python.',
        slug: '/category/idiomatic-language-patterns',
      },
      items: [
        {
          type: 'category',
          label: 'TypeScript',
          link: {
            type: 'generated-index',
            title: 'TypeScript Idiomatic Patterns',
            slug: '/category/idioms-typescript',
          },
          items: ['idiomatic/typescript'],
        },
        {
          type: 'category',
          label: 'React',
          link: {
            type: 'generated-index',
            title: 'React Design Patterns',
            slug: '/category/idioms-react',
          },
          items: ['idiomatic/react'],
        },
        {
          type: 'category',
          label: 'Go',
          link: {
            type: 'generated-index',
            title: 'Go Idiomatic Patterns',
            slug: '/category/idioms-go',
          },
          items: ['idiomatic/go'],
        },
        {
          type: 'category',
          label: 'Java',
          link: {
            type: 'generated-index',
            title: 'Java Modern Patterns',
            slug: '/category/idioms-java',
          },
          items: ['idiomatic/java'],
        },
        {
          type: 'category',
          label: 'Kotlin',
          link: {
            type: 'generated-index',
            title: 'Kotlin Idiomatic Patterns',
            slug: '/category/idioms-kotlin',
          },
          items: ['idiomatic/kotlin'],
        },
        {
          type: 'category',
          label: 'Rust',
          link: {
            type: 'generated-index',
            title: 'Rust Idiomatic Patterns',
            slug: '/category/idioms-rust',
          },
          items: ['idiomatic/rust'],
        },
        {
          type: 'category',
          label: 'Python',
          link: {
            type: 'generated-index',
            title: 'Python Idiomatic Patterns',
            slug: '/category/idioms-python',
          },
          items: ['idiomatic/python'],
        },
      ],
    },
    {
      type: 'category',
      label: '5. Pattern Synergies',
      link: {
        type: 'generated-index',
        title: 'Pattern Synergies',
        description: 'Compound real-world patterns: Order Fulfillment Engine, Processing Pipelines, and Event-Driven systems.',
        slug: '/category/pattern-synergies',
      },
      items: ['synergies/order-fulfillment-engine'],
    },
    {
      type: 'category',
      label: '6. Architectural Layouts',
      link: {
        type: 'generated-index',
        title: 'Architectural Layouts',
        description: 'System architectural patterns: Hexagonal (Ports & Adapters), MVC, and Domain-Driven Design (DDD).',
        slug: '/category/architectural-layouts',
      },
      items: [
        {
          type: 'category',
          label: 'Hexagonal Architecture',
          link: {
            type: 'generated-index',
            title: 'Hexagonal Architecture',
            slug: '/category/hexagonal-architecture',
          },
          items: ['architectures/hexagonal-ports-adapters'],
        },
        {
          type: 'category',
          label: 'Model-View-Controller (MVC)',
          link: {
            type: 'generated-index',
            title: 'MVC Architecture',
            slug: '/category/mvc-architecture',
          },
          items: ['architectures/mvc'],
        },
        {
          type: 'category',
          label: 'Domain-Driven Design (DDD)',
          link: {
            type: 'generated-index',
            title: 'Domain-Driven Design',
            slug: '/category/ddd-architecture',
          },
          items: ['architectures/ddd-sample-slice'],
        },
      ],
    },
    {
      type: 'category',
      label: '7. AI Design Advisor',
      link: {
        type: 'generated-index',
        title: 'AI Design Advisor',
        description: 'Interactive decision tree and trade-off analyzer for design pattern selection.',
        slug: '/category/ai-design-advisor',
      },
      items: [
        'advisor-skill/index',
        'advisor-skill/smell-to-pattern-matrix',
      ],
    },
  ],
};

export default sidebars;
