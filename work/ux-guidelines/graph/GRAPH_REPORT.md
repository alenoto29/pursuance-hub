# Graph Report - graph/corpus.md  (2026-06-18)

## Corpus Check
- Corpus is ~13,089 words - fits in a single context window. You may not need a graph.

## Summary
- 172 nodes · 446 edges · 10 communities
- Extraction: 31% EXTRACTED · 69% INFERRED · 0% AMBIGUOUS · INFERRED: 306 edges (avg confidence: 0.65)
- Token cost: 0 input · 0 output

## Community Hubs (Navigation)
- [[_COMMUNITY_Gestalt & UX Laws|Gestalt & UX Laws]]
- [[_COMMUNITY_CTA & Button Conversion|CTA & Button Conversion]]
- [[_COMMUNITY_Selection Controls & Labels|Selection Controls & Labels]]
- [[_COMMUNITY_Cards & CTA Microcopy|Cards & CTA Microcopy]]
- [[_COMMUNITY_Forms, Errors & Inputs|Forms, Errors & Inputs]]
- [[_COMMUNITY_Visual Consistency & Pricing|Visual Consistency & Pricing]]
- [[_COMMUNITY_Layout & Visual Flow|Layout & Visual Flow]]
- [[_COMMUNITY_Form Labels & Input Format|Form Labels & Input Format]]
- [[_COMMUNITY_Feedback & Attention|Feedback & Attention]]
- [[_COMMUNITY_Chart Selection|Chart Selection]]

## God Nodes (most connected - your core abstractions)
1. `Hick's Law` - 16 edges
2. `Law of Prägnanz` - 13 edges
3. `Aesthetic-Usability Effect` - 11 edges
4. `Chunking` - 11 edges
5. `Miller's Law` - 11 edges
6. `Single Primary CTA in Hero` - 11 edges
7. `Cognitive Bias` - 10 edges
8. `Fitts's Law` - 10 edges
9. `Cognitive Load` - 9 edges
10. `Visible Options Over Dropdown for Small Sets` - 9 edges

## Surprising Connections (you probably didn't know these)
- `Above-the-Fold CTA` --semantically_similar_to--> `Aesthetic-Usability Effect`  [INFERRED] [semantically similar]
  graph/corpus.md → graph/corpus.md  _Bridges community 1 → community 0_
- `Contextual Button Copy in Modals` --semantically_similar_to--> `Equal-Width Alignment for Uneven Elements`  [INFERRED] [semantically similar]
  graph/corpus.md → graph/corpus.md  _Bridges community 1 → community 5_
- `Aesthetic-Usability Effect` --semantically_similar_to--> `Equal-Width Alignment for Uneven Elements`  [INFERRED] [semantically similar]
  graph/corpus.md → graph/corpus.md  _Bridges community 0 → community 5_
- `Aesthetic-Usability Effect` --semantically_similar_to--> `Choice Overload`  [INFERRED] [semantically similar]
  graph/corpus.md → graph/corpus.md  _Bridges community 0 → community 4_
- `Avatar Transparent Fallback` --semantically_similar_to--> `Choice Overload`  [INFERRED] [semantically similar]
  graph/corpus.md → graph/corpus.md  _Bridges community 5 → community 4_

## Import Cycles
- None detected.

## Communities (10 total, 0 thin omitted)

### Community 0 - "Gestalt & UX Laws"
Cohesion: 0.14
Nodes (30): Aesthetic-Usability Effect, Inline Feedback Over Toast, Jakob's Law, Never Disable Submit Buttons, Display Keyboard Shortcuts Near Actions, Law of Common Region, Law of Prägnanz, Law of Proximity (+22 more)

### Community 1 - "CTA & Button Conversion"
Cohesion: 0.13
Nodes (27): Above-the-Fold CTA, Actionable Link Buttons, Contextual Button Copy in Modals, Direct Attention with Media, Auto-Submit Fixed-Length Verification Codes, Keep Submit Buttons Enabled, Restrained Brand Color Use, Use Buttons Instead of Plain Links for Key Actions (+19 more)

### Community 2 - "Selection Controls & Labels"
Cohesion: 0.16
Nodes (25): Checkboxes for Grouped Selection, Checkboxes for Hierarchical Selection, Checkbox Indeterminate State for Hierarchies, Chunking, Cognitive Load, Use Labels Cleverly 2, Color Labels for Accessibility, Contextual Label Omission (+17 more)

### Community 3 - "Cards & CTA Microcopy"
Cohesion: 0.13
Nodes (21): Make Cards Explicitly Clickable, Cards Need Explicit CTA, Unambiguous CTA Microcopy, Copy-to-Clipboard Visual Feedback, Cognitive Bias, Constrain Text Line Width, Copy-to-Clipboard Feedback, Descriptive CTA Copy (+13 more)

### Community 4 - "Forms, Errors & Inputs"
Cohesion: 0.22
Nodes (19): Choice Overload, Pick The Correct Element, Provide Specific Error Messages, Date of Birth Split Fields, Date of Birth Split Fields, Doherty Threshold, Allow Input Beyond Character Limit, FAB Visibility on Scroll (+11 more)

### Community 5 - "Visual Consistency & Pricing"
Cohesion: 0.19
Nodes (13): Active State Highlight, Equal-Width Alignment for Uneven Elements, Align Uneven Items by Width, Handle Transparent Avatar Backgrounds, Avatar Transparent Fallback, Nested Border Radius Consistency, Consistent Border Radius on Cards, Highlight the Recommended Pricing Plan (+5 more)

### Community 6 - "Layout & Visual Flow"
Cohesion: 0.24
Nodes (13): Empty States Should Provide Starting Templates, Place the Submit CTA at Form End, Gaze Direction for Attention, Gaze Direction for Attention, Gutenberg Z-Pattern CTA, Gutenberg Principle (Z-Pattern Layout), Gutenberg Z-Pattern CTA Placement, The Perfect Header (+5 more)

### Community 7 - "Form Labels & Input Format"
Cohesion: 0.33
Nodes (11): Keep Form Labels Permanently Visible, Mark Only the Minority Field Type, Use Placeholders to Show Expected Format, Auto-Format Structured Input Fields, Self-Explanatory Inputs, Use inputmode='numeric' Instead of type='number', Use Labels Cleverly, Postel's Law (+3 more)

### Community 8 - "Feedback & Attention"
Cohesion: 0.31
Nodes (10): Prioritize UX Over Short-Term Conversions, Progressive Loading Messages, Mobile-Friendly Tooltips, Scroll-to-Top Shortcut, Selective Attention, Serial Position Effect, Place Keyboard Shortcuts Next to Their Action, Display Shortcuts Next to Actions (+2 more)

### Community 9 - "Chart Selection"
Cohesion: 0.67
Nodes (3): Bar Charts for Discrete Data, Match Chart Type to Data Structure, Match Chart Type to Data Structure

## Knowledge Gaps
- **3 isolated node(s):** `Auto-Submit Fixed-Length Verification Codes`, `Bar Charts for Discrete Data`, `Match Chart Type to Data Structure`
  These have ≤1 connection - possible missing edges or undocumented components.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Hick's Law` connect `Forms, Errors & Inputs` to `Gestalt & UX Laws`, `Selection Controls & Labels`, `Cards & CTA Microcopy`, `Visual Consistency & Pricing`, `Form Labels & Input Format`?**
  _High betweenness centrality (0.112) - this node is a cross-community bridge._
- **Why does `Aesthetic-Usability Effect` connect `Gestalt & UX Laws` to `CTA & Button Conversion`, `Forms, Errors & Inputs`, `Visual Consistency & Pricing`?**
  _High betweenness centrality (0.067) - this node is a cross-community bridge._
- **Why does `Law of Prägnanz` connect `Gestalt & UX Laws` to `CTA & Button Conversion`, `Selection Controls & Labels`, `Forms, Errors & Inputs`, `Layout & Visual Flow`, `Form Labels & Input Format`?**
  _High betweenness centrality (0.065) - this node is a cross-community bridge._
- **Are the 5 inferred relationships involving `Hick's Law` (e.g. with `Use Radio Buttons for Three or Fewer Options` and `Persistent Primary Action (FAB)`) actually correct?**
  _`Hick's Law` has 5 INFERRED edges - model-reasoned connections that need verification._
- **Are the 6 inferred relationships involving `Law of Prägnanz` (e.g. with `Descriptive Modal Button Labels` and `Single Primary CTA in Hero`) actually correct?**
  _`Law of Prägnanz` has 6 INFERRED edges - model-reasoned connections that need verification._
- **Are the 5 inferred relationships involving `Aesthetic-Usability Effect` (e.g. with `Above-the-Fold CTA` and `Equal-Width Alignment for Uneven Elements`) actually correct?**
  _`Aesthetic-Usability Effect` has 5 INFERRED edges - model-reasoned connections that need verification._
- **Are the 4 inferred relationships involving `Chunking` (e.g. with `Cards Need Explicit CTA` and `Choice Overload`) actually correct?**
  _`Chunking` has 4 INFERRED edges - model-reasoned connections that need verification._