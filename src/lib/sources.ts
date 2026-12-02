// A source link to a site's front page (https://www.semianalysis.com) points at no particular report,
// so it must not be presented as the source of a specific claim.
export function isHomepageUrl(url: string): boolean {
  try {
    const u = new URL(url);
    return (u.pathname === '/' || u.pathname === '') && !u.search;
  } catch {
    return false;
  }
}
