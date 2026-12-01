# Klinik Nissa: influenza vaccine promo (30 s, 9:16)

A 30-second vertical commercial in Bahasa Melayu for TikTok, Instagram Reels and Facebook Reels.
1080 × 1920, 30 fps, exactly 30.0 s.

Final render: `renders/klinik-nissa-vaksin-influenza-30s.mp4`

## How it was made

| Part | Tool | Notes |
| --- | --- | --- |
| B-roll (5 clips, 21 s) | Higgsfield, MAGI-2, 1080p | Animated from five GPT Image 2.6 start frames so the same family appears throughout. Silent, no text in the footage. |
| Titles, 3D graphics, price reveal, closing | HyperFrames + GSAP + Three.js | All text is set in the composition (`index.html`). The protection graphic and the gold RM85 are real 3D, rendered locally. |
| Narration | ElevenLabs, Eleven v4, "Dr Azren" voice | One take, 25.3 s, cut at its natural pauses into five phrases. |
| Music | ElevenLabs Music v2.5 (through Higgsfield) | One instrumental take, ducked under the voice. |
| Sound effects | `tools/make_audio.py` | Synthesised from oscillators and noise. |
| Logo | `assets/klinik-nissa-logo-official.png` | The clinic's own logo file, unmodified. `@2x` is a Lanczos resample only. The closing background uses the logo's own navy (`#042550`) so it sits without an edge. |

## Credits used

| Generation | Model | Credits |
| --- | --- | --- |
| 5 start-frame stills | GPT Image 2.6, 2K | 10.00 |
| Clip 1, 5 s | MAGI-2 1080p | 12.50 |
| Clips 2–5, 4 s each | MAGI-2 1080p | 40.00 |
| Music, 32 s | ElevenLabs Music v2.5 | 4.66 |
| **Higgsfield total** | | **67.16** |
| Narration, 1 take | Eleven v4 (ElevenLabs account) | 451 ElevenLabs credits |

Nothing was regenerated.

## Storyboard

| Time | Scene | Picture | On-screen text |
| --- | --- | --- | --- |
| 0–5 | Hook | Child with fever on the sofa, mother's hand on his forehead | SEORANG DEMAM... / SATU KELUARGA BOLEH TERKESAN. |
| 5–11 | Problem | Mother with compress and thermometer, then father unwell; drifting virus particles | INFLUENZA BUKAN SEKADAR SELESEMA BIASA. |
| 11–19 | Solution | Doctor with the family, vaccination, then a 3D graphic: antibodies form and meet the virus | VAKSIN INFLUENZA / SALAH SATU LANGKAH PERLINDUNGAN. / MEMBANTU BADAN MEMBINA PERTAHANAN |
| 19–26 | Price | HARGA ASAL RM100 struck through, then 3D gold RM85 | KINI DI KLINIK NISSA / VAKSIN INFLUENZA / HARGA ASAL RM100 / HARGA PROMOSI RM85 SAHAJA |
| 26–30 | CTA | Official logo on navy and gold | JAGA DIRI. LINDUNGI KELUARGA. / VAKSIN INFLUENZA HANYA RM85 / HUBUNGI KLINIK NISSA UNTUK MAKLUMAT LANJUT / 012-608 1411 |

Narration:

> Seorang demam… satu keluarga boleh terkesan. Influenza bukan sekadar selesema biasa. Ia mudah merebak
> dalam kalangan ahli keluarga. Vaksin influenza ialah salah satu langkah perlindungan — membantu badan
> membina pertahanan terhadap virus influenza. Kini di Klinik Nissa, daripada harga asal RM100… hanya RM85
> sahaja! Jaga diri, lindungi keluarga. Hubungi Klinik Nissa hari ini.

The graphic carries the line "Ilustrasi sahaja. Tahap perlindungan berbeza bagi setiap individu."
Nothing in the video says the vaccine guarantees prevention.

All text sits between y ≈ 230 and y ≈ 1540, clear of the platform caption and button areas.

## Timing

On-screen beats are keyed to the narration through the `CUE` table at the top of the script in
`index.html`. The phrase placements are in `VO_SEGMENTS` in `tools/make_audio.py`. Change both together.

## Rebuild

From the repository root:

```bash
npm ci
npm run flu:audio    # audio/soundtrack.wav from vo-raw.mp3 + music-raw.mp3 + synthesised effects
npm run flu:lint
npm run flu:render   # -> influenza-promo/renders/klinik-nissa-vaksin-influenza-30s.mp4
```

`npm run flu:vendor` rebuilds `assets/vendor/three-bundle.js` from `tools/three-entry.js`.

## Before posting

Check the price, the WhatsApp number and any advertising approval the clinic needs for a
medical-service advertisement (for example KKLIU) before the video goes live.
