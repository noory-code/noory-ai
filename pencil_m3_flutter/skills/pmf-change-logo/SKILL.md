---
name: pmf-change-logo
description: >
  Replace the app logo in the design guide .pen file.
  Triggers when the user asks to change, replace, or update the logo,
  app icon, or brand mark in the Pencil design guide.
user-invocable: true
metadata:
  version: "1.1.0"
  category: design
  type: unit
  style: procedural
  triggers: [change logo, replace logo, update app icon, brand mark, app logo]
  uses: []
---

# Change Logo

> Before executing this workflow, read and apply `../HOST_CONTRACT.md`.

Replace the logo component in the design guide.

## Logo Specifications

- **Shape**: Square. The component is 1024x1024; keep that size
- **Background**: Transparent or app Primary color
- **Placement**: Reusable component named `logo` -- all instances update simultaneously

## Step 1 -- Verify Current File

```
mcp__pencil__get_editor_state()
```

Verify that the currently open `.pen` file is the app design guide.
If it is `material-design-guide.lib.pen`, instruct the user to open the app-specific file.

## Step 2 -- Determine Logo Source

Ask the user:

- **Image file path provided** -- Apply the image as a fill
- **AI generation requested** -- Generate an AI logo based on the app name
- **Text/initials only** -- Generate a text-based logo

## Step 3 -- Find Logo Node

```
mcp__pencil__batch_get(patterns=["logo"])
```

Find two nodes. The IDs are the ones in `material-design-guide.lib.pen`, which every app library is a copy of:

- `<logoFrameId>`: the reusable frame named `logo`, lowercase (`tF7NK`). Every logo in the library is an
  instance of it, so a second component would leave them all unchanged.
- `<logoImageId>`: the rectangle inside it that holds the picture, named `logoImage` (`yQbUR`)

- If the frame does not exist: create a 1024x1024 reusable frame `logo` with `justifyContent` and
  `alignItems` set to `center`, using `mcp__pencil__batch_design`
- If the frame has no `logoImage` (an earlier run replaced it with initials) and the new logo is a picture
  (Case A or B): delete what is inside the frame and insert the rectangle again with
  `mcp__pencil__batch_design`. Its new ID is `<logoImageId>`:

  ```
  D(<oldChildId>)
  logoImage=I(<logoFrameId>, { type: "rectangle", name: "logoImage", width: "fill_container", height: "fill_container" })
  ```

## Step 4 -- Replace Logo

### Case A: AI Generation

```
G(<logoImageId>, "ai", "<appname> app logo square minimal")
```

### Case B: Image File

> SVG files cannot be applied directly as Pencil image fills (they render as transparent).
> Convert to PNG/JPG before use:
> - macOS: `sips -s format png logo.svg --out logo.png`
> - Linux: `rsvg-convert logo.svg -o logo.png` (package `librsvg2-bin` on Debian/Ubuntu)
> - Windows: `magick -background none logo.svg logo.png` (ImageMagick 7)
>
> Pillow cannot open SVG files.

```
mcp__pencil__batch_design
U(<logoImageId>, { fill: { type: "image", url: "<file_path>" } })
```

### Case C: Text Initials

Delete what is inside the frame (`<logoImageId>`, or the `logoInitials` of an earlier run), then insert a
colored square into the frame and the text into the square:

```
mcp__pencil__batch_design
D(<logoImageId>)
bg=I(<logoFrameId>, { type: "frame", name: "logoInitials", width: "fill_container", height: "fill_container", fill: "$primary", justifyContent: "center", alignItems: "center" })
label=I(bg, { type: "text", content: "<initials>", fontSize: 400, fill: "$onPrimary", textAlign: "center" })
```

`fontSize: 400` is for one or two letters. For three letters use 280.

## Step 5 -- Verify Result

```
mcp__pencil__get_screenshot(<logoFrameId>)
```

After Case C, also take a screenshot of a small instance, such as `NwfKo` (120x120). If the letters do not
shrink with it and are cut off, tell the user, and offer Case B with a picture of the initials.

Verify the result via screenshot and show it to the user.
If unsatisfactory, return to Step 4 and retry.
