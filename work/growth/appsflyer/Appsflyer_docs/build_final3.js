const fs = require("fs");
const {
  Document, Packer, Paragraph, TextRun, AlignmentType, HeadingLevel,
  LevelFormat, BorderStyle, Footer, PageNumber, ImageRun
} = require("docx");

const PRIMARY = "5A52FF";
const INK = "000000";
const BODY = "63697F";
const RULE = "ECECF2";

const bodyRun = (text, opts = {}) => new TextRun({ text, font: "Arial", size: 22, color: opts.bold ? INK : BODY, bold: !!opts.bold, italics: !!opts.italics });
const boldInline = (text) => new TextRun({ text, font: "Arial", size: 22, color: INK, bold: true });

function bodyPara(text) {
  return new Paragraph({ spacing: { after: 160 }, children: [bodyRun(text)] });
}

function glossaryEntry(term, def) {
  return new Paragraph({ spacing: { after: 140 }, children: [boldInline(term + ": "), bodyRun(def)] });
}

function noteBox(lines) {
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

function h2(text) {
  return new Paragraph({ heading: HeadingLevel.HEADING_2, children: [new TextRun({ text, color: PRIMARY, bold: true, size: 26, font: "Arial" })] });
}

const imgBuffer = fs.readFileSync("diagram.png");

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
        children: [new TextRun({ text: "How Google Ads Attribution Works with AppsFlyer", font: "Arial", size: 40, bold: true, color: INK })],
      }),
      new Paragraph({
        spacing: { after: 260 },
        children: [new TextRun({ text: "The Android install flow, end to end", font: "Arial", size: 26, bold: true, color: PRIMARY })],
      }),

      bodyPara("This article describes how AppsFlyer measures and attributes an Android app install driven by a Google Ads campaign, and how the resulting installation is later connected to an internal user identifier for CRM and BI use. It covers the Google Ads and Android case specifically; other operating systems, ad networks, and channels follow related but distinct mechanics."),

      // Diagram
      new Paragraph({
        alignment: AlignmentType.CENTER,
        spacing: { before: 120, after: 300 },
        children: [new ImageRun({
          type: "png",
          data: imgBuffer,
          transformation: { width: 620, height: 390 },
          altText: { title: "Flow diagram", description: "Block diagram of the Google Ads / Android / AppsFlyer flow", name: "diagram" },
        })],
      }),

      // 1
      h2("1. Google Ads: the click and the referrer"),
      bodyPara("When a user taps a Google Ads app campaign ad (Search, YouTube, Discover, or Display), Google Ads logs the click and generates a click identifier, the gclid. This happens for every click, regardless of whether the gclid later ends up being used for attribution (see section 4). Because the ad runs on a Google-owned surface, Google's ad-serving infrastructure already has direct access to the device's advertising ID (GAID) at the moment of the click, and records the gclid, the device ID, and the campaign data together in its own internal click log. As part of redirecting the user to the app's Play Store listing, Google Ads appends an encrypted referrer string to the Play Store install URL, carrying the gclid and other campaign parameters."),
      noteBox([bodyRun("The exact content of this referrer beyond the gclid is not publicly documented, since it is designed to be opaque outside of Google's own systems.", { italics: true })]),

      // 2
      h2("2. Google Play: storing the referrer"),
      bodyPara("The Play Store stores this referrer string locally, tied to the app package being installed. It performs no processing on it; the string simply sits there until the app retrieves it after installation."),

      // 3
      h2("3. The app: install and first launch"),
      bodyPara("Once the app is installed, the AppsFlyer SDK initializes on first launch and performs two independent reads, both local to the device and requiring no network round trip:"),
      bullet("The device advertising ID (GAID), obtained directly through Google Play Services. It is available to the SDK immediately, without being requested from any external system."),
      bullet("The install referrer, retrieved through Google Play's local Install Referrer API — a lookup of whatever string the Play Store cached for that package."),
      bodyPara("The SDK also generates the AppsFlyer ID (af_id) at this point, a unique identifier for this specific installation, and sends what it has collected (af_id, device ID, referrer) to AppsFlyer's servers."),

      // 4
      h2("4. AppsFlyer and Google Ads: attribution"),
      bodyPara("AppsFlyer's servers communicate with Google Ads through a dedicated Link ID integration to determine whether the install should be attributed to a Google Ads campaign. The primary matching signal is the device ID: AppsFlyer sends it to Google, which compares it against its own internal click log — the one where the gclid and device ID from section 1 were originally recorded together. When the device ID is not available, the gclid extracted from the referrer is used instead, as a fallback, to look up the same record by a different key."),
      bodyPara("Google replies with either a claim — campaign, ad group, and keyword — or no claim at all. The device ID is not sent back by Google, since the app already holds it locally."),

      // 5
      h2("5. Login and the Customer User ID"),
      bodyPara("The af_id identifies the installation within AppsFlyer, but it is meaningless outside of it until connected to an internal system. When the user logs into the app, the SDK method setCustomerUserId is called with the internal user identifier (referred to here as ppn_id). This sends the af_id / ppn_id pairing to AppsFlyer, and from that point on, every data export from AppsFlyer carries both fields, enabling a direct join with CRM or BI systems."),

      // 6
      h2("6. Sending data to AppsFlyer from your backend"),
      bodyPara("Beyond what the SDK collects automatically, the backend can send events directly to AppsFlyer through the Server-to-Server (S2S) Events API — for example, to report conversions or revenue. These events carry af_id and can include any additional data."),

      // 7
      h2("7. Reporting conversions back to Google Ads"),
      bodyPara("To feed Google's own optimization algorithms, AppsFlyer forwards selected events back to Google Ads as postbacks, through the same Link ID mechanism used for attribution. Access to it is restricted to certified Mobile Measurement Partners (MMPs) — independent third-party attribution companies accredited by ad networks such as Google to measure attribution neutrally."),
      bodyPara("Each conversion is matched on the Google Ads side using the device ID if available, or the gclid as a fallback; if neither is available, the event is not sent."),
      bullet("Postbacks can include conversions that were never attributed to Google Ads at all."),
      bullet("AppsFlyer data can also be used to build audiences that are synced directly to Google Ads."),

      // 8
      h2("8. When the install isn't from Google Ads"),
      bodyPara("Attribution is not decided against a single candidate: at first launch, AppsFlyer evaluates every connected source in parallel. If Google Ads has no click on record for the device, and no valid gclid to fall back on, it simply returns no claim, and the install is attributed to whichever other source does claim it, or tagged Organic if nothing does."),
      bodyPara("Everything downstream of this — the af_id, the login-based mapping to ppn_id, the CRM correlation, the enrichment via S2S events — works identically regardless of which source, if any, the install is attributed to. Attribution is simply a label attached to the af_id."),

      // Glossary
      h2("Glossary"),
      glossaryEntry("AF", "Shorthand for AppsFlyer, used throughout this document."),
      glossaryEntry("af_id (AppsFlyer ID)", "A unique identifier automatically generated by the AppsFlyer SDK for a given app installation, created at first launch. It is the primary key AppsFlyer uses for all data recorded about that installation, both before and after it is tied to an internal user identifier."),
      glossaryEntry("Device ID", "A general term for the advertising identifier used to match a device between an ad click and an app install (GAID on Android, IDFA on iOS). In this document, it refers specifically to the GAID."),
      glossaryEntry("GAID (Google Advertising ID)", "The advertising identifier used on Android devices, accessible through Google Play Services and resettable by the user. It is the primary signal used to match an install to the ad click that drove it."),
      glossaryEntry("MMP (Mobile Measurement Partner)", "An independent third-party attribution company (e.g. AppsFlyer, Adjust, Branch) certified by ad networks like Google to measure attribution neutrally. This certification is what grants access to the Link ID channel, rather than a generic public API."),
      glossaryEntry("Referrer (install referrer)", "A string attached to the Play Store install URL and cached locally by Google Play for a given app package. The app retrieves it after installation through the Install Referrer API; it carries click-related parameters, such as the gclid, from the ad click through to the app."),
    ],
  }],
});

Packer.toBuffer(doc).then((buffer) => {
  fs.writeFileSync("appsflyer-gads-android-flow-v5.docx", buffer);
  console.log("done");
});
