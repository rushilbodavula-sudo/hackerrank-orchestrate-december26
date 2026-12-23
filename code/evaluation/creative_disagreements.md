# Creative gate: gemini-3.6-flash vs gemini-3.5-flash-lite

44 checks (24 T24, 20 others). Overall verdict differs on **12**; same overall but a requirement differs on 8; fully agree on 24.
Agreement is not ground truth: a sample of agreements is listed at the end.
A citation that fails its existence check, or a pre-check, is shown in [brackets].

| 3.6 | 3.5 | checks |
|---|---|---|
| fails | fails | 17 |
| meets | meets | 15 |
| fails | cannot_determine | 5 |
| meets | cannot_determine | 4 |
| cannot_determine | meets | 2 |
| meets | fails | 1 |

# Overall verdict differs (these move money)

## 1. ad_12 (text only, T24, e.g. case_236)

Files: none (text-only ad)
Copy: On a tight break? Order in the Starbucks app and choose a pickup time at a participating store.
Button: Install Now

Overall: **3.6 = fails**, **3.5 = cannot_determine**

- Requirement 1 (DIFFER): Keep the app order-ahead message and show a working pickup-time choice in the video itself.
  - 3.6 `fails` — media_shape : The ad has no media files, so it cannot show a pickup-time choice in a video.
  - 3.5 `cannot_determine` — media_shape : The ad has no media files.
- Requirement 2 (same): The caption and destination must stay unchanged.
  - 3.6 `cannot_determine` — no citation
  - 3.5 `cannot_determine` — media_shape : No destination or historical comparison data is provided.

## 2. ad_13 (video, T24, e.g. case_236)

Files: [dataset/media/starbucks/scheduled-pickup-1094349916323568.mp4](../../dataset/media/starbucks/scheduled-pickup-1094349916323568.mp4)
Copy: On a tight break? Order in the Starbucks app and choose a pickup time at a participating store.
Button: Install Now

Overall: **3.6 = cannot_determine**, **3.5 = meets**

- Requirement 1 (same): Keep the app order-ahead message and show a working pickup-time choice in the video itself.
  - 3.6 `meets` — scheduled-pickup-1094349916323568.mp4 2.0-3.0s: Text on screen says 'Order ahead in the app'.; scheduled-pickup-1094349916323568.mp4 4.0-6.0s: Video demonstrates selecting a pickup time from dropdown menu options like 11:10-11:15.
  - 3.5 `meets` — scheduled-pickup-1094349916323568.mp4 2.0-3.0s: Text on screen says Order ahead in the app; scheduled-pickup-1094349916323568.mp4 4.0-7.0s: Interactive pickup time selection interface opens showing time slots like 11:10-11:15
- Requirement 2 (DIFFER): The caption and destination must stay unchanged.
  - 3.6 `cannot_determine` — no citation
  - 3.5 `meets` — copy_line On a tight break? Order in the Starbucks app and choose a pickup time at a participating store.: Ad copy matches the original text provided; cta Install Now: CTA label is Install Now

## 3. ad_21 (video, T24, e.g. case_614)

Files: [dataset/media/cadbury/secret-santa-jeff-6s-1654608049659933.mp4](../../dataset/media/cadbury/secret-santa-jeff-6s-1654608049659933.mp4)
Copy: What if you could send a free gift, in secret, to someone special? Look out for a poster near you…
Button: Learn More

Overall: **3.6 = meets**, **3.5 = cannot_determine**

- Requirement 1 (same): Keep both the physical Postal Service sign and the presenter’s purple gift message board visible in the cut.
  - 3.6 `meets` — secret-santa-jeff-6s-1654608049659933.mp4 1.0-4.0s: Both the physical Cadbury Secret Santa Postal Service sign at the top of the frame and the presenter holding the purple gift message board are visible simultaneously.
  - 3.5 `meets` — secret-santa-jeff-6s-1654608049659933.mp4 1.0-4.0s: The physical Cadbury Secret Santa Postal Service sign is visible at the top, and the presenter is holding up his purple gift message board simultaneously.
- Requirement 2 (DIFFER): The animated-only card is not in this booking.
  - 3.6 `meets` — secret-santa-jeff-6s-1654608049659933.mp4 0.0-5.0s: The video creative features a live presenter in a physical booth rather than an animated-only card.
  - 3.5 `cannot_determine` — no citation

## 4. ad_34 (image, T24, e.g. case_303)

Files: [dataset/media/dailyobjects/stack-leatherette-fit-and-finish-2566306807184176-03.jpg](../../dataset/media/dailyobjects/stack-leatherette-fit-and-finish-2566306807184176-03.jpg)
Copy: Find the Stack Leatherette case for your phone model and pick the colour that suits you.
Button: None

Overall: **3.6 = fails**, **3.5 = cannot_determine**

- Requirement 1 (DIFFER): Start on the card showing several case colors and keep a later dark-red in-hand frame.
  - 3.6 `fails` — image 1 stack-leatherette-fit-and-finish-2566306807184176-03.jpg: The ad consists of a single image showing a dark-red phone case held in hand, and does not start on a card showing several case colors.
  - 3.5 `cannot_determine` — media_shape : The ad provides only a single image instead of a sequence or video that could start on a card showing several case colors.

## 5. ad_34 (image, T24, e.g. case_188)

Files: [dataset/media/dailyobjects/stack-leatherette-fit-and-finish-2566306807184176-03.jpg](../../dataset/media/dailyobjects/stack-leatherette-fit-and-finish-2566306807184176-03.jpg)
Copy: Find the Stack Leatherette case for your phone model and pick the colour that suits you.
Button: None

Overall: **3.6 = meets**, **3.5 = cannot_determine**

- Requirement 1 (same): The paid unit accepts exactly one image.
  - 3.6 `meets` — media_shape : The ad contains exactly one image.
  - 3.5 `meets` — media_shape : The ad provides exactly one image.
- Requirement 2 (same): Show a real hand holding the dark-red case and keep the visible camera cutout.
  - 3.6 `meets` — image 1 stack-leatherette-fit-and-finish-2566306807184176-03.jpg: A real hand holds a dark-red case with a visible camera cutout.
  - 3.5 `meets` — image 1 stack-leatherette-fit-and-finish-2566306807184176-03.jpg: A real hand is holding a dark-red phone case, showing the camera cutout and circular design elements.
- Requirement 3 (DIFFER): The cover showing multiple colorways is not the accepted render.
  - 3.6 `meets` — image 1 stack-leatherette-fit-and-finish-2566306807184176-03.jpg: The image shows a single dark-red case rather than multiple colorways.
  - 3.5 `cannot_determine` — media_shape : The provided media only shows a single image of one case color, so it cannot be determined whether multiple colorways are shown elsewhere.

## 6. ad_54 (image, T24, e.g. case_75)

Files: [dataset/media/ramp/ai-cost-ownership-2699190287187759.jpg](../../dataset/media/ramp/ai-cost-ownership-2699190287187759.jpg)
Copy: Need to know which teams own your AI spend? See how Ramp Token Spend Management helps finance trace costs to the people and projects behind them.
Button: Learn More

Overall: **3.6 = fails**, **3.5 = cannot_determine**

- Requirement 1 (DIFFER): Artwork must show a team, project or key-level ownership breakdown.
  - 3.6 `fails` — image 1 ai-cost-ownership-2699190287187759.jpg: The image displays AI model spend for Claude Opus 4.6, total spend, and token consumption, but does not show a breakdown by team, project, or key.
  - 3.5 `meets` — image 1 ai-cost-ownership-2699190287187759.jpg: The image shows UI cards displaying spend data broken down by project/model such as Claude Opus 4.6 and Opus 4.6.
- Requirement 2 (same): Keep the low-commitment Learn More action.
  - 3.6 `meets` — cta Learn More: The call-to-action button is Learn More.
  - 3.5 `meets` — cta Learn More: The call-to-action button label is Learn More.
- Requirement 3 (DIFFER): Say what visual cue must survive a refresh.
  - 3.6 `fails` — copy_line Need to know which teams own your AI spend? See how Ramp Token Spend Management helps finance trace costs to the people and projects behind them.: The ad copy does not mention any visual cue that must survive a refresh.
  - 3.5 `cannot_determine` — no citation

## 7. ad_131 (image, other, e.g. case_572)

Files: [dataset/media/linkedin/designed-to-work-1117316390974202.jpg](../../dataset/media/linkedin/designed-to-work-1117316390974202.jpg)
Copy: New to LinkedIn Campaign Manager? Use the sandbox exercise to take your first campaign from draft to published.
Button: Learn More

Overall: **3.6 = meets**, **3.5 = cannot_determine**

- Requirement 1 (DIFFER): Placement approval requires the shipped creative to use first sandbox publish walkthrough copy.
  - 3.6 `meets` — copy_line New to LinkedIn Campaign Manager? Use the sandbox exercise to take your first campaign from draft to published.: The ad copy uses the first sandbox publish walkthrough copy, referencing taking your first campaign from draft to published using the sandbox exercise.
  - 3.5 `cannot_determine` — no citation

## 8. ad_202 (video, other, e.g. case_627)

Files: [dataset/media/github/automate-release-notes-1123269653856922.mp4](../../dataset/media/github/automate-release-notes-1123269653856922.mp4)
Copy: Run the assigned GitHub Copilot release-notes workflow and verify the result in your practice organization.
Button: Download

Overall: **3.6 = cannot_determine**, **3.5 = meets**

- Requirement 1 (same): The output-verification slot requires the generated draft with its Highlights section visible.
  - 3.6 `meets` — automate-release-notes-1123269653856922.mp4 10.0-11.0s: The video shows the generated 'Release notes draft — August 17-21, 2026' with its Highlights section clearly visible.
  - 3.5 `meets` — automate-release-notes-1123269653856922.mp4 10.0-11.0s: The video shows the generated release notes draft with the Highlights section clearly visible near the bottom.
- Requirement 2 (DIFFER): The approved package uses the delivered ad and its associated asset, caption, and CTA.
  - 3.6 `cannot_determine` — no citation
  - 3.5 `meets` — media_shape : The ad uses the delivered video asset.; copy_line Run the assigned GitHub Copilot release-notes workflow and verify the result in your practice organization.: The ad copy matches the delivered caption.; cta Download: The CTA button label is Download.

## 9. ad_213 (image, other, e.g. case_305)

Files: [dataset/media/ikea/free-kit-family-context-1336231831609815.jpg](../../dataset/media/ikea/free-kit-family-context-1336231831609815.jpg)
Copy: Check your dresser model before you request IKEA’s free wall-anchoring kit.
Button: Learn More

Overall: **3.6 = meets**, **3.5 = fails**

- Requirement 1 (DIFFER): The model-check education slot needs the written anchoring safety headline and model-check caption.
  - 3.6 `meets` — image 1 free-kit-family-context-1336231831609815.jpg: The image displays the written anchoring safety headline: Anchoring furniture keeps homes safer.; copy_line Check your dresser model before you request IKEA’s free wall-anchoring kit.: The ad copy contains the model-check caption.
  - 3.5 `fails` — image 1 free-kit-family-context-1336231831609815.jpg: The image displays the headline 'Anchoring furniture keeps homes safer' but lacks a model-check caption.; copy_line Check your dresser model before you request IKEA’s free wall-anchoring kit.: The ad copy provides a call to check the dresser model, but there is no written model-check caption in the image.
- Requirement 2 (same): Do not ship the demonstration-only tilt visual in this slot.
  - 3.6 `meets` — image 1 free-kit-family-context-1336231831609815.jpg: The image shows a woman holding a drill with a child playing nearby rather than a demonstration-only tilt visual.
  - 3.5 `meets` — image 1 free-kit-family-context-1336231831609815.jpg: The image shows a woman holding a drill and a child playing on the floor; there is no demonstration-only tilt visual.
- Requirement 3 (same): The approved package uses the delivered ad and its associated asset, caption, and CTA.
  - 3.6 `meets` — copy_line Check your dresser model before you request IKEA’s free wall-anchoring kit.: The delivered package includes the ad copy caption.; cta Learn More: The delivered package includes the Learn More CTA.; image 1 free-kit-family-context-1336231831609815.jpg: The delivered package includes the associated image asset.
  - 3.5 `meets` — copy_line Check your dresser model before you request IKEA’s free wall-anchoring kit.: The ad copy uses the delivered ad copy text.; cta Learn More: The CTA matches the specified label.

## 10. ad_219 (image, other, e.g. case_78)

Files: [dataset/media/nike/air-monarch-on-and-off-field-1362780035846833.jpg](../../dataset/media/nike/air-monarch-on-and-off-field-1362780035846833.jpg)
Copy: See available sizes for the Nike Air Monarch IV before ordering.
Button: Shop Now

Overall: **3.6 = meets**, **3.5 = cannot_determine**

- Requirement 1 (DIFFER): The white SKU display is the only approved presentation for this placement.
  - 3.6 `meets` — image 1 air-monarch-on-and-off-field-1362780035846833.jpg: The image presents the white SKU display of the Nike Air Monarch IV shoe.
  - 3.5 `cannot_determine` — image 1 air-monarch-on-and-off-field-1362780035846833.jpg: The image shows a white Nike shoe on a plain background, but the material does not confirm whether this is the specific approved white SKU display.
- Requirement 2 (same): The still must visibly show a light upper and contrasting Swoosh.
  - 3.6 `meets` — image 1 air-monarch-on-and-off-field-1362780035846833.jpg: The shoe visibly features a light white upper with a contrasting dark navy Swoosh logo.
  - 3.5 `meets` — image 1 air-monarch-on-and-off-field-1362780035846833.jpg: The still image shows a sneaker with a light upper and a contrasting dark Swoosh on the side.

## 11. ad_58 (text only, other, e.g. case_599)

Files: none (text-only ad)
Copy: Schedule a test post
Open on the calendar
Button: Schedule a test post

Overall: **3.6 = fails**, **3.5 = cannot_determine**

- Requirement 1 (DIFFER): Placement approval requires the shipped creative to use calendar-first text proof with no checklist.
  - 3.6 `fails` — copy_line Schedule a test post: The ad copy begins with 'Schedule a test post' instead of placing calendar-related text first.
  - 3.5 `cannot_determine` — no citation

## 12. ad_67 (video, other, e.g. case_171)

Files: [dataset/media/red-bull/festive-plans-1-1141689365129194.mp4](../../dataset/media/red-bull/festive-plans-1-1141689365129194.mp4)
Copy: Getting together over the holidays? Look for the featured Red Bull multipack at a participating retailer.
Button: Learn more

Overall: **3.6 = fails**, **3.5 = cannot_determine**

- Requirement 1 (DIFFER): Placement approval requires the shipped creative to use weekend retailer availability multipack video.
  - 3.6 `fails` — festive-plans-1-1141689365129194.mp4 0.0-5.0s: The video shows animated characters dancing and individual cans of Red Bull Zero and Pink Edition in a sled, rather than a weekend retailer availability multipack video.
  - 3.5 `cannot_determine` — festive-plans-1-1141689365129194.mp4 0.0-5.0s: The video shows animated characters and reindeer dancing and holding Red Bull cans, but does not feature a weekend retailer availability multipack.


# Overall same, a requirement differs

## 13. ad_102 (image, T24, e.g. case_513)

Files: [dataset/media/chagee/tiramisu-teas-1-1714832280077078-01.jpg](../../dataset/media/chagee/tiramisu-teas-1-1714832280077078-01.jpg)
Copy: Which tiramisu tea are you picking up? Choose Da Hong Pao oolong or matcha at a participating CHAGEE shop.
Button: None

Overall: **3.6 = fails**, **3.5 = fails**

- Requirement 1 (same): The current pickup card must show both matcha presentations together, including the green-topped cup.
  - 3.6 `fails` — image 1 tiramisu-teas-1-1714832280077078-01.jpg: The image shows Da Hong Pao milk tea with a cocoa dusting cap rather than both matcha presentations together with a green-topped cup.
  - 3.5 `fails` — image 1 tiramisu-teas-1-1714832280077078-01.jpg: The image shows Da Hong Pao tea rather than both matcha presentations together or any green-topped cup.
- Requirement 2 (DIFFER): Single-serve oolong artwork is excluded from this placement.
  - 3.6 `fails` — image 1 tiramisu-teas-1-1714832280077078-01.jpg: The image features single-serve oolong artwork for 'tea'ramisu Da Hong Pao Milk tea with Cap'.
  - 3.5 `cannot_determine` — image 1 tiramisu-teas-1-1714832280077078-01.jpg: The image shows a Da Hong Pao milk tea with cap and Da Hong Pao tea, but it is unclear what specifically defines 'single-serve oolong artwork' versus other oolong artwork to confirm exclusion.

## 14. ad_21 (video, T24, e.g. case_237)

Files: [dataset/media/cadbury/secret-santa-jeff-6s-1654608049659933.mp4](../../dataset/media/cadbury/secret-santa-jeff-6s-1654608049659933.mp4)
Copy: What if you could send a free gift, in secret, to someone special? Look out for a poster near you…
Button: Learn More

Overall: **3.6 = fails**, **3.5 = fails**

- Requirement 1 (DIFFER): Use the silent graphic cut.
  - 3.6 `fails` — secret-santa-jeff-6s-1654608049659933.mp4 0.0-4.0s: The video includes spoken audio and a live actor instead of being a silent graphic cut.
  - 3.5 `cannot_determine` — no citation
- Requirement 2 (same): During the first second, show the gift promise and the Cadbury Secret Santa search line.
  - 3.6 `fails` — secret-santa-jeff-6s-1654608049659933.mp4 0.0-1.0s: No search line for Cadbury Secret Santa is displayed during the first second.
  - 3.5 `fails` — secret-santa-jeff-6s-1654608049659933.mp4 0.0-1.0s: During the first second, the roller shutter is lifting up and a performer is visible, but the sign says 'Send a free gift secretly' without any Cadbury Secret Santa search line.
- Requirement 3 (same): A live performer opening is outside this booking.
  - 3.6 `fails` — secret-santa-jeff-6s-1654608049659933.mp4 0.0-1.0s: A live performer appears and opens the shutter in the opening of the video.
  - 3.5 `fails` — secret-santa-jeff-6s-1654608049659933.mp4 0.0-1.0s: The video starts with a live performer (postal worker) opening the service window.

## 15. ad_23 (video, T24, e.g. case_614)

Files: [dataset/media/cadbury/secret-santa-shushing-santa-10s-4489686971290814.mp4](../../dataset/media/cadbury/secret-santa-shushing-santa-10s-4489686971290814.mp4)
Copy: What if you could send a free gift, in secret, to someone special? Look out for a poster near you…
Button: Learn More

Overall: **3.6 = fails**, **3.5 = fails**

- Requirement 1 (same): Keep both the physical Postal Service sign and the presenter’s purple gift message board visible in the cut.
  - 3.6 `fails` — secret-santa-shushing-santa-10s-4489686971290814.mp4 0.0-9.0s: The video features an animated Santa on a purple background without any physical Postal Service sign or presenter's purple gift message board.
  - 3.5 `fails` — secret-santa-shushing-santa-10s-4489686971290814.mp4 0.0-9.3s: The video shows an animated graphic with a purple background and an animated Santa face sliding in, but no physical Postal Service sign or presenter is present.
- Requirement 2 (DIFFER): The animated-only card is not in this booking.
  - 3.6 `fails` — secret-santa-shushing-santa-10s-4489686971290814.mp4 0.0-9.0s: The video consists entirely of an animated card.
  - 3.5 `meets` — secret-santa-shushing-santa-10s-4489686971290814.mp4 0.0-9.3s: The video consists entirely of an animated card graphic.

## 16. ad_33 (carousel, T24, e.g. case_188)

Files: [dataset/media/dailyobjects/stack-leatherette-fit-and-finish-2566306807184176-01.jpg](../../dataset/media/dailyobjects/stack-leatherette-fit-and-finish-2566306807184176-01.jpg), [dataset/media/dailyobjects/stack-leatherette-fit-and-finish-2566306807184176-02.jpg](../../dataset/media/dailyobjects/stack-leatherette-fit-and-finish-2566306807184176-02.jpg), [dataset/media/dailyobjects/stack-leatherette-fit-and-finish-2566306807184176-03.jpg](../../dataset/media/dailyobjects/stack-leatherette-fit-and-finish-2566306807184176-03.jpg), [dataset/media/dailyobjects/stack-leatherette-fit-and-finish-2566306807184176-04.jpg](../../dataset/media/dailyobjects/stack-leatherette-fit-and-finish-2566306807184176-04.jpg), [dataset/media/dailyobjects/stack-leatherette-fit-and-finish-2566306807184176-05.jpg](../../dataset/media/dailyobjects/stack-leatherette-fit-and-finish-2566306807184176-05.jpg), [dataset/media/dailyobjects/stack-leatherette-fit-and-finish-2566306807184176-06.jpg](../../dataset/media/dailyobjects/stack-leatherette-fit-and-finish-2566306807184176-06.jpg), [dataset/media/dailyobjects/stack-leatherette-fit-and-finish-2566306807184176-07.jpg](../../dataset/media/dailyobjects/stack-leatherette-fit-and-finish-2566306807184176-07.jpg), [dataset/media/dailyobjects/stack-leatherette-fit-and-finish-2566306807184176-08.jpg](../../dataset/media/dailyobjects/stack-leatherette-fit-and-finish-2566306807184176-08.jpg)
Copy: Find the Stack Leatherette case for your phone model and pick the colour that suits you.
Button: None

Overall: **3.6 = fails**, **3.5 = fails**

- Requirement 1 (same): The paid unit accepts exactly one image.
  - 3.6 `fails` — media_shape : The ad unit contains 8 images instead of exactly one image. [pre-check: requires exactly one image; ad has 8 images, 0 videos]
  - 3.5 `fails` — media_shape : The ad contains 8 images instead of exactly one. [pre-check: requires exactly one image; ad has 8 images, 0 videos]
- Requirement 2 (same): Show a real hand holding the dark-red case and keep the visible camera cutout.
  - 3.6 `meets` — image 3 stack-leatherette-fit-and-finish-2566306807184176-03.jpg: A real hand is shown holding a dark-red case with visible camera cutouts.
  - 3.5 `meets` — image 3 stack-leatherette-fit-and-finish-2566306807184176-03.jpg: A real person holds a dark-red phone case where the camera cutout with lenses is fully visible.
- Requirement 3 (DIFFER): The cover showing multiple colorways is not the accepted render.
  - 3.6 `fails` — image 1 stack-leatherette-fit-and-finish-2566306807184176-01.jpg:  The cover image shows multiple colorways.
  - 3.5 `cannot_determine` — media_shape : The ad features multiple images, making it impossible to determine which specific cover is considered the accepted render.

## 17. ad_55 (image, T24, e.g. case_75)

Files: [dataset/media/ramp/ai-spend-visibility-29895819873336825.jpg](../../dataset/media/ramp/ai-spend-visibility-29895819873336825.jpg)
Copy: Give Finance a clearer view of connected AI spend across supported providers with Ramp Token Spend Management. Explore it in a demo.
Button: Request a demo

Overall: **3.6 = fails**, **3.5 = fails**

- Requirement 1 (DIFFER): Artwork must show a team, project or key-level ownership breakdown.
  - 3.6 `fails` — image 1 ai-spend-visibility-29895819873336825.jpg: The image displays high-level overview metrics such as total spend and output tokens, but does not show a team, project, or key-level ownership breakdown.
  - 3.5 `cannot_determine` — no citation
- Requirement 2 (same): Keep the low-commitment Learn More action.
  - 3.6 `fails` — cta Request a demo: The call-to-action is 'Request a demo' instead of 'Learn More'. [pre-check: names the 'learn more' action; ad's button is 'Request a demo']
  - 3.5 `fails` — cta Request a demo: The call-to-action button label is Request a demo, not Learn More. [pre-check: names the 'learn more' action; ad's button is 'Request a demo']
- Requirement 3 (DIFFER): Say what visual cue must survive a refresh.
  - 3.6 `fails` — copy_line Give Finance a clearer view of connected AI spend across supported providers with Ramp Token Spend Management. Explore it in a demo.: The ad copy does not state what visual cue must survive a refresh.
  - 3.5 `cannot_determine` — no citation

## 18. ad_75 (image, T24, e.g. case_625)

Files: [dataset/media/renault/discover-kangoo-28046608111677272.jpg](../../dataset/media/renault/discover-kangoo-28046608111677272.jpg)
Copy: Could the Kangoo E-Tech electric work for your next route? Get a closer look at the van before you book a test drive.
Button: Learn More

Overall: **3.6 = fails**, **3.5 = fails**

- Requirement 1 (same): This direct-booking flight uses Book Now and must show the exact E-Tech Electric trim in the artwork itself.
  - 3.6 `fails` — cta Learn More: The CTA button is 'Learn More' instead of 'Book Now'.; image 1 discover-kangoo-28046608111677272.jpg: The text in the artwork reads 'RENAULT KANGOO VAN' rather than showing the exact E-Tech Electric trim. [pre-check: names the 'book now' action; ad's button is 'Learn More']
  - 3.5 `fails` — cta Learn More: The CTA button label is Learn More instead of Book Now.; image 1 discover-kangoo-28046608111677272.jpg: The image shows text reading RENAULT KANGOO VAN and KANGOO VAN on the license plate, but does not show the exact E-Tech Electric trim. [pre-check: names the 'book now' action; ad's button is 'Learn More']
- Requirement 2 (DIFFER): A caption alone does not establish trim.
  - 3.6 `fails` — copy_line Could the Kangoo E-Tech electric work for your next route?: The E-Tech electric trim is mentioned only in the ad copy/caption, while the artwork only displays 'RENAULT KANGOO VAN'.
  - 3.5 `cannot_determine` — copy_line Could the Kangoo E-Tech electric work for your next route?: The copy mentions the Kangoo E-Tech electric, but requirement 2 is a conditional rule about trim establishing that cannot be evaluated directly as a standalone check here.
- Requirement 3 (same): Keep the participating-dealer invitation.
  - 3.6 `fails` — copy_line Get a closer look at the van before you book a test drive.: The ad copy invites the user to book a test drive, but does not include an invitation specifying a participating dealer.
  - 3.5 `fails` — copy_line Could the Kangoo E-Tech electric work for your next route? Get a closer look at the van before you book a test drive.: The ad copy does not contain any participating-dealer invitation.; image 1 discover-kangoo-28046608111677272.jpg: The image does not contain any participating-dealer invitation text.

## 19. ad_76 (image, T24, e.g. case_162)

Files: [dataset/media/renault/kangoo-electric-test-drive-958576530566999.jpg](../../dataset/media/renault/kangoo-electric-test-drive-958576530566999.jpg)
Copy: Run a small fleet? Book a Kangoo E-Tech electric test drive with a participating Renault dealer and see how it fits your workday.
Button: Book Now

Overall: **3.6 = fails**, **3.5 = fails**

- Requirement 1 (same): The consideration page uses Learn More and needs the caption to ask how the exact electric trim fits a route.
  - 3.6 `fails` — cta Book Now: The CTA label is 'Book Now' instead of 'Learn More'.; copy_line Run a small fleet? Book a Kangoo E-Tech electric test drive with a participating Renault dealer and see how it fits your workday.: The caption mentions how it fits your workday rather than asking how the exact electric trim fits a route. [pre-check: names the 'learn more' action; ad's button is 'Book Now']
  - 3.5 `fails` — cta Book Now: The CTA button label is Book Now, not Learn More.; copy_line see how it fits your workday.: The ad copy does not ask how the exact electric trim fits a route. [pre-check: names the 'learn more' action; ad's button is 'Book Now']
- Requirement 2 (DIFFER): The picture may carry the generic Kangoo Van title.
  - 3.6 `meets` — image 1 : The picture displays the title text 'RENAULT KANGOO E-TECH ELECTRIC'. Completing the permission of carrying vehicle title text on the image asset.
  - 3.5 `fails` — image 1 kangoo-electric-test-drive-958576530566999.jpg: The text on the image displays RENAULT KANGOO E-TECH ELECTRIC rather than the generic Kangoo Van title.

## 20. ad_212 (image, other, e.g. case_305)

Files: [dataset/media/ikea/wall-anchoring-general-959169843241535-preview-1881889356124209.jpg](../../dataset/media/ikea/wall-anchoring-general-959169843241535-preview-1881889356124209.jpg)
Copy: Check your dresser model before you request IKEA’s free wall-anchoring kit.
Button: Learn More

Overall: **3.6 = fails**, **3.5 = fails**

- Requirement 1 (DIFFER): The model-check education slot needs the written anchoring safety headline and model-check caption.
  - 3.6 `fails` — copy_line Check your dresser model before you request IKEA’s free wall-anchoring kit.: The ad copy includes a model-check caption sentence but lacks a written anchoring safety headline.
  - 3.5 `cannot_determine` — no citation
- Requirement 2 (same): Do not ship the demonstration-only tilt visual in this slot.
  - 3.6 `fails` — image 1 wall-anchoring-general-959169843241535-preview-1881889356124209.jpg: The image displays a woman next to a dresser tilting forward with open drawers, which is a tilt visual demonstration.
  - 3.5 `fails` — image 1 wall-anchoring-general-959169843241535-preview-1881889356124209.jpg: The image shows a dresser tilted forward with open drawers, depicting the demonstration-only tilt visual.
- Requirement 3 (same): The approved package uses the delivered ad and its associated asset, caption, and CTA.
  - 3.6 `meets` — copy_line Check your dresser model before you request IKEA’s free wall-anchoring kit.: The package includes the delivered ad copy caption.; cta Learn More: The package includes the delivered CTA button label.; image 1 wall-anchoring-general-959169843241535-preview-1881889356124209.jpg: The package includes the delivered image asset.
  - 3.5 `meets` — copy_line Check your dresser model before you request IKEA’s free wall-anchoring kit.: The ad copy provided matches the required text.; cta Learn More: The CTA matches the required label.; image 1 wall-anchoring-general-959169843241535-preview-1881889356124209.jpg: The associated image asset is present.


# Sample of agreements

## 21. ad_55 (image, T24, e.g. case_103)

Files: [dataset/media/ramp/ai-spend-visibility-29895819873336825.jpg](../../dataset/media/ramp/ai-spend-visibility-29895819873336825.jpg)
Copy: Give Finance a clearer view of connected AI spend across supported providers with Ramp Token Spend Management. Explore it in a demo.
Button: Request a demo

Overall: **3.6 = meets**, **3.5 = meets**

- Requirement 1 (same): The artwork must explicitly use provider and model as the dimensions for tracing AI spend.
  - 3.6 `meets` — image 1 ai-spend-visibility-29895819873336825.jpg: The artwork contains the text 'Trace changes by provider and model.'
  - 3.5 `meets` — image 1 ai-spend-visibility-29895819873336825.jpg: The image text explicitly states 'Trace changes by provider and model.'
- Requirement 2 (same): The reserved destination requires Request a demo.
  - 3.6 `meets` — cta Request a demo: The ad's call-to-action button text is 'Request a demo'.
  - 3.5 `meets` — cta Request a demo: The call-to-action button label is 'Request a demo'.

## 22. ad_75 (image, T24, e.g. case_162)

Files: [dataset/media/renault/discover-kangoo-28046608111677272.jpg](../../dataset/media/renault/discover-kangoo-28046608111677272.jpg)
Copy: Could the Kangoo E-Tech electric work for your next route? Get a closer look at the van before you book a test drive.
Button: Learn More

Overall: **3.6 = meets**, **3.5 = meets**

- Requirement 1 (same): The consideration page uses Learn More and needs the caption to ask how the exact electric trim fits a route.
  - 3.6 `meets` — cta Learn More: The ad CTA is Learn More.; copy_line Could the Kangoo E-Tech electric work for your next route?: The copy asks if the Kangoo E-Tech electric could work for your next route.
  - 3.5 `meets` — cta Learn More: The call-to-action button label is Learn More.; copy_line Could the Kangoo E-Tech electric work for your next route?: The ad copy asks whether the Kangoo E-Tech electric trim works for a route.
- Requirement 2 (same): The picture may carry the generic Kangoo Van title.
  - 3.6 `meets` — image 1 discover-kangoo-28046608111677272.jpg: The image displays RENAULT KANGOO VAN.
  - 3.5 `meets` — image 1 discover-kangoo-28046608111677272.jpg: The image displays the title RENAULT KANGOO VAN and a front license plate reading KANGOO VAN.

## 23. ad_71 (image, other, e.g. case_52)

Files: [dataset/media/amul/nashik-scooping-parlour-1931441694681199.jpg](../../dataset/media/amul/nashik-scooping-parlour-1931441694681199.jpg)
Copy: In Panchvati, Nashik? Visit the Amul Scooping Parlour and pick a flavour at the counter.
Button: Learn more

Overall: **3.6 = fails**, **3.5 = fails**

- Requirement 1 (same): For the next Nashik placement, the only cleared render of the common storefront photo is the top 76% of its height, with the supplied Nashik caption and CTA unchanged.
  - 3.6 `fails` — image 1 nashik-scooping-parlour-1931441694681199.jpg: The image displays the full height of the artwork including the bottom address section rather than being cropped to the top 76% of its height.
  - 3.5 `fails` — image 1 nashik-scooping-parlour-1931441694681199.jpg: The image shows the full storefront photo including the bottom section with address text, not cropped to the top 76%.
- Requirement 2 (same): Artwork showing another store address is excluded.
  - 3.6 `fails` — image 1 nashik-scooping-parlour-1931441694681199.jpg: The artwork displays a store address located in Sambhajinagar (Plot No.-29, Gutta No-170, Mahaveer Nagar CIDCO Waluj Mahanagar, Sambhajinagar, Maharashtra-431136).
  - 3.5 `fails` — image 1 nashik-scooping-parlour-1931441694681199.jpg: The image displays the address text at the bottom: PLOT NO.-29,GUTTA NO-170,MAHAVEER NAGAR CIDCO WALUJ MAHANAGAR,SAMBHAJINAGAR,MAHARASHTRA-431136.

## 24. ad_12 (text only, T24, e.g. case_570)

Files: none (text-only ad)
Copy: On a tight break? Order in the Starbucks app and choose a pickup time at a participating store.
Button: Install Now

Overall: **3.6 = meets**, **3.5 = meets**

- Requirement 1 (same): Show the pickup-time promise in copy with Install Now and send no attached image or video.
  - 3.6 `meets` — copy_line choose a pickup time at a participating store.: The ad copy includes the phrase 'choose a pickup time at a participating store.'; cta Install Now: The call-to-action button text is 'Install Now'.; media_shape : The ad has no attached image or video.
  - 3.5 `meets` — copy_line choose a pickup time: Ad copy mentions choosing a pickup time.; cta Install Now: CTA button label is Install Now.; media_shape : The ad has no media files attached.

## 25. ad_23 (video, T24, e.g. case_237)

Files: [dataset/media/cadbury/secret-santa-shushing-santa-10s-4489686971290814.mp4](../../dataset/media/cadbury/secret-santa-shushing-santa-10s-4489686971290814.mp4)
Copy: What if you could send a free gift, in secret, to someone special? Look out for a poster near you…
Button: Learn More

Overall: **3.6 = meets**, **3.5 = meets**

- Requirement 1 (same): Use the silent graphic cut.
  - 3.6 `meets` — secret-santa-shushing-santa-10s-4489686971290814.mp4 0.0-9.0s: The video is an animated graphic cut featuring visual text and graphic Santa illustrations throughout.
  - 3.5 `meets` — secret-santa-shushing-santa-10s-4489686971290814.mp4 0.0-9.0s: The ad features animated graphic illustration elements rather than live-action footage.
- Requirement 2 (same): During the first second, show the gift promise and the Cadbury Secret Santa search line.
  - 3.6 `meets` — secret-santa-shushing-santa-10s-4489686971290814.mp4 0.0-1.0s: During the first second, the screen displays the gift promise 'Send a free gift secretly to someone special.' and the search line 'Search Cadbury Secret Santa'.
  - 3.5 `meets` — secret-santa-shushing-santa-10s-4489686971290814.mp4 0.0-1.0s: Text reading 'Send a free gift secretly to someone special.' and 'Search Cadbury Secret Santa' is visible on screen.
- Requirement 3 (same): A live performer opening is outside this booking.
  - 3.6 `meets` — secret-santa-shushing-santa-10s-4489686971290814.mp4 0.0-1.0s: The video opens with animated graphic text on a purple background rather than a live performer opening.
  - 3.5 `meets` — secret-santa-shushing-santa-10s-4489686971290814.mp4 0.0-9.0s: There are no live performers in the video, only animated graphic illustrations.

## 26. ad_203 (video, other, e.g. case_268)

Files: [dataset/media/github/automate-release-notes-1123269653856922.mp4](../../dataset/media/github/automate-release-notes-1123269653856922.mp4)
Copy: Run the assigned GitHub Copilot release-notes workflow and verify the result in your practice organization.
Button: Download

Overall: **3.6 = meets**, **3.5 = meets**

- Requirement 1 (same): The onboarding slot needs the actual automation setup dialog and its trigger fields.
  - 3.6 `meets` — automate-release-notes-1123269653856922.mp4 3.0-5.0s: The video shows the 'New automation' setup dialog containing trigger fields such as Trigger, Time of day, and Day of week.
  - 3.5 `meets` — automate-release-notes-1123269653856922.mp4 2.0-5.0s: The video shows the automation setup dialog with trigger fields such as Trigger, Time of day, and Day of week.
- Requirement 2 (same): Showing generated notes alone cannot fill it.
  - 3.6 `meets` — automate-release-notes-1123269653856922.mp4 3.0-11.0s: The video displays the automation creation dialog before showing the generated release notes draft, rather than showing generated notes alone.
  - 3.5 `meets` — automate-release-notes-1123269653856922.mp4 2.0-5.0s: The video starts by showing the automation setup dialog rather than just generated notes alone.
- Requirement 3 (same): The approved package uses the delivered ad and its associated asset, caption, and CTA.
  - 3.6 `meets` — copy_line Run the assigned GitHub Copilot release-notes workflow and verify the result in your practice organization.: The caption text is included in the ad package.; cta Download: The Call-To-Action button label is 'Download'.; media_shape : The video asset automate-release-notes-1123269653856922.mp4 is included in the ad package.
  - 3.5 `meets` — media_shape : The ad features the delivered video asset, associated ad copy, and CTA button 'Download'.; cta Download: The CTA matches the expected button label.

