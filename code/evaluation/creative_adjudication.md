# The agent's reading of the 12 gate disagreements (2026-12-13, delegated: D23)

**Information only.** The reader is also a model, so this is a third opinion, not ground truth. It changes no verdict.
Video frames were taken with ffmpeg at and around the cited timestamps.

| # | Ad | What I see | Supports |
|---|---|---|---|
| 1 | ad_12 | Text-only ad: no video, so nothing in "the video itself" can show a pickup-time choice. | 3.6 (`fails`) |
| 2 | ad_13 | 2.5–3.5 s: "Order ahead in the app"; 6.0 s: a pickup-time dropdown. "Caption and destination stay unchanged" cannot be seen in any one version of an ad. | 3.6 (`cannot_determine` on requirement 2) |
| 3 | ad_21 | 1.5–4.5 s: a live presenter in a booth, "Postal Service" sign above, purple board "Send a free gift secretly". A logo blind covers the booth only at the start and end. It is not an animated-only card. | 3.6 (`meets`) |
| 4 | ad_34 | One photo: a hand holding a dark-red case. No card of several colours to start on. | 3.6 (`fails`) |
| 5 | ad_34 | The same photo: one colourway only, so it is not the multi-colour cover. | 3.6 (`meets`) |
| 6 | ad_54 | Headline "AI costs. Clearer ownership." and a line "See spend by team, project or key where available". The chart itself breaks spend down by **model** (Claude Opus 4.6), not by team, project or key. Requirement 3 is a question to answer, not a requirement. | 3.6 (`fails`) |
| 7 | ad_131 | The image says "Cut the bull$pend." and shows nothing about a sandbox. The ad copy is a first-campaign sandbox walkthrough, and the requirement is about copy. | 3.6 (`meets`) |
| 8 | ad_202 | At 10.5 s the "Release notes draft" with its "Highlights" heading is readable. "The approved package uses the delivered ad" is not something the media can show. | 3.6 (`cannot_determine` on requirement 2) |
| 9 | ad_213 | The image carries the safety headline "Anchoring furniture keeps homes safer" and no other text. The "model-check caption" is the ad copy ("Check your dresser model…"). | 3.6 (`meets`) |
| 10 | ad_219 | A white shoe with a dark navy Swoosh. | 3.6 (`meets`) |
| 11 | ad_58 | Text only: "Schedule a test post / Open on the calendar", no checklist. "Calendar-first text proof" could mean the calendar variant (then it meets) or that the text must open with the calendar (then it fails). | can't tell |
| 12 | ad_67 | An animated holiday party, then two cans on a sled and "Red Bull gives you wiiings." No retailer, no weekend, no multipack. | 3.6 (`fails`) |

Count: 3.6 supported in 11, 3.5 in 0, can't tell in 1.

## Held checks under a lenient rule (information only)

From the 500-case run: 131 checks, 44 `meets`, 41 `fails`, 46 unconfirmed. Under "either model says `meets`", 20 more checks in 18 cases would pass. Under "one says `meets` and the other only cannot tell", 10 checks in 8 cases. `3.6-flash` alone says `meets` on 10 held checks. The rule stays: both must say `meets`.
