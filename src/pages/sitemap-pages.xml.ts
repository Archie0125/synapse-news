import { SITE } from '../data/site';
import { CATEGORIES } from '../lib/categories';
import { renderUrlset, xmlResponse, type SitemapEntry } from '../lib/sitemap';
import models from '../data/models.json';

export const prerender = true;

export async function GET() {
  const entries: SitemapEntry[] = [
    { loc: `${SITE.url}/en/`, changefreq: 'daily', priority: 0.9 },
    { loc: `${SITE.url}/zh/`, changefreq: 'daily', priority: 0.9 },
    ...CATEGORIES.flatMap((c): SitemapEntry[] => [
      { loc: `${SITE.url}/en/${c.slug}/`, changefreq: 'daily', priority: 0.8 },
      { loc: `${SITE.url}/zh/${c.slug}/`, changefreq: 'daily', priority: 0.8 },
    ]),
    { loc: `${SITE.url}/en/weekly/`, changefreq: 'weekly', priority: 0.8 },
    { loc: `${SITE.url}/zh/weekly/`, changefreq: 'weekly', priority: 0.8 },
    { loc: `${SITE.url}/en/models/`, lastmod: models.data_date, changefreq: 'daily', priority: 0.8 },
    { loc: `${SITE.url}/zh/models/`, lastmod: models.data_date, changefreq: 'daily', priority: 0.8 },
    ...['about', 'privacy', 'corrections'].flatMap((page): SitemapEntry[] => [
      { loc: `${SITE.url}/en/${page}/`, changefreq: 'yearly', priority: 0.3 },
      { loc: `${SITE.url}/zh/${page}/`, changefreq: 'yearly', priority: 0.3 },
    ]),
  ];

  return xmlResponse(renderUrlset(entries));
}
