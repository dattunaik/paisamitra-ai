# 27 December 2026 · Language coverage

Saaras v4 receives the selected speech code. Auto detect remains available on expense capture. Sarvam 105B can classify a spending question or extract a draft. Check transcripts and draft amounts before saving. Automatic categorization still uses the existing keyword rules. Review categories manually.

Quick summaries in English, Telugu and Hindi use local templates. For the eight additional languages the server requests fixed labels and category names from Mayura v1 at POST /translate, caches them in memory, and inserts amounts calculated from confirmed records. Translation does not receive merchant names or monetary values. Category labels can reveal spending categories. Audio playback sends the composed summary including figures to Bulbul v3. Recording sends audio and Ask may send the question. Calls can consume credits. A new topic may request several labels.

Translation failure displays English with a warning and hides playback for that answer. An English fallback is not a successful translation. Navigation and topic controls remain English.

Validation used simulated provider responses, 67 passing automated tests and Voice Coach balance checks at 390 and 1280 CSS pixels. Live pronunciation and translation quality require human verification. The prior receipt scan returned MITRA CAFE and ₹315.00 in the local live test.
