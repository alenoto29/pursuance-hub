const fs = require("fs");
const {
  Document, Packer, Paragraph, TextRun, AlignmentType, HeadingLevel,
  LevelFormat, BorderStyle, Footer, PageNumber, ImageRun
} = require("docx");

const PRIMARY = "5A52FF";
const INK = "000000";
const BODY = "63697F";
const RULE = "ECECF2";
const WARNING = "EA580C";

const bodyRun = (text, opts = {}) => new TextRun({ text, font: "Arial", size: 22, color: opts.bold ? INK : BODY, bold: !!opts.bold, italics: !!opts.italics });
const boldInline = (text) => new TextRun({ text, font: "Arial", size: 22, color: INK, bold: true });
const tagRun = () => new TextRun({ text: "  [NEEDS FURTHER RESEARCH]", font: "Arial", size: 20, color: WARNING, bold: true });

function bodyPara(text, indent) {
  return new Paragraph({ spacing: { after: 160 }, indent: indent ? { left: indent } : undefined, children: [bodyRun(text)] });
}

function glossaryEntry(term, def) {
  return new Paragraph({ spacing: { after: 140 }, children: [boldInline(term + ": "), bodyRun(def)] });
}

function noteBox(lines) {
  return new Paragraph({
    indent: { left: 560 },
    border: { left: { style: BorderStyle.SINGLE, size: 12, color: PRIMARY, space: 8 } },
    spacing: { before: 80, after: 200 },
    children: lines,
  });
}

function warnBox(lines) {
  return new Paragraph({
    indent: { left: 560 },
    border: { left: { style: BorderStyle.SINGLE, size: 12, color: WARNING, space: 8 } },
    spacing: { before: 80, after: 200 },
    children: lines,
  });
}

function bullet(text, indent) {
  return new Paragraph({
    numbering: { reference: "bullets", level: 0 },
    indent: indent ? { left: 720 + indent, hanging: 360 } : undefined,
    spacing: { after: 100 },
    children: [bodyRun(text)],
  });
}

// Level 1: top channel section (Google Ads, Meta Ads, ...)
function h2(text, flag) {
  const children = [new TextRun({ text, color: PRIMARY, bold: true, size: 26, font: "Arial" })];
  if (flag) children.push(tagRun());
  return new Paragraph({ heading: HeadingLevel.HEADING_2, children });
}

// Level 2: step within a channel (The ad click, Redirect, ...)
function hStep(text, flag) {
  const children = [new TextRun({ text, color: INK, bold: true, size: 24, font: "Arial" })];
  if (flag) children.push(tagRun());
  return new Paragraph({
    spacing: { before: 260, after: 120 },
    border: { bottom: { style: BorderStyle.SINGLE, size: 2, color: RULE, space: 4 } },
    children,
  });
}

// Level 3: OS split (Android / Apple)
function h4(text, flag) {
  const children = [new TextRun({ text, color: INK, bold: true, size: 22, font: "Arial" })];
  if (flag) children.push(tagRun());
  return new Paragraph({ indent: { left: 200 }, spacing: { before: 160, after: 100 }, children });
}

const imgAndroid = fs.readFileSync("diagram_android.png");
const imgIos = fs.readFileSync("diagram_ios.png");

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
        paragraph: { spacing: { before: 420, after: 160 }, outlineLevel: 1,
          border: { bottom: { style: BorderStyle.SINGLE, size: 4, color: PRIMARY, space: 4 } } },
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
        children: [new TextRun({ text: "How App Install Attribution Works with AppsFlyer", font: "Arial", size: 40, bold: true, color: INK })],
      }),
      new Paragraph({
        spacing: { after: 260 },
        children: [new TextRun({ text: "A channel-by-channel reference, Android and iOS", font: "Arial", size: 26, bold: true, color: PRIMARY })],
      }),

      bodyPara("This article maps how AppsFlyer measures and attributes app installs, and how the result is connected to an internal user identifier for CRM and BI use, across the different channels that can drive an install: Google Ads, Meta Ads, Apple Ads, organic installs, owned/SEO traffic, and offline QR codes."),

      bodyPara("No channel is treated as more important than another here. Google Ads is simply the one mapped in the most detail so far, so it is used as the reference model: its section is broken down step by step, and every other channel's section is written as a comparison against those same steps, rather than repeating the same mechanics from scratch."),

      bodyPara("Within the Google Ads section, the two platforms diverge sharply, and the differences are not minor implementation details. The most consequential one is structural: Android has an install-referrer mechanism that carries campaign data, including the gclid, from the ad click all the way through to the freshly installed app. iOS has no equivalent at all — nothing is passed through the App Store install flow. On iOS, deterministic attribution instead depends entirely on the IDFA device identifier, and reading it requires the user to accept Apple's App Tracking Transparency (ATT) prompt separately in both the app that showed the ad and the advertiser's own app once installed — a dual consent requirement with no parallel on Android."),

      bodyPara("This dual-consent requirement matters in practice, not just in theory. Industry-wide, ATT opt-in rates average around 35% (Q2 2025 benchmark, Adjust). France is a comparatively high-consent market: reported opt-in rates have ranged from roughly 48% to 55% since ATT launched, well above the Western European average. Even using France's higher rate, and assuming the two consent decisions are statistically independent, only about one in four installs (roughly 50% x 50% = 25%) would involve a user who accepted tracking in both apps required for a deterministic IDFA match. In practice this share may be somewhat higher, since a user who accepts once is likely more consistently open to tracking than average — but a majority of iOS installs still cannot rely on a direct device-ID match. This is precisely why Google and AppsFlyer built two additional layers for iOS — on-device probabilistic modeling and SKAdNetwork — that simply don't exist on Android."),

      // ================= SECTION 1: GOOGLE ADS =================
      h2("1. Google Ads"),
      bodyPara("Used here as the reference model for the rest of this document. Each step below matches the numbering shown in the two diagrams."),

      new Paragraph({
        alignment: AlignmentType.CENTER,
        spacing: { before: 200, after: 40 },
        children: [new TextRun({ text: "Android", font: "Arial", size: 20, bold: true, color: INK })],
      }),
      new Paragraph({
        alignment: AlignmentType.CENTER,
        spacing: { before: 0, after: 260 },
        children: [new ImageRun({
          type: "png",
          data: imgAndroid,
          transformation: { width: 560, height: 337 },
          altText: { title: "Android flow diagram", description: "Block diagram of the Google Ads / Android / AppsFlyer flow", name: "diagram-android" },
        })],
      }),
      new Paragraph({
        alignment: AlignmentType.CENTER,
        spacing: { before: 0, after: 40 },
        children: [new TextRun({ text: "iOS", font: "Arial", size: 20, bold: true, color: INK })],
      }),
      new Paragraph({
        alignment: AlignmentType.CENTER,
        spacing: { before: 0, after: 300 },
        children: [new ImageRun({
          type: "png",
          data: imgIos,
          transformation: { width: 560, height: 362 },
          altText: { title: "iOS flow diagram", description: "Block diagram of the Google Ads / iOS / AppsFlyer flow", name: "diagram-ios" },
        })],
      }),

      // Step 1
      hStep("Step 1 — The ad click"),
      h4("Android"),
      bodyPara("When a user taps a Google Ads app campaign ad inside a publisher app (Google Search, YouTube, or a third-party app in the Display network), Google Ads logs the click and generates a click identifier, the gclid. The publisher app reads the device's GAID locally through Google Play Services — no permission prompt is required — and reports it to Google Ads together with the click. Google records the gclid, the GAID, and the campaign data together in its own internal click log.", 200),
      h4("Apple"),
      bodyPara("The same click happens inside a publisher app (Google Search, YouTube, or a third-party app in the Display network), and Google Ads generates a gclid the same way. But reading the IDFA is conditional: only if that specific publisher app has already obtained the user's consent through Apple's App Tracking Transparency (ATT) prompt can it read the real IDFA value and report it alongside the click. If consent was not granted in that app, no device identifier travels with the click at all — only the gclid and campaign data are logged.", 200),

      // Step 2
      hStep("Step 2 — Redirect toward the store"),
      h4("Android"),
      bodyPara("Google Ads redirects the user to the Play Store listing, appending an encrypted referrer string to the install URL. This referrer carries the gclid and other campaign parameters.", 200),
      h4("Apple"),
      bodyPara("Google Ads redirects the user to the App Store listing. This is a plain redirect: no referrer or campaign data is attached to the URL, because the App Store has no equivalent mechanism for carrying that information.", 200),

      // Step 3
      hStep("Step 3 — What the store does with it"),
      h4("Android"),
      bodyPara("The Play Store stores the referrer string locally, tied to the app package being installed. It performs no processing on it; the app retrieves it after installation.", 200),
      h4("Apple"),
      bodyPara("The App Store has nothing to store, since nothing was passed to it. This absence is the structural difference referenced in the introduction: there is no install-referrer channel on iOS at all.", 200),

      // Step 4
      hStep("Step 4 — Install and first launch"),
      h4("Android"),
      bodyPara("Once the app is installed, the AppsFlyer SDK initializes on first launch and performs two independent, local reads requiring no network round trip: the GAID, obtained directly through Google Play Services, and the referrer, retrieved through Google Play's local Install Referrer API. The SDK generates the AppsFlyer ID (af_id) at this point and sends what it has collected (af_id, GAID, referrer) to AppsFlyer's servers.", 200),
      h4("Apple"),
      bodyPara("The AppsFlyer SDK initializes on first launch. It reads the IDFV (always available, no consent required) and, if this specific app has separately obtained its own ATT consent, the real IDFA as well. If the app also integrates Google's Firebase SDK or the Google ODM standalone SDK, additional de-identified signals (IP address, timestamps, event data) are collected for on-device conversion measurement. The SDK generates the af_id and sends what it has collected to AppsFlyer's servers. There is no referrer to read, since none exists on this platform.", 200),

      // Step 5
      hStep("Step 5 — AppsFlyer and Google Ads: attribution"),
      h4("Android"),
      bodyPara("AppsFlyer's servers communicate with Google Ads through a dedicated Link ID integration. The primary matching signal is the GAID: AppsFlyer sends it to Google, which compares it against its own internal click log — the same one where the gclid and GAID from step 1 were recorded together. When the GAID is not available, the gclid extracted from the referrer is used instead, as a fallback. Google replies with either a claim — campaign, ad group, and keyword — or no claim at all.", 200),
      h4("Apple", true),
      bodyPara("Three distinct paths exist here, none of which has an Android equivalent beyond the first:", 200),
      bullet("Deterministic match: if the dual ATT consent condition is met (both the publisher app and this app), AppsFlyer sends the IDFA to Google, which matches it against its click log and returns a claim with campaign, ad group, and keyword — structurally identical to the Android case, just gated by consent.", 200),
      bullet("ODM / ICM (on-device measurement): when the IDFA is unavailable, and the app integrates Firebase or the Google ODM SDK, Google's on-device model correlates local signals (IDFV, de-identified event data) with recent ad activity. This produces a non-deterministic, probabilistic claim, limited to campaign and campaign ID only, which AppsFlyer validates independently with its own model before accepting it.", 200),
      bullet("SKAdNetwork: a channel entirely separate from the Link ID integration. Apple itself determines the attribution and sends a signed postback directly to Google Ads, with a 24-72 hour delay, no device identifier, and aggregated data only. AppsFlyer is not involved in this exchange.", 200),
      warnBox([bodyRun("The exact reconciliation between the SKAdNetwork postback (Apple to Google Ads, direct) and what AppsFlyer itself can see or report for that same install is not fully mapped yet, nor is the precise internal logic of AppsFlyer's independent validation model for ODM/ICM claims. Both need dedicated follow-up research before being presented as fully verified.", { italics: true })]),

      // Step 6
      hStep("Step 6 — Login and the Customer User ID"),
      bodyPara("Identical on both platforms. The af_id identifies the installation within AppsFlyer, but it is meaningless outside of it until connected to an internal system. When the user logs into the app, the SDK method setCustomerUserId is called with the internal user identifier (referred to here as ppn_id). This sends the af_id / ppn_id pairing to AppsFlyer, and from that point on, every data export from AppsFlyer carries both fields, enabling a direct join with CRM or BI systems.", 200),

      // Step 7
      hStep("Step 7 — Sending data to AppsFlyer from your backend"),
      bodyPara("Identical on both platforms. Beyond what the SDK collects automatically, the backend can send events directly to AppsFlyer through the Server-to-Server (S2S) Events API — for example, to report conversions or revenue. These events carry af_id and can include any additional data.", 200),

      // Step 8
      hStep("Step 8 — Reporting conversions back to Google Ads"),
      h4("Android"),
      bodyPara("AppsFlyer forwards selected events back to Google Ads as postbacks, through the same Link ID mechanism used for attribution, accessible only to certified Mobile Measurement Partners (MMPs). Each conversion is matched using the GAID if available, or the gclid as a fallback; if neither is available, the event is not sent.", 200),
      h4("Apple"),
      bodyPara("The same Link ID / MMP channel is used, but the matching key changes: the IDFA if available (dual consent), otherwise gbraid (for re-engagement via deep link, an aggregated identifier) or odm_info (for installs, also aggregated) as fallback keys. Both are considerably less precise than a device ID, being aggregate rather than user-level signals.", 200),
      bullet("On both platforms: postbacks can include conversions that were never attributed to Google Ads at all.", 200),
      bullet("On both platforms: AppsFlyer data can also be used to build audiences that are synced directly to Google Ads.", 200),

      // Step 9
      hStep("Step 9 — When the install isn't from Google Ads"),
      h4("Android"),
      bodyPara("Attribution is not decided against a single candidate: at first launch, AppsFlyer evaluates every connected source in parallel. If Google Ads has no click on record for the device, and no valid gclid to fall back on, it simply returns no claim, and the install is attributed to whichever other source does claim it, or tagged Organic if nothing does.", 200),
      h4("Apple"),
      bodyPara("The same parallel-evaluation principle applies, but the practical effect is larger. Given the consent constraints described in the introduction, a large share of genuinely ad-driven iOS installs cannot produce a deterministic claim at all, and fall back to ODM/ICM or SKAdNetwork instead of the traditional attribution dashboard. This means the traditional dashboard tends to under-represent Google Ads' real contribution on iOS; AppsFlyer recommends checking the separate SKAdNetwork dashboard to get a fuller picture of iOS campaign performance.", 200),
      bodyPara("Everything downstream of attribution — the af_id, the login-based mapping to ppn_id, the CRM correlation, the enrichment via S2S events — works identically regardless of platform or which source, if any, the install is attributed to. Attribution is simply a label attached to the af_id."),

      // ================= SECTION 2: META ADS =================
      h2("2. Meta Ads", true),
      bodyPara("Structurally similar to Google Ads (section 1): Meta is also an SRN, with its own referrer mechanism on Android and SKAdNetwork on iOS, following the same device-ID-primary pattern described in steps 1-9 above. Points still to verify: Meta's own click identifier (the equivalent of gclid), its own aggregate/probabilistic framework for iOS traffic without IDFA (Aggregated Event Measurement, AEM — the Meta counterpart to Google's ODM/ICM), and its use of the Facebook SDK rather than Firebase for deep linking."),

      // ================= SECTION 3: APPLE ADS =================
      h2("3. Apple Ads (Apple Search Ads)", true),
      bodyPara("Different from Google Ads and Meta (sections 1-2). Apple is both the platform and the network, so attribution runs through Apple's own first-party AdServices framework rather than the referrer / device-ID / Link-ID pattern used by third-party SRNs. Installs from Apple Search Ads are also excluded from the SKAdNetwork dashboard, meaning even the reporting split is separate. This channel needs dedicated research rather than reuse of the Google Ads / Meta structure."),

      // ================= SECTION 4: ORGANIC INSTALLS =================
      h2("4. Organic installs (Play Store / App Store)"),
      bodyPara("A special case of step 9 in the Google Ads section: no click occurs outside the store on either platform, so there is nothing to capture. The platform (iOS vs Android) is always known regardless of attribution outcome, since it is basic SDK metadata, not an attribution signal — no additional work needed here."),

      // ================= SECTION 5: ORGANIC SEO / OWNED =================
      h2("5. Organic SEO & owned channels (OneLink)", true),
      bodyPara("Different from the Google Ads / Meta model. Without OneLink instrumentation on the website, this traffic is indistinguishable from pure store-organic (section 4). With OneLink Smart Banners in place, AppsFlyer itself becomes the party logging the click directly — no SRN, no Link ID exchange with a third party — producing a deterministic referrer on Android and a probabilistic match on iOS (AppsFlyer's own model, not Google's ODM/ICM)."),

      // ================= SECTION 6: OFFLINE QR CODES =================
      h2("6. Offline QR codes", true),
      bodyPara("Same family as the OneLink case in section 5: if the QR code encodes a OneLink, the mechanism is identical — AppsFlyer logs the scan directly, with a deterministic referrer on Android and a probabilistic match on iOS. No SRN or Link ID exchange with a third party is involved."),

      // ================= SECTION 7: PLAY STORE ADS =================
      h2("7. Play Store Ads — verified, no gap"),
      bodyPara("Confirmed: not a separate product. Play Store is simply one of the placement/network types within the same Google Ads App Campaign infrastructure covered in section 1, alongside Search, YouTube, Display, and Discover. The mechanism is identical end to end; only the reported network_type value differs."),

      // Glossary
      h2("Glossary"),
      glossaryEntry("AF", "Shorthand for AppsFlyer, used throughout this document."),
      glossaryEntry("af_id (AppsFlyer ID)", "A unique identifier automatically generated by the AppsFlyer SDK for a given app installation, created at first launch. It is the primary key AppsFlyer uses for all data recorded about that installation, both before and after it is tied to an internal user identifier."),
      glossaryEntry("ATT (App Tracking Transparency)", "Apple's consent framework, introduced with iOS 14.5. An app must explicitly ask the user for permission before it can read a non-zeroed IDFA. Consent is granted or denied per app, not system-wide."),
      glossaryEntry("Device ID", "A general term for the advertising identifier used to match a device between an ad click and an app install (GAID on Android, IDFA on iOS). In the Android sections of this document, it refers specifically to the GAID."),
      glossaryEntry("GAID (Google Advertising ID)", "The advertising identifier used on Android devices, accessible through Google Play Services without any consent prompt, and resettable by the user. It is the primary signal used to match an install to the ad click that drove it."),
      glossaryEntry("gbraid / odm_info", "Aggregated, non-user-level identifiers used as iOS fallback keys when no IDFA is available: gbraid for re-engagement via deep link, odm_info for installs."),
      glossaryEntry("IDFA (Identifier for Advertisers)", "The advertising identifier used on iOS devices, exposed by Apple's AdSupport framework. Reading a real, non-zeroed value requires the user to have granted ATT consent in that specific app."),
      glossaryEntry("IDFV (Identifier for Vendor)", "An iOS identifier shared across all apps from the same developer on a given device. Unlike the IDFA, it requires no ATT consent to read, but it does not allow cross-developer matching."),
      glossaryEntry("MMP (Mobile Measurement Partner)", "An independent third-party attribution company (e.g. AppsFlyer, Adjust, Branch) certified by ad networks like Google to measure attribution neutrally. This certification is what grants access to the Link ID channel, rather than a generic public API."),
      glossaryEntry("ODM / ICM (On-Device / Integrated Conversion Measurement)", "Google's privacy-preserving mechanism for iOS installs and events when no IDFA is available. Using the Firebase SDK or the Google ODM standalone SDK, it correlates de-identified signals (IDFV, IP, timestamps) on the device to produce a probabilistic conversion claim, which AppsFlyer validates independently before accepting."),
      glossaryEntry("Referrer (install referrer)", "A string attached to the Play Store install URL and cached locally by Google Play for a given app package. The app retrieves it after installation through the Install Referrer API; it carries click-related parameters, such as the gclid, from the ad click through to the app. No equivalent exists on iOS."),
      glossaryEntry("SKAdNetwork (SKAN)", "Apple's native, privacy-first attribution framework for iOS. Apple itself determines attribution and sends a signed postback directly to the ad network, with a 24-72 hour delay, no device identifier, and aggregated data only. It operates independently of AppsFlyer's Link ID integration."),
      glossaryEntry("SRN (Self-Reporting Network)", "A large ad network (Google, Meta, TikTok, etc.) that self-attributes conversions using its own click log, rather than relying on AppsFlyer's own attribution links. Google Ads, Meta, and Apple Ads are all SRNs."),
    ],
  }],
});

Packer.toBuffer(doc).then((buffer) => {
  fs.writeFileSync("appsflyer-attribution-by-channel.docx", buffer);
  console.log("done");
});
