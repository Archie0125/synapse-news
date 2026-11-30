import { SITE } from '../data/site';
import { getNewsSitemapArticles } from '../lib/articles';

export const prerender = true;

function xmlEscape(s: string): string {
  return s
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;')
    .replace(/"/g, '&quot;')
    .replace(/'/g, '&apos;');
}

// Always built, even with no <url> (still a valid urlset): robots.txt declares this file directly,
// so it must not 404. Only the sitemap index leaves it out while it is empty.
export async function GET() {
  const recent = await getNewsSitemapArticles();

  const items = recent
    .map((a) => {
      const url = `${SITE.url}/${a.data.lang}/${a.data.category}/${a.id}/`;
      const language = a.data.lang === 'zh' ? 'zh-TW' : 'en';
      return `  <url>
    <loc>${xmlEscape(url)}</loc>
    <news:news>
      <news:publication>
        <news:name>${xmlEscape(SITE.name)}</news:name>
        <news:language>${language}</news:language>
      </news:publication>
      <news:publication_date>${a.data.publishedAt.toISOString()}</news:publication_date>
      <news:title>${xmlEscape(a.data.title)}</news:title>
    </news:news>
  </url>`;
    })
    .join('\n');

  const xml = `<?xml version="1.0" encoding="UTF-8"?>
<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9"
        xmlns:news="http://www.google.com/schemas/sitemap-news/0.9">
${items}
</urlset>
`;

  return new Response(xml, {
    headers: { 'Content-Type': 'application/xml; charset=UTF-8' },
  });
}
