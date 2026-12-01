# Clearview Theme for FreeScout

A clean, modern look for [FreeScout](https://freescout.net), with an optional
dark mode. It only changes how FreeScout looks: no data, settings or
behaviour are touched, and it can be switched off per browser in one click.

![Conversation list](screenshots/list-light.png)

| Dark mode | Light, Dark or Match my device |
| --- | --- |
| ![Conversation in dark mode](screenshots/conversation-dark.png) | ![Appearance menu](screenshots/appearance-menu.png) |

## Features

- White top bar with a pill-style menu and a search box (press Ctrl K, or
  ⌘K on a Mac, to jump to it; FreeScout's quick links appear underneath).
- Sidebar with outline icons, round count badges, a "New Conversation"
  button at the top and the mailbox settings button at the bottom.
- Folder pages get a heading ("Unassigned · 3 conversations") and the list
  becomes a rounded card with initials avatars for customers.
- Conversations waiting for your reply (Active) stand out: a blue bar on the
  left, a light tint and bold text. Ones waiting on the customer (Pending)
  stay plain.
- Dark mode, chosen by each person from the moon/sun icon in the top bar:
  Light, Dark or Match my device. Applied before the page draws, so there's
  no white flash.
- Emails that bring their own colours (newsletters, many signatures) are
  shown on a light card in dark mode, exactly as the sender styled them, so
  they never become unreadable.
- Phones keep FreeScout's own mobile layout, restyled.
- Everything is bundled: fonts (Geist) and icons (Lucide) are inside the
  module. Nothing is loaded from Google or any other outside server.

<img src="screenshots/phone.png" alt="Phone view" width="300">

## Requirements

- FreeScout 1.8.x. Tested on 1.8.253, on desktop and phone widths, in
  Chromium-based browsers (Chrome, Edge). It uses only standard CSS that
  current Firefox and Safari support, but they haven't been tested yet.
- Nothing else: no extra PHP extensions, no build step.

## Install

1. Download the latest `ClearviewTheme-x.y.z.zip` from the Releases page and
   unzip it into FreeScout's `Modules/` folder. The folder must be named
   exactly `Modules/ClearviewTheme` (if you use GitHub's "Download ZIP"
   button instead, rename `ClearviewTheme-main` to `ClearviewTheme`).
2. Clear FreeScout's cache, or the module won't show up for up to an hour:
   go to **Manage → System → Tools** and click **Clear Cache**. Or, from
   the FreeScout folder on the server:

       php artisan freescout:clear-cache

3. Go to **Manage → Modules** and click **Activate** on *Clearview Theme*.
4. Hard-refresh your browser (Ctrl+Shift+R / Cmd+Shift+R).

To update, replace the `Modules/ClearviewTheme` folder with the new version,
then repeat steps 2 and 4.

## Kill switch

If anything looks wrong, you can turn the theme off **in your own browser
only** without touching the server:

- Add `?notheme=1` to any FreeScout address. The theme (styles and script)
  stays off in that browser for 30 days, on every page.
- Add `?notheme=0` to turn it back on.

## Dark mode

- Each person picks Light, Dark or Match my device from the icon in the top
  bar. The choice is kept in their own browser; the default is Light.
- Images in messages get a white backing, for logos designed for white paper.
- FreeScout's own pages, including ones the theme doesn't otherwise restyle,
  are darkened by `dark-base.css`. Add-on modules may still show light
  patches; if one does, switch to Light while using it, and please open an
  issue with the module's name.

## Changing colours

Colours are CSS variables at the top of `Public/css/theme.css` (light) and
`Public/css/dark.css` (dark): accent, surfaces, text, the Active row tint
(`--ct-row-active`, `--ct-row-active-bar`) and the text selection colour
(`--ct-selection-bg`). After editing, clear the cache (step 2 above) and
hard-refresh. Keep a copy of your changes, as updating the module replaces
these files.

## Removing it

The safe way: **deactivate it in Manage → Modules**, then delete
`Modules/ClearviewTheme`. FreeScout goes straight back to its default look;
nothing else changes.

If you delete the folder while the module is still active, FreeScout's
cached module list still points at it and FreeScout shows an error until
that cache expires (up to an hour). The Clear Cache button and command
can't run in that state either. To fix it straight away, delete the contents of
FreeScout's `storage/framework/cache/data/` folder (only that folder's
contents), then reload. This is how FreeScout treats any module removed
while active, not something specific to this theme.

## Known limitations

- Add-on modules haven't been tested; most will look fine, some may keep
  parts of FreeScout's default styling.
- The theme's own few labels (the Light/Dark menu, the folder heading) are
  in English only.
- The login page is dark only in a browser where someone has already
  chosen Dark (or Match my device on a dark device), since the choice is
  saved per browser. FreeScout's logo looks dimmer there.

## Generated files

`Public/css/dark-base.css`, `icons.css` and `fonts.css` are generated; edit
the scripts in `tools/` rather than the files:

- `tools/gen_dark.py` builds `dark-base.css` from FreeScout's own
  stylesheets (needs `pip install tinycss2`). Re-run it against a new
  FreeScout release if FreeScout changes its colours.
- `tools/build_assets.py` builds `icons.css` and `fonts.css` from the
  Lucide and Geist packages. Usage is at the top of each script.

## Support

Please report problems through this repository's Issues, with your
FreeScout version, browser, any add-on modules you use, and a screenshot.
`?notheme=1` (above) is the quickest way to check whether something is
caused by the theme.

## Licence

Copyright © 2026 [Swift Dev Works](https://swiftdevworks.co.uk).

Clearview Theme is free software, licensed under the GNU Affero General
Public License v3.0 (see `LICENSE`), the same licence as FreeScout.
`dark-base.css` is derived from FreeScout's stylesheets.

Bundled third-party files:

- Geist and Geist Mono fonts: SIL Open Font License 1.1
  (`Public/fonts/Geist-OFL.txt`).
- Lucide icons: ISC licence (`Public/fonts/Lucide-LICENSE.txt`).

This is a community module, not made or endorsed by the FreeScout team.
