import {themes as prismThemes} from 'prism-react-renderer';
import type {Config} from '@docusaurus/types';
import type * as Preset from '@docusaurus/preset-classic';
import {remarkEscalidraw} from '@sylhare/docusaurus-plugin-escalidraw';
import rehypeRaw from 'rehype-raw';

const config: Config = {
  title: 'Design Patterns Reference',
  tagline: 'Multi-Language Idiomatic Patterns & Architectural Layouts',
  favicon: 'img/logo.svg',

  url: 'https://sylhare.github.io',
  baseUrl: '/DesignPattern/',
  organizationName: 'sylhare',
  projectName: 'DesignPattern',
  trailingSlash: false,

  onBrokenLinks: 'throw',
  markdown: {
    mermaid: true,
    hooks: {
      onBrokenMarkdownLinks: 'throw',
    },
  },
  themes: ['@docusaurus/theme-mermaid'],
  plugins: ['@sylhare/docusaurus-plugin-escalidraw'],

  presets: [
    [
      'classic',
      {
        docs: {
          sidebarPath: './sidebars.ts',
          editUrl: 'https://github.com/sylhare/DesignPattern/tree/master/docs/',
          beforeDefaultRemarkPlugins: [remarkEscalidraw],
          rehypePlugins: [
            [
              rehypeRaw,
              {
                passThrough: [
                  'mdxjsEsm',
                  'mdxJsxFlowElement',
                  'mdxJsxTextElement',
                  'mdxTextExpression',
                  'mdxFlowExpression',
                ],
              },
            ],
          ],
        },
        blog: false,
        theme: {
          customCss: './src/css/custom.css',
        },
      } satisfies Preset.Options,
    ],
  ],

  themeConfig: {
    colorMode: {
      defaultMode: 'dark',
      respectPrefersColorScheme: true,
    },
    navbar: {
      title: 'Design Patterns',
      logo: {
        alt: 'Design Patterns Hub Logo',
        src: 'img/logo.svg',
      },
      items: [
        {
          type: 'doc',
          docId: 'intro',
          position: 'left',
          label: 'Docs',
        },
        {
          to: '/docs/category/core-principles',
          label: 'Principles',
          position: 'left',
        },
        {
          to: '/docs/category/gof-design-patterns',
          label: 'Patterns',
          position: 'left',
        },
        {
          to: '/docs/category/pattern-synergies',
          label: 'Synergies',
          position: 'left',
        },
        {
          to: '/docs/category/architectural-layouts',
          label: 'Architectures',
          position: 'left',
        },
        {
          to: '/docs/category/ai-design-advisor',
          label: 'AI Advisor',
          position: 'left',
        },
        {
          href: 'https://github.com/sylhare/DesignPattern',
          label: 'GitHub',
          position: 'right',
        },
      ],
    },
    footer: {
      style: 'dark',
      links: [
        {
          title: 'Catalog',
          items: [
            {
              label: 'Introduction',
              to: '/docs/intro',
            },
            {
              label: 'Core Principles',
              to: '/docs/category/core-principles',
            },
            {
              label: 'GoF Patterns',
              to: '/docs/category/gof-design-patterns',
            },
            {
              label: 'Concurrency Patterns',
              to: '/docs/category/concurrency-patterns',
            },
          ],
        },
        {
          title: 'Deep Dives',
          items: [
            {
              label: 'Idiomatic Patterns',
              to: '/docs/category/idiomatic-language-patterns',
            },
            {
              label: 'Pattern Synergies',
              to: '/docs/category/pattern-synergies',
            },
            {
              label: 'Architectures',
              to: '/docs/category/architectural-layouts',
            },
            {
              label: 'AI Design Advisor',
              to: '/docs/category/ai-design-advisor',
            },
          ],
        },
        {
          title: 'Code & Community',
          items: [
            {
              label: 'GitHub Repository',
              href: 'https://github.com/sylhare/DesignPattern',
            },
          ],
        },
      ],
      copyright: `Copyright © ${new Date().getFullYear()} Design Patterns & Architecture Contributors. Built with Docusaurus.`,
    },
    prism: {
      theme: prismThemes.github,
      darkTheme: prismThemes.dracula,
      additionalLanguages: [
        'java',
        'kotlin',
        'rust',
        'python',
        'go',
        'bash',
        'json',
        'yaml',
        'toml',
      ],
    },
  } satisfies Preset.ThemeConfig,
};

export default config;
