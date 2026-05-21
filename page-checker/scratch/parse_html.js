const fs = require('fs');
const path = require('path');

const filePath = process.argv[2];
if (!filePath) {
    console.error('No file path provided');
    process.exit(1);
}

const html = fs.readFileSync(filePath, 'utf8');

// Simple regex extraction
const title = html.match(/<title>(.*?)<\/title>/i)?.[1] || 'Not found';
const description = html.match(/<meta\s+name="description"\s+content="(.*?)"/i)?.[1] || 'Not found';
const h1 = html.match(/<h1.*?>(.*?)<\/h1>/i)?.[1] || 'Not found';
const canonical = html.match(/<link\s+(?:[^>]*?)rel="canonical"\s+href="([^"]*)"/i)?.[1] || 'Not found';
const hreflang = [...html.matchAll(/<link\s+(?:[^>]*?)hreflang="([^"]*)"/gi)].map(m => m[1]);

console.log('--- META INFO ---');
console.log('TITLE:', title);
console.log('DESCRIPTION:', description);
console.log('CANONICAL:', canonical);
console.log('HREFLANG:', hreflang);
console.log('H1:', h1);

console.log('\n--- HEADINGS ---');
const h2s = [...html.matchAll(/<h2.*?>(.*?)<\/h2>/gi)].map(m => m[1].replace(/<[^>]*>/g, '').trim());
console.log('H2s:', h2s);

const h3s = [...html.matchAll(/<h3.*?>(.*?)<\/h3>/gi)].map(m => m[1].replace(/<[^>]*>/g, '').trim());
console.log('H3s:', h3s);

console.log('\n--- CONTENT ---');
const bodyText = html.match(/<body.*?>([\s\S]*)<\/body>/i)?.[1] || '';
const cleanText = bodyText.replace(/<script[\s\S]*?<\/script>/gi, '').replace(/<style[\s\S]*?<\/style>/gi, '').replace(/<[^>]*>/g, ' ');
const wordCount = cleanText.split(/\s+/).filter(w => w.length > 0).length;
console.log('Approximate Word Count:', wordCount);

const gutenberg = html.includes('<!-- wp:') ? 'Found' : 'Not found';
const faqMarkup = html.includes('<details') && html.includes('<summary') ? 'Found' : 'Not found';
console.log('Gutenberg comments:', gutenberg);
console.log('FAQ <details>/<summary>:', faqMarkup);

console.log('\n--- LINKS ---');
const linkMatches = [...html.matchAll(/<a\s+(?:[^>]*?)href="([^"]*)"(?:[^>]*?)>((?:.|\n)*?)<\/a>/gi)];
const internalLinks = linkMatches.filter(m => m[1].startsWith('/') || m[1].includes('papernest.it'));
console.log('Internal links count:', internalLinks.length);
const allAnchors = internalLinks.map(m => m[2].replace(/<[^>]*>/g, '').trim()).filter(a => a.length > 0);
console.log('Sample anchor texts:', allAnchors.slice(0, 10));

const lowerHtml = html.toLowerCase();
const relatedPos1 = lowerHtml.indexOf('scopri i contatti di altri');
const relatedPos2 = lowerHtml.indexOf('articoli correlati');
const relatedPos3 = lowerHtml.indexOf('potrebbero interessarti');
const relatedPos4 = lowerHtml.indexOf('leggi anche');
const positions = [relatedPos1, relatedPos2, relatedPos3, relatedPos4].filter(p => p !== -1);
const relatedPos = positions.length > 0 ? Math.min(...positions) : html.length;

const badAnchors = [];
for (const m of internalLinks) {
    const text = m[2].replace(/<[^>]*>/g, '').trim().toLowerCase();
    const isBadText = text.includes('clicca') || text.includes('scopri di') || text === 'voltura' || text === 'subentro' || text.includes('leggi');
    if (isBadText && m.index < relatedPos) {
        badAnchors.push(text);
    }
}

if (badAnchors.length > 0) {
    console.log('WARNING: Found bad anchor texts (e.g. "clicca qui", "voltura", "leggi l\'articolo"):', [...new Set(badAnchors)].slice(0, 5));
}

console.log('\n--- IMAGES ---');
const images = [...html.matchAll(/<img\s+(?:[^>]*?)alt="([^"]*)"/gi)].map(m => m[1]);
console.log('Images count:', images.length);
console.log('Sample alt texts:', images.slice(0, 10));

console.log('\n--- COMPONENTS ---');
const cta = html.includes('ppn-cta') ? 'Found' : 'Not found';
const deal = html.includes('ppn-deal') ? 'Found' : 'Not found';
const callout = html.includes('ppn-callout') ? 'Found' : 'Not found';
console.log('ppn-cta:', cta);
console.log('ppn-deal:', deal);
console.log('ppn-callout:', callout);

const ctaPos = html.indexOf('<ppn-cta-block-double');
if (ctaPos !== -1) {
    if (relatedPos !== html.length) {
        if (ctaPos > relatedPos) {
            console.log('WARNING: <ppn-cta-block-double> is positioned AFTER the related articles section!');
        } else {
            console.log('OK: <ppn-cta-block-double> is positioned before the related articles section.');
        }
    } else {
        console.log('OK: <ppn-cta-block-double> found.');
    }
} else {
    console.log('OK: <ppn-cta-block-double> non presente (non è più considerato un errore bloccante).');
}

console.log('\n--- STRUCTURED DATA ---');
const ldJson = [...html.matchAll(/<script type="application\/ld\+json">(.*?)<\/script>/gi)].map(m => m[1]);
console.log('LD+JSON count:', ldJson.length);

