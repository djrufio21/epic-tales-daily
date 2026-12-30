# Epic Tales Daily: how every episode is made

This repo publishes one illustrated episode a day to https://epictalesdaily.blogspot.com/.
The owner approved the format on 17 November 2026 and the longer written format on 27 November 2026 (after AdSense rejected the blog for low value content). Every new episode must follow it exactly.

## The fixed template

Each episode lives in `episodes/NNN/` (three digits) and has two source files:

- `episode.json`: the words.
- `scenes.py`: the pictures. From episode 17 on (owner's choice, 30 November 2026) it is just `from epic import *` and `SCENES=ai_scenes(__file__)`, which loads the AI illustrations in `episodes/NNN/ai/01.jpg` to `07.jpg` (see "AI illustrations" below). Episodes 1 to 16 stay drawn with the kit in `tools/epic.py`.

`python tools/build.py NNN /tmp/preview.png` renders everything and writes a preview sheet.

An episode always has:

1. Exactly 7 scenes and 7 captions, telling one part of the story in order.
2. A closing value: `value_name` (a Sanskrit value such as Shraddha, Vinaya, Satya, Dharma, Seva, Kshama, Karuna, Dhairya), `value_meaning` (a few plain words), `lesson` (3 or 4 sentences for the blog), `card_lesson` (2 or 3 sentences for the closing card) and `question` (a "Talk about it" question a parent can ask a child).
3. The written article that goes under the pictures (this is what makes the blog worth reading on its own, and what AdSense and Google search look for). Aim for 550 to 700 words in total per episode:
   - `story`: 5 paragraphs, about 200 to 250 words, retelling this episode in plain prose. Add only details that are in Valmiki (names, places, family links), never new events.
   - `lesson_long`: 3 short paragraphs. First a one sentence meaning of the value, then how a character lived it in this episode, then one line of what our elders teach. Shown under "Today's value" in place of `lesson`.
   - `tradition`: 2 paragraphs linking the episode to Hindu practice, scripture or festivals today (a verse, a ritual, a festival, a well known saying). Only facts you are sure of; if a detail comes from a later telling such as Tulsidas, say so.
   - `words`: 5 or 6 pairs of [word, short plain meaning] for "Words to know".
   - `questions`: 3 "Talk about it" questions. The first is the same as `question`.
4. `next`: the title of the following episode.
5. `moods`: 7 entries, one per scene, each one of `calm`, `happy`, `sad`, `dramatic`, `inspirational`. It picks the background music for that scene in the Shorts and full-story videos (see `tools/music.py`). Put it right after `captions`.

Keep `lesson`, `question` and `card_lesson` as well: the closing card, the social pictures and the Shorts use them.

Copy the field layout from `episodes/001/episode.json`.

## Output, and why there are two sets of pictures

- `episodes/NNN/01.png` to `07.png`: pictures only, no text inside. The blog shows each caption as real text under its picture, so text inside the picture would repeat.
- `episodes/NNN/social/01.png` to `08.png`: the same pictures with captions, plus the closing value card. These are for Instagram, Facebook and WhatsApp.

## Writing rules

- Audience: children first, read together with a parent. Adults should still enjoy it. Write for a curious 8 to 12 year old.
- Tell the stories through a Hindu lens, with respect. These are sacred texts. No jokes at the expense of deities, sages or elders.
- Follow the widely told Valmiki Ramayana (and later the Vyasa Mahabharata). Do not invent events.
- Captions: one or two short sentences, plain words. Dialogue uses curly quotes.
- The lesson names one value, explains it simply, ties it to what a character did in this episode, and avoids preaching. Say "our elders teach" or "in our tradition", not "you must".
- Violence (Ramayana): battles may be shown fully as Valmiki describes them, with arrows striking and demons falling or defeated, but no blood and no cut off body parts (owner's choice, 30 November 2026). Demons keep their fixed design as dark silhouettes (`demon()` in the kit).
- Do not use dashes in prose.

## AI illustrations (episode 17 onward)

- Pictures are made with Google's Gemini image models (Nano Banana) by `tools/aiart.py`, run on GitHub by `.github/workflows/aiart.yml` with the `GEMINI_API_KEY` secret. Edit `aiart/request.json` (episode, which `scenes` to make, `sheets`) and push; the pictures are attached to a release named `aiart-NNN`. Download them with `gh api` (release assets), look at every one, and copy the good ones into `episodes/NNN/ai/`.
- Each episode's scene prompts live in `aiart/episodes/NNN.json`: 7 entries, each with `chars` (names from `aiart/characters.json`) and a `prompt` describing that caption's moment. Name every person in the scene in `chars` so their reference sheet is sent with it.
- Characters are fixed: their written description in `aiart/characters.json` and their reference sheet in `aiart/sheets/NAME.jpg`. Never change an existing one. For a new character, add a description and make only that sheet (`"sheets": ["NAME"]`), then commit the sheet.
- Forest look (owner's choice, 4 December 2026): from the moment Rama, Sita and Lakshmana leave Ayodhya for the forest (episode 20 scene 4 on) until they return to Ayodhya, use `RAMA_FOREST`, `LAKSHMANA_FOREST` and `SITA_FOREST` in `chars`, never `RAMA`, `LAKSHMANA` or `SITA`. No crowns or tiaras: hair in a topknot, orange kavi clothes, bows and quivers; From episode 22: Rama's clothes are all orange kavi with no pink sash, and Lakshmana wears a pink sash (episodes 20 and 21 were drawn earlier and stay as they are). Sita in a plain saffron saree. Say "NO crown" in the prompt too.
- Ravana (owner's choice, 16 December 2026): in his palace and in calm scenes, draw him in his royal form with ONE head and two arms, as on `aiart/sheets/RAVANA.jpg`. When he is in a war or a fight (from the fight with Jatayu on, and every battle in the Yuddha Kanda), draw him with TEN heads but only TWO arms (the usual temple and Dussehra look, owner's choice; never twenty arms): use a separate battle sheet `RAVANA_BATTLE` (same face, skin, clothes and jewels as RAVANA, made once when first needed). Count the heads in every battle picture and redo any that do not show exactly ten.
- Ravana's chariot (owner's choice, 18 December 2026): never pulled by donkeys or any animal, and no charioteer. Draw it as a majestic flying golden chariot (vimana) that flies by itself: an ornate open golden pavilion with carved pillars, red silk curtains, small golden temple spires and a domed canopy, a red cushioned throne, glowing lanterns, a red flag, a curved boat shaped golden base with rubies, a roaring golden lion head at the front, a carved golden wing on each side and a soft golden glow underneath. Copy the full description from `aiart/episodes/043.json` scene 6 into every prompt. In the words, call it his golden flying chariot, never a donkey chariot. When Jatayu fights Ravana, Jatayu damages this chariot and it crashes, but Ravana drags Sita back into it and it flies on, battered, all the way to Lanka (owner's choice, 25 December 2026): Ravana never flies through the sky carrying Sita without it. Only broken pieces (a spire, part of a wing, curtain, rubies) are left behind in the forest. After Jatayu dies, never draw him as a living bird: show his soul as a soft golden light rising to the sky.
- Vali and Sugriva (owner's choice, 30 December 2026): they are identical twins, so alike that Rama could not tell them apart in their first fight. Vali wears exactly the same clothes as Sugriva (dark green dhoti, thin gold head band, brown bead necklace, NO crown, NO red clothes). The only difference is his stern, angry face. `aiart/sheets/VALI.jpg` was drawn from Sugriva's sheet with `"sheet_refs": {"VALI": ["SUGRIVA"]}` in `aiart/request.json`. In the second fight Sugriva wears the gajapushpi flower garland that Lakshmana puts on him at Rama's word.
- When Raj gives feedback on pictures (owner's choice, 30 December 2026): answer his questions first, tell him the plan and its cost, and make no paid pictures until he says he is happy with it.
- Check every picture for: the same face, skin, crown and clothes as the sheet; the right number of people; no extra limbs or broken hands; no text in the picture; respectful look for deities and sages; the violence rule above. Redo a bad picture by pushing a request with `"scenes": [N]` (about 7 cents each). Keep the cost low: Raj pays for every picture, about $15 a month in total.
- Never waste Raj's money (rule set after RM9.50 of sheets were lost to an upload bug on 1 December 2026): after ANY change to `tools/aiart.py` or `.github/workflows/aiart.yml`, first push the same request with `"dry_run": true`. That makes free placeholder pictures and nothing is sent to Google; check they arrive in the release `aiart-dryrun-...` before running it for real. Every run also keeps a safety copy of all pictures as the workflow artifact `aiart-RUNID` for 30 days: if a release upload ever fails, download the artifact, never pay to make the pictures again.
- Track every run's cost: after downloading a run's log.txt, `python tools/spend.py add NNN log.txt "note"` adds it to `aiart/ledger.csv` and prints what is left of Raj's prepaid Google top ups (`aiart/balance.json`; add new top ups there). When it prints TOP UP NEEDED (under RM20 left), tell Raj.
- Shorts and full-story videos animate AI scenes for free with `tools/aimotion.py` (people breathe, sway and drift against the background; thought bubbles float). Never use paid video models.

## Drawing rules (episodes 1 to 16, and any kit drawing)

- Use only `tools/epic.py`. Add new props or backdrops to the kit, never one-off styles in a scene file.
- Character designs are fixed constants in the kit (KING, SAGE for Vasishtha, VISHVAMITRA, Q1 Kausalya green, Q2 Kaikeyi red, Q3 Sumitra yellow, RAMA blue skin and yellow robe, LAKSHMANA red, BHARATA green, SHATRUGHNA purple). Add new characters as new constants and reuse them forever.
- Scene space is 1000 wide by 860 tall. Keep faces away from the edges.
- Always open the preview sheet and look at it before committing. Fix overlaps, hidden faces and labels that are hard to read.

## Publishing

- `.github/workflows/publish.yml` runs every morning, with tries at 07:23, 08:41 and 10:17 Malaysia time, and posts at most one episode per day: it posts the lowest numbered episode not yet listed in `published.json`.
- To publish now: run the workflow manually with the `update` box empty.
- To refresh posts that are already live after changing their files: run the workflow with `update` set to the episode numbers, for example `002`, `002,005`, `001-012` or `all`.
- Or, without the Actions page: set `update` in `refresh.json` (for example {"update": "008-016"}) and push; publish.yml refreshes those posts and never publishes a new one from a push.
- Never edit `published.json` by hand.
- Approval hold: if `hold.json` exists, publishing never posts an episode numbered above its `approved_up_to`. Episodes above it are drawn and committed as usual but wait for Raj's approval; when he approves, raise the number (or delete the file when he no longer wants the hold).

## Story order

`PLAN.md` lists the episodes in order with their values. Draw the next one that is not yet in `episodes/`.

## YouTube Shorts

- `tools/short.py NNN shorts` turns an episode into a 1080x1920 Short: title pop in, hook line, the 7 scenes ANIMATED (see `tools/animate.py`: people pop in, breathe, sway, blink and bounce for joy, trees sway, flames flicker, light pulses, flowers fall, birds fly, boats rock; plus a different camera move per scene (`CAMERA` in short.py), floating light specks and slide transitions) with captions that light up word by word as they are read, then the value card. `animate.py` only patches the kit while a Short renders, so blog pictures never change. Keep new kit motion small and respectful. Narration uses the free Kokoro voice (`af_heart`). Under it plays real flute music chosen by each scene's mood (`tools/music.py`): five YouTube Audio Library tracks Raj picked on 1 December 2026, attribution not required, kept encrypted in `music/*.mp3.enc` because the repo is public and unlocked in the workflows with the `MUSIC_KEY` secret. Never commit the plain mp3 files. Without the key, the quiet tanpura drone made in code plays instead.
- Each Short opens (spoken and in the description) with a one line hook from `tools/short_hooks.json`, and its title leads with the searchable name of the event or character from `tools/short_titles.json` (for example "Sita Swayamvar: Rama and Sita"; check demand with vidIQ keyword research when unsure). Add both for each new episode. Titles always keep "Ramayana for Kids Ep N" because the posting task finds episodes by it.
- Every Short ends with a spoken "Next, episode N: title. Follow, so you don't miss it!"
- Indian and Sanskrit words are spoken from the Indian (Sanskrit form) sounds in `tools/pronounce.py`. When an episode introduces a new name or Sanskrit word, add it there in the same commit. Screen text keeps the normal spelling.
- `.github/workflows/shorts.yml` is a separate job from Blogger publishing: it runs at 12:37 Malaysia time, only reads `published.json`, never commits, and attaches the video plus a ready title and description to a GitHub release named `short-NNN`.
- Daily uploads to YouTube run only when the `YOUTUBE_REFRESH_TOKEN` secret exists AND the repo variable `YOUTUBE_AUTO` is `true` (set it only after the YouTube API audit passes). Until then the owner uploads from the release. The `test_upload` option uploads one episode as private, for the audit screencast.
- Shorts are marked not made for kids (family audience) and declare synthetic media.

## Blog pages

- About, Contact and Privacy Policy live in `pages/pages.json`. Editing that file and pushing runs `.github/workflows/pages.yml`, which creates or updates the pages on Blogger.
- Public contact email: epictalesdaily21@gmail.com. Never put the owner's personal email or name on the blog.

## Full-story videos (long form)

- `tools/longform.py FIRST LAST "Part name" PART out_dir` joins episodes into one 1920x1080 video: intro card, each episode's title card, its 7 animated scenes with the caption lighting up word by word in a side panel, the value card, and a closing card. The JSON beside it has the title, tags and a description with chapter times.
- To build one on GitHub, edit `longform/request.json` and push; `.github/workflows/longform.yml` attaches it to a release `long-FIRST-LAST`. Separate from Blogger publishing; never commits.
- Plan: one part per 7 episodes (1 to 7, 8 to 14, ...).
