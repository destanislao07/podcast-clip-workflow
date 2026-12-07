# From podcast episode to social clips

Two Codex skills turn long conversations into social clips. Both start by finding complete points, ranking them before editing and writing platform-specific posts from the finished cuts.

| Use this skill | When to choose it |
| --- | --- |
| [$chris-podcast-edit](.agents/skills/chris-podcast-edit/SKILL.md) | Chris Drzyzga’s show. Find `@ChrisDrz`, rank seven clips for X and LinkedIn, edit in the approved navy-and-yellow landscape style, and deliver both posts for every clip in one episode note. |
| [$podcast-to-clips](.agents/skills/podcast-to-clips/SKILL.md) | Any show. Set the speakers, audience, shortlist size, platforms, visual style and approval process in a [show profile](.agents/skills/podcast-to-clips/references/show-profile-template.md). |

### Use the skills on another device

1. Sign in to GitHub with the account that has access to this repository. On the repository page, choose **Code → Download ZIP** and extract it, or clone the repository with Git if you want to pull future updates.
2. Open the extracted or cloned folder in Codex as a project. Both skills are already in its `.agents/skills/` directory. To use just one in an existing project, copy that skill’s entire folder into the project’s `.agents/skills/` directory.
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

For Episode 42, the raw underwriting excerpt ran from **14:52.30 to 16:46.98** on the full recording. It ranked first because Chris poses a question buyers face after a distressed purchase. The edit used property footage when he described the discount and returned to the full panel when he challenged the buyer’s assumptions. The final clip ran **1:08.87** and received one X post and one LinkedIn post.

The [Chris editing skill](.agents/skills/chris-podcast-edit/SKILL.md) includes his magazine components, original audio generator and a frame-based panel example. The [general production guide](.agents/skills/podcast-to-clips/references/production.md) shows how to adapt the same approach to a different panel or show.

The diagram is editable in this README and renders on GitHub. [PNG for sharing](docs/workflow.png) · [GitHub diagram documentation](https://docs.github.com/en/get-started/writing-on-github/working-with-advanced-formatting/creating-diagrams)
