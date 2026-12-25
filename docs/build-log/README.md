# Day 1 · 25 December 2026

The first question was how much was left today. Testing raised a second question. What if the next purchase changes the answer?

## What changed

An earlier prototype and starter files existed before kickoff. The first commit records that baseline. The following commits document the changes made during testing.

| Commit | Work |
|---|---|
| [b1ebbc2](https://github.com/dattunaik/paisamitra-ai/commit/b1ebbc2) | Established the voice and daily expense baseline. |
| [149be23](https://github.com/dattunaik/paisamitra-ai/commit/149be23) | Added [number confirmation and day selection](2026-12-25.md) after దోసో was missed in mixed speech. |
| [04f537f](https://github.com/dattunaik/paisamitra-ai/commit/04f537f) | Moved the balance above editable rows and added a [waveform and budget ring](2026-12-25-ui.md). |
| [7803ac9](https://github.com/dattunaik/paisamitra-ai/commit/7803ac9) | Added [Before you spend](2026-12-25-preview.md) to test a purchase against a reserve. |

## Evidence and open questions

- Windows Python 3.11.9 passed 21 automated tests in 0.350 seconds. The Starlette test client raised a deprecation warning.
- The mixed-day screen showed ₹350 spent today and ₹650 left. The screenshot alone cannot establish how the spoken number was transcribed.
- In a separate run ₹200 spent from ₹1,000 left ₹800. Previewing ₹288 showed ₹512 left and a ₹750 cap with ₹50 reserved.
- The last server log showed three successful transcription requests and one HTTP 422. The response detail was not captured. Retry with one clear price and inspect the response if it recurs. Confirm the suggested price before relying on it.

Next test the same prices across languages, especially mixed speech and pauses. Track corrections separately from successful requests.
