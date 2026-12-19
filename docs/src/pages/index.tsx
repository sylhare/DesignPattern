import React from 'react';
import Link from '@docusaurus/Link';
import useDocusaurusContext from '@docusaurus/useDocusaurusContext';
import Layout from '@theme/Layout';

interface FeatureItem {
  title: string;
  description: string;
  link: string;
  badge?: string;
  languages?: string[];
}

const FEATURES: FeatureItem[] = [
  {
    title: 'Core Principles',
    description:
      'SOLID, Law of Demeter, and Code Reduction fundamentals providing actionable constraints for resilient system design.',
    link: '/docs/category/core-principles',
    badge: 'Foundations',
  },
  {
    title: 'GoF Design Patterns',
    description:
      'Creational, Structural, and Behavioral patterns implemented across polyglot languages with real-world scenarios.',
    link: '/docs/category/gof-design-patterns',
    badge: 'Classic 23',
  },
  {
    title: 'Concurrency Patterns',
    description:
      'Thread pools, async pipelines, worker patterns, reactive streams, and mutex synchronization across modern runtimes.',
    link: '/docs/category/concurrency-patterns',
    badge: 'Multi-threaded',
  },
  {
    title: 'Idiomatic Language Patterns',
    description:
      'Zero-cost abstractions and idioms tailored to TypeScript, React, Go, Java, Kotlin, Rust, and Python.',
    link: '/docs/category/idiomatic-language-patterns',
    languages: ['TypeScript', 'React', 'Go', 'Java', 'Kotlin', 'Rust', 'Python'],
  },
  {
    title: 'Pattern Synergies',
    description:
      'End-to-end architectures combining multiple patterns: Order Fulfillment Engine, Processing Pipelines, and Event Hubs.',
    link: '/docs/category/pattern-synergies',
    badge: 'Compound',
  },
  {
    title: 'Architectural Layouts',
    description:
      'Hexagonal (Ports & Adapters), Model-View-Controller (MVC), and Domain-Driven Design (DDD) enterprise blueprints.',
    link: '/docs/category/architectural-layouts',
    badge: 'Systems',
  },
];

function HomepageHeader() {
  const {siteConfig} = useDocusaurusContext();
  return (
    <header className="hero heroBanner">
      <div className="container">
        <h1 className="heroTitle">{siteConfig.title}</h1>
        <p className="heroSubtitle">{siteConfig.tagline}</p>
        <div className="buttons">
          <Link
            className="button button--primary button--lg"
            to="/docs/intro">
            Get Started
          </Link>
          <Link
            className="button button--outline button--secondary button--lg"
            to="/docs/category/gof-design-patterns">
            Browse Patterns
          </Link>
          <Link
            className="button button--outline button--primary button--lg"
            href="https://github.com/sylhare/DesignPattern">
            GitHub
          </Link>
        </div>
      </div>
    </header>
  );
}

export default function Home(): React.JSX.Element {
  const {siteConfig} = useDocusaurusContext();
  return (
    <Layout
      title={siteConfig.title}
      description="Polyglot software design patterns and architectural layouts implemented across TypeScript, Go, Python, Java, Kotlin, and Rust.">
      <HomepageHeader />
      <main>
        <section className="featuresSection">
          <div className="container">
            <div className="row">
              {FEATURES.map((item, idx) => (
                <div key={idx} className="col col--4" style={{marginBottom: '1.5rem'}}>
                  <div className="featureCard">
                    <div style={{display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '0.5rem'}}>
                      <h3>{item.title}</h3>
                      {item.badge && (
                        <span className="badge badge--secondary">{item.badge}</span>
                      )}
                    </div>
                    <p>{item.description}</p>
                    {item.languages && (
                      <div className="languageBadges">
                        {item.languages.map((lang) => (
                          <span key={lang} className="languageBadge">
                            {lang}
                          </span>
                        ))}
                      </div>
                    )}
                    <div style={{marginTop: '1rem'}}>
                      <Link to={item.link} style={{fontWeight: 600}}>
                        Learn more &rarr;
                      </Link>
                    </div>
                  </div>
                </div>
              ))}
            </div>
          </div>
        </section>
      </main>
    </Layout>
  );
}
