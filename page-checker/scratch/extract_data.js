const fs = require('fs');
const path = require('path');

const filePath = process.argv[2];
if (!filePath) {
    console.error('No file path provided');
    process.exit(1);
}

const html = fs.readFileSync(filePath, 'utf8');

// Extraction helpers
const extractTag = (regex, targetHtml = html) => {
    const match = targetHtml.match(regex);
    return match ? match[1].trim() : 'Not found';
};

const extractAllTags = (regex, targetHtml = html) => {
    return [...targetHtml.matchAll(regex)].map(m => m[1].replace(/<[^>]*>/g, '').trim());
};

const title = extractTag(/<title>(.*?)<\/title>/i);
const description = extractTag(/<meta\s+name="description"\s+content="(.*?)"/i);
const canonical = extractTag(/<link\s+rel="canonical"\s+href="(.*?)"/i);
const h1 = extractTag(/<h1.*?>(.*?)<\/h1>/i);

const h2s = extractAllTags(/<h2.*?>(.*?)<\/h2>/gi);
const h3s = extractAllTags(/<h3.*?>(.*?)<\/h3>/gi);
const h4s = extractAllTags(/<h4.*?>(.*?)<\/h4>/gi);

// Visible text extraction (basic)
const bodyMatch = html.match(/<main.*?>([\s\S]*)<\/main>/i) || html.match(/<body.*?>([\s\S]*)<\/body>/i);
const bodyHtml = bodyMatch ? bodyMatch[1] : '';
const cleanText = bodyHtml
    .replace(/<script[\s\S]*?<\/script>/gi, '')
    .replace(/<style[\s\S]*?<\/style>/gi, '')
    .replace(/<[^>]*>/g, ' ')
    .replace(/\s+/g, ' ')
    .trim();

// Internal body links
const linkMatches = [...bodyHtml.matchAll(/<a\s+(?:[^>]*?)href="([^"]*)"(?:[^>]*?)>([\s\S]*?)<\/a>/gi)];
const internalInBody = linkMatches
    .filter(m => {
        const href = m[1];
        // Filter out nav/footer/breadcrumb by looking at parent classes if possible, 
        // but since we extracted from <main> or <body>, we'll manually check for typical sidebars/footers
        return (href.startsWith('/') || href.includes('papernest.it')) && 
               !href.includes('tel:') && !href.includes('mailto:');
    })
    .map(m => ({
        href: m[1],
        anchor: m[2].replace(/<[^>]*>/g, '').trim(),
        context: "" // Will be handled better if needed
    }));

// CTA extraction
const ctaTests = [
    ...extractAllTags(/<button.*?>([\s\S]*?)<\/button>/gi, bodyHtml),
    ...linkMatches.filter(m => m[0].includes('btn') || m[0].includes('cta') || m[0].includes('button')).map(m => m[2].replace(/<[^>]*>/g, '').trim())
];
const phones = [...bodyHtml.matchAll(/(?:\+39|0\d)\s?\d{2,3}\s?\d{2,3}\s?\d{2,4}/g)].map(m => m[0]);

// Images
const images = [...bodyHtml.matchAll(/<img\s+(?:[^>]*?)alt="([^"]*)"/gi)].map(m => m[1]);

const data = {
    meta: { title, description, canonical, h1 },
    headings: { h2s, h3s, h4s },
    wordCount: cleanText.split(' ').length,
    text: cleanText,
    links: internalInBody,
    ctas: [...new Set(ctaTests)].filter(t => t.length > 0),
    phones: [...new Set(phones)],
    images: images
};

fs.writeFileSync('extraction_result.json', JSON.stringify(data, null, 2));
console.log('Extraction complete. Data saved to extraction_result.json');
console.log('Word count:', data.wordCount);
console.log('H2 count:', h2s.length);
console.log('Link count:', internalInBody.length);
