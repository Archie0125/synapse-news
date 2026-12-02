// Chinese (and Japanese/Korean) has no spaces between words, so splitting on whitespace counts a whole
// paragraph as one word. Each of these characters counts as one word instead.
const CJK = /[\p{Script=Han}\p{Script=Hiragana}\p{Script=Katakana}\p{Script=Hangul}]/gu;
const HAS_LETTER_OR_DIGIT = /[\p{L}\p{N}]/u;

const ENGLISH_WORDS_PER_MINUTE = 230;
// The Chinese versions run about 1.5 characters per English word (median over 967 article pairs,
// 2026-12), so 350 characters a minute gives both versions of an article the same reading time.
const CJK_CHARS_PER_MINUTE = 350;

// Readers see a link's text, not its address, so markdown link and image targets and bare URLs are dropped
// before counting. Markdown marks need no stripping: a token without a letter or digit is not counted.
function visibleText(markdown: string): string {
  return markdown
    .replace(/(!?\[[^\]]*\])\([^)]*\)/g, '$1')
    .replace(/<https?:\/\/[^>]*>|https?:\/\/\S+/g, ' ');
}

function split(markdown: string): { cjk: number; words: number } {
  const text = visibleText(markdown);
  const cjk = text.match(CJK)?.length ?? 0;
  const words = text.replace(CJK, ' ').split(/\s+/).filter((w) => HAS_LETTER_OR_DIGIT.test(w)).length;
  return { cjk, words };
}

export function countWords(text: string): number {
  const { cjk, words } = split(text);
  return cjk + words;
}

export function readingMinutes(text: string): number {
  const { cjk, words } = split(text);
  return Math.max(1, Math.round(words / ENGLISH_WORDS_PER_MINUTE + cjk / CJK_CHARS_PER_MINUTE));
}
