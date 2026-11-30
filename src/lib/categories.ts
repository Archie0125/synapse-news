import type { Lang } from './i18n';

export type CategorySlug = 'ai-ml' | 'startups' | 'products' | 'policy' | 'industry' | 'developer-tools' | 'hardware';

export interface Category {
  slug: CategorySlug;
  name: string;
  color: string;
  description: Record<Lang, string>;
}

export const CATEGORIES: Category[] = [
  {
    slug: 'ai-ml', name: 'AI & ML', color: '#7C3AED',
    description: {
      en: 'AI and machine learning news and analysis: model releases, AI research, AI products and rules, plus the weekly AI Week recaps.',
      zh: 'AI 與機器學習的新聞與分析：模型發布、AI 研究、AI 產品與規範，以及每週的 AI 週報。',
    },
  },
  {
    slug: 'startups', name: 'Startups', color: '#F59E0B',
    description: {
      en: 'Startup news: funding rounds, acquisitions, shutdowns and founders across the tech industry, with links to the original sources.',
      zh: '新創公司新聞：募資、併購、收攤與創辦人動態，每篇附原始來源連結。',
    },
  },
  {
    slug: 'products', name: 'Products', color: '#10B981',
    description: {
      en: 'Consumer tech product news: launches, gadgets, games, apps and deals, with links to the original sources.',
      zh: '消費性科技產品新聞：新品發表、3C 裝置、遊戲、App 與優惠，每篇附原始來源連結。',
    },
  },
  {
    slug: 'policy', name: 'Policy', color: '#EF4444',
    description: {
      en: 'Tech policy news: regulation, courts, privacy, surveillance, export controls and digital rights, with links to the original sources.',
      zh: '科技政策新聞：法規、訴訟、隱私、監控、出口管制與數位權利，每篇附原始來源連結。',
    },
  },
  {
    slug: 'industry', name: 'Industry', color: '#3B82F6',
    description: {
      en: 'Tech industry news: big-company strategy, earnings, deals, outages and leadership changes, with links to the original sources.',
      zh: '科技產業新聞：大公司策略、財報、交易、服務中斷與經營層異動，每篇附原始來源連結。',
    },
  },
  {
    slug: 'developer-tools', name: 'Dev Tools', color: '#06B6D4',
    description: {
      en: 'Developer news: programming languages, frameworks, databases, cloud platforms and engineering practice, with links to the original sources.',
      zh: '開發者新聞：程式語言、框架、資料庫、雲端平台與工程實務，每篇附原始來源連結。',
    },
  },
  {
    slug: 'hardware', name: 'Hardware', color: '#F97316',
    description: {
      en: 'Hardware news: CPUs, GPUs, servers, memory, chips and supercomputers, with links to the original sources.',
      zh: '硬體新聞：CPU、GPU、伺服器、記憶體、晶片與超級電腦，每篇附原始來源連結。',
    },
  },
];

export function getCategoryBySlug(slug: string): Category {
  return CATEGORIES.find(c => c.slug === slug) ?? CATEGORIES[4]; // default to industry
}

export function getCategoryColor(slug: string): string {
  return getCategoryBySlug(slug).color;
}
