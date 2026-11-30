import { getCollection } from 'astro:content';

// The production site was last intentionally published through 2026-08-03.
// Later local-preview drafts are hidden unless the repaired publisher marks
// them safeForPublic after the editorial and source-link gates pass.
const LEGACY_PUBLIC_CUTOFF = Date.parse('2026-08-04T00:00:00.000Z');

export function isPublicArticle(article: {
  data: { publishedAt: Date; safeForPublic?: boolean };
}): boolean {
  return article.data.safeForPublic === true
    || article.data.publishedAt.getTime() < LEGACY_PUBLIC_CUTOFF;
}

export async function getPublicArticles() {
  const articles = await getCollection('articles');
  return articles.filter(isPublicArticle);
}

// Every sitemap lists only these; noindex articles keep their public page.
export async function getSitemapArticles() {
  const articles = await getPublicArticles();
  return articles.filter((a) => !a.data.noindex);
}

// Google News crawls articles published in the last ~2 days. Start the window at UTC midnight
// 2 days ago so midnight-timestamped articles are included. Taken once per build so the sitemap
// index and news-sitemap.xml agree even when a build runs across UTC midnight.
const NEWS_WINDOW_START = (() => {
  const start = new Date();
  start.setUTCHours(0, 0, 0, 0);
  start.setUTCDate(start.getUTCDate() - 2);
  return start.getTime();
})();

// What news-sitemap.xml lists, newest first. The sitemap index lists news-sitemap.xml only when
// this is non-empty: sitemap checkers (the a7 weekly report) treat a listed child sitemap with
// no <url> as broken, and it is empty on days nothing was published.
export async function getNewsSitemapArticles() {
  const articles = await getSitemapArticles();
  return articles
    // Weekly recaps are type 'analysis' and are not news; keep them out of Google News.
    .filter((a) => a.data.type === 'news' && a.data.publishedAt.getTime() >= NEWS_WINDOW_START)
    .sort((a, b) => b.data.publishedAt.getTime() - a.data.publishedAt.getTime());
}
