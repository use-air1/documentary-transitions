# slug | family | sound | duration | use | avoid
ROWS = """
film-shutter|Film / optical|shutter|0.42|Photographic chapter or photographic evidence|Interview emotion or live continuous event
film-gate|Film / optical|gate|0.58|Archival material change, analog film cue|Implying source footage is authentic film
film-burn|Film / optical|burn|0.66|Strongly motivated archival or memory passage|Frequent cuts or photosensitive audience
light-leak|Film / optical|flicker|0.80|Sunlit exterior to another scene|Unmotivated decoration or repeated flashing
dark-frame|Film / optical|cloth|0.40|A decisive chapter boundary|A small cut within spoken continuity
exposure-ramp|Film / optical|air-soft|0.70|A motivated change in available light|Changing evidence appearance
rack-focus|Film / optical|lens|0.88|Shift attention from object to new scene|Misleading documentary continuity
defocus-cut|Film / optical|lens-soft|0.50|Two shots with similar shallow focus|Evidence requiring crisp uninterrupted viewing
whip-pan|Camera / movement|whip|0.58|Matching horizontal motion across shots|Static interview or arbitrary camera motion
tilt-sweep|Camera / movement|vertical-air|0.64|Matching upward movement or geography reveal|Dropping text or captions out of frame
zoom-in-cut|Camera / movement|zoom-in|0.64|Moving from wide context to detail|Making unrelated locations appear adjacent
zoom-out-cut|Camera / movement|zoom-out|0.72|Moving from detail to wider context|False spatial continuity
push-through|Camera / movement|push|0.76|A doorway or dark foreground edge|No actual visual motivation available
lateral-occlusion|Camera / movement|cloth-sweep|0.72|Use an aligned moving foreground occluder|Default synthetic matte in factual evidence
motion-smear|Camera / movement|air-fast|0.44|Brief movement conceals scene change|Need crisp detail at edit
handheld-settle|Camera / movement|soft-tap|0.62|Handheld camera settles into next scene|Artificial movement on testimony
exclusion-bridge|Compositing|reverse-air|0.80|Brief abstract visual link between motifs|Source evidence needing accurate colors
difference-bridge|Compositing|reverse-tick|0.52|Aligned silhouettes and graphic research montage|Unaligned footage or evidence alteration
luma-shadow|Compositing|low-air|0.85|Shadow structure supports a localized dark pulse at cut|Too much low contrast or flicker
luma-highlight|Compositing|bright-air|0.82|Shared highlight shape supports a localized exposure pulse at cut|Faces or source color fidelity
grain-exchange|Compositing|grain|0.70|Textural archive section change|Too many noisy beats
haze-bridge|Compositing|haze|0.90|Atmosphere links landscape scenes|Fabricating smoke or environmental evidence
paper-snap|Desk / archive|paper-tick|0.62|Replace one labeled document with another|Live-action dialogue without archive motif
page-curl|Desk / archive|page-turn|0.90|Move between document pages|Unrelated live-action shots
document-overlay|Desk / archive|paper-rustle|0.84|Temporarily overlay new document on current image|Covering essential source credit
photo-stack|Desk / archive|photo-place|0.80|Organize supplied photos or evidence|Presenting imagined evidence as authentic
contact-sheet|Desk / archive|film-slide|0.70|Move across neighboring photographic frames|Misleading physical source treatment
torn-paper|Desk / archive|paper-tear|0.80|Editorial collage between sourced graphic elements|Sensationalizing real harm
geometry-match|Editorial match|muted-tick|0.16|Same silhouette or framing; confirm alignment yourself|Any unmatched geometry
action-match|Editorial match|action-tap|0.12|Same stage and direction of action; confirm yourself|Unmatched timing or fake sequential event
color-match|Editorial match|color-tap|0.28|Strong shared color field; hard cut after confirming visual link|Distorting source colors
sound-bridge|Editorial match|room-tail|0.12|Quiet scene cut with an anticipatory sound cue|Replacing actual dialogue or room tone
""".strip()
CAT={r.split('|')[0]:dict(zip(('id','family','sfx','duration','use','avoid'),r.split('|'))) for r in ROWS.splitlines()}
for v in CAT.values(): v['duration']=float(v['duration'])
# v1.1: motivated, restrained physical and compositing mechanisms plus editorial
# cut recipes whose visual mechanism is honestly a direct cut.
NEW_ROWS = """
focus-plane-cut|Film / optical|lens-plane|0.88|Shift between two focused subjects via a passing focus plane|Critical evidence text or unrelated focus
aperture-breathe|Film / optical|aperture|0.66|Lens adjustment between connected photographic shots|Using it as a generic decorative iris
soft-exposure-dip|Film / optical|exposure-dip|0.62|Brief lighting dip motivates a scene cut|Dark interview faces
mono-bridge|Film / optical|mono-air|0.80|Connect monochrome archival media to neutral imagery|Misrepresenting original evidence colors
white-balance-bridge|Film / optical|balance-air|0.76|A motivated change between warm and cool light|Uncorrected evidence material
contrast-settle|Film / optical|soft-mech|0.62|Flat archive scan into restored image or graphic context|Altering material represented as evidence
highlight-bloom|Film / optical|bloom-air|0.76|Strong highlight or luminous window motivates cut|Repeated light changes
halation-bridge|Film / optical|halation|0.78|Backlit scenes with authentic analog context|Everyday digital interview footage
chromatic-lens-cut|Film / optical|glass-click|0.50|Very small optical displacement during lens movement|Glitch-like exaggeration or captions
film-weave|Film / optical|weave|0.54|Brief analog projection splice|Fabricating film provenance
snapshot-freeze|Film / optical|snapshot|0.64|A photo moment deliberately held then released to next shot|Unannounced freeze of factual action
radial-shutter-zoom|Camera / movement|radial-air|0.62|Lens zoom blur hides an aligned cut|Stationary dialogue
roll-settle|Camera / movement|roll-air|0.68|Small deliberate roll follows a change of camera angle|Unmotivated rotation
lateral-glide-cut|Camera / movement|glide-air|0.80|Two slow lateral moves with shared direction|No movement match
vertical-rise-cut|Camera / movement|rise-air|0.76|Matching elevator camera or vertical motion|Artificial spatial continuation
parallax-crossover|Camera / movement|depth-air|0.86|Foreground mask and background move at different rates into cut|Unmasked source represented as real separated depth
focal-anchor-match|Camera / movement|anchor-tick|0.70|Recenter corresponding source motifs toward same anchor at cut|No shared subject or landmark
source-occlusion-cut|Camera / movement|foreground-brush|0.64|Actual foreground matte masks a cut at the motivated moment|No real mask or foreground alignment
reflection-bridge|Compositing|glass-air|0.82|Window or reflection motif across two shots|Implying a real reflection that was not recorded
shadow-focus-mask|Compositing|shadow-air|0.72|Selective masked blur around an important subject at cut|Missing subject matte
tone-isolation|Compositing|tone-air|0.72|Selective desaturation only outside masked subject|Color as factual evidence
registered-overlay-cut|Compositing|register-tick|0.72|Aligned before/after or map/plan comparison briefly registered|Unaligned images or questionable comparisons
split-reference-cut|Compositing|compare-tick|0.90|View both evidence sources side by side then move to B|Tiny text or arbitrary comparison
edge-light-wrap|Compositing|edge-air|0.76|Backlight wraps silhouette along actual supplied matte|No meaningful silhouette matte
paper-field-cut|Desk / archive|paper-soft|0.76|Separate two archival pages against neutral paper surround|Pretending the original paper source changed
projection-strip|Desk / archive|projector-gate|0.82|Projection motif with neighboring film-frame track|Digital material mislabelled archival
card-turn|Desk / archive|card-fold|0.88|Turn over one supplied evidence card to reveal another|Suggesting unrelated sources were same physical card
desk-slide|Desk / archive|desk-rustle|0.88|Slide one document off desk while next takes its place|Live interview or casual camera cut
archive-detail-bridge|Desk / archive|detail-tick|0.84|Move from matching archival detail to full page|Unrelated photos or hidden captions
annotation-closeout|Desk / archive|pencil-lift|0.75|An illustrative document review ends with a tracing line withdrawn|Implying invented annotation is original
matte-window-match|Desk / archive|mount-tick|0.82|Frame two genuinely corresponding archival details in fixed matte|Cropping important evidence
ink-paper-bridge|Desk / archive|ink-brush|0.80|Black-and-white document illustration transitions through printed-poster treatment|Representing processing as original scan
eyeline-cut|Editorial match|eyeline-tick|0.12|Cut on subject eyeline toward object actually being observed|Fabricated gaze or location
gesture-cut|Editorial match|gesture-tap|0.12|Cut at repeated human gesture or hand movement phase|Different action or fabricated continuity
screen-direction-cut|Editorial match|direction-air|0.12|Preserve left/right motion across aligned clips|Crossing axis inadvertently
scale-match-cut|Editorial match|scale-tick|0.12|Match apparent size of genuinely corresponding object|No scale comparison basis
texture-match-cut|Editorial match|texture-tick|0.12|Match repeated real surface texture in new context|Visual coincidence mistaken for factual evidence
shape-rhyme-cut|Editorial match|shape-tick|0.12|Use two related silhouettes with clear editorial meaning|Misleading visual equivalence
motivated-reaction-cut|Editorial match|reaction-soft|0.12|Use authentic response temporally tied to shown event|Unverified reaction or fabricated chronology
cutaway-return|Editorial match|return-tick|0.12|Return from genuinely relevant cutaway to same scene|Invented temporal connection
location-establish-cut|Editorial match|location-air|0.12|Cut from establishing view to actual location detail|Misidentifying geography
chapter-punctuation-cut|Editorial match|chapter-soft|0.16|Brief deliberate chapter punctuation with muted mechanical cue|Emotional testimony or frequent use
""".strip()
for row in NEW_ROWS.splitlines():
 v=dict(zip(('id','family','sfx','duration','use','avoid'),row.split('|'))); v['duration']=float(v['duration']);CAT[v['id']]=v
DIRECT_CUTS={'geometry-match','action-match','color-match','sound-bridge'}|{v['id'] for v in CAT.values() if v['family']=='Editorial match'}
MASK_REQUIRED={'lateral-occlusion','parallax-crossover','source-occlusion-cut','shadow-focus-mask','tone-isolation','edge-light-wrap'}
for v in CAT.values():
 v['mechanism']='direct editorial cut' if v['id'] in DIRECT_CUTS else 'rendered visual treatment'
 v['requires_source_alignment']=v['id'] in DIRECT_CUTS or v['id'] in {'focal-anchor-match','registered-overlay-cut','archive-detail-bridge','matte-window-match'}
 v['requires_mask_for_real_media']=v['id'] in MASK_REQUIRED
