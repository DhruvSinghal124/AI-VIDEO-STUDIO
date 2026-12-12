# Hindi Lip-sync Validation

The production pipeline writes a sidecar JSON report next to the rendered MP4: `final.lipsync_qa.json`. It compares faster-whisper decoder word timestamps with Rhubarb phonetic mouth-cue intervals and the intended dialogue script.

## Metrics

- Speech timeline coverage: share of ASR word-duration time covered by mouth cues.
- Script/transcript similarity: normalized text similarity between intended dialogue and recognized speech.
- Viseme timeline integrity: cue ordering and overlap checks.
- Silence mouth control: open-mouth activity during longer gaps between recognized words.
- Speaker-turn coverage: share of recognized word midpoints falling inside recorded speaker turns, when speaker timing data is available.

The report is also packaged as `lip_sync_qa.json` in the project delivery bundle.

## Interpretation and limitations

The score is an alignment-health heuristic, not an accuracy percentage. Whisper timestamps are decoder estimates, not forced alignment. Rhubarb phonetic mode is not a Hindi-specific ground-truth phoneme recognizer. This report does not inspect the final rendered mouth pixels or determine whether the character's visible mouth shape is anatomically appropriate. Always watch the final MP4 with sound, check the transcript for Hindi matras and names, and inspect the flagged intervals.
