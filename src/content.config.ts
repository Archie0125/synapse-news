import { z, defineCollection } from 'astro:content';
import { glob } from 'astro/loaders';

const articles = defineCollection({
  loader: glob({ pattern: '**/*.md', base: './src/content/articles' }),
  schema: z.object({
    title: z.string().max(200),
    summary: z.string().max(1000),
    category: z.enum(['ai-ml', 'startups', 'products', 'policy', 'industry', 'developer-tools', 'hardware']),
    publishedAt: z.coerce.date(),
    featured: z.boolean().default(false),
    trending: z.boolean().default(false),
    sources: z.array(z.object({
      name: z.string(),
      url: z.string(),
    })).default([]),
    relatedSlugs: z.array(z.string()).default([]),
    tags: z.array(z.string()).default([]),
    type: z.enum(['news', 'analysis']).default('news'),
    lang: z.enum(['en', 'zh']).default('en'),
    // Only pipeline output that passed the editorial gate may bypass the
    // legacy production cutoff. Existing local preview drafts stay private.
    safeForPublic: z.boolean().default(false),
    // Independent of safeForPublic: the page still builds (200, linkable from
    // relatedSlugs) but gets robots noindex and is left out of every sitemap.
    noindex: z.boolean().default(false),
    // Optional — pipeline doesn't emit these yet; present articles still validate
    modifiedAt: z.coerce.date().optional(),
    faqs: z.array(z.object({
      question: z.string(),
      answer: z.string(),
    })).default([]),
  }),
});

export const collections = { articles };
