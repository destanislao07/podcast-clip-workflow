# Rebuild the synchronized panel after a dialogue edit

Use the names burned into the recording to identify each camera. Sample the first, middle and last frames of the retained takes. When a guest or promotional slide moves, inspect the intervening source frames to locate the first frame of the new layout. A participant can move while the featured speaker stays put.

The [Rank 7 edit map](panel-example.json) is a worked example. Its `ranges` are frame pairs on the restored dialogue timeline. Its `panel.sourceRanges` carry the corresponding frame pairs on the uncropped raw clip. Both are inclusive at the start and exclusive at the end. Split an interval wherever the previous edit jumped forward in the raw footage. For example, if a previously edited segment starts at frame 435 and draws from raw frame 686, frame 466 on that edit maps to raw frame 717. The number of output frames must agree across both lists.

For constant-frame-rate sources at the composition frame rate, the [panel builder](../scripts/build_panel.py) applies these camera positions to every retained source frame. From the skill directory, run the command below with Python 3, Pillow and FFmpeg with H.264 support. Use `--ffmpeg /path/to/ffmpeg` if the executable is outside your PATH.

```sh
python3 scripts/build_panel.py raw-clip.mp4 edit.json public/panel.mp4
```

The JSON’s `panel` object gives `fps`, the decoded `sourceSize`, the `outputSize`, the canvas `background`, the ordered `sourceRanges`, the fixed destination `tiles`, and the `layouts`. Sizes are width and height. Destination tiles use left, top, width and height. Source crops use left, top, right and bottom. Each layout begins at its `from` frame on the raw clip and identifies every tile by the same participant name. For variable-frame-rate material, conform the source to the edit clock and check speech sync before recording frame numbers.

Pass the episode label, topic and participant names explicitly to the [magazine components](../assets/LandscapeMagazine.jsx). The label’s `y` position is the bottom of its tile. For example, the featured tile in the sample map is at `[48, 202, 500, 278]`, so its label is `{x: 48, y: 480, w: 500, name: 'Chris Drzyzga', lead: true}`. Build one label per participant from the current episode. Set `src` to the synchronized panel video and `start` to the elapsed frame where the panel returns.

Keep the resulting video muted and run the restored voice on the same elapsed timeline. On each return from B-roll or graphics, resume the panel at the current elapsed frame. In the export, compare the three labeled tiles with the corresponding raw frames at the opening, around a tile reorder and on the closing line. Check dialogue against the locked voice stem on both sides of cutaways. A match between export duration and the edit map alone cannot establish sync.
