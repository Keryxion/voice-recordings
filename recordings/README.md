# Recordings

One directory per recording session. Each holds the takes as mono 16 kHz
16-bit FLAC and a `manifest.json` listing them:

```json
{
  "id": "2026-11-15",
  "capture": {"sample_rate": 16000, "channels": 1, "echo_cancellation": true,
              "noise_suppression": false, "auto_gain_control": true},
  "notes": "MacBook microphone, office, TV two metres away",
  "clips": [
    {"index": 0, "take": "talk-quiet", "prompt": "Talk for a minute or two in a quiet room.",
     "file": "01-talk-quiet.flac", "seconds": 94.2, "bytes": 1503211, "sha256": "…"}
  ]
}
```

An enrolment session also names its take list, purpose and target, and each
clip carries the take's labels:

```json
{
  "id": "hey-arya-enrolment-2026-12-04",
  "takes": "takes/hey-arya-enrolment.json",
  "purpose": "training-enrolment",
  "target": "Hey Arya",
  "clips": [
    {"index": 0, "take": "hey-arya-01", "prompt": "Hey Arya.", "positive": true,
     "positive_for": ["Hey Arya", "Arya"], "file": "01-hey-arya-01.flac", "…": "…"}
  ]
}
```

## Labelled wake-word sessions

The sessions from Keryxion/wakeword-training (`arya-bare-2026-11-13`,
`cancel-human-2026-11-11`, `hermie-bare-2026-11-13`, `penny-bare-2026-11-13`,
`sakura-bare-2026-11-13`, `saved-owner-bank-2026-11-10`,
`sakura-converse-2026-12-01`) moved here unchanged on 2026-12-03, and the Hey
Arya labels of its copy of `2026-11-15` were added to that session's manifest. Their manifests carry wake-word labels: each clip has a boolean
`positive`, optional per-phrase `positive_for`, a `split` (`train` clips may
train models, `test` clips measure them) and a session `group`. Some also
have `label_profiles` overlays. A clip with `label_scope` is labelled only for
the phrases listed there. wakeword-training reads this repository as a
submodule pinned to a commit.
