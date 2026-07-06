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
        children: [new TextRun({ text: "AppsFlyer Attribution Flow", font: "Arial", size: 40, bold: true, color: INK })],
      }),
      new Paragraph({
        spacing: { after: 260 },
        children: [new TextRun({ text: "Google Ads × Android — recap", font: "Arial", size: 26, bold: true, color: PRIMARY })],
      }),

      // Scope note
      noteBox([bodyRun("Scope: this note covers only the Google Ads → Android installs flow discussed in this session. Other combinations (other operating systems, other networks, other channels) will be covered later.", { italics: true })]),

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

      // 1-2
      h2("1–2. Referrer written to Google Play"),
      bodyPara("Google Ads appends an encrypted referrer to the app's Play Store install URL. This referrer carries the gclid and other campaign parameters."),
      noteBox([bodyRun("It is not confirmed that the device ID itself is included in this referrer — device ID matching happens through a separate channel (see step 4).", { italics: true })]),
      bodyPara("The Play Store stores this referrer and does nothing further with it."),

      // 3
      h2("3. Install & first launch"),
      bodyPara("Once the app is installed and the AppsFlyer SDK runs, it performs two local reads — neither requires a network call:"),
      bullet("The device ID (GAID): the SDK reads it directly. The app already has access to it locally — it isn't something obtained by calling an API."),
      bullet("The referrer: read through Google Play's local Install Referrer API. This is a local lookup — no device ID needs to be passed to retrieve it."),
      bodyPara("The SDK generates the af_id at this point."),

      // 4
      h2("4. Attribution — AppsFlyer to Google Ads"),
      bodyPara("It is AppsFlyer's server — not the SDK — that sends the device ID to Google Ads via the Link ID integration."),
      noteBox([bodyRun("The device ID is the primary/default matching signal, not the gclid. The gclid from the referrer is only used as a fallback when the device ID isn't available — the reverse of what was assumed.", { italics: true })]),
      bodyPara("Google matches this against its own click log and replies with campaign, ad group, and keyword. The device ID is not something Google sends back — as noted above, the app already has it locally."),

      // 5
      h2("5. Login → Customer User ID mapping"),
      bodyPara("Once the user logs into the app, the SDK method setCustomerUserId is called with your internal user ID (ppn_id). This sends the af_id / ppn_id mapping to AppsFlyer's database."),
      bodyPara("From then on, data exported from AppsFlyer is correlated with ppn_id."),

      // 6
      h2("6. Sending events from your DB"),
      bodyPara("From your DB, you can send events via the S2S Events API to post back conversions and revenue to AppsFlyer, passing af_id and any other data."),

      // 7
      h2("7. Postback to Google Ads"),
      bodyPara("This last step is done entirely by AppsFlyer, via the Link ID, dedicated to certified Mobile Measurement Partners (MMPs) like AppsFlyer."),
      bodyPara("Conversions (events stored in AppsFlyer, including those received from your DB) are matched by Google Ads using the device ID if available, otherwise the gclid if available — otherwise they don't reach Google Ads at all."),
      bullet("It's also possible to send Google Ads conversions that were not attributed to Google Ads."),
      bullet("It's possible to create audiences using AppsFlyer data."),

      // Open question
      h2("What happens when the user isn't from Google Ads?"),
      bodyPara("Nothing in the process stops or breaks. Attribution is evaluated in parallel across all connected sources, not sequentially against a single candidate. If Google has no click on record for that device (and no valid gclid), it simply returns no claim, and the install is attributed to another source or tagged Organic."),
      bodyPara("Everything else described above — af_id, login mapping, CRM correlation, S2S events — works the same regardless of the attribution outcome: attribution is just a label attached to the af_id."),

      // Glossary
      h2("Glossary"),
      new Paragraph({ spacing: { after: 160 }, children: [boldInline("MMP (Mobile Measurement Partner): "), bodyRun("an independent third-party attribution company (e.g. AppsFlyer, Adjust, Branch) certified by ad networks like Google to measure attribution neutrally. This certification is what grants access to the Link ID channel, rather than a generic public API.")] }),
    ],
  }],
});

Packer.toBuffer(doc).then((buffer) => {
  fs.writeFileSync("appsflyer-gads-android-flow-v2.docx", buffer);
  console.log("done");
});
