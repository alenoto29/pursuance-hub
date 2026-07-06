const fs = require("fs");
const {
  Document, Packer, Paragraph, TextRun, AlignmentType, HeadingLevel,
  LevelFormat, BorderStyle, Footer, PageNumber, TabStopType, TabStopPosition
} = require("docx");

const PRIMARY = "5A52FF";
const INK = "000000";
const BODY = "63697F";
const RULE = "ECECF2";

const bodyRun = (text, opts = {}) => new TextRun({ text, font: "Arial", size: 22, color: opts.bold ? INK : BODY, bold: !!opts.bold, italics: !!opts.italics });
const boldInline = (text) => new TextRun({ text, font: "Arial", size: 22, color: INK, bold: true });

function para(children, opts = {}) {
  return new Paragraph({ spacing: { after: 160, ...(opts.spacing || {}) }, children });
}

function bodyPara(text) {
  return para([bodyRun(text)]);
}

function noteBox(lines) {
  // indented, italic, left-border paragraph to act as a callout
  return new Paragraph({
    indent: { left: 360 },
    border: { left: { style: BorderStyle.SINGLE, size: 12, color: PRIMARY, space: 8 } },
    spacing: { before: 80, after: 200 },
    children: lines,
  });
}

function bullet(text) {
  return new Paragraph({
    numbering: { reference: "bullets", level: 0 },
    spacing: { after: 100 },
    children: [bodyRun(text)],
  });
}

const doc = new Document({
  numbering: {
    config: [
      {
        reference: "bullets",
        levels: [{ level: 0, format: LevelFormat.BULLET, text: "•", alignment: AlignmentType.LEFT,
          style: { paragraph: { indent: { left: 720, hanging: 360 } } } }],
      },
    ],
  },
  styles: {
    default: { document: { run: { font: "Arial", size: 22, color: BODY } } },
    paragraphStyles: [
      {
        id: "Heading1", name: "Heading 1", basedOn: "Normal", next: "Normal", quickFormat: true,
        run: { size: 34, bold: true, font: "Arial", color: INK },
        paragraph: { spacing: { before: 60, after: 240 }, outlineLevel: 0 },
      },
      {
        id: "Heading2", name: "Heading 2", basedOn: "Normal", next: "Normal", quickFormat: true,
        run: { size: 26, bold: true, font: "Arial", color: PRIMARY },
        paragraph: { spacing: { before: 360, after: 140 }, outlineLevel: 1,
          border: { bottom: { style: BorderStyle.SINGLE, size: 4, color: RULE, space: 4 } } },
      },
    ],
  },
  sections: [{
    properties: {
      page: {
        size: { width: 12240, height: 15840 },
        margin: { top: 1440, right: 1440, bottom: 1440, left: 1440 },
      },
    },
    footers: {
      default: new Footer({
        children: [new Paragraph({
          alignment: AlignmentType.RIGHT,
          children: [
            new TextRun({ text: "papernest — internal note · page ", font: "Arial", size: 16, color: BODY }),
            new TextRun({ children: [PageNumber.CURRENT], font: "Arial", size: 16, color: BODY }),
          ],
        })],
      }),
    },
    children: [
      // Title
      new Paragraph({
        spacing: { after: 60 },
        children: [new TextRun({ text: "AppsFlyer Attribution Flow", font: "Arial", size: 40, bold: true, color: INK })],
      }),
      new Paragraph({
        spacing: { after: 260 },
        children: [new TextRun({ text: "Google Ads × Android — technical walkthrough", font: "Arial", size: 26, bold: true, color: PRIMARY })],
      }),

      // Scope note
      noteBox([bodyRun("Scope: this note covers only the Google Ads campaigns → Android installs case, as walked through step by step in this session. Other combinations — iOS (SKAdNetwork, IDFA/ATT, gbraid, on-device measurement), other ad networks (Meta, TikTok, etc.), and owned channels (OneLink, email, SMS) — follow analogous but distinct mechanics and will be covered in a separate note.", { italics: true })]),

      // 1
      new Paragraph({ heading: HeadingLevel.HEADING_2, children: [new TextRun({ text: "1. The ad click (Google Ads side)", color: PRIMARY, bold: true, size: 26, font: "Arial" })] }),
      bodyPara("The user sees and taps a Google Ads app campaign ad (Search, YouTube, Discover, or Display). Google's own ad-serving infrastructure logs the click internally, tied to the device's advertising ID (GAID) — Google already has access to this device-level identifier at click time, independent of the app being advertised. Google also generates a click identifier (gclid) for this specific click."),

      // 2
      new Paragraph({ heading: HeadingLevel.HEADING_2, children: [new TextRun({ text: "2. The referrer written to Google Play", color: PRIMARY, bold: true, size: 26, font: "Arial" })] }),
      bodyPara("As part of redirecting the user to the Play Store listing, Google Ads appends an encrypted referrer string to the Play Store URL. This referrer mainly carries the gclid and campaign-related parameters. Google Play caches this string locally on the device, tied to the app package being installed."),
      noteBox([bodyRun("What's actually inside the referrer beyond gclid is not fully public — Google does not document it in detail, precisely because it's meant to be opaque to anyone but Google (anti-fraud / anti click-injection). It is not confirmed that the raw device ID is embedded in this string; the device-ID based matching described in step 4 happens through a separate channel.", { italics: true })]),
      bodyPara("For a genuinely organic install (user found the app via Play Store search, no ad involved), the referrer instead contains a plain “utm_source=google-play&utm_medium=organic”, with nothing to attribute."),

      // 3
      new Paragraph({ heading: HeadingLevel.HEADING_2, children: [new TextRun({ text: "3. Install & first launch — what the SDK reads locally", color: PRIMARY, bold: true, size: 26, font: "Arial" })] }),
      bodyPara("At first launch, the AppsFlyer SDK performs two independent, local, on-device reads. Neither one requires a network call to Google:"),
      bullet("The device's GAID, read directly through Google Play Services’ AdvertisingIdClient API — the SDK already has local access to it; nothing is “received back” from anyone."),
      bullet("The referrer string cached by Google Play, read through the (local, on-device) Install Referrer API — a simple lookup of whatever was stored for that package, no device ID needs to be passed to retrieve it."),
      bodyPara("The SDK also generates the AppsFlyer ID (af_id) at this point — independent of any attribution outcome. It's simply a unique identifier for this install on this device, and it exists whether the install ends up attributed to Google Ads, to another source, or to nothing at all (organic)."),

      // 4
      new Paragraph({ heading: HeadingLevel.HEADING_2, children: [new TextRun({ text: "4. The attribution request — AppsFlyer server ↔ Google server", color: PRIMARY, bold: true, size: 26, font: "Arial" })] }),
      bodyPara("This is the step most easily mis-modeled: the on-device SDK never talks directly to a Google Ads API. It only sends what it collected locally (af_id, GAID, referrer string) to AppsFlyer's own servers. It's AppsFlyer's backend that then queries Google — through the dedicated Link ID integration set up between the two companies — asking whether Google has a matching click for this install."),
      bullet("Primary signal: the device ID (GAID). This is the main, default matching key. AppsFlyer sends it to Google, and Google compares it against its own internal click log (built when it served the original ad on that same device)."),
      bullet("Fallback signal: the gclid extracted from the referrer — used only when the GAID isn't available. (This is the reverse of a common assumption: the device ID is the default path, not the exception.)"),
      bodyPara("Google replies with a claim: a positive claim (campaign, campaign ID, ad group, ad/creative ID, network type, and — for Search only — keyword) or no claim at all. The claim can be deterministic (ID match) or non-deterministic / probabilistic (via Google's on-device measurement modeling, used when no device ID is available)."),
      bodyPara("AppsFlyer then runs this claim through its own attribution waterfall, comparing it against claims from other networks and other attribution links, to decide the final source. If Google's claim wins, the af_id gets tagged as attributed to that Google Ads campaign / ad group."),

      // 5
      new Paragraph({ heading: HeadingLevel.HEADING_2, children: [new TextRun({ text: "5. Login → Customer User ID mapping", color: PRIMARY, bold: true, size: 26, font: "Arial" })] }),
      bodyPara("Once the user logs into the app, the app calls the AppsFlyer SDK method setCustomerUserId(), passing your own internal user identifier (here: ppn_id) as the customer_user_id (CUID). From that moment, every event the SDK sends to AppsFlyer includes both af_id and customer_user_id together, and AppsFlyer's backend stores the pairing. Every future raw data export includes both fields, enabling a direct join with your CRM / BI systems."),
      noteBox([bodyRun("Events that happened before login (install, early anonymous sessions) only carry af_id, not yet the CUID — there's no retroactive backfill. But since af_id stays constant for the life of the install, once you know which CUID that af_id was later tied to, you can still reconstruct the full pre-login history by filtering raw data on that af_id.", { italics: true })]),

      // 6
      new Paragraph({ heading: HeadingLevel.HEADING_2, children: [new TextRun({ text: "6. Enriching data with CRM attributes via the S2S Events API", color: PRIMARY, bold: true, size: 26, font: "Arial" })] }),
      bodyPara("Your backend can send events directly to AppsFlyer's Server-to-Server (S2S) Events API, attaching any CRM-derived data (predicted LTV, plan tier, churn risk, etc.) as custom event parameters. The only mandatory identifier is af_id; customer_user_id and any custom fields are optional additions."),
      bodyPara("Important nuance: what you can send to AppsFlyer is not the same as what ultimately reaches Google Ads via postback (next section) — the ad network's own conversion schema is much narrower than AppsFlyer's event model."),

      // 7
      new Paragraph({ heading: HeadingLevel.HEADING_2, children: [new TextRun({ text: "7. Postback to Google Ads", color: PRIMARY, bold: true, size: 26, font: "Arial" })] }),
      bodyPara("For any in-app event you choose to forward — install, session_start, purchase, or a custom event enriched with CRM data — the postback to Google Ads travels through the same Link ID channel used for install attribution, not the public Google Ads API. (The public Google Ads API's Offline Conversion Import service, keyed on gclid, is reserved for web / PC / console conversions — a separate flow, out of scope here.)"),
      bodyPara("Access to the Link ID mechanism is restricted to certified Mobile Measurement Partners (MMPs) — independent third-party attribution companies (AppsFlyer, Adjust, Branch, Singular, etc.) certified by ad networks such as Google and Meta to measure attribution neutrally. This is why the integration isn't a generic public API call: Google only grants this data-sharing channel to accredited partners."),
      bodyPara("Matching for postback events follows the same hierarchy as install attribution: GAID/IDFA first, gclid as fallback, otherwise the event simply isn't sent to Google."),
      bullet("You can send postbacks for conversions that were never attributed to Google Ads at all (toggle: “all media sources, including organic”) — useful to feed Google's optimization algorithm with broader behavioral signal even when it doesn't get install credit."),
      bullet("You can sync entire CRM-built audience segments (keyed by customer_user_id) to Google Ads and other networks via AppsFlyer's Audiences feature — a separate mechanism from event-level postbacks, meant for retargeting, exclusion, and lookalike modeling."),

      // 8
      new Paragraph({ heading: HeadingLevel.HEADING_2, children: [new TextRun({ text: "8. What happens when the user isn't from Google Ads?", color: PRIMARY, bold: true, size: 26, font: "Arial" })] }),
      bodyPara("Nothing in the pipeline “breaks.” Attribution isn't sequential with a single candidate — it's evaluated in parallel across every connected source. At first launch, AppsFlyer queries every connected SRN (Google, Meta, TikTok, etc.) with the same GAID, and separately checks its own records for non-SRN attribution links or OneLink clicks."),
      bodyPara("If Google has no click on record for that GAID (and no valid gclid fallback), it simply returns “no claim.” The install then either gets attributed to whichever other source did claim it, or — if nothing claims it within the lookback window — gets tagged Organic."),
      bodyPara("Everything downstream — af_id generation, login mapping to customer_user_id, CRM correlation via raw data exports, S2S event enrichment — works identically regardless of attribution source. Attribution is just a label attached to the af_id; it doesn't gate the rest of the tracking pipeline. The only Google-Ads-specific piece is the postback loop back to Google for optimization — and even that can still include non-Google-attributed or organic users, if configured to do so."),

      // Glossary
      new Paragraph({ heading: HeadingLevel.HEADING_2, children: [new TextRun({ text: "Glossary", color: PRIMARY, bold: true, size: 26, font: "Arial" })] }),
      para([boldInline("MMP (Mobile Measurement Partner): "), bodyRun("an independent, third-party attribution company (e.g. AppsFlyer, Adjust, Branch, Singular) certified by ad networks such as Google and Meta to measure app install and event attribution neutrally across all traffic sources. This certification is what unlocks privileged data-sharing channels like Google's Link ID integration.")]),
    ],
  }],
});

Packer.toBuffer(doc).then((buffer) => {
  fs.writeFileSync("appsflyer-gads-android-flow.docx", buffer);
  console.log("done");
});
