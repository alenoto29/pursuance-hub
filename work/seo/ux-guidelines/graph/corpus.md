# UX Principles Corpus

## Above-the-Fold CTA (above-fold-cta)

Many visitors never scroll, so a CTA must be visible in the initial viewport to capture users who won't explore further.

- Applies to: hero, cta
- When: designing the top section of a landing or conversion page
- Action: Always include at least one CTA button visible without scrolling on the hero or header section.
- Related principles: single-primary-cta-hero, gutenberg-cta-placement
- Source: https://www.uidesign.tips/ui-tips

## Actionable Link Buttons (actionable-link-buttons)

Plain text links often lack the affordance needed outside of body copy; using a button-style link with action-oriented copy improves click-through.

- Applies to: button, cta
- When: placing navigation or action links outside of article body text (e.g., in cards, banners)
- Action: Render standalone action links as styled buttons with verb-led labels that hint at the destination or action
- Related principles: card-explicit-cta
- Source: https://www.uidesign.tips/ui-tips/tags/ui

## Contextual Button Copy in Modals (actionable-modal-button-copy)

Generic confirmation labels like 'Yes' or 'No' in destructive-action modals cause confusion; explicit action verbs communicate consequences clearly.

- Applies to: modal, button
- When: presenting confirmation dialogs for irreversible actions
- Action: Write button labels as short imperative phrases describing the specific action (e.g., 'Delete account') instead of generic yes/no labels.
- Related principles: validate-deletion
- Source: https://www.uidesign.tips/ui-tips

## Active State Highlight (active-state-highlight)

Visually marking the currently active item in a menu removes ambiguity about where the user is.

- Applies to: nav
- When: a menu can reflect a current selection or active page
- Action: Highlight the active tab or menu item with a distinct visual treatment (color, weight, or indicator) to orient users.
- Related principles: menu-icon-labels
- Source: https://www.uidesign.tips/ui-tips/better-menus

## Aesthetic-Usability Effect (aesthetic-usability-effect)

Users perceive visually attractive interfaces as easier to use, which increases tolerance for minor usability flaws.

- Applies to: card, hero, pricing-table, offer-card
- When: designing any user-facing interface, especially first impressions
- Action: invest in visual polish; be aware that good aesthetics can mask real usability issues during testing — always validate actual functionality separately
- Related principles: law-of-pragnanz, doherty-threshold
- Source: https://lawsofux.com/aesthetic-usability-effect

## Equal-Width Alignment for Uneven Elements (align-uneven-elements-equal-width)

When aligning items of different sizes, giving them all the same width (matching the largest) produces a cleaner visual result than relying on equal spacing alone.

- Applies to: card, nav, button
- When: laying out a row or grid of elements that vary significantly in size
- Action: set a uniform width equal to the widest element across all items in the group to achieve visual alignment consistency
- Source: https://www.uidesign.tips/ui-tips/tags/alignment

## Align Uneven Items by Width (align-uneven-items)

Uneven elements with identical spacing can look visually misaligned; normalizing their widths to the largest item creates optical alignment.

- Applies to: nav, button, card
- When: aligning a row of elements that differ in size
- Action: Set all elements in a row to the width of the largest item so spacing appears optically equal
- Source: https://www.uidesign.tips/ui-tips/tags/ui

## Direct Attention with Media (attention-direction-media)

Human gaze naturally follows the direction another person is looking, so using imagery of people or arrows pointing toward key UI elements steers attention there.

- Applies to: hero, cta
- When: hero section uses a human photo or illustration
- Action: Orient faces or arrows in hero imagery toward the primary CTA or key information to exploit innate gaze-following behaviour.
- Related principles: single-primary-cta-hero
- Source: https://www.uidesign.tips/ui-tips

## Auto-Submit Fixed-Length Verification Codes (auto-submit-fixed-length-code)

When a verification code input reaches its known fixed length, submitting automatically removes an unnecessary extra step and feels natural to users.

- Applies to: input, form
- When: the input has a predetermined fixed length and completion of entry unambiguously signals user intent to proceed
- Action: Trigger form submission automatically when all digits of a fixed-length code are entered; immediately show a loading state and disable the input while processing, and refocus on error so the user can retry.
- Related principles: verification-code-paste
- Source: https://uxgoodpatterns.com/example/auto-submit-code

## Handle Transparent Avatar Backgrounds (avatar-transparent-background-fix)

Transparent PNG avatars can break visual consistency; adding a matching background color or a subtle same-color border prevents them from blending awkwardly into the UI.

- Applies to: card, reviews
- When: user-uploaded avatars are displayed and may be transparent PNGs
- Action: Apply a background color or a border matching the app background behind every avatar to ensure it always appears distinct from surrounding content
- Source: https://www.uidesign.tips/ui-tips/tags/avatar

## Avatar Transparent Fallback (avatar-transparent-fallback)

PNG avatars with transparent backgrounds can break visual consistency; adding a subtle background color and border matching the app's background prevents rendering artifacts.

- Applies to: card, nav
- When: displaying user-uploaded PNG avatars against non-white or variable backgrounds
- Action: Apply a background color and thin border to avatar containers that match the surrounding surface color, neutralizing transparency bleed.
- Source: https://www.uidesign.tips/ui-tips/avatar-background-1

## Keep Submit Buttons Enabled (avoid-disabled-submit-button)

Disabling a form's submit button until all fields are valid leaves users confused about why they cannot proceed; showing inline error messages on submission is more helpful.

- Applies to: form, button, input
- When: a form has validation requirements before submission is allowed
- Action: Keep the submit button always enabled; validate on submit and display specific inline error messages (with aria-invalid and aria-describedby) next to each invalid field
- Related principles: descriptive-error-messages, form-inline-validation
- Source: https://uxgoodpatterns.com/example/form-validation-feedback

## Bar Charts for Discrete Data (bar-chart-discrete-data)

Line charts imply continuous data between points; when x-axis categories are discrete, a bar chart is more accurate and less misleading.

- Applies to: chart
- When: charting data with a small number of distinct x-axis categories (e.g., months)
- Action: Use a bar chart instead of a line chart when x-axis values are discrete categories to avoid implying false intermediate values
- Source: https://www.uidesign.tips/ui-tips/tags/ui

## Nested Border Radius Consistency (border-radius-consistency)

Inner elements rounded inside a container look odd if the radii are unrelated; the outer radius should be roughly double the inner plus padding.

- Applies to: card
- When: placing rounded elements (images, badges) inside rounded containers
- Action: Set outer border-radius to approximately 2× the inner element's border-radius to maintain visual harmony
- Source: https://www.uidesign.tips/ui-tips/tags/ui

## Restrained Brand Color Use (brand-color-restraint)

Overusing the primary brand color dilutes its signaling power; reserving it for the most important interactive elements makes those elements stand out.

- Applies to: button, cta
- When: applying color across a multi-element interface
- Action: Limit the primary brand color to the main CTA and key highlights; use tints and shades for supporting elements.
- Related principles: von-restorff-effect
- Source: https://www.uidesign.tips/ui-tips

## Use Buttons Instead of Plain Links for Key Actions (button-link-upgrade)

Standalone links outside nav/footer/body text convert better when styled as buttons with actionable copy.

- Applies to: button, cta
- When: a call-to-action appears outside its natural text context
- Action: Replace bare hyperlinks with button components and write copy that names the action (e.g. 'Start free trial' not 'Click here')
- Related principles: single-primary-cta-hero, card-clickability-cta
- Source: https://www.uidesign.tips/ui-tips/tags/button

## Consistent Border Radius on Cards (card-border-radius-consistency)

The outer border-radius of a card containing a rounded inner element should be roughly double the inner radius to maintain visual harmony.

- Applies to: card, offer-card
- When: a card contains rounded images or inner elements with their own border-radius
- Action: Set the card's outer border-radius to approximately 2× the inner element's border-radius to prevent mismatched rounding
- Source: https://www.uidesign.tips/ui-tips/tags/card

## Cards Must Signal Clickability with an Explicit CTA (card-clickability-cta)

Cards without a visible action button rely on assumption; an explicit button eliminates ambiguity about what clicking does.

- Applies to: card, cta, button
- When: a card represents a navigable or selectable item
- Action: Add an actionable CTA button inside the card rather than relying solely on hover effects or implicit clickability
- Related principles: single-primary-cta-hero, visual-distinction-multi-attribute
- Source: https://www.uidesign.tips/ui-tips/tags/button

## Make Cards Explicitly Clickable (card-explicit-clickability)

Cards that are interactive must include a visible action button rather than relying on hover effects or user assumptions to indicate clickability.

- Applies to: card, offer-card, cta
- When: a card is the primary clickable unit (e.g. product card, offer card)
- Action: Add a labeled action button inside the card; never rely solely on hover states or cursor changes to communicate interactivity
- Related principles: cta-copy-clarity
- Source: https://www.uidesign.tips/ui-tips/tags/card

## Cards Need Explicit CTA (card-explicit-cta)

Cards that rely solely on hover effects or user intuition to signal clickability miss users who don't explore; an explicit action button removes ambiguity.

- Applies to: card, cta
- When: card component is interactive and leads to a detail view or action
- Action: Include a visible button with an action-oriented label inside the card rather than relying on the entire card being clickable.
- Related principles: inform-users-beforehand
- Source: https://www.uidesign.tips/ui-tips

## Match Chart Type to Data Structure (chart-type-selection)

Choosing the wrong chart type can misrepresent data — use bar charts for discrete categorical x-axes and reserve line charts for continuous data series.

- Applies to: chart
- When: the x-axis contains a limited number of distinct categories rather than a continuous time series
- Action: Use a bar chart when x-axis options are discrete and finite; avoid line charts that imply false intermediate values between data points.
- Source: https://www.uidesign.tips/ui-tips/right-chart-type

## Checkboxes for Deferred Grouped Selection (checkbox-for-deferred-grouped-selection)

Checkboxes communicate 'select now, confirm later' semantics, while toggle switches imply instant individual effect, so mixing them misleads users about when an action takes effect.

- Applies to: checkbox-radio, form, modal
- When: users must select multiple related options that are processed together after a confirmation button
- Action: Use checkboxes (not toggles) for any grouped selection that requires a submit/apply step, and use toggle switches only for settings that activate immediately
- Source: https://uxgoodpatterns.com/example/checkbox-grouped-selection

## Checkboxes for Grouped Selection (checkbox-grouped-selection)

Checkboxes are appropriate when users select from a group and the action is deferred until an explicit submit or confirm step.

- Applies to: checkbox-radio, form
- When: users must choose multiple items from a list before triggering an action
- Action: Use checkboxes with a submit/confirm button for grouped selection; do not use toggles for this pattern
- Related principles: toggle-immediate-settings, checkbox-hierarchical-selection
- Source: https://uxgoodpatterns.com

## Checkboxes for Hierarchical Selection (checkbox-hierarchical-indeterminate)

Use checkboxes with an indeterminate state for parent-child option trees because toggle switches cannot represent partial selection of children.

- Applies to: checkbox-radio, form
- When: presenting options with a parent-child structure where partial sub-selection must be visible
- Action: use checkboxes (not toggles) with indented child items; show a mixed/dash state on the parent when only some children are selected
- Related principles: checkbox-grouped-selection, toggle-immediate-effect
- Source: https://uxgoodpatterns.com/example/checkbox-hierarchical-options

## Checkbox Indeterminate State for Hierarchies (checkbox-hierarchical-selection)

Parent checkboxes in a tree must show an indeterminate state when only some children are selected, something toggles cannot express.

- Applies to: checkbox-radio, form
- When: building hierarchical option trees where parent and child items can be independently selected
- Action: Use checkboxes with indeterminate state on parent items when partial child selections exist; avoid toggles for hierarchy
- Related principles: checkbox-grouped-selection
- Source: https://uxgoodpatterns.com

## Choice Overload (choice-overload)

Presenting too many options simultaneously degrades decision quality and overall satisfaction, making users less likely to commit to any choice.

- Applies to: pricing-table, deals-list, podium, nav
- When: the interface presents multiple selectable options at the same time
- Action: Reduce visible options by featuring a recommended default, provide search/filter tools to narrow choices, and use side-by-side comparison only for a small shortlist
- Related principles: hicks-law, progressive-disclosure
- Source: https://lawsofux.com/choice-overload

## Match Chart Type to Data Structure (choose-chart-type-carefully)

Line charts imply continuous data and can introduce misleading intermediate values when data is actually discrete or sparse; bar charts are safer for categorical x-axes.

- Applies to: chart
- When: selecting chart type for data with a limited, non-continuous x-axis (months, categories)
- Action: Use bar charts when x-axis values are discrete categories; reserve line charts for truly continuous time-series data to avoid implying non-existent intermediate data points.
- Source: https://www.uidesign.tips/ui-tips

## Chunking (chunking)

Breaking information into visually distinct, semantically related groups helps users scan quickly and understand how pieces of content relate to each other.

- Applies to: table, card, pricing-table, steps
- When: presenting a list or set of data items where relationships matter
- Action: Group related items into visually separated modules with clear labels; use whitespace, dividers, and heading hierarchy to mark boundaries between groups
- Related principles: millers-law, selective-attention
- Source: https://lawsofux.com/chunking

## Unambiguous CTA Microcopy (clear-ux-copy-cta)

Vague CTA labels ('Record', 'Start') cause users to pause and second-guess what will happen; specific language describing the exact outcome eliminates hesitation.

- Applies to: cta, button
- When: CTA triggers a process whose immediate effect is unclear (recording, posting, submitting)
- Action: Write CTA labels that name the immediate result (e.g., 'Preview recording before posting') not just the action.
- Related principles: inform-users-beforehand
- Source: https://www.uidesign.tips/ui-tips

## Copy-to-Clipboard Visual Feedback (clipboard-copy-feedback)

When a user triggers a copy action, immediately show visible confirmation so they know the operation succeeded before moving on.

- Applies to: button, alert
- When: the interface includes a 'copy' button for codes, links, API keys, or any clipboard-destined content
- Action: change button state or show a brief inline/toast notification confirming the copy succeeded; avoid silently doing nothing
- Related principles: toast-vs-inline-feedback, progressive-loading-messages
- Source: https://uxgoodpatterns.com/example/copy-feedback

## Cognitive Bias (cognitive-bias-awareness)

Users rely on mental shortcuts shaped by past experience, which can skew judgment in predictable ways that designers can account for.

- Applies to: alert, modal, callout, cta
- When: design decisions involve persuasion, warnings, or presenting comparative information
- Action: Audit UI copy and layouts for confirmation-bias traps and framing effects; present balanced information and avoid patterns that exploit shortcuts to manipulate rather than assist users.
- Related principles: peak-end-rule, serial-position-effect, chunking
- Source: https://lawsofux.com/cognitive-bias

## Cognitive Load (cognitive-load)

The mental effort required to process an interface is finite, and exceeding it causes errors, missed details, and user frustration.

- Applies to: form, modal, table, steps
- When: an interface presents dense information or requires the user to track multiple things simultaneously
- Action: Eliminate extraneous design elements that add no informational value (extraneous load) and break complex tasks into smaller steps so intrinsic load stays within comfortable limits.
- Related principles: chunking, working-memory, millers-law
- Source: https://lawsofux.com/cognitive-load

## Use Labels Cleverly 2 (color-blind-label-fallback)

Color-only differentiation fails for color-blind users; text labels must accompany color swatches or coded elements.

- Applies to: tag-chip, select, form
- When: using color as the primary differentiator between options (e.g., color picker)
- Action: Keep text labels on color swatches and coded elements even if the design would look cleaner without them, as color-blind users need the textual fallback.
- Related principles: multi-attribute-distinction
- Source: https://www.uidesign.tips/ui-tips/tags/accessibility

## Color Labels for Accessibility (color-label-accessibility)

When using color swatches or pickers, keep text labels visible to support users with color vision deficiencies.

- Applies to: select, checkbox-radio
- When: color is the primary differentiator between options in a form control
- Action: show text labels alongside color swatches by default; only omit them when context makes color unambiguous AND accessibility is not a concern
- Related principles: visual-label-preview
- Source: https://www.uidesign.tips/ui-tips/tags/labels

## Constrain Text Line Width (constrain-line-width)

Long text lines force readers to track far across the screen, increasing fatigue; keeping lines between 500–700px improves readability.

- Applies to: intro, callout
- When: displaying body copy or long-form text
- Action: Limit paragraph width to 500–700px or 60–75 characters per line using max-width or the CSS ch unit
- Source: https://www.uidesign.tips/ui-tips/tags/ui

## Contextual Label Omission (contextual-label-omission)

Labels can be omitted when the UI element itself communicates its meaning visually, but should be kept whenever color alone is used so color-blind users still have a text reference.

- Applies to: input, checkbox-radio, form
- When: a control uses a purely visual representation (such as a color swatch) to convey its value
- Action: Omit the text label only when the visual representation is unambiguous for all users; always retain a visible text label when the control relies solely on color to distinguish options.
- Source: https://www.uidesign.tips/ui-tips/use-labels-cleverly-2

## Copy-to-Clipboard Feedback (copy-clipboard-feedback)

Users need immediate visual confirmation that a copy action succeeded because the clipboard is invisible by nature.

- Applies to: button, callout
- When: providing a one-click copy action for codes, links, or values
- Action: Change the copy button label or icon immediately after click (e.g., to a checkmark) to confirm the value was copied
- Related principles: inline-feedback-over-toast
- Source: https://uxgoodpatterns.com

## Pick The Correct Element (correct-input-element)

Matching the UI control to the type of value being entered reduces friction and speeds up user input.

- Applies to: input, form, slider
- When: user must enter a constrained numeric or enumerated value
- Action: Use a stepper (+/-) control for small integer quantities instead of a free-text field; reserve text inputs only for open-ended values.
- Related principles: postels-law
- Source: https://www.uidesign.tips/ui-tips/number-input-1

## Descriptive CTA Copy (cta-copy-clarity)

Vague button labels like 'Yes' or 'No' create uncertainty; action-specific copy eliminates guessing and reduces hesitation.

- Applies to: button, cta, modal
- When: writing copy for any button that triggers a significant or irreversible action
- Action: Replace generic labels (Yes/No/Submit/Send) with sentence-style copy that names the exact action (e.g. 'Delete Account', 'Send Feedback', 'Reserve Now')
- Related principles: avoid-disabled-submit-button
- Source: https://www.uidesign.tips/ui-tips/tags/cta

## CTA Copy Eliminates Surprises (cta-copy-no-surprises)

Button and CTA labels must precisely describe what will happen next so users are never left uncertain about the outcome of their action.

- Applies to: cta, button
- When: a button or CTA triggers an action whose immediate consequence may be ambiguous to the user
- Action: Write action-specific copy that states the exact outcome (e.g., "Preview before sending" vs. "Record") to remove ambiguity and prevent friction from unexpected results
- Related principles: inform-users-beforehand, clear-button-copy
- Source: https://www.uidesign.tips/ui-tips/users-hate-surprises

## How To Enhance Hierarchy (cta-prominence)

The primary CTA must be the most visually prominent element on a page so users know exactly what to do first.

- Applies to: cta, button, card
- When: multiple interactive elements coexist on a page or card
- Action: Make the primary CTA the standout element using size, color, and weight; ensure secondary elements like tags look visually distinct from primary buttons.
- Related principles: de-emphasize-dangerous-actions
- Source: https://www.uidesign.tips/ui-tips/tags/visual-effect

## CTA Visual Prominence (cta-visual-hierarchy)

The primary call-to-action must be the most visually prominent element so users immediately know what action to take.

- Applies to: cta, button, hero
- When: designing any interface with a primary action
- Action: Make the primary CTA the highest-contrast, most visually distinct element on the screen; ensure secondary elements like tags do not compete with it
- Related principles: hero-single-primary-cta
- Source: https://www.uidesign.tips/ui-tips/tags/ui

## De-emphasize Dangerous Actions (de-emphasize-dangerous-actions)

Destructive actions should be visually subordinate to safe defaults by using multiple visual attributes (color, size, weight, placement) to reduce accidental triggering.

- Applies to: button, modal
- When: UI includes an irreversible action alongside a primary safe action
- Action: Style destructive buttons as secondary using color, smaller size, and ghost/text style; never give them the same visual weight as the primary action.
- Related principles: validate-deletion, actionable-modal-button-copy
- Source: https://www.uidesign.tips/ui-tips

## De-emphasize Destructive Actions (deemphasize-destructive-actions)

Dangerous or irreversible actions should be visually subordinate to the primary action to reduce the risk of accidental execution.

- Applies to: button, modal
- When: presenting a choice between a safe default action and a destructive one
- Action: Use secondary visual style (smaller, ghost/text button, lower contrast) for the destructive action and full-emphasis primary style for the safe action
- Related principles: descriptive-modal-button-labels
- Source: https://www.uidesign.tips/ui-tips/tags/ui

## Provide Specific Error Messages (descriptive-error-messages)

Generic error messages leave users unable to fix their mistakes; explaining the exact problem and how to resolve it is essential.

- Applies to: form, input, alert
- When: a form field fails validation
- Action: Display an inline error message next to the invalid field that explains the specific problem and what the user must do to fix it
- Related principles: avoid-disabled-submit-button
- Source: https://www.uidesign.tips/blog/top-ui-ux-design-tips-for-better-forms

## Descriptive Modal Button Copy (descriptive-modal-button-copy)

Confirmation dialog buttons must describe the specific action they perform rather than using generic words like 'Yes' or 'No' that lose meaning without context.

- Applies to: modal, button
- When: a modal or confirmation dialog has action buttons
- Action: Write button labels as short sentences that name the outcome (e.g. 'Delete account', 'Cancel subscription') instead of 'Yes', 'No', 'OK', or 'Confirm'.
- Related principles: validate-deletion, deemphasize-destructive-actions
- Source: https://www.uidesign.tips/ui-tips/tags/dangerous-actions

## Descriptive Modal Button Labels (descriptive-modal-button-labels)

Generic confirmation labels like 'Yes' or 'No' on destructive action dialogs increase the chance of user error; action-specific labels clarify consequences.

- Applies to: modal, button, cta
- When: showing a confirmation dialog for a destructive or irreversible action
- Action: Write button labels that describe the action they perform (e.g., 'Delete account' instead of 'Yes'); de-emphasize the destructive option visually
- Source: https://www.uidesign.tips/ui-tips/quick-ui-fixes

## Visible Options Over Dropdown for Small Sets (display-options-toggle)

When users must choose between 2–5 mutually exclusive options, showing all choices simultaneously as radio buttons or selectable cards eliminates one interaction and lets users compare before deciding.

- Applies to: checkbox-radio, select, card, pricing-table
- When: a selection has 2–5 distinct options that users need to evaluate side by side
- Action: Replace the dropdown with visible radio buttons, selectable cards, or a segmented control; fall back to a dropdown only when the option count reaches 6 or more, or when horizontal space is severely constrained.
- Related principles: searchable-combobox-for-long-lists, hicks-law
- Source: https://uxgoodpatterns.com/example/display-options

## Visually Distinguish Selected State (distinguish-selected-items)

Selected items in a list or grid must be immediately recognisable at a glance to confirm user choices and reduce cognitive strain.

- Applies to: checkbox-radio, tag-chip, table
- When: user can select one or more items from a list or grid
- Action: Change the background color (and optionally add a checkmark) on selected items so selection state is unambiguous without hovering.
- Related principles: von-restorff-effect
- Source: https://www.uidesign.tips/ui-tips

## Date of Birth Split Fields (dob-input-split-fields)

Three separate text inputs with auto-advance for day/month/year outperform native date pickers or long dropdowns for date of birth entry.

- Applies to: form, input
- When: collecting date of birth in a form, especially on mobile
- Action: Use three labeled text fields (DD / MM / YYYY) with auto-focus advancing on completion instead of a date picker or dropdown
- Related principles: input-auto-format
- Source: https://uxgoodpatterns.com

## Date of Birth Split Fields (dob-split-fields)

Splitting date-of-birth input into three separate text fields with auto-advance is faster and more mobile-friendly than native date pickers or long dropdowns.

- Applies to: input, form
- When: collecting a known historical date (birth date, anniversary, expiry) in a form
- Action: Use three text inputs (day, month, year) with inputmode="numeric", maxLength enforcement, auto-advance on completion, backspace-to-previous-field support, and paste parsing; add autocomplete bday-day/bday-month/bday-year attributes
- Related principles: input-auto-format, dropdown-usability
- Source: https://uxgoodpatterns.com/example/date-of-birth-input

## Doherty Threshold (doherty-threshold)

System responses under 400ms keep users in flow; delays above this threshold break concentration and reduce productivity.

- Applies to: progress, button, alert
- When: any user action triggers a system operation that takes noticeable time
- Action: Respond to every user action within 400ms at minimum with visual acknowledgement; use progress bars or animations to manage perceived wait time for longer operations, and consider that a slight artificial delay can increase perceived quality for trust-sensitive actions.
- Related principles: flow
- Source: https://lawsofux.com/doherty-threshold

## Allow Input Beyond Character Limit (dont-block-input-at-limit)

Silently blocking typing at a character limit hides the user's intent; showing overflow with visual feedback is less frustrating.

- Applies to: input, form, helper-text
- When: input fields or textareas have a character limit
- Action: Let users type past the limit, highlight the overflow text in red, and display a counter showing characters over the limit so users can decide what to trim
- Related principles: input-auto-format
- Source: https://uxgoodpatterns.com/example/dont-limit-user-input

## Use Radio Buttons for Three or Fewer Options (dropdown-vs-radio-threshold)

Dropdowns hide all options behind an extra click; for three or fewer choices, radio buttons allow users to compare all options at once.

- Applies to: select, checkbox-radio, form
- When: choosing a form control for a field with a fixed set of mutually exclusive options
- Action: Use radio buttons when there are 3 or fewer options (all visible at once); switch to a dropdown/select only when there are 4 or more options
- Source: https://www.uidesign.tips/blog/top-ui-ux-design-tips-for-better-forms

## Empty State Templates (empty-state-templates)

Replacing blank empty states with pre-made content templates accelerates onboarding by letting users experience product value immediately.

- Applies to: callout, card
- When: user encounters a zero-content state (first use, empty list, cleared data)
- Action: Populate empty states with actionable template starters instead of blank screens or plain 'No data' messages.
- Source: https://www.uidesign.tips/ui-tips

## Empty States Should Provide Starting Templates (empty-state-with-templates)

Showing pre-made templates in an empty state accelerates onboarding by letting users experience product value immediately instead of starting from a blank slate.

- Applies to: intro, callout, steps
- When: a user lands on an empty data view for the first time
- Action: Replace blank empty states with ready-to-use templates that demonstrate the product's core value and reduce time-to-first-success
- Related principles: inform-users-beforehand
- Source: https://www.uidesign.tips/ui-tips/tags/on-boarding

## FAB Visibility on Scroll (fab-hide-on-scroll-down)

Hiding a Floating Action Button when scrolling down reduces clutter and restoring it on scroll-up keeps the primary action accessible.

- Applies to: button, nav
- When: a FAB overlays a long scrollable list or feed
- Action: Hide the FAB on downward scroll and show it again on upward scroll to keep the primary action reachable without blocking content
- Related principles: scroll-to-top-button
- Source: https://uxgoodpatterns.com

## Fitts's Law — Shortcut Key Proximity (fitts-law-shortcut-proximity)

Placing keyboard shortcuts visually adjacent to their corresponding buttons reduces the memory load for power users without cluttering the UI.

- Applies to: button, cta, nav
- When: an interface exposes keyboard shortcuts for frequently used actions
- Action: Display the shortcut key label directly next to or inside the action button so users learn it passively while using the primary trigger
- Source: https://www.uidesign.tips/ui-tips/tags/cta

## Fitts's Law (fittss-law)

The time needed to tap or click a target grows with distance and shrinks with target size, so interactive elements should be large and placed close to where user attention already sits.

- Applies to: button, cta, input, nav
- When: sizing or positioning any interactive control
- Action: Make touch/click targets generously large, add adequate spacing between adjacent targets, and place primary actions near the user's natural focus area rather than far from related content
- Related principles: choice-overload, doherty-threshold
- Source: https://lawsofux.com/fittss-law

## Persistent Primary Action (FAB) (floating-action-button-persistence)

A floating action button that stays visible during scroll ensures the primary action is always one tap away, reducing friction and preventing broken intent flow.

- Applies to: button, nav, cta
- When: the page has a single dominant action and content is long enough to scroll
- Action: Keep the primary action button fixed and visible at all times; do not let it scroll out of view — use a FAB in the bottom-right corner on mobile and a persistent sidebar or header placement on desktop.
- Related principles: fittss-law
- Source: https://uxgoodpatterns.com/example/floating-action-button

## Flow (flow)

Users reach optimal engagement when task difficulty is balanced with their skill level and the interface removes unnecessary friction.

- Applies to: steps, form, progress
- When: designing multi-step or skill-dependent interactions
- Action: Match task challenge to user skill; provide continuous feedback on progress and actions taken; eliminate unnecessary friction and surface content progressively to prevent disengagement.
- Related principles: doherty-threshold, goal-gradient-effect
- Source: https://lawsofux.com/flow

## Place the Submit CTA at Form End (form-cta-placement)

Users expect to submit after filling the last field; a CTA placed near the beginning or in an unexpected location violates this mental model.

- Applies to: form, button, cta
- When: adding a submit or primary action button to any form
- Action: Position the submit button immediately below the last form field so it falls naturally at the end of the completion flow
- Related principles: fitts-law-shortcut-proximity, single-primary-cta
- Source: https://www.uidesign.tips/blog/top-ui-ux-design-tips-for-better-forms

## Disclose Field Constraints Before Input (form-field-constraints-upfront)

Revealing character limits, number ranges, or format restrictions only after the user submits causes frustration; showing them up front prevents errors.

- Applies to: input, form, helper-text
- When: a form field has any length, range, or format constraint
- Action: Display the constraint (e.g. character counter, min/max range, accepted formats) as helper text below the field before the user starts typing
- Related principles: descriptive-error-messages
- Source: https://www.uidesign.tips/blog/top-ui-ux-design-tips-for-better-forms

## Group Related Form Fields (form-group-related-fields)

Long undivided forms feel daunting; visually grouping related fields into sub-sections makes completion feel more manageable.

- Applies to: form, steps
- When: a form has more than five fields covering distinct topics
- Action: Cluster related fields into labeled sub-sections and optionally provide a partial save button per section to reduce perceived effort
- Related principles: form-single-column-layout
- Source: https://www.uidesign.tips/blog/top-ui-ux-design-tips-for-better-forms

## Place Labels Above Input Fields (form-labels-above-fields)

Labels placed to the left of fields create a Z-pattern that slows scanning; placing them above allows a faster vertical read.

- Applies to: form, input
- When: adding a label to any form field
- Action: Position the label directly above the input field it describes; if left-aligned labels are unavoidable, right-align their text to minimize scan distance
- Related principles: form-labels-always-visible, form-single-column-layout
- Source: https://www.uidesign.tips/blog/top-ui-ux-design-tips-for-better-forms

## Keep Form Labels Permanently Visible (form-labels-always-visible)

Hiding labels after a field is filled prevents users from reviewing their entries, causing confusion and errors.

- Applies to: form, input
- When: designing any input field in a form
- Action: Always display labels above input fields and never hide them when the field is filled; use floating labels only if they remain fully visible in the filled state
- Related principles: form-labels-above-fields, form-placeholder-guidance
- Source: https://www.uidesign.tips/blog/top-ui-ux-design-tips-for-better-forms

## Mark Only the Minority Field Type (form-optional-required-labeling)

Annotating every required field when most are required (or vice versa) creates unnecessary clutter; mark only the exception.

- Applies to: form, input
- When: a form mixes required and optional fields
- Action: Identify which type (required or optional) is in the minority and annotate only those fields, leaving the majority unmarked
- Source: https://www.uidesign.tips/blog/top-ui-ux-design-tips-for-better-forms

## Use Placeholders to Show Expected Format (form-placeholder-guidance)

Placeholder text that shows an example value (not just a label repeat) helps users understand the required format before they start typing.

- Applies to: input, form
- When: a field expects data in a specific format (dates, phone numbers, codes, etc.)
- Action: Set placeholder text to a realistic example of the expected value (e.g. '07 12 34 56 78') rather than repeating the field label
- Related principles: form-labels-always-visible
- Source: https://www.uidesign.tips/blog/top-ui-ux-design-tips-for-better-forms

## Use Single-Column Form Layout (form-single-column-layout)

Multi-column form grids force users into a Z-shaped reading path that is harder to follow than a simple vertical scan.

- Applies to: form, input
- When: a form has more than one or two fields
- Action: Arrange form fields in a single vertical column so users can scan from top to bottom without visual zigzagging
- Related principles: form-labels-above-fields
- Source: https://www.uidesign.tips/blog/top-ui-ux-design-tips-for-better-forms

## Gaze Direction for Attention (gaze-direction-attention)

Humans instinctively follow the eye gaze of faces in images, so pointing a character's gaze toward a CTA draws user focus there.

- Applies to: hero, cta
- When: using human or avatar imagery alongside a CTA in the hero section
- Action: Orient the subject in hero imagery to face or gaze toward the primary CTA or the next section to guide user attention naturally
- Related principles: hero-scroll-prompt, hero-always-cta
- Source: https://www.uidesign.tips/ui-tips/hero-section-cta-2

## Gaze Direction for Attention (gaze-direction-for-attention)

People instinctively follow another person's eye direction in images, so positioning a subject looking toward a key UI element steers user attention there without explicit instructions.

- Applies to: hero, cta
- When: a hero or banner uses a photo of a person alongside a primary CTA or content element
- Action: Orient the subject's gaze toward the CTA, headline, or scroll direction; use downward-looking poses to encourage scrolling and face-toward poses to highlight adjacent content.
- Source: https://www.uidesign.tips/ui-tips/tags/attention

## Goal-Gradient Effect (goal-gradient-effect)

Users accelerate effort and stay motivated as they perceive themselves getting closer to completing a goal, so visible progress increases task completion.

- Applies to: progress, steps, form
- When: user is partway through a multi-step task or funnel and motivation may wane
- Action: Display a clear progress indicator and consider providing artificial early progress to trigger the goal-gradient motivation boost and reduce drop-off.
- Related principles: hicks-law, fittss-law
- Source: https://lawsofux.com/goal-gradient-effect

## Gutenberg Z-Pattern CTA (gutenberg-cta-placement)

Users' eyes follow a Z-shaped path from top-left to bottom-right, so placing the primary CTA at the end of this flow captures maximum attention.

- Applies to: cta, hero
- When: designing landing pages or full-width hero sections
- Action: Position the primary CTA at the bottom-right of the above-the-fold area to align with the natural Z-pattern eye flow.
- Related principles: single-primary-cta-hero
- Source: https://www.uidesign.tips/ui-tips

## Gutenberg Principle (Z-Pattern Layout) (gutenberg-principle)

In text-heavy layouts users scan in a Z-pattern from top-left to bottom-right, so placing the primary CTA at the end of that path aligns with natural eye flow.

- Applies to: cta, hero, intro
- When: designing text-heavy or homepage layouts where eye flow determines engagement
- Action: Position the primary call-to-action at the bottom-right terminal point of the Z-scan path to capture users after they have absorbed the key content.
- Related principles: fittss-law
- Source: https://www.uidesign.tips/ui-tips/gutenburg-principle

## Gutenberg Z-Pattern CTA Placement (gutenberg-z-pattern-cta)

Users' eyes naturally follow a Z-shaped path from top-left to bottom-right, so placing the primary CTA at the bottom-right of a layout section increases the chance of it being seen after key content.

- Applies to: cta, hero, card
- When: designing a content block or hero where a single action should follow the reading flow
- Action: Position the primary CTA at the terminal point of the Z-pattern (bottom-right) so it appears after the user has absorbed headline and supporting content
- Related principles: single-primary-cta
- Source: https://www.uidesign.tips/ui-tips/tags/cta

## The Perfect Header (header-type-hierarchy)

A clear type scale and contrast hierarchy in headers guides readers from title to description without cognitive effort.

- Applies to: hero, intro, card
- When: designing a page or section header with a title and supporting description
- Action: Apply a 1.25x type scale between title and subtitle, use lower contrast for secondary text, set adequate line-height, and left-align for readability.
- Source: https://www.uidesign.tips/ui-tips/tags/visual-effect

## Header Typographic Hierarchy (header-typographic-hierarchy)

A well-structured header uses a consistent type scale, weight contrast, and left alignment to guide the reader's eye from title to description.

- Applies to: hero, intro
- When: designing page headers or hero sections with title plus supporting text
- Action: Use a 1.25× type scale between title and subtitle; lower subtitle contrast; set appropriate line-height; left-align for LTR reading.
- Source: https://www.uidesign.tips/ui-tips

## Header Typography Hierarchy (header-typography-hierarchy)

A well-structured header uses a clear typographic scale (title larger, subtitle smaller with lower contrast) and left alignment to guide the reader's eye from headline to description.

- Applies to: hero, intro, callout
- When: designing any section that leads with a headline and a supporting description
- Action: Use a consistent type scale (e.g. 1.25x ratio), set the subtitle to lower contrast, add adequate line-height on body text, and align text left for readability
- Source: https://www.uidesign.tips/ui-tips/how-to-design-the-perfect-header

## Above-the-Fold CTA (hero-always-cta)

Many visitors never scroll, so the hero section must always contain a clear call-to-action to capture conversion opportunity immediately.

- Applies to: hero, cta
- When: designing a landing page or homepage above the fold
- Action: Always include at least one primary CTA button visible without scrolling in the hero section
- Related principles: hero-single-primary-cta, hero-scroll-prompt
- Source: https://www.uidesign.tips/ui-tips/tags/conversions

## Scroll Prompt (hero-scroll-prompt)

Showing a sliver of the next section below the fold signals to users that more content exists and triggers curiosity to scroll.

- Applies to: hero
- When: the hero section does not fully communicate the product value on its own
- Action: Reveal the top edge of the next section or add a visible scroll cue (arrow/animation) to indicate scrollable content below
- Related principles: hero-always-cta, gaze-direction-attention
- Source: https://www.uidesign.tips/ui-tips/hero-section-prompt-scroll

## Single Primary CTA in Hero (hero-single-primary-cta)

Multiple inconsistent buttons in the hero confuse visitors; a single, consistent primary CTA focuses attention and intent.

- Applies to: hero, button, cta
- When: designing the header/hero section of a landing page
- Action: Use exactly one primary CTA button in the hero section with consistent styling and a clear action-oriented label
- Related principles: hero-always-cta
- Source: https://www.uidesign.tips/ui-tips/tags/ui

## Hick's Law (hicks-law)

Decision time grows logarithmically with the number and complexity of available choices, so reducing options speeds up user actions.

- Applies to: nav, pricing-table, form, select
- When: user faces a set of options to choose from and response speed matters
- Action: Limit the number of visible choices, highlight a recommended option, group related items, and use progressive disclosure to surface complexity only when needed.
- Related principles: choice-overload, doherty-threshold, fittss-law
- Source: https://lawsofux.com/hicks-law

## Highlight the Recommended Pricing Plan (highlight-best-pricing-plan)

Make your most popular or preferred pricing option visually stand out so users can quickly identify the best-fit choice.

- Applies to: pricing-table, card
- When: displaying multiple pricing tiers or subscription plans side by side
- Action: use at least two visual differentiators (color, size, elevation/shadow) to make the recommended plan pop out from the rest
- Related principles: visual-hierarchy-cta-prominence, hicks-law
- Source: https://www.uidesign.tips/ui-tips/tags/pricing

## Highlight the Best Pricing Plan (highlight-popular-pricing-plan)

Visually distinguishing the recommended pricing tier (using color, size, and elevation together) helps users identify the most popular choice and drives selection toward the intended plan.

- Applies to: pricing-table, offer-card
- When: presenting multiple pricing tiers or subscription options
- Action: Apply at least two differentiating styles (e.g., accent color + drop shadow + badge) to the recommended plan; never rely on a single visual cue.
- Related principles: von-restorff-effect
- Source: https://www.uidesign.tips/ui-tips

## Highlight Recommended Pricing Plan (highlight-recommended-plan)

Visually elevating the most popular plan helps users quickly identify the best choice and nudges them toward the preferred offering.

- Applies to: pricing-table, offer-card, card
- When: displaying multiple pricing tiers or product plans side by side
- Action: Differentiate the recommended plan using at least two visual attributes (color, elevation/shadow, and/or larger size)
- Source: https://www.uidesign.tips/ui-tips/tags/ui

## Always Label Icons (icon-label-support)

Icons alone are frequently misinterpreted across user groups and cultures, especially on mobile where hover labels are unavailable.

- Applies to: button, nav, cta
- When: icons are used as standalone interactive elements without accompanying text
- Action: Add a short text label beneath or beside every icon used as a standalone action, particularly in mobile navigation and toolbars
- Related principles: mobile-tooltip-tap-trigger
- Source: https://www.uidesign.tips/ui-tips/tags/mobile

## Icon Labels in Menus (icon-menu-labels)

Adding text labels next to menu icons reduces the cognitive effort required to identify actions without having to read every label fully.

- Applies to: nav
- When: designing menus or navigation with action items
- Action: Pair each menu action with a recognizable icon and highlight the active item; add text labels alongside icons for clarity
- Related principles: support-icons-with-text
- Source: https://www.uidesign.tips/ui-tips/tags/ui

## Design Better Menus (icon-plus-text-menu)

Adding an icon alongside each menu item lets users scan and identify actions without reading every label.

- Applies to: nav
- When: designing a menu or navigation list with multiple actions
- Action: Pair each menu item with a recognizable icon and highlight the currently active tab to reduce reading load and orient the user.
- Related principles: support-icons-with-labels
- Source: https://www.uidesign.tips/ui-tips/tags/visual-effect

## Support Icons With Labels (icon-text-label)

Icons alone are ambiguous — pairing them with a short text label removes interpretation errors and improves accessibility across cultures and experience levels.

- Applies to: button, nav
- When: using icons as standalone interactive or informational elements, especially on mobile where hover tooltips are unavailable
- Action: Add a concise text label beneath or beside every icon to make its purpose unambiguous without relying on hover effects.
- Source: https://www.uidesign.tips/ui-tips/tags/icon

## Support Icons With Labels (icon-text-label-pairing)

Icons without text labels are frequently misunderstood, especially across cultures or by inexperienced users, and are inaccessible on mobile.

- Applies to: nav, button, tag-chip
- When: icons serve as the primary affordance for an action or navigation item
- Action: Add a concise text label near every non-universal icon; on mobile where hover is unavailable, this is essential since tooltips cannot be triggered.
- Related principles: responsive-tooltips, color-blind-label-fallback
- Source: https://www.uidesign.tips/ui-tips/support-icons-with-text

## Inform Before Action (inform-users-beforehand)

Users hesitate to click CTAs when they are uncertain what will happen next; clarifying the outcome in advance removes conversion friction.

- Applies to: cta, button
- When: CTA triggers a significant commitment or unclear next step (e.g., 'Reserve', 'Start')
- Action: Add supporting microcopy near the CTA that previews the next step or confirms no payment/commitment is made on click.
- Source: https://www.uidesign.tips/ui-tips

## Inline Feedback Over Toast (inline-feedback-over-toast)

Contextual inline feedback tied to the triggering element is clearer than a disconnected toast notification.

- Applies to: alert, callout
- When: an action (e.g., copy link) produces a result that can be shown near the action itself
- Action: Show feedback inline next to the element that triggered the action instead of a floating toast that appears away from context
- Related principles: copy-clipboard-feedback
- Source: https://uxgoodpatterns.com

## Input Auto-Formatting (input-auto-format)

Automatically formatting structured inputs (phone, credit card, IBAN) as the user types reduces errors and cognitive load.

- Applies to: input, form
- When: collecting structured numeric inputs like phone numbers, credit card numbers, or IBANs
- Action: Apply real-time formatting masks to structured fields so the value formats itself as the user types
- Related principles: dob-input-split-fields
- Source: https://uxgoodpatterns.com

## Auto-Format Structured Input Fields (input-auto-format-structured-data)

Automatically inserting visual separators (spaces, dashes) as the user types structured data like credit card numbers or IBANs makes long strings easier to verify and reduces errors.

- Applies to: input, form
- When: a field collects structured numeric data that users need to read back and verify (credit cards, IBANs, phone numbers)
- Action: Format the displayed value with visual separators as the user types; store the raw value without spaces internally; handle paste events to clean and reformat pasted content
- Related principles: right-input-type-for-content, form-placeholder-guidance
- Source: https://uxgoodpatterns.com/example/input-auto-format

## Self-Explanatory Inputs (input-self-explanatory)

Placeholder text and appropriate input type together guide users on what to enter and reduce wrong-format submissions.

- Applies to: input, form
- When: designing form fields that require specific formats (phone, email, country code, etc.)
- Action: Use placeholder text to demonstrate the expected format, not to repeat the label; set the correct input type and use predefined values (e.g., country code selector) for common patterns.
- Source: https://www.uidesign.tips/ui-tips

## Use inputmode='numeric' Instead of type='number' (inputmode-numeric-over-type-number)

The type='number' attribute introduces browser inconsistencies and unwanted spinner controls; inputmode='numeric' triggers the numeric keyboard on mobile without those side effects.

- Applies to: input, form
- When: a field collects pure numeric data (credit cards, codes, IBANs) that should display the numeric keyboard on mobile
- Action: Set inputmode='numeric' (or type='tel' for phone numbers) instead of type='number' to get the mobile numeric keyboard without spinner arrows or scientific notation issues
- Related principles: input-auto-format-structured-data, right-input-type-for-content
- Source: https://uxgoodpatterns.com/example/input-auto-format

## Jakob's Law (jakobs-law)

Users build expectations from other products they use frequently, so designs that match familiar conventions reduce learning effort and feel more intuitive.

- Applies to: nav, form, button
- When: making structural or interaction design decisions, especially for widely-used UI patterns
- Action: Default to established conventions for navigation, controls, and layouts; when introducing a redesign, let users switch back to the familiar version temporarily so they can adapt at their own pace
- Related principles: mental-model, aesthetic-usability-effect
- Source: https://lawsofux.com/jakobs-law

## Never Disable Submit Buttons (keep-submit-button-enabled)

Disabled submit buttons give no explanation for why submission is blocked; keeping them enabled and showing errors on submit is more helpful.

- Applies to: button, form, alert
- When: a form has required fields or validation rules
- Action: Keep the submit button enabled at all times; show inline validation errors on submit attempt rather than disabling the button pre-emptively
- Source: https://uxgoodpatterns.com

## Display Keyboard Shortcuts Near Actions (keyboard-shortcuts-visible)

Power users benefit from keyboard shortcuts but often forget them; placing the shortcut hint directly next to the action button removes the memory burden.

- Applies to: button, nav
- When: UI has keyboard shortcuts for frequently used actions
- Action: Show keyboard shortcut keys as secondary labels adjacent to their corresponding action buttons or menu items.
- Source: https://www.uidesign.tips/ui-tips

## Use Labels Cleverly (label-as-value-preview)

Labels can do double duty by showing a preview of the selected value rather than just repeating the field name.

- Applies to: input, select, form
- When: a field selection has a visually meaningful output that can be previewed
- Action: Style labels to reflect the actual selected state (e.g., show capitalization style as it will appear) so users confirm their choice without switching context.
- Related principles: self-explanatory-inputs
- Source: https://www.uidesign.tips/ui-tips/tags/forms

## Law of Common Region (law-of-common-region)

Elements enclosed within a shared boundary or background are automatically perceived as a group, making it a reliable tool for communicating structure.

- Applies to: card, form, table, pricing-table
- When: you need to signal that a set of elements belongs together as a logical unit
- Action: Wrap related elements in a visible container — a border, a distinct background fill, or a card surface — to create a clear visual grouping without relying solely on proximity.
- Related principles: law-of-proximity, law-of-uniform-connectedness
- Source: https://lawsofux.com/law-of-common-region

## Law of Prägnanz (law-of-pragnanz)

The brain automatically interprets complex visuals in the simplest possible way to minimize cognitive load, so simpler UI shapes are processed and remembered more easily.

- Applies to: card, hero, modal, nav
- When: designing any visual element that must be quickly understood
- Action: reduce visual complexity to its simplest meaningful form; avoid ornamental complexity that forces the eye to work harder to interpret the element
- Related principles: hicks-law, choice-overload, law-of-common-region
- Source: https://lawsofux.com/law-of-pr%C3%A4gnanz

## Law of Proximity (law-of-proximity)

Elements placed close together are perceived as a related group, so spatial arrangement directly communicates relationships between UI components.

- Applies to: card, form, table, nav
- When: laying out any set of related UI elements that should be perceived as a unit
- Action: Place related elements close together with clearly smaller gaps than the space separating unrelated groups; use whitespace to create visual clusters that reflect semantic relationships
- Related principles: law-of-common-region, law-of-uniform-connectedness
- Source: https://lawsofux.com/law-of-proximity

## Law of Similarity (law-of-similarity)

The human eye groups visually similar elements together, so consistent shape, color, and size signal shared functionality while visual differences signal distinct interactive types.

- Applies to: nav, button, tag-chip
- When: designing interfaces with multiple element types that must be perceived as distinct groups
- Action: Use consistent visual styling (color, shape, size, movement) for elements sharing the same function; visually differentiate navigation links from body text and buttons from tags to prevent mis-grouping.
- Related principles: law-of-common-region, law-of-proximity, law-of-pragnanz
- Source: https://lawsofux.com/law-of-similarity

## Law of Uniform Connectedness (law-of-uniform-connectedness)

Elements that share a visible visual container, color, or connecting line are automatically perceived as belonging to the same group, making this a reliable tool for expressing relationships without text.

- Applies to: card, table, callout, tag-chip
- When: two or more elements need to communicate that they are related or part of the same category
- Action: Enclose related elements in a shared border, background, or frame; use a consistent color or connecting line to signal their relationship rather than relying on proximity alone.
- Related principles: law-of-common-region, law-of-proximity
- Source: https://lawsofux.com/law-of-uniform-connectedness

## Constrain Paragraph Line Width (limit-line-width)

Full-width text paragraphs cause reader fatigue and make it hard to track from the end of one line to the start of the next.

- Applies to: intro, callout, card
- When: rendering long-form text content in any component wider than a narrow column
- Action: Cap paragraph width to 500–700px (or roughly 60–80 characters per line using the CSS 'ch' unit) to maintain comfortable readability
- Source: https://www.uidesign.tips/ui-tips/line-width

## Limit Paragraph Line Width (limit-paragraph-line-width)

Text blocks that span the full container width force users to scan excessively long lines, hurting readability; capping width between 500–700 px (or ~60–80 ch) keeps reading comfortable.

- Applies to: intro, callout, card
- When: body text or long-form content is placed in a wide container
- Action: Constrain paragraph max-width to 500–700 px or use the CSS 'ch' unit (e.g. max-width: 70ch) to limit characters per line regardless of font size.
- Source: https://www.uidesign.tips/ui-tips/tags/text

## Optimal Line Width (line-width-readability)

Text lines wider than 700px cause readability fatigue; constraining line length to 500-700px or 60-80 characters per line improves reading comfort.

- Applies to: intro, callout
- When: displaying blocks of body text on wide screens
- Action: Cap paragraph widths at 700px or use the CSS `ch` unit (60-80ch) to prevent excessively long line lengths.
- Source: https://www.uidesign.tips/ui-tips

## Upgrade Key Links to Buttons (link-as-button)

Inline text links outside of articles or headers are easy to miss; styling them as buttons gives them the affordance and visual weight they need for conversion-critical paths.

- Applies to: button, cta
- When: a navigation or conversion link appears outside of nav bars, footers, or article body text
- Action: Replace plain text links for important actions with clearly styled button components; always use action-oriented copy.
- Related principles: single-primary-cta-hero
- Source: https://www.uidesign.tips/ui-tips

## Link-as-Button for Key Actions (link-as-button-for-key-actions)

Standalone calls to action that live outside headers, footers, or body text are more effective when styled as buttons rather than plain hyperlinks.

- Applies to: cta, button
- When: a navigational or conversion link sits in an isolated position away from surrounding text content
- Action: Style the link as a full button with background, padding, and clear label; use plain hyperlink style only within flowing prose or nav/footer contexts.
- Related principles: single-primary-cta-hero
- Source: https://www.uidesign.tips/ui-tips/engaging-links

## Mental Model (mental-model)

Users approach new interfaces by mapping them onto familiar systems, so designs that match existing mental models reduce the learning curve.

- Applies to: nav, card, form, steps
- When: designing navigation structures, flows, or component layouts for a domain users already know from other products
- Action: Follow established conventions for your domain (e.g. product cards, cart, checkout for e-commerce) and run user research to identify gaps between your design's model and users' expectations
- Related principles: jakobs-law
- Source: https://lawsofux.com/mental-model

## Menu Icon Labels (menu-icon-labels)

Pairing icons with menu action text helps users recognize options at a glance without reading each label fully.

- Applies to: nav
- When: designing dropdown or contextual menus with multiple actions
- Action: Add a distinct icon next to each menu item to support visual scanning and reduce reliance on text alone.
- Source: https://www.uidesign.tips/ui-tips/better-menus

## Miller's Law (millers-law)

Working memory can hold roughly 7 items at once, so grouping related information into meaningful chunks reduces cognitive overload and aids comprehension.

- Applies to: nav, form, pricing-table, steps
- When: presenting lists, options, or sequential steps to users
- Action: Organize content into chunks of 5-9 items; use visual grouping (headers, whitespace, dividers) to break larger sets into digestible sub-groups; do not arbitrarily cap lists at 7 without user testing.
- Related principles: chunking, hicks-law, cognitive-load
- Source: https://lawsofux.com/millers-law

## Mobile-Responsive Tooltips (mobile-responsive-tooltips)

Hover-triggered tooltips are invisible on touch devices, so a tappable help icon must be added as an alternative trigger on mobile interfaces.

- Applies to: helper-text, button, input
- When: a tooltip is attached to an element that mobile users will interact with
- Action: Next to any hover-only tooltip, place a small tappable icon (e.g. a question mark); on tap, reveal the tooltip text inline or as a popup so touch users can access the same contextual help.
- Source: https://www.uidesign.tips/ui-tips/tags/tooltip

## Make Tooltips Touch-Accessible (mobile-tooltip-tap-trigger)

Hover-triggered tooltips are invisible on touch devices, so a dedicated tap target must be provided to surface the same information on mobile.

- Applies to: button, input, helper-text
- When: a UI element has a tooltip that is triggered on hover in the desktop layout
- Action: Add a tappable help icon (e.g. info circle) adjacent to the element that reveals the tooltip text on tap for touch devices
- Related principles: icon-label-support
- Source: https://www.uidesign.tips/ui-tips/tags/mobile

## Modal Autofocus (modal-autofocus)

Automatically focusing the primary input when a modal opens eliminates the extra click users would otherwise need to start interacting.

- Applies to: modal, input, form
- When: a modal contains a single input field or a clearly primary field (e.g. search, quick-add)
- Action: Set autofocus on the main input when the modal opens; reserve this only for single-field or search modals, not confirmation dialogs or multi-field forms without clear hierarchy.
- Related principles: modal-closing-interactions
- Source: https://uxgoodpatterns.com/example/autofocus-modal

## Autofocus Modal Input (modal-autofocus-input)

When a modal contains a single primary input, auto-focusing it saves the user a tap and speeds up task completion.

- Applies to: modal, input
- When: a modal opens with a single input field as its primary purpose
- Action: Set autofocus on the input when the modal opens so the user can start typing immediately without clicking
- Related principles: modal-multiple-close-methods
- Source: https://uxgoodpatterns.com

## Modal Multiple Close Methods (modal-multiple-close-methods)

Standard modals should support at least three dismissal paths — X button, backdrop click, and Escape key — to respect different user preferences and interaction styles.

- Applies to: modal
- When: implementing any standard dialog, lightbox, settings panel, or non-critical modal
- Action: Enable X button, outside-click, and Escape key dismissal by default; disable outside-click only for destructive confirmations, loading states, or multi-step wizards, but always keep explicit Cancel/Confirm buttons; return focus to the triggering element on close
- Related principles: autofocus-modal-input
- Source: https://uxgoodpatterns.com/example/modal-closing

## Multi-Attribute Visual Differentiation (multi-attribute-differentiation)

Relying on color alone to differentiate elements creates accessibility barriers for color-blind users; combining color with shape, icon, and size ensures all users can distinguish elements.

- Applies to: button, tag-chip, alert
- When: designing elements that must be visually distinct (e.g., primary vs secondary button, error vs success)
- Action: Always combine at least two attributes (color + icon, or color + shape) when distinguishing functionally different elements.
- Related principles: de-emphasize-dangerous-actions
- Source: https://www.uidesign.tips/ui-tips

## Multi-Attribute Visual Distinction (multi-attribute-distinction)

Using only color to distinguish interactive element types fails for colorblind users; always combine color with another attribute.

- Applies to: button, tag-chip, cta
- When: differentiating interactive elements that could be confused with one another
- Action: Combine at least two visual attributes (color + icon, color + shape, color + label) to distinguish element types for accessibility
- Source: https://www.uidesign.tips/ui-tips/tags/ui

## Nested Border-Radius Ratio (nested-border-radius-ratio)

When a rounded element sits inside another rounded container, the outer radius should be roughly twice the inner radius to keep the geometry visually coherent.

- Applies to: card, modal
- When: placing an image, avatar, or inner element with its own border-radius inside a card or container that also has rounded corners
- Action: Set outer border-radius to approximately 2x the inner element's border-radius to avoid mismatched curvatures
- Source: https://www.uidesign.tips/ui-tips/border-radius-consistency

## Occam's Razor (occams-razor)

Prefer the simplest design that achieves the goal; strip every element that does not contribute to function.

- Applies to: form, modal, nav, card
- When: reviewing a design for unnecessary complexity or redundant elements
- Action: Remove UI elements one by one; keep removing until further removal would break the design's core function.
- Related principles: aesthetic-usability-effect, pareto-principle
- Source: https://lawsofux.com/occams-razor

## OTP Auto-Submit (otp-auto-submit)

Auto-submitting a verification code when the last digit is entered removes a redundant confirmation step.

- Applies to: input, form
- When: collecting a fixed-length OTP or verification code
- Action: Trigger form submission automatically once all digits are filled; do not require the user to press a verify button
- Related principles: otp-paste-support
- Source: https://uxgoodpatterns.com

## OTP Paste Support (otp-paste-support)

Allowing users to paste a full verification code into OTP fields eliminates error-prone digit-by-digit typing and dramatically improves mobile usability.

- Applies to: input, form
- When: collecting verification codes, 2FA tokens, or any multi-digit OTP
- Action: Enable clipboard paste on OTP input fields so the entire code fills automatically; auto-advance focus between digit fields when typing manually.
- Related principles: auto-submit-verification-code
- Source: https://uxgoodpatterns.com/example/verification-code-input

## Paradox of the Active User (paradox-of-the-active-user)

Users skip documentation and start using products immediately, so guidance must be embedded contextually in the interface rather than front-loaded as instructions.

- Applies to: intro, callout, helper-text
- When: designing onboarding or feature introduction for new users
- Action: Embed contextual guidance (tooltips, inline hints, progressive disclosure) within the flow of actual tasks rather than requiring users to read manuals or tutorials before starting
- Related principles: aesthetic-usability-effect, occams-razor
- Source: https://lawsofux.com/paradox-of-the-active-user

## Pareto Principle (pareto-principle)

Roughly 80% of outcomes stem from 20% of causes, so design effort should concentrate on the small set of features and flows that deliver the most value to most users.

- Applies to: nav, cta, hero, steps
- When: prioritising which features or UI areas to improve
- Action: Identify the 20% of actions or features your users rely on most and optimise those paths first before tackling long-tail edge cases.
- Related principles: occams-razor, aesthetic-usability-effect
- Source: https://lawsofux.com/pareto-principle

## Parkinson's Law (parkinsons-law)

Tasks expand to fill the time available for them, so designing forms and flows to match users' expected completion time directly improves experience.

- Applies to: form, steps, input
- When: designing multi-step flows, checkout processes, or any form where completion speed matters
- Action: Reduce actual task completion time to below the user's mental estimate by enabling autofill, smart defaults, and progressive disclosure; eliminate unnecessary steps and fields to prevent task inflation
- Related principles: doherty-threshold, paradox-of-the-active-user
- Source: https://lawsofux.com/parkinsons-law

## Peak-End Rule (peak-end-rule)

Users judge the overall quality of an experience by its emotional peak and its final moment, not by the average of all moments.

- Applies to: modal, steps, alert, progress
- When: designing the emotional arc of a user journey or flow
- Action: Invest heavily in the most impactful moments (e.g., success confirmation, completion screens) and the final step of any flow; add delight, personality, or relief at those points because they disproportionately shape lasting memory.
- Related principles: serial-position-effect
- Source: https://lawsofux.com/peak-end-rule

## Header Typography Hierarchy (perfect-header-hierarchy)

A well-structured header uses stronger weight for the title, a scaled type system, lower contrast for subtitles, and proper line height to guide reading order.

- Applies to: hero, intro
- When: designing a page or section header
- Action: Apply bolder weight to titles, use a 1.25× type scale between levels, reduce subtitle contrast, and set appropriate line height for descriptive text
- Related principles: constrain-line-width
- Source: https://www.uidesign.tips/ui-tips/tags/ui

## Postel's Law (postels-law)

Interfaces should accept a wide range of user inputs flexibly while producing consistent, well-formed output.

- Applies to: form, input, select
- When: designing how an interface accepts and processes user input
- Action: Accept variable, imperfect input from users gracefully (auto-correct, normalize, tolerate edge cases) and provide clear feedback when boundaries are exceeded — never force the user to conform to brittle input rules.
- Related principles: hicks-law, law-of-pragnanz
- Source: https://lawsofux.com/postels-law

## Prioritize UX Over Short-Term Conversions (prioritize-ux-over-conversions)

Placing commercially motivated elements in positions that generate accidental clicks trades a few extra conversions for significant user frustration and long-term trust erosion.

- Applies to: nav, cta
- When: considering placement of revenue-generating features in habitual navigation spots
- Action: Never replace high-frequency utility navigation items with promotional elements; accidental clicks from habit create negative experiences.
- Source: https://www.uidesign.tips/ui-tips

## Progressive Loading Messages (progressive-loading-messages)

Displaying contextual status messages during long operations tells users what is happening and reduces perceived wait time.

- Applies to: progress, alert
- When: an operation takes more than 2–3 seconds to complete
- Action: Replace a static spinner with sequential contextual messages that describe what the system is currently doing
- Related principles: skeleton-loading
- Source: https://uxgoodpatterns.com

## Prompt to Scroll with Peek (prompt-scroll-peek)

Showing a sliver of the next section below the fold signals that more content exists and encourages users to scroll rather than bounce.

- Applies to: hero, intro
- When: hero content alone doesn't fully convey product value
- Action: Crop the hero section so that the top edge of the next section is partially visible, prompting curiosity-driven scrolling.
- Source: https://www.uidesign.tips/ui-tips

## Make Tooltips Responsive (responsive-tooltips)

Hover-triggered tooltips fail on mobile; a tappable help icon is needed to surface the same information on touch devices.

- Applies to: helper-text, button, input
- When: a tooltip provides essential context for an element on both desktop and mobile
- Action: Add a dedicated tappable help icon (e.g., question mark) next to the element so mobile users can access tooltip content without relying on hover.
- Related principles: support-icons-with-labels
- Source: https://www.uidesign.tips/ui-tips/tags/accessibility

## Mobile-Friendly Tooltips (responsive-tooltips-mobile)

Hover-triggered tooltips are invisible on touch devices; replacing them with tap-activated help icons ensures mobile users can access supplementary information.

- Applies to: button, helper-text
- When: UI uses hover tooltips for contextual help on elements that also appear on mobile
- Action: Add a tappable help icon (e.g., ?) next to the trigger element that reveals tooltip text on tap, replacing or supplementing hover-only behavior.
- Source: https://www.uidesign.tips/ui-tips

## Choose the Right Input Control (right-input-element)

Matching the UI control type to the nature of the value (e.g., stepper for small integers vs. free-text field) makes data entry faster and reduces errors.

- Applies to: input, form
- When: collecting numeric or bounded values from users
- Action: Replace generic text inputs with purpose-built controls (number stepper, date picker, select) when the expected value range is small or well-defined.
- Related principles: input-self-explanatory
- Source: https://www.uidesign.tips/ui-tips

## Match Input Type to Data Type (right-input-type-for-content)

Using a generic text field for specialized data (phone numbers, dates, colors) creates unnecessary friction; native or purpose-built input types reduce effort.

- Applies to: input, form, select
- When: a field collects a known structured data type
- Action: Use the semantically correct input type or a dedicated control for each data type (e.g. number picker for integer quantities, date picker for dates, tel for phone)
- Related principles: form-placeholder-guidance
- Source: https://www.uidesign.tips/blog/top-ui-ux-design-tips-for-better-forms

## Increase Padding on Non-Rounded Card Edges (rounded-card-edge-padding)

When a card has rounded corners but contains sharp-edged elements near the boundary, use larger padding on those edges to avoid visual tension.

- Applies to: card, offer-card
- When: a card has a significant border-radius but inner content (text, icons) sits close to a straight edge
- Action: Apply double the default padding on card edges where the content is not itself rounded
- Related principles: card-border-radius-consistency
- Source: https://www.uidesign.tips/ui-tips/tags/card

## Rounded Card Padding Compensation (rounded-card-padding)

Flat-edged content (text, icons) inside rounded cards needs extra inner padding on the non-rounded edges to look optically balanced.

- Applies to: card, offer-card
- When: a rounded card contains flat-edged elements like icons or left-aligned text near the card border
- Action: Apply approximately double padding on the side where non-rounded elements (text, icons) meet the card edge to achieve visual balance.
- Source: https://www.uidesign.tips/ui-tips/round-card-padding

## Prompt User to Scroll (scroll-prompt)

Revealing a glimpse of below-the-fold content signals there is more to see and encourages scrolling.

- Applies to: hero, intro
- When: the hero section alone does not convey the full product value
- Action: Show the top edge of the next section or a scroll indicator so users know more content exists below.
- Source: https://www.uidesign.tips/ui-tips/tags/visual-effect

## Scroll-to-Top Shortcut (scroll-to-top-button)

Long pages should provide a floating scroll-to-top button that appears only after the user scrolls past a threshold, offering an instant way back without requiring manual reverse scrolling.

- Applies to: nav, button
- When: page content exceeds 2-3 viewport heights
- Action: Show a fixed bottom-right arrow button after 300-500px of scroll; use smooth scroll behavior; hide on short pages or when sticky nav already covers this need.
- Source: https://uxgoodpatterns.com/example/scroll-to-top

## Searchable Combobox for Long Lists (searchable-combobox-for-long-lists)

When a dropdown has more than roughly 10–15 options, replacing it with a type-to-filter combobox dramatically reduces selection time and cognitive load.

- Applies to: select, input, form
- When: a select element contains 15 or more options, or the list is data-driven and can grow
- Action: Replace the native select with a searchable combobox; show recently used or popular items first for very large lists, and display a clear 'No results' state when the query matches nothing.
- Related principles: display-options-toggle, hicks-law
- Source: https://uxgoodpatterns.com/example/dropdown-usability

## Searchable Select for Long Lists (searchable-select)

A native dropdown with many options is hard to scan; a searchable select component drastically reduces the effort needed to find an option.

- Applies to: select, form
- When: a dropdown contains more than 10–15 options
- Action: Replace long native dropdowns with a searchable select component that filters options as the user types
- Source: https://uxgoodpatterns.com

## Selectable Cards or Radio Buttons for Display Options (selectable-cards-for-options)

Selectable card groups or radio buttons make single-choice options clearer and more visually intuitive than ambiguous checkboxes.

- Applies to: checkbox-radio, card, form
- When: users must choose one option from a small set of mutually exclusive display configurations
- Action: Use selectable cards or radio button groups instead of checkboxes for exclusive single-choice options like subscription plans
- Related principles: toggle-immediate-settings
- Source: https://uxgoodpatterns.com

## Selective Attention (selective-attention)

Users automatically filter out stimuli unrelated to their current goal, so designers must actively guide attention toward relevant actions and information.

- Applies to: hero, callout, alert, card
- When: placing important content or actions on a page that also contains secondary information
- Action: Guide focus with strong visual hierarchy; avoid ad-like styling for real content, and ensure simultaneous competing changes don't cancel each other's noticeability
- Related principles: chunking, von-restorff-effect
- Source: https://lawsofux.com/selective-attention

## Self-Demonstrating Labels (self-demonstrating-labels)

When possible, render option labels in the style they represent so users can preview the effect of their choice before selecting it.

- Applies to: select, input, form
- When: a control lets users choose a visual style, format, or transformation (e.g. text capitalization, font, color)
- Action: Style each option label to visually reflect what selecting it would produce, so the label doubles as a live preview.
- Source: https://www.uidesign.tips/ui-tips/use-labels-cleverly

## Self-Explanatory Input Fields (self-explanatory-inputs)

Input placeholders that guide rather than repeat labels, combined with the right input type, reduce user confusion and data errors.

- Applies to: input, form
- When: designing form inputs, especially for structured data like phone numbers or country codes
- Action: Write placeholder text that gives an example or contextual hint; use input type and predefined values (e.g., country code prefix) to constrain format
- Related principles: input-auto-format
- Source: https://www.uidesign.tips/ui-tips/tags/ui

## Serial Position Effect (serial-position-effect)

Users most reliably recall the first and last items in any sequence, so item placement in lists and navigation directly affects what gets remembered.

- Applies to: nav, deals-list, steps, podium
- When: ordering items in a list, menu, or sequential flow
- Action: place the most important actions or items at the beginning or end of sequences; put low-priority items in the middle where recall is weakest
- Related principles: peak-end-rule, chunking
- Source: https://lawsofux.com/serial-position-effect

## Place Keyboard Shortcuts Next to Their Action (shortcut-proximity)

Displaying keyboard shortcut hints directly adjacent to the action button removes the need to memorise them, leveraging Fitts's Law to minimise the cognitive distance between hint and action.

- Applies to: button, cta, nav
- When: an interface has power-user keyboard shortcuts for important actions
- Action: Show the shortcut key label physically next to its corresponding button so users discover and learn shortcuts in context
- Related principles: fittss-law
- Source: https://www.uidesign.tips/ui-tips/tags/on-boarding

## Display Shortcuts Next to Actions (shortcuts-next-to-actions)

Placing keyboard shortcut hints adjacent to their associated button removes the need to memorize them.

- Applies to: button, nav
- When: designing interfaces that support keyboard shortcuts for power users
- Action: Show keyboard shortcut hints inline next to the action button they trigger
- Source: https://www.uidesign.tips/ui-tips/tags/ui

## One Primary CTA per Screen (single-primary-cta)

Multiple competing primary buttons fragment attention and lower conversion; a single dominant action focus guides users more effectively.

- Applies to: cta, hero, button
- When: designing a hero section, landing page fold, or any high-stakes conversion surface
- Action: Limit the screen to one visually dominant CTA; demote secondary actions to ghost or text-link variants
- Related principles: gutenberg-z-pattern-cta
- Source: https://www.uidesign.tips/ui-tips/tags/cta

## Single Primary CTA in Hero (single-primary-cta-hero)

Using multiple competing CTAs in the hero section confuses visitors; a single consistently styled primary button focuses conversion intent.

- Applies to: hero, cta, button
- When: designing the hero or above-the-fold section of a landing or product page
- Action: Restrict the hero to one primary CTA button; ensure its style (color, size, copy) is consistent and not duplicated elsewhere in the hero.
- Related principles: above-fold-cta, gutenberg-cta-placement
- Source: https://www.uidesign.tips/ui-tips/hero-section-consistency

## Skeleton Loading (skeleton-loading)

Showing placeholder shapes that mirror expected content layout makes loading feel faster and less disruptive than a generic spinner.

- Applies to: card, table, deals-list
- When: content takes more than ~300ms to load and has a predictable structure
- Action: Replace spinners with animated skeleton shapes that match the dimensions and layout of the actual content; fade them out smoothly once data arrives.
- Related principles: progressive-loading-messages
- Source: https://uxgoodpatterns.com/example/skeleton-loading

## Social Login First (social-login-placement)

Placing social login options above email/password authentication lowers friction and boosts conversion by surfacing the fastest path first.

- Applies to: form, button
- When: designing authentication or registration screens
- Action: Put social login buttons at the top; keep email/password below as a fallback for privacy-conscious users.
- Related principles: single-primary-cta-hero
- Source: https://www.uidesign.tips/ui-tips

## Submit Button Loading State (submit-button-loading-state)

Showing a loading indicator on a submit button after click prevents double submissions and confirms the action was received.

- Applies to: button, form
- When: a form submission triggers an async operation
- Action: Disable the submit button and show a spinner or loading label immediately after the first click, until the operation completes
- Related principles: keep-submit-button-enabled
- Source: https://uxgoodpatterns.com

## Support Icons With Labels (support-icons-with-labels)

Icons alone are ambiguous across cultures and experience levels; a text label alongside each icon ensures universal comprehension.

- Applies to: nav, button, tag-chip
- When: using icons as primary UI affordances, especially on mobile where hover is unavailable
- Action: Always pair icons with a visible text label unless the icon meaning is universally unambiguous (e.g., X for close); this is non-negotiable on mobile.
- Related principles: responsive-tooltips
- Source: https://www.uidesign.tips/ui-tips/tags/accessibility

## Support Icons With Text Labels (support-icons-with-text)

Icons alone are ambiguous across cultures and experience levels, especially on mobile where hover tooltips are unavailable.

- Applies to: button, nav
- When: using icons as the sole identifier for actions, especially in mobile interfaces
- Action: Add a short text label beneath or beside each icon to eliminate ambiguity; do not rely on hover tooltips for mobile
- Related principles: icon-menu-labels
- Source: https://www.uidesign.tips/ui-tips/tags/ui

## Label Every Icon (support-icons-with-text-labels)

Icons alone are frequently misinterpreted across different cultures and experience levels; adding a short text label eliminates ambiguity, especially on mobile where hover is unavailable.

- Applies to: button, nav
- When: using icons as standalone interactive elements, especially on mobile
- Action: Add a short descriptive text label beneath or beside every icon that serves as an interactive control; on mobile this is mandatory.
- Source: https://www.uidesign.tips/ui-tips

## Tesler's Law (teslers-law)

Every system has irreducible complexity that must be handled either by the product or the user — good design absorbs it so users don't have to.

- Applies to: form, steps, modal
- When: simplifying complex processes or workflows
- Action: Invest engineering and design effort to absorb inherent task complexity internally (smart defaults, contextual help, auto-fill) rather than exposing that complexity to users through extra steps or decisions.
- Related principles: hicks-law, law-of-pragnanz
- Source: https://lawsofux.com/teslers-law

## Toggle Switches for Immediate Settings (toggle-for-immediate-effect)

Toggle switches communicate instant on/off changes, while checkboxes imply deferred selection requiring explicit submission.

- Applies to: checkbox-radio, form
- When: a setting takes effect immediately and is independent of other settings
- Action: Use a toggle switch for any independent on/off preference that applies instantly; reserve checkboxes for grouped selections that require a submit action or have parent-child relationships.
- Source: https://uxgoodpatterns.com/example/toggle-immediate-effect

## Toggle for Immediate Settings (toggle-immediate-settings)

Toggles signal that a setting takes effect instantly, while checkboxes imply deferred action requiring an explicit save.

- Applies to: checkbox-radio, form
- When: building settings panels where options activate immediately without a submit step
- Action: Use toggle switches for independent, instantly-applied settings; reserve checkboxes for batch selections that require confirmation
- Related principles: checkbox-grouped-selection, checkbox-hierarchical-selection
- Source: https://uxgoodpatterns.com

## Uniform Width for Uneven Elements (uniform-width-for-uneven-elements)

When aligning a row of elements with different natural widths, giving all items the same fixed width — based on the widest element — makes the layout feel optically balanced even with equal spacing.

- Applies to: card, button, tag-chip
- When: a horizontal group of items have varying label lengths or icon sizes that make equal-gap alignment look misaligned
- Action: Measure the widest element, then apply that width to all siblings in the row so spacing appears consistent to the eye.
- Source: https://www.uidesign.tips/ui-tips/align-unever-items

## UX Over Accidental Conversions (ux-over-accidental-clicks)

Optimizing placement to generate accidental clicks degrades the experience for many users and harms long-term retention more than any conversion gain is worth.

- Applies to: nav, cta
- When: considering layout changes that trade user experience for short-term conversion metrics
- Action: Reject any placement decision that generates accidental clicks; prioritize intuitive, expected positioning over conversion-baiting
- Source: https://www.uidesign.tips/ui-tips/ux-vs-conversions

## Validate Deletion (validate-deletion)

Permanent delete actions must be confirmed before execution to protect users from accidental data loss caused by misclicks.

- Applies to: modal, button
- When: user triggers an irreversible delete or destructive action
- Action: Always intercept deletion with an inline or modal confirmation step; offer undo where engineering allows; never execute permanent deletes on a single unconfirmed click.
- Related principles: de-emphasize-dangerous-actions, actionable-modal-button-copy
- Source: https://www.uidesign.tips/ui-tips/how-to-validate-deletion

## Use Multiple Attributes to Distinguish Elements (visual-distinction-multi-attribute)

Differentiating UI elements with both color and icon (not color alone) improves accessibility for colorblind users while strengthening visual hierarchy.

- Applies to: button, alert, tag-chip
- When: elements of different types or states appear together and must be told apart
- Action: Combine at least two visual attributes (e.g. color + icon) to distinguish elements; never rely on color alone
- Source: https://www.uidesign.tips/ui-tips/tags/button

## CTA Visual Hierarchy (visual-hierarchy-cta-prominence)

The primary action must be the most visually dominant element on screen, clearly distinct from secondary elements like tags or links.

- Applies to: cta, button, card
- When: a screen contains multiple interactive elements of varying importance
- Action: make the primary CTA visually dominant using weight, size, and color; ensure secondary elements (tags, labels) look distinctly different from primary buttons
- Related principles: above-fold-cta, right-input-element
- Source: https://www.uidesign.tips/ui-tips/quick-ui-fixes-1

## Visual Hierarchy Techniques (visual-hierarchy-hacks)

Combining opacity reduction, bold weight, consistent type-scale ratios, left alignment, and element grouping creates a clear visual hierarchy that guides user attention in the intended order.

- Applies to: hero, card, intro
- When: designing any content-heavy layout that needs to communicate priority
- Action: Reduce opacity of secondary text, apply bold to primary labels, scale type at 1.25× between levels, left-align for LTR layouts, and group semantically related elements spatially.
- Related principles: header-typographic-hierarchy, whitespace-over-dividers
- Source: https://www.uidesign.tips/ui-tips/visual-hierarchy

## Visual Label Preview (visual-label-preview)

Complement option labels with a live visual preview of the selected value so users can judge outcomes before committing.

- Applies to: select, checkbox-radio, input
- When: a form control has options whose appearance or effect can be visually shown (e.g. text style, color)
- Action: render labels as styled examples of their own value (e.g. show capitalization label in that capitalization style) to make choice outcomes self-evident
- Source: https://www.uidesign.tips/ui-tips/tags/labels

## Von Restorff Effect (von-restorff-effect)

Among visually similar items, the one that stands out visually is most likely to be noticed and remembered, so important actions or information should be made distinctively different.

- Applies to: button, cta, pricing-table, offer-card
- When: one item in a set of similar elements (plan, feature, action) needs to be prioritised
- Action: Make the key element visually distinctive using color, size, shape, or motion; do not rely on color alone to ensure accessibility for users with color vision deficiencies; apply emphasis sparingly to avoid dilution.
- Related principles: highlight-popular-pricing-plan, multi-attribute-differentiation
- Source: https://lawsofux.com/von-restorff-effect

## Prefer Whitespace Over Dividers (whitespace-over-dividers)

Using whitespace to separate menu sections reduces visual noise compared to dividers, making the UI feel cleaner while still providing enough separation.

- Applies to: nav, divider
- When: separating distinct groups within a navigation menu or list
- Action: Use whitespace between groups as the primary separator; add dividers only between major sections if extra emphasis is needed; avoid dividers between every individual item.
- Source: https://www.uidesign.tips/ui-tips

## Working Memory (working-memory-limits)

Human working memory can hold only 4-7 chunks of information for about 20-30 seconds, so interfaces must minimise what users need to memorise.

- Applies to: form, table, steps, modal
- When: users must carry information from one screen or step to another
- Action: Carry critical information forward across screens (e.g. comparison tables, order summaries), differentiate visited items visually, and provide breadcrumbs so users never have to rely on recall.
- Related principles: chunking, cognitive-load, millers-law
- Source: https://lawsofux.com/working-memory

## Zeigarnik Effect (zeigarnik-effect)

People retain uncompleted tasks more readily in memory than completed ones, so showing partial progress motivates users to return and finish.

- Applies to: progress, steps
- When: user is partway through a multi-step process and may abandon before completing
- Action: Display clear progress indicators and provide artificial progress toward a goal (e.g., profile completion bars) to increase motivation to finish; add signifiers hinting at content still to be discovered.
- Related principles: goal-gradient-effect, chunking
- Source: https://lawsofux.com/zeigarnik-effect
