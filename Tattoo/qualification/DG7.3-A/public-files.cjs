// Approved v0.5 public inputs shared by the pinned baseline and the working-tree preview.
const works = Array.from({length: 15}, (_, i) => `assets/gallery/work-${String(i+1).padStart(2, '0')}.jpg`);
const allowed = new Set([...works, 'index.html', 'gallery.html', 'styles.css', 'fonts.css', 'script.js',
  'smoke-loader.js', 'assets/branding/nash-wordmark.svg', 'assets/branding/skull-logo2.png',
  'assets/decorative/hero-blackwork.webp', 'assets/decorative/oxblood-rose.webp',
  'assets/decorative/preloader.gif', 'assets/photography/artist-process.jpg',
  'assets/photography/artist-portrait.jpg', 'assets/photography/artist-achievements.jpg',
  'fonts/brand.ttf', 'fonts/barlowcondensed-0.woff2', 'fonts/cormorantgaramond-0.woff2',
  'fonts/cormorantgaramond-1.woff2', 'fonts/inter-0.woff2', 'fonts/inter-1.woff2',
  'fonts/unifrakturmaguntia-0.woff2']);
const types = {html:'text/html', css:'text/css', js:'text/javascript', svg:'image/svg+xml',
  png:'image/png', jpg:'image/jpeg', webp:'image/webp', gif:'image/gif', woff2:'font/woff2', ttf:'font/ttf'};
module.exports = { works, allowed, types };
