# Working from one dialogue timeline

Keep the episode clock for discovery and the final clip clock for production. For example, a raw clip might begin at 14:52.30 in the episode. If its first retained speech starts 9.90 seconds into the excerpt, that moment is 15:02.20 in the episode and 00:00 in the final edit.

Use frame ranges with an inclusive start and an exclusive end. At 30 fps, two retained ranges of `[30, 90)` and `[150, 210)` produce 120 frames. Raw frame 165 appears at final frame 75, or 2.50 seconds. The word spoken there, its camera frame and a highlight cued by that word all use the same final frame. When a cutaway ends, resume the panel at the elapsed frame of the dialogue.

### Panel assembly

You can build the panel in Remotion or an editor using synchronized camera sources. For a single recording with several embedded cameras, the [panel helper](../scripts/build_panel.py) produces a muted H.264 background for the composition. It requires Python 3, Pillow and FFmpeg with H.264 encoding. Use a constant-frame-rate source conformed to the composition frame rate and verify the decoded dimensions before recording crop coordinates.

This small example uses a 1280 × 720 two-person source. Destination tiles are `[left, top, width, height]`. Source crops are `[left, top, right, bottom]`. Here, the speakers trade places at raw frame 120. Their destination labels stay in the same place.

```json
{
  "panel": {
    "fps": 30,
    "sourceSize": [1280, 720],
    "outputSize": [1280, 720],
    "background": "#102447",
    "sourceRanges": [[30, 90], [150, 210]],
    "tiles": {
      "speaker": [48, 162, 650, 366],
      "guest": [748, 225, 448, 252]
    },
    "layouts": [
      {"from": 0, "crops": {"speaker": [0, 180, 640, 540], "guest": [640, 180, 1280, 540]}},
      {"from": 120, "crops": {"speaker": [640, 180, 1280, 540], "guest": [0, 180, 640, 540]}}
    ]
  }
}
```

Save the example as `edit.json`. Run this command from the skill directory.

```sh
python3 scripts/build_panel.py raw.mp4 edit.json public/panel.mp4
```

Add nameplates, timed captions and cutaways in the composition. For a solo episode, use the speaker camera directly. For audio-only material, use a verified speaker image or title card. Verify the final panel against the original at the beginning, after a layout change and on the last line.

### Dialogue and music

Choose the cleanest mic channel and apply the same retained ranges to its audio. Trim at low-energy boundaries, add a short fade where a splice clicks, and leave space for the end of the last word. Match gain across takes before applying gentle noise reduction or compression. Mute camera audio when adding the restored stem.

For Chris’s show, follow the [Chris scoring guide](../../chris-podcast-edit/SKILL.md#restore-chriss-voice-and-score-the-edit) for the selected episode track, dialogue levels and frame-timed paper and desk cues. It also covers the original documentary score for edits where the user has left music selection open.

For a show that calls for a bright instrumental bed, the [audio helper](../scripts/editorial_audio.py) generates three original 48 kHz WAV files. Run it from the skill directory with the locked cut’s duration in seconds, for example `python3 scripts/editorial_audio.py public/score --seconds 42.5`. Mix `market-bed.wav` below speech. Use `paper-reveal.wav` for an excerpt and `data-tick.wav` for a decisive data reveal when appropriate. For a different show, choose the sound specified in its profile.

Play the rendered master as well as the project preview. Check quiet phrase endings over the music, listen across splices and verify that an insert returns to the correct camera moment. For a spoken social clip without another delivery specification, −16 LUFS integrated and a true peak at or below −1 dBTP are useful starting targets.
