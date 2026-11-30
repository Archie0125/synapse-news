import { SITE } from '../data/site';
import { CATEGORIES } from '../lib/categories';
import { getNewsSitemapArticles, getPublicArticles } from '../lib/articles';
import { renderSitemapIndex, xmlResponse } from '../lib/sitemap';

export const prerender = true;

export async function GET() {
  const articles = await getPublicArticles();
  const news = await getNewsSitemapArticles();

  const lastmodByCategory: Record<string, string> = {};
  let globalLastmod: string | undefined;
  for (const a of articles) {
    const iso = a.data.publishedAt.toISOString();
    const cat = a.data.category;
    if (!lastmodByCategory[cat] || iso > lastmodByCategory[cat]) {
      lastmodByCategory[cat] = iso;
    }
    if (!globalLastmod || iso > globalLastmod) {
      globalLastmod = iso;
    }
  }

  const sitemaps = [
    { loc: `${SITE.url}/sitemap-pages.xml`, lastmod: globalLastmod },
    ...CATEGORIES.map((c) => ({
      loc: `${SITE.url}/sitemap-${c.slug}.xml`,
      lastmod: lastmodByCategory[c.slug],
    })),
    // An empty child sitemap reads as broken (see getNewsSitemapArticles); robots.txt still declares it.
    ...(news.length > 0 ? [{ loc: `${SITE.url}/news-sitemap.xml`, lastmod: globalLastmod }] : []),
  ];

  return xmlResponse(renderSitemapIndex(sitemaps));
}
