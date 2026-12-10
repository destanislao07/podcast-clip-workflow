# From podcast episode to social clips

Two Codex skills turn long conversations into social clips. Both start by finding complete points, ranking them before editing and writing platform-specific posts from the finished cuts.

| Use this skill | When to choose it |
| --- | --- |
| [$chris-podcast-edit](.agents/skills/chris-podcast-edit/SKILL.md) | Chris Drzyzga’s show. Find `@ChrisDrz`, rank up to seven clips for X and LinkedIn, and edit the selections in the approved 1080p landscape style with graded cameras, paper-cutout graphics and a restrained documentary score. Deliver both posts for each clip in one episode note. |
| [$podcast-to-clips](.agents/skills/podcast-to-clips/SKILL.md) | Any show. Set the speakers, audience, shortlist size, platforms, visual style and approval process in a [show profile](.agents/skills/podcast-to-clips/references/show-profile-template.md). |

### Use the skills on another device

1. Sign in to GitHub with the account that has access to this repository. On the repository page, choose **Code → Download ZIP** and extract it, or clone the repository with Git if you want to pull future updates.
2. Open the extracted or cloned folder in Codex as a project. Both skills are in its `.agents/skills/` directory. For Chris’s workflow alone, copy the entire `chris-podcast-edit` folder into an existing project’s `.agents/skills/` directory. If you use the general skill with its Chris profile, copy both folders so the profile can open the same template and sound generator.
3. Add the new recording to a local `episodes/` folder in the project, or give Codex its location on this device. For Chris, try the prompt below. For another show, supply its profile and invoke `$podcast-to-clips`.

> Use $chris-podcast-edit for this episode. Find every complete point from @ChrisDrz, list its original start and end timestamps and topic, then rank the seven best for X and LinkedIn. Deliver the shortlist first.

For a video edit, the device needs a working Remotion project with React and Node.js. The included panel helper uses Python 3, Pillow and FFmpeg with H.264 encoding. The audio helper uses Python’s standard library. Recordings, raw cuts and exports stay in the episode’s local media folder.

### Workflow diagram

```mermaid
flowchart LR
    subgraph choose["1 · Select the clips"]
        direction TB
        intake["Episode recording<br/>and show profile"] --> points["Verify who is speaking.<br/>Mark each complete point."]
        points --> rank["Rank the strongest points.<br/>Give source in/out, topic and reason."]
    end
    subgraph make["2 · Edit each selection"]
        direction TB
        raw["Cut a raw excerpt.<br/>Keep its source timecodes."] --> lock["Tighten the dialogue.<br/>Lock one shared timeline."]
        lock --> picture["Frame the speaker and panel.<br/>Add B-roll, sound and captions."]
        picture --> review{"Do the picture, sound and<br/>claims match the source?"}
        review -->|Revise| lock
    end
    subgraph deliver["3 · Deliver the episode"]
        direction TB
        master["Export and check<br/>each finished MP4."] --> posts["Write a post per clip<br/>for each platform."]
        posts --> note["Deliver the clips together<br/>with one copy-and-paste note."]
        note -.-> keep["Keep raw clips until the user confirms<br/>approval to delete specific clips."]
    end
    choose --> make
    make -->|Review passes| deliver
    classDef step fill:#f7f4eb,stroke:#708198,color:#102447
    classDef decision fill:#ffda35,stroke:#836e14,color:#102447
    class intake,points,rank,raw,lock,picture,master,posts,note,keep step
    class review decision
```

**Raw-clip retention runs through all three stages.** Keep every raw excerpt after delivery. Delete only the clips covered by the user’s explicit confirmation that the designated approver authorized their deletion. For Chris’s show, the user relays Chris’s approval. A finished or published clip can still have retained raw footage.

### An example from Chris’s show

Episode 43’s *Buying Below Replacement Cost* sets the finishing standard. All four speakers stay visible as a paper apartment facade separates into floors and ten $10,000 units illustrate Chris’s $70,000-or-less offer. Ivory paper, dark teal shadows and muted gold connect the scenes. Chris sits about 21 dB above the selected interview music during both dollar figures, with soft paper and desk cues timed to the artwork. The Episode 43 music file lives in the local project. [View four frames from the approved edit](.agents/skills/chris-podcast-edit/assets/c19-finish.jpg).

For Episode 42, the raw underwriting excerpt ran from **14:52.30 to 16:46.98** on the full recording. It ranked first because Chris poses a question buyers face after a distressed purchase. The edit used property footage when he described the discount and returned to the full panel when he challenged the buyer’s assumptions. The final clip ran **1:08.87** and received one X post and one LinkedIn post.

The [Chris editing skill](.agents/skills/chris-podcast-edit/SKILL.md) includes his magazine components, original audio generator and a frame-based panel example. The [general production guide](.agents/skills/podcast-to-clips/references/production.md) shows how to adapt the same approach to a different panel or show.

The diagram is editable in this README and renders on GitHub. [PNG for sharing](docs/workflow.png) · [GitHub diagram documentation](https://docs.github.com/en/get-started/writing-on-github/working-with-advanced-formatting/creating-diagrams)
