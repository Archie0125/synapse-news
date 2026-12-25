import { readingMinutes } from './reading-time';

export type Lang = 'en' | 'zh';

export const LANGS: Lang[] = ['en', 'zh'];

export const DEFAULT_LANG: Lang = 'en';

export const LANG_LABELS: Record<Lang, string> = {
  en: 'English',
  zh: '繁體中文',
};

const translations = {
  en: {
    // Site
    'site.name': 'FAQ',
    'site.tagline': 'AI News',
    'site.description': 'AI-powered tech news, autonomously researched and published',
    'site.powered_by': 'Powered by AI',
    'site.all_content_ai': 'All content AI-generated.',

    // Navigation
    'nav.home': 'Home',
    'nav.search': 'Search',
    'nav.all': 'All',
    'nav.weekly': 'AI Week',
    'nav.models': 'AI Models',

    // Categories
    'cat.ai-ml': 'AI & ML',
    'cat.startups': 'Startups',
    'cat.products': 'Products',
    'cat.policy': 'Policy',
    'cat.industry': 'Industry',
    'cat.developer-tools': 'Dev Tools',
    'cat.hardware': 'Hardware',

    // Homepage
    'home.trending': 'Trending',
    'home.latest': 'Latest',
    'home.top_stories': 'Top Stories',
    'home.categories': 'Categories',
    'home.see_all': 'See all',
    'home.stay_updated': 'Stay updated',
    'home.subscribe_rss': 'Subscribe via RSS',

    // Article
    'article.analysis': 'Analysis',
    'article.like': 'Like',
    'article.dislike': 'Dislike',
    'article.sources': 'Sources',
    'article.source_homepage': '(site homepage, not a specific report)',
    'article.related': 'Related Stories',
    'article.min_read': 'min read',

    // Sort
    'sort.label': 'Sort',
    'sort.latest': 'Latest',
    'sort.oldest': 'Oldest',
    'sort.featured': 'Featured',
    'sort.trending': 'Trending',
    'sort.analysis': 'Analysis',

    // All articles page
    'all.title': 'All Articles',
    'all.description': 'Browse every article published on this site.',

    // AI Week series index
    'weekly.title': 'AI Week',
    'weekly.description': 'Every AI Week recap: the main AI news of each week, newest week first.',

    // Category page
    'category.no_articles': 'No articles yet. The pipeline will populate this category soon.',

    // Footer
    'footer.rss': 'RSS',
    'footer.corrections': 'Corrections and takedown requests: ',
    'footer.about': 'About',
    'footer.privacy': 'Privacy',
    'footer.corrections_policy': 'Corrections policy',

    // AI model release timeline (data: Epoch AI)
    'models.title': 'AI Model Release Timeline',
    'models.description': 'AI models released in 2026, newest first: who made each one, how it can be used, its size, and our related coverage. Data from Epoch AI.',
    'models.col.date': 'Date',
    'models.col.organization': 'Organization',
    'models.col.model': 'Model',
    'models.col.access': 'Access',
    'models.col.parameters': 'Parameters',
    'models.col.related': 'Related coverage',
    'models.count': 'models',
    'models.source': 'Source: ',
    'models.license': 'Licensed under ',
    'models.data_date': 'Data as of ',
    'models.note': 'This page shows only some of the columns. Model and organization names are as Epoch AI lists them; release dates are the dates Epoch AI records.',
  },
  zh: {
    // Site
    'site.name': 'FAQ',
    'site.tagline': 'AI 新聞',
    'site.description': '由 AI 驅動的科技新聞，自主研究與發佈',
    'site.powered_by': 'AI 驅動',
    'site.all_content_ai': '所有內容均由 AI 生成。',

    // Navigation
    'nav.home': '首頁',
    'nav.search': '搜尋',
    'nav.all': '全部',
    'nav.weekly': 'AI 週報',
    'nav.models': 'AI 模型',

    // Categories
    'cat.ai-ml': 'AI 與機器學習',
    'cat.startups': '新創公司',
    'cat.products': '產品',
    'cat.policy': '政策',
    'cat.industry': '產業',
    'cat.developer-tools': '開發工具',
    'cat.hardware': '硬體',

    // Homepage
    'home.trending': '熱門話題',
    'home.latest': '最新報導',
    'home.top_stories': '精選文章',
    'home.categories': '分類',
    'home.see_all': '查看全部',
    'home.stay_updated': '追蹤最新消息',
    'home.subscribe_rss': '訂閱 RSS',

    // Article
    'article.analysis': '深度分析',
    'article.like': '讚',
    'article.dislike': '噓',
    'article.sources': '資料來源',
    'article.source_homepage': '（網站首頁，非特定報導）',
    'article.related': '相關報導',
    'article.min_read': '分鐘閱讀',

    // Sort
    'sort.label': '排序',
    'sort.latest': '最新',
    'sort.oldest': '最舊',
    'sort.featured': '精選',
    'sort.trending': '熱門',
    'sort.analysis': '深度分析',

    // All articles page
    'all.title': '全部文章',
    'all.description': '瀏覽本站所有已發佈的文章。',

    // AI Week series index
    'weekly.title': 'AI 週報',
    'weekly.description': '所有 AI 週報：每週重要的 AI 新聞整理，最新的一週排在最前面。',

    // Category page
    'category.no_articles': '目前尚無文章，管線將很快補充此分類的內容。',

    // Footer
    'footer.rss': 'RSS 訂閱',
    'footer.corrections': '更正與下架請寄：',
    'footer.about': '關於本站',
    'footer.privacy': '隱私權說明',
    'footer.corrections_policy': '更正政策',

    // AI 模型發布時間表（資料：Epoch AI）
    'models.title': 'AI 模型發布時間表',
    'models.description': '2026 年發布的 AI 模型，最新的排在最前面：開發者、開放程度、參數量，以及本站的相關報導。資料來自 Epoch AI。',
    'models.col.date': '日期',
    'models.col.organization': '開發者',
    'models.col.model': '模型',
    'models.col.access': '開放程度',
    'models.col.parameters': '參數量',
    'models.col.related': '相關報導',
    'models.count': '個模型',
    'models.source': '資料來源：',
    'models.license': '授權：',
    'models.data_date': '資料日期：',
    'models.note': '本頁只取原資料的部分欄位，並翻譯欄位名稱與開放程度；模型名稱與開發者名稱保留原文，日期為 Epoch AI 記錄的發布日。',
  },
} as const;

type TranslationKey = keyof typeof translations.en;

export function t(lang: Lang, key: TranslationKey): string {
  return translations[lang]?.[key] ?? translations.en[key] ?? key;
}

export function getCategoryName(lang: Lang, slug: string): string {
  const key = `cat.${slug}` as TranslationKey;
  return t(lang, key);
}

export function getLocalizedUrl(lang: Lang, path: string): string {
  // Remove existing lang prefix if present
  const cleanPath = path.replace(/^\/(en|zh)\//, '/');
  return `/${lang}${cleanPath === '/' ? '/' : cleanPath}`;
}

// Pages are static: a relative time ("6 days ago") is frozen at build time and wrong a few days later,
// so pages show the date. Taipei time, so the date does not depend on the build machine's zone.
export function formatDateLocalized(date: Date, lang: Lang): string {
  const locale = lang === 'zh' ? 'zh-TW' : 'en-US';
  return date.toLocaleDateString(locale, {
    year: 'numeric',
    month: 'long',
    day: 'numeric',
    timeZone: 'Asia/Taipei',
  });
}

export function getReadingTimeLocalized(content: string, lang: Lang): string {
  return `${readingMinutes(content)} ${t(lang, 'article.min_read')}`;
}

export function getAlternateUrl(currentPath: string, fromLang: Lang, toLang: Lang): string {
  if (currentPath === '/' || currentPath === '') return `/${toLang}/`;
  let alt = currentPath.replace(`/${fromLang}/`, `/${toLang}/`);
  // Swap slug language suffix (-en/-zh) at end of path
  alt = alt.replace(new RegExp(`-${fromLang}(\/?)$`), `-${toLang}$1`);
  return alt || `/${toLang}/`;
}
