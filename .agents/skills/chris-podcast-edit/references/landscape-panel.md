# Build the Full HD landscape panel

Register the Remotion composition with `landscapeFormat` (1920 × 1080, 30 fps). Wrap the **whole** layout in one `LandscapeStage`. Tile positions and artwork use a 1280 × 720 design grid. The stage scales them together and the live camera canvas draws at the composition’s actual pixel dimensions. The same component also works in an existing 1280 × 720 composition.

## Start with the camera plate

Use the original episode or isolated camera tracks to build a graded plate on the locked edit clock. Correct each camera’s white balance, exposure and skin tone against representative frames before reassembling the takes. Keep footage at the best available source resolution. The Full HD composition draws the typography, charts and cutouts at delivery size.

Identify participants from voice and nameplates. Check their positions at the start, middle and end of retained takes and on both sides of screen-share starts, returns and tile reorders. Record each new crop map at the first affected frame. If switching to a share removes a camera from the recording, use a synchronized isolated track when available. Flag missing coverage if there is no recorded view.

## Large panel and live footer

Copy [LandscapeMagazine.jsx](../assets/LandscapeMagazine.jsx) into the episode project's `src/`. Copy the [DM Sans font](../assets/fonts/dm-sans.woff2) and its [license](../assets/fonts/DM-Sans-LICENSE.txt) into the project's `public/fonts/` directory using their supplied filenames. `LandscapeStage` waits for the local font to load before rendering captions and labels. Pass the episode label, headline, graded plate and tile map to `LandscapePanel`. The tile map accepts the following fields.

| Field | Coordinates or content |
| --- | --- |
| `name`, `shortName`, `lead` | Full name, optional short strip label, and which camera features Chris. |
| `x, y, w, h` | Logical output pixels. `x` is the left edge and `y` is the **bottom** of the picture, where the label starts. |
| `crop` | `[left, top, right, bottom]` in decoded source pixels. The component center-crops to the destination aspect ratio. |
| `stripCrop` | Optional tighter source box in the same units. Frame the face at the footer’s smaller size. |

C19’s four-person layout used a 940 × 388 lead picture at (48, 151) and a 222px-wide guest column starting at x=1010. In its tile object the lead picture’s `y` was **539**. Adapt the positions for the episode’s participants. Reserve room for nameplates and check the source framing at both sizes.

The following composition body assumes an already-trimmed plate and frame-indexed episode data. `layouts` starts at edit frame zero. Each entry supplies the full `tiles` array for that interval. `artworkAt` returns a full-width graphic during an insert and `null` on a panel beat. `captionAt` returns the spoken phrase or an animated text element.

```jsx
import {staticFile, useCurrentFrame} from 'remotion';
import {LandscapeStage, LandscapePanel} from './LandscapeMagazine';

function EpisodeClip({episode, title, layouts, artworkAt, captionAt}) {
  const frame = useCurrentFrame();
  const {tiles} = layouts.findLast(layout => layout.from <= frame);
  return (
    <LandscapeStage>
      <LandscapePanel
        src={staticFile('panel-graded.mp4')}
        episode={episode}
        title={title}
        tiles={tiles}
        artwork={artworkAt(frame)}
        caption={captionAt(frame)}
      />
    </LandscapeStage>
  );
}
```

Keep the panel mounted through cutaways. One source decode supplies each participant from the same elapsed frame. On insert frames the artwork receives the full 1280 × 588 space above the footer. The component draws the live cameras and labels on the right of the footer and reserves the left for captions. Supply artwork with a background covering its canvas. On panel frames it returns to the large cameras and centers the caption. The camera decode is muted, so play the master mix once on the locked composition timeline.

Use the shared `navy`, `deep`, `accentInk`, `cream`, `silver` and `gold` exports in each new artwork and caption layer. The older `yellow` export is an alias for the same muted gold. Use Georgia for headlines and payoff figures, the inherited DM Sans for captions and labels, and gold on the figure or qualification that matters.

## Existing precomposed panels

The [Rank 7 frame map](panel-example.json) demonstrates an existing 720p precomposed panel. Its `ranges` use the restored dialogue clock and its `panel.sourceRanges` use the uncropped raw clip clock. Start frames are inclusive and end frames are exclusive. Split a range at each prior edit. For example, if edited frame 435 draws from raw frame 686, edited frame 466 draws from raw frame 717. The duration of the two sets of ranges must agree.

For a constant-frame-rate source that matches the edit frame rate, run the [panel builder](../scripts/build_panel.py) with Python 3, Pillow and FFmpeg with H.264 support. Run this command **from the repository root**, replacing the episode and project names with the actual paths. Use `--ffmpeg /path/to/ffmpeg` for an executable outside PATH.

```sh
python3 .agents/skills/chris-podcast-edit/scripts/build_panel.py "Episode N/Raw clips/raw-clip.mp4" "Episode N/Clip project/edit.json" "Episode N/Clip project/public/panel.mp4"
```

In this JSON, `panel.sourceSize` and `outputSize` are decoded and output dimensions. `tiles` use left, **top**, width and height in the precomposed output. Each `layout.from` uses the raw frame clock and each named `crop` uses source left, top, right and bottom. For a variable-frame-rate source, conform it to the edit clock and check speech sync before recording frame numbers.

A legacy panel shot can continue passing `src`, `start`, `title`, `episode` and nameplates (`x, y, w, name, lead`) to `LandscapePanel`. In the sample, a precomposed tile at `[48, 202, 500, 278]` has label `{x:48, y:480, w:500, name:'Chris Drzyzga', lead:true}`. A newly mounted sequence returning to the panel should set `start` to the elapsed frame on the trimmed plate. To use the live-strip layout with a precomposed plate, also supply `h` and each picture’s source box on that plate.

## Check the export

Play the rendered MP4 at normal speed. Inspect the first and last frames of insert transitions, a screen-share change, an established chart, an offer or qualification, and the closing line. Compare each labeled camera to the corresponding source frame. Check the phone-size crop for legible text and unobscured faces. Confirm 1920 × 1080 H.264 Rec.709 video at 30 fps with stereo AAC and the expected duration. C19 used PNG intermediates, `--color-space=bt709 --pixel-format=yuv420p --crf=15`, and 320 kbps AAC.
