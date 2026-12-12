# Hindi/Hinglish pronunciation lexicon

The Edge TTS adapter can now apply a project-level pronunciation dictionary before synthesis. This is a deterministic text substitution layer, not a phoneme engine or a guarantee of correct pronunciation.

## Configuration

Edit the `pronunciation` object in `config/voice_profiles.json`. The key is the written form and the value is the form you want the TTS engine to speak.

```json
{
  "pronunciation": {
    "AI Video Studio": "ए आई वीडियो स्टूडियो",
    "AI": "ए आई",
    "YouTube": "यूट्यूब",
    "Instagram": "इंस्टाग्राम",
    "Shorts": "शॉर्ट्स",
    "Reels": "रील्स"
  }
}
```

Longer phrases are matched before shorter entries. Latin terms use word boundaries, so an entry for `AI` will not alter the letters inside `paid`. Devanagari entries are matched literally. Substitutions are applied only to the TTS input; the original dialogue JSON remains unchanged.

## Workflow

1. Add names, abbreviations and frequently misread Hinglish terms to the dictionary.
2. Generate a voice audition with `aivs voice-audition ... --render`.
3. Listen to the MP3 and adjust the spoken form if needed.
4. Keep the approved spoken script and captions under human review.

The dictionary does not perform automatic transliteration, pronunciation prediction, forced alignment or emotional acting. It must be tuned by listening to the actual configured voice.
