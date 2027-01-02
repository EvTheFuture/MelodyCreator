# Melody creator

A local web page for making melodies to give to an AI music creator. Pick a key, and only the notes of
that key are on the grid. Export the melody as MP3 or MIDI.

## Alpine

```sh
doas apk add python3 ffmpeg

python3 melody_creator.py
```

This starts a small web server, on this computer only, and opens the page in the browser. Keep
`melody_creator.py`, `melody_schema.py`, `melody_tables.json` and `melody_creator.html` in the same folder. Ctrl+C stops it.

- `--host 0.0.0.0` lets phones and other computers on your network in, see below
- `--port N` uses another port than 8775
- `--https` answers https too, also without `--host`. With `--host` it does that by itself, see [Humming](#humming)
- `--projects DIR` saves the projects in another folder than `projects`, next to the program
- `--melodies DIR` is where melodies from version 0.3.0 or older are, if not in `melodies`
- `--no-browser` only prints the address

Programs and AI agents can make songs without the page, see [Without the page](#without-the-page).

## On a phone

```sh
python3 melody_creator.py --host 0.0.0.0
```

The program prints the address to open on the phone, such as `http://192.168.1.20:8775/`. The phone has to be
on the same network as the computer, and a firewall on the computer has to let the port through.

**There is no password.** Anyone on the network can open, change and delete the melodies, so do this only on a
network you trust, and never open the port to the internet.

- Tap a square to add a note, and tap the note to remove it. Drag a note to move it, or drag its right end to
  make it longer. Swipe on empty squares to scroll.
- **Record** is played on the names of the notes, to the left of the grid, and on the chord pads.
- Tap a chord to hear it, press it long to change it, and drag its right end to change its length.
- **Melodies** at the top opens the list of melodies, where each can be duplicated or deleted.
- **Edit song** has what changes the song: the name and length of the open section, the order, **+ Section**,
  **Inspire song** and **Auto arrange**.
- Each track is one row with its volume, **M** for Mute and **S** for Solo. The arrow unfolds the rest, such as the sound
  and the Inspire buttons.
- **More** also has Human feel, Quantize and the volume of the metronome.
- An iPhone can turn off the sound of the browser as a whole, so that a reload does not help. Press **Play** again. If it is still
  silent, play something in another app for a moment and come back.
- The melodies are the same as on the computer. Do not change one in both places at once, as the last change
  replaces the other. Reload the page to see what was changed elsewhere.

## Using it

- Click a square to add a note, and click the note to remove it. Drag a note to move it, or drag its end
  to make it longer. Notes on different rows can overlap, to sound together.
- Changing the key moves the melody along and keeps its shape.
- Click the line with the bar numbers to play from there. The arrow beside a number plays only that bar, and so does a
  long press on the line. While the bar plays, the arrow is a square that stops it.
- The two bent arrows after it loop only that bar. Press them while the bar is heard, also when all of the melody plays, and it
  loops without a break. Press them again to let the bar play to its end and stop. The number and the buttons stay in sight
  while you scroll in the bar.
- The list in the corner of the grid, beside the bar number and its buttons, is how short a note a square is: 1/8, 1/16, 1/32 or
  1/64. The drums have all but 1/8.
- **More** has the octave and Clear all notes.
- Every change is saved by itself.
- To try another version of a song, hold the mouse over it in the list and press the two squares, **Duplicate**. The copy has
  every section, track, sound and setting, and a project folder of its own. The steps for Undo and the exported files are not copied.

## If the sound crackles

A computer that is busy, or that gives the sound no priority, can be late with it, and then it crackles. Firefox does not
let a page ask for a larger buffer, but it has a setting of its own:

1. Open `about:config` in Firefox and accept the warning.
2. Search for `media.cubeb_latency_mtg_frames` and set it to `4096`. If it is not there, choose **Number** and press **+**.
3. Start Firefox again.

The sound then survives hold-ups of about 80 ms, instead of 20 ms. In return, notes, chord pads and drums that you play live
are heard about a tenth of a second later. Try `2048` if that is too much. The setting is for the sound of all pages that make
their own, and the arrow beside it takes it back. Chrome and Chromium give the page a somewhat larger buffer by themselves.
If Firefox stops answering when you press Play, take the setting back first.

## Notes of your own on every track

Chords, arpeggios, basses and drums can be drawn and changed on the grid, the same way as the melody.

- The buttons above the grid choose which track is on it. The name of a track under the grid does the same, and so does a
  press on the lane of an arpeggio or a bass. The melodies are then seen behind it in blue.
- To see several tracks together, press the boxes beside their names. Each has the colour of its box, and the orange one is
  the one you change. Press the name of another chosen track to change that one, or the name of one that is not chosen to
  have it alone. Ctrl or Shift and a press on the name is the same as the box.
- A chosen track that is too high or low for the grid is seen in another octave, and a line above the grid says so.
- The drums are diamonds on the grid of another track, small ones for soft hits, with a line for each drum. On the grid
  of the drums, the other tracks are seen as thin lines, with the high notes at the top.
- At first you see the notes the track makes from the chords. Change one, and they become the track's own notes.
  The track is turned on if it was off.
- **Start empty** takes those notes away, to draw everything from nothing. **Follow the chords** goes back to the notes made
  from the chords, and so does choosing a pattern. Undo brings your notes back.
- Every track can have several notes at the same time, the melodies and basses too. Notes on the same row do not
  overlap: a new one takes the place of what it covers.
- The grid gets more rows when the notes need them. Put a note on the outermost row, and there is another octave.
- **Record**, Quantize, the octave and Clear all notes are for the track on the grid. You can hold several keys
  at once on every track.
- When you change a chord under the grid, the **Chords** track gets new notes for that chord and keeps yours in the others.
  Arpeggios and basses with notes of their own keep all of them.
- Each section has its own notes on every track.

## Loop a part of a track

A track does not need music in every bar. **No loop**, above the grid, is a list where you choose how many bars the track on the
grid has before it begins again: 1, 2, 4 or 8. The other tracks go on as they are, so a bass of one bar can go under a melody of eight.

- The first bars are what is repeated. The repeats are seen a little weaker, and a change in one of them is made in all.
- They are heard in **Play**, **Play song** and the export, and each section has its own loops.
- **No loop** gives the track all its bars again. The notes that were there before come back, if you have not changed any since.
- An arpeggio or a bass made from the chords plays the chords of its own first bars all the way. The **Chords** track loops the
  chords under the grid too, so what follows them does the same.
- **Record** in a loop adds to it each time round. **Inspire me** and **Refine** make only as many bars as the loop has.
- What you do with **Select** changes only that place. The loop then becomes longer, or ends, and a message says so.
- The drums have their own list for the same thing, the length of the pattern.

## Copy and paste an area

**Select**, beside Solo above the grid, is for copying a part of the music to another place.

1. Press **Select** and drag over the notes. For whole bars, press the bar numbers instead: one bar, and then another to have
   all bars between them too. A press on a note takes just that note.
2. Press **Copy**, or **Cut** to take it away from there as well.
3. Press the grid where it shall begin. Press again to paste it once more, or **Paste after** to put it right after the
   last one. Open another section or melody first to paste it there. **Done** goes back to drawing notes.

- The area has the notes of all tracks that are chosen above the grid. The drums come along when the area is as high as the
  grid, as it is for whole bars and after **All rows**.
- What is pasted takes the place of what was there, in its own tracks and rows only. Undo brings it back.
- Whole bars are pasted at the beginning of a bar, and other areas at the square you press. The notes keep their pitch.
- To copy from one track to another, copy with only that track chosen, and then put the other one on the grid.
- The chords under the grid come along with the **Chords** track, when the area is as high as the grid and has whole beats.
- When drums are pasted, a short pattern becomes as long as it needs to be for only that place to change.
- On a phone, hold the finger at the edge while you drag to go on further. To scroll, swipe on the bar numbers.

### Move notes up or down together

Choose an area with **Select**, and press **Step ↑** or **Step ↓** to move all its notes one step, or **Octave ↑** and
**Octave ↓** to move them an octave. The arrow keys do the same, with Shift for an octave.

- The notes stay in the key and keep their shape, so a phrase can be copied and then moved to begin on another note.
- The notes of all chosen tracks in the area are moved, but not the drums. For everything in a section, press the first
  bar number and then the last.
- Presses after each other are one move. One Undo takes all of it back.
- Nothing is moved when one of the notes would leave the grid.
- Moved chords, arpeggios and basses become notes of the track's own. The names of the chords under the grid stay.

## Sections and a whole song

A melody begins with one section, the verse. Above the grid you can add more, to make a song.

- **+ Section** adds an intro, chorus, bridge or other part. **Inspire it** makes a random one that goes with the open
  section, **Copy of** begins with the same music, and **Empty** has nothing in it.
- **Inspire song** makes a whole song around the verse you have: intro, verse, chorus, verse, chorus, bridge, chorus and
  outro. The verse is kept, and is made first if it is empty. Press it again for another song.
- Each section has its own notes, chords, drums and length, and its own choice of which tracks are on and how the arpeggio
  and bass move. The key, tempo, beat, sounds and volumes are the same in all of them.
- Press the name of a section to put it on the grid. **Play** plays that section, and Loop repeats it.
- **Play song** plays the sections in the order beside it, once, and the grid follows along. Press a place in the order to
  play from there, move it earlier or later, or take it out. The **+** button beside the order adds the open section once more.
- A section can be 4, 8 or 16 bars. There can be 12 sections, and 40 places in the song.

### Auto arrange

**Auto arrange** builds the rest of the song from a section with everything in it: intro, build-ups, breaks, outro and
what else the style has. Make that section first, with the drums, bass and chords you want, and press the button.

- The list beside it tells how the song is built. **By style** goes by the drum template, the melody and chord styles, the
  bass and the tempo. You can also choose the genre yourself. All genres of the melody styles are there, and also Disco,
  Drum and bass, Reggaeton and Bossa nova. Each has its own parts, such as the dub in Reggae, the montuno in Latin, the solos in
  Jazz and Rock, and the calm interludes in New age.
- The new sections use your own tracks and sounds. A build-up in dance music has a drum roll that gets faster, your melody
  in shorter and shorter pieces, no bass, and a riser. Pop has a pre-chorus instead, and gets a new chorus if
  you only have a verse.
- Press it again for another way to build it. Sections you made, renamed or changed are kept and play the part their name tells, such as Verse,
  Chorus, Drop, Bridge or Build-up. The others are made anew, also when you have changed the main section.
- **+ Section** and **Inspire it** make a single Build-up or Break from the open section.
- **Riser** is a noise that rises through the whole section. It follows the volume and Mute of the drums, and is in the
  MP3 but not in the MIDI file.

## Human feel

**Human feel**, under **More**, lets each note come a little late, by chance, so that it sounds as if somebody plays it. It is
for the whole song.

- **Subtle** is up to 10 ms, **Natural** 20 ms and **Loose** 30 ms. **Sloppy**, 50 ms, is heard as bad timing on purpose. Short notes
  are less late than that.
- Each track drifts slowly, as people do, and each note has a little of its own on top. So the notes of a chord do not begin at quite the
  same time.
- The drums stay on the beat, for the others to move around. Notes that were recorded without Quantize keep the timing they were
  played with.
- Each time round in a loop or a song is a little different. The MP3 and the MIDI file have the same timing as when you press Play
  from the beginning.
- The notes on the grid stay where they are, and **Off** puts everything back on the beat.

## Undo and redo

**Undo** and **Redo** step through every change to the melody: notes, chords, drums, key, tempo, human feel, beat, length,
tracks, sounds and name. A line at the bottom says what was undone, and holding the mouse over the button says what is next.

- On a phone they are the two arrows in the bar at the bottom.
- Each melody has its own history. It is still there after opening another melody, reloading the page or
  restarting the program, up to the last 100 steps.
- A step made in another section opens that section, so that you see what changed.
- Loop, the metronome, Mute, Solo, quantize and the export choices are not part of the music, and Undo leaves them alone.

## Inspire me

**Inspire me** makes a random melody in the key you have picked and plays it. Press it again for another.
**Inspire melody** on the Melody track does the same. With several melodies each has its own.

- It follows the chords under the grid and keeps them. A progression shorter than the melody is repeated.
- Without chords it makes a progression too, in the chord style. **Inspire chords** gives another one.
- It uses the beat, the length and the squares that are set. Its shortest notes are sixteenths.
- It keeps the notes that are there and goes on after them, with their rhythm and shape. Press again for
  another way to go on, or choose **All new instead** in the message.
- When the melody already goes on to the end, it asks whether to make it longer or replace it.
- In a song, the melody suits the kind of section it is made for, as told by the name of the section. The button then says so, such as
  **Inspire chorus melody**. This goes for **Inspire song**, **Inspire it** and **Auto arrange** too:
    - A **verse** lies lower, with more and smaller steps, and does not come to rest at the end.
    - A **chorus** or **drop** lifts above the verse you have, with a hook that comes back, fuller notes and an end that comes home. In a
      chorus the notes are longer too.
    - A **pre-chorus** or **build-up** climbs from bar to bar and leads on without a pause.
    - A **bridge** has larger moves and fewer notes, and rises towards what comes next.
    - A **break**, **intro** or **outro** has few notes and leaves room between them. The outro sinks at the end.
    - A **solo** has many notes and wide moves.
- A section with another name, such as Part A, has the melody style alone. So has a new melody with nothing but its first section.
- Notes may overlap: some have another note of the chord below them, and some are held while the melody goes on above. It
  depends on the style. Ambient, New age and Dreamy let many notes ring, and Minimal techno has mostly one at a time.
- The list beside **Inspire melody** is the **melody style**, the kind of melody it makes, such as Pop, Blues, Jazz, Trap or Ambient. Each has its own
  rhythms, for every beat, and its own way of moving. Choose one and press **Inspire me**: choosing does not
  change the notes. **Any melody style** can become anything.
- Soul, Funk, Hip hop, Trap, House, Minimal techno, Progressive house, Dubstep and Latin have short notes, and change the squares to sixteenths.

## Refine melody

**Refine melody**, or **Refine** on a phone, is above the grid when a melody is there. It makes the melody you have more
melodic but keeps its feel, whether you drew it, hummed it or got it from Inspire me. Press it to open its choices, and then
**Refine it**.

- The first list is what to refine: the **whole melody** or a single bar. Only notes that begin in that bar are changed, and
  only that bar is played afterwards. If you loop the bar, it goes on looping while you refine it.
- The second list is the **genre**. **Its own style** makes the small changes below. A genre, such as Jazz, House or Ballad,
  gives each bar a rhythm of that genre, the one that is near to its own. Your notes keep their order and pitch as far as they
  fit, so this changes more. Genres with short notes change the squares to sixteenths.
- When notes sound together, the highest ones are the melody. The others stay, and one that begins and ends with a note of
  the melody follows it. Both ways of refining can also add notes that overlap.
- In its own style, most notes stay where they are. It adds some between others, and takes away or joins some, about one change in each bar.
  Bars with the same rhythm are changed in the same way.
- Long notes and notes on a beat that clash with the chord move one step. Without chords it goes by those that would suit
  the melody, and does not add them. The last note comes home to the key when that is near.
- Press it again for another way. It always begins from your own notes, so they are not lost bit by bit. Another bar
  goes on from the melody as it is, so you can refine one bar after the other. When you
  change a note yourself, it begins from the melody as it is then. **Undo** goes back.
- The notes it adds are never shorter than a square, so 1/16 in the corner of the grid gives it more to work with.

## Add harmony

**Add harmony** makes a melody with one note at a time into one with two or three, where that suits it. It is in the same
line as **Refine it**, under **Refine melody**. The first list there, the whole melody or a single bar, goes for this too.

- **Where it suits** adds a note to long notes, to notes on a beat that are not too short, and where a phrase ends. A long
  note at the end of a phrase can get two. **Long notes only** is more careful, and **Every note, up to three** is the fullest.
- Your melody is not changed and is always the highest. The new notes are below it, mostly a third or a sixth, fit
  the chord and begin and end together with it. Without chords it goes by those that would suit the melody.
- Where nothing fits, the melody is left alone. A very low melody has no room below it, so move it up first with **Select**.
- Press it again for another way, or choose another amount first. The new harmony takes the place of the one before.
  **Undo** goes back.

## Project folders

Each melody is a project with a folder of its own, `projects/<id>-<title>`. The file `project.json` in it
has the notes, the chords and every setting: key, tempo, beat, tracks, metronome, loop, quantize and
export. Hold the mouse over **Saved** to see where the folder is.

- `history.json` has the steps for Undo and Redo. It can be deleted without harm to the melody.
- Renaming the melody renames its folder. The id in front stays, and is how the program knows it.
- To back up a melody or take it to another computer, copy its folder into `projects` there and reload the page.
- Exported MP3 and MIDI files are saved in the folder too. A new export never replaces an older one: it gets
  a number after its name.
- Your own files can be put in the folder. Deleting the melody removes `project.json` and `history.json`, and the folder only
  if nothing else is in it, so exports are kept.
- `projects/settings.json` remembers which melody was open last.

Melodies from version 0.3.0 or older are moved from `melodies` into project folders at the first start.

## Recording and quantization

**Record** gives one bar of clicks and then records what you play on the computer keyboard. The letters
beside the notes show which key plays which note: the A row for the low octave, the Q row for the high.
With Loop on you can add more each time round. One Undo removes the whole recording.
Chords are recorded at the same time, from the chord pads below.

**Quantize** moves what you record to the nearest quarter, eighth, sixteenth, thirty-second or sixty-fourth. Off keeps your own timing.
**Apply to all notes** quantizes the notes already there.

## Humming

**Hum a melody**, beside Record, or **Hum** on a phone, turns what you hum into notes on the track that is on the grid.

1. Choose the track above the grid and press **Hum a melody**. Allow the microphone when the browser asks.
2. A line above the grid counts down with one bar of clicks, and then says **Hum now!** Hum in time with the clicks.
3. Press the same button, now a red **Stop**, when you are done, or go on to the end of the section. The notes are then on the grid.

- It begins at the bar where Play would.
- All notes are in the key. You can hum in any key: the whole melody is moved by as few semitones as it takes to fit, and a
  message says how far.
- To hear the music while you hum, choose it as **Hum to** under **More**, and use headphones, or the microphone hears the
  music too. You then hum in the key you hear, and each note goes to the nearest one.
- The octave is moved so that the notes are on the grid, so a low voice can hum a high melody, and the other way round.
- The notes are placed on the squares of the grid. For a fast melody, choose 1/16 in the corner of the grid. A finer
  **Quantize** gives shorter notes too, down to thirty-seconds, and with Quantize off they keep your own timing.
- To have the same note twice, hum "da da" or leave a small gap between them. One note at a time can be hummed.
- The new notes take the place of those that were there, from the first to the last one you hummed. One Undo takes them back.
- What you hum stays in the browser. The sound is not saved and is not sent anywhere. The
  microphone is on only while you hum.

### The microphone of a phone

Browsers give the microphone only to pages on the same computer and to https. With `openssl`
installed, the program has an https page too when it is started for phones:

```sh
doas apk add openssl

python3 melody_creator.py --host 0.0.0.0
```

Press **Hum** on the phone and then **Open it**, or open the https address the program prints. The browser warns the first time, as the certificate is made by your own computer. Choose to go on
to the page anyway. The certificate and its key are kept in the folder `certificate`, next to the program. The key is a secret, so do not share
that folder.

## Chords and arpeggio

- **Inspire chords** makes a random progression and plays it. Most styles mix plain chords with sevenths, sus chords
  and added ninths, all from the notes of the key. If there is a melody, its
  notes lead the way: chords that clash with them are left out, and where the melody comes back the chords most often do too.
- Or choose a chord for each bar under the grid, or let **Suggest chords** find those that go best
  with the melody and with one another. Long notes and those on the beat count the most, for both buttons. Melodies that
  are turned off do not count, unless all of them are. They follow along when the key is changed.
- The list beside them is the **chord style**, for both. **Simplest** has plain chords that last whole bars. In the
  others some bars have several chords: now and then in Pop, Rock and Folk, and in most bars in Jazz.
  **Minimal techno** often holds a chord for two bars or more. Choosing a style
  does not change the chords until you press one of the buttons. **Any chord style** takes a style by chance for
  Inspire chords, and lets Suggest chords change plain chords where the melody asks for it.
- Click a chord to hear it. A line under the grid then has its list, to choose another, and **Play bar** for the bar it is
  in. A long press or the right mouse button goes straight to the list.
- Drag the right end of a chord to make it longer or shorter, one beat at a time. It can go on over several bars and is
  then held as one chord. A longer chord takes from the next one, and a shorter one leaves a **+** where you can choose
  another chord, let the one before go on, or start the next one earlier.
- To change chord before the next bar, open the list of a chord and choose **Change chord on beat 2**, **3** or **4**.
  In 6/8 the change is on beat 4. **Remove this change** or **One chord for the whole bar** in the same list takes it back.
- To move one chord, open its list and choose **Octave up** or **Octave down**. An arrow beside its name shows it, and
  **Normal octave** takes it back. Arpeggios move with the chord, and a bass stays where it is.
  The octave list on the **Chords** track moves all its chords.
- **Held chords** on the Chords track is the list for **chord stabs**, short hits instead of long chords. The numbers are
  how many there are on each beat: **Stabs 2 1 2 2** has two on the first beat, one on the second, and two on the third and
  fourth. There are also House, Techno, Latin, Charleston, Backbeat and Off the beat stabs. The chords under the grid stay
  as they are. Put the Chords track on the grid to see the stabs and change them one by one.
- **Edit stabs** opens the rhythm as squares, one for each sixteenth, to make **your own stabs**. Press a square for a stab, and drag
  to the right to hold it longer. Press a stab again to remove it. The rhythm is 1 to 16 bars long and is played again
  through the section, with whatever chords are there. It begins as the rhythm that is chosen, so you can also change a ready-made one.
- **Update stabs** is one button to press while the music plays. The chord that is heard then sounds as long as you hold it, and gets your
  presses as its stabs, in place of those it had. The chords where you press nothing keep theirs, so you can go on until each
  is right. Enter does the same. Each time the chord comes around you can do it again, and one Undo takes back one
  chord. The rhythm is as long as the section after that, as the chords may differ.
- **Chords of stabs** shows every bar of the section, with the chord on each stab. Press a stab to choose it, and then one of the
  chords below it, or another kind such as **7** or **sus4**. Only that stab changes, and it turns green. **Higher chord ↑** and
  **Lower chord ↓** move it to the next chord of the key, and all its notes go that way. **Same chord ↑** and **↓** keep the chord
  and place its notes higher or lower. The button marked
  **under the grid** gives it the usual chord back. Arpeggios and basses do not follow the chord of a single stab. When you tap a
  chord anew with **Update stabs**, its stabs have the chord under the grid again.
- **Record all anew** plays one bar of clicks and then the music. Tap a whole new rhythm on **Tap here**, or with Enter or a letter key, and hold
  for a longer stab. The stabs land on the nearest sixteenth. Each time round you can add more. The recording takes the
  place of the old rhythm when you tap the first stab, and Undo brings that back.
- **Pitch close** on the same track is where the pitch goes from chord to chord. **Pitch up** has each new chord a little
  above the one before, and **Pitch down** a little below. It begins again when the chords do. In a long section where
  they never do, it begins again after half of it or less. With many chords in a row it stops at the highest or lowest place
  that sounds good. It works with held chords too.
- Each section has its own stabs and direction, such as held chords in the verse and stabs in the chorus. A sound that begins slowly
  is weak in stabs, so the page then offers **House stab**.
- **Arpeggio** plays the notes of the chords one by one, in four patterns and three speeds.
  Its length is how many notes the pattern has before it repeats, from 2 to 8. A longer one reaches into the
  octaves above. The pattern starts again at each bar and each new chord.
- Each track has an on/off button and a volume.

## Chord pads

**Chord pads** on the Chords track opens a pad for each chord of the key. Press them to play live, alone or while the
melody plays, when they are heard instead of the chords that are there.

- Press **Record** to keep what you play. The chords begin and end on the nearest beat, take the place of those that
  were there, and are left alone where you play nothing.
- A chord sounds as long as its pad is held. With **Hold** it goes on until the next one, or until the same pad is
  pressed again. A chord that is recorded ends where the melody starts over.
- **Plain**, **7**, **sus2**, **sus4** and **add9** choose the kind of chord. Where the key does not have it, the pad stays plain.
- The keys 1 to 7 play the pads while they are open.

## Bass

**Bass** plays a line made from the chords. Press it to turn it on.

- **Sound** has a finger bass, slap bass, upright bass, pick bass, fretless bass, 808 bass and more, under Basses.
- The list beside it is what the bass plays: long notes, pop, walking, funk, disco octaves, reggae, bossa nova,
  minimal techno, progressive house, dubstep, dreamy, rock ballad, new age and others.
- It follows the chords when they or the key are changed, and is silent in a bar without a chord.
- While a bass is on, the chords leave out their own lowest note, so that the two do not blur.

## Drums

- **Choose a template** has ready-made patterns, such as pop, rock, house, minimal techno, progressive house, dubstep,
  dreamy, rock ballad, new age, trap, bossa nova and reggaeton. 3/4 and 6/8
  have templates of their own. When your tempo is unusual for the template, a message offers the usual one.
- **Inspire drums** makes random drums for four bars, with a fill at the end, and plays them. Where the melody
  has notes, the kick is more likely. Press it again for others.
- **Edit drums** puts them on the grid, and so do the **Drums** button above it and a press on their lane. Press a square for
  a hit, again for a soft one, and once more to remove it. With a mouse, drag a hit to move it, or drag over empty squares
  to fill them. For fast rolls, choose 1/32 or 1/64 in the corner of the grid.
- The pattern is 1, 2, 4, 8 or 16 bars long and is repeated through the section. The repeats are seen a little weaker, and a change in
  one of them is made in all. For drums that differ from bar to bar, choose a longer pattern above the grid.
- **Record** with the drums on the grid lets you play them with the letters beside their names, or by pressing the names.
- **Kit** is the sound of the drums: Studio, Deep 808, Club, Lo-fi, Arena, Soft or Dubstep. A template brings the kit that suits it.
- In another beat a template is changed for one made for that beat. Drums you have changed keep their squares.
- The drums are in the MP3, and on the drum channel in the MIDI file. **Melody alone** leaves them out.

## More tracks

**+ Melody**, **+ Chords**, **+ Arpeggio** and **+ Bass** under the tracks add another of each, up to five of a kind. Every
track has its own sound, volume and on/off button. **Remove** takes an added track away, and Undo brings it back.

- The buttons above the grid choose which track is on it. The other melodies are seen behind it in blue.
  Inspire me is for the melody on the grid, or the first one when another kind of track is there.
- **Lower** under **More** makes a melody into a bass line.
- Added chords are the same as the first ones, to put two sounds together. Choose **Its own chords** to give them a
  lane of their own under the grid.
- An arpeggio or a bass can follow any of the chords. Chords and arpeggios can be moved an octave up or down, and a bass up.
- To name a track, press **Sound** on it and write the name at the top.

## Mute and solo

Every track, the drums too, has **Mute** and **Solo** beside its volume. They work while the music plays.

- **Mute** silences the track. **Solo** plays only that track, and more tracks can have Solo on at the same time.
- **Solo** above the grid, or the key O, plays only the tracks that are chosen there, whatever had Solo before. Press the
  boxes to add or take away tracks while it plays, or the names to listen through the tracks one by one.
- A track with Solo is heard also in the sections where it is off, in **Play song** and in the export too.
- They are the same in every section, and are saved with the melody. Undo leaves them alone. The button with the name of
  the track is instead for whether it takes part in the open section.
- The export follows them too. To get each track as a file of its own, press Solo on one, export, and go on with the next.
  The files have the same number of bars, so they fit on top of each other, and the track is in the file name. Each
  track is as loud as it is in the whole, so the balance between them is kept where you put them together.
- Inspire me, Inspire chords, Inspire drums and the drum templates make their own track heard again.

## Sounds

Each track but the drums has a synthesizer of its own. Press **Sound** on the track to open it. Choose a ready-made sound,
in groups such as keys, winds and pads, and change it from there if you like. **Try it** plays a little of the track, and while the melody plays the
changes are heard in the notes that follow.

- **Tone** is one or two waves, a little noise, and how far apart the two are. **Snap** is the knock of a finger or a pick
  as a note begins. **Distortion** is that of a guitar amplifier, from a little warmth to a roar.
- **Filter** takes away the high or low part of the tone, or makes it a vowel.
- **Envelope** is how a note rises, falls, is held and dies away.
- **Modulators** move the pitch, the filter or the volume while a note is held. There are three. Each has a
  movement, a speed that is free or follows the beat, and an amount. Below zero it moves the other way.

Some that suit a genre:

- **New age**: Breath pad, Felt piano, Singing bowl, Pan flute and Harp, with the kit Soft.
- **Dreamy**: Shimmer pad, Dream pad, Dreamy guitar and Dream bells, with the kit Soft.
- **Rock ballad**: Clean guitar for the arpeggio, Power guitar or Rock organ for the chords and Lead guitar for the melody,
  with the kit Arena.
- **Dubstep**: Wobble bass, Slow wobble bass or Growl bass, with Screech lead and Dubstep stab, and the kit Dubstep. The
  wobble follows the tempo. Its speed is under **Modulator 1**.

The sounds are saved in the project and are in the MP3. A MIDI file has only the notes.

## Keyboard

| Key | Does |
| --- | --- |
| Space | Play or stop |
| A to J, Q to I | Play the notes of the key |
| Enter, or a letter | Tap a stab, while a new rhythm is recorded |
| Enter | Update stabs, when Edit stabs is open and the music plays |
| Enter, on a square of the stabs | Put a stab there or remove it |
| Shift + left or right, on a stab | Change its length |
| Up and down, with a stab chosen in Chords of stabs | The next higher or lower chord |
| Shift + up and down, with a stab chosen | The same chord higher or lower |
| Left and right, with a stab chosen | Choose the stab before or after |
| 1 to 7 | Play the chord pads, when they are open |
| Ctrl+Z, Ctrl+Shift+Z | Undo, redo |
| M | Metronome on or off |
| L | Loop on or off |
| O | Solo for the tracks chosen above the grid, on or off |
| Ctrl+C, Ctrl+X, Ctrl+V | Copy, cut and paste the area chosen with Select |
| Up and down, Shift + up and down | Move the notes in the chosen area a step or an octave |
| Delete, Escape | Empty the chosen area, or leave Select |
| Arrow keys, on a note | Move it |
| Shift + left or right, on a note | Change its length |
| Shift + left or right, on a chord | Change its length |
| Delete, on a note | Remove it |

## Exporting

The file goes to the browser's downloads and to the melody's project folder.

With several sections, choose **Whole song** or only the open section. In the MIDI file of a song, markers tell where the
sections begin.

The export has the tracks you hear, without those that are off or muted, or only the melody. It never has
the metronome. In the MIDI file each track is its own. Empty bars at the end are left out. **Repeat** makes a
short melody longer. The MP3 sounds as when you press Play, and is as loud, so the volume of each track counts there too.
In 6/8 the tempo counts two beats to a bar.

## Without the page

An AI agent, or any program, can write a song as a `project.json`, check it, and make it into MP3 and MIDI. It is the same format as in
`projects`, so the songs can be opened in the page too. The sound is made by the page itself in a browser without a window, so a song
sounds the same as when it is exported there. That needs Chromium or Firefox:

```sh
doas apk add python3 ffmpeg chromium
```

The first one found of Chromium, Chrome, Edge and Firefox is used. `MELODY_BROWSER=/path/to/browser` chooses another.
`schema` and `validate` need no browser.

### Commands

```sh
# The format, all sounds, scales and drum patterns, and two examples, as JSON
python3 melody_creator.py schema > schema.json

# Exit code 0 if it is valid. If not, 1 and a line for each error
python3 melody_creator.py validate song.json

# Either file, or both. - in place of song.json reads standard input
python3 melody_creator.py render song.json --mp3 song.mp3 --midi song.mid
```

A small project that works:

```json
{"title": "Small", "root": 9, "scale": "minor", "tempo": 100, "meter": "4/4", "bars": 4,
 "notes": [{"d": 7, "s": 0, "l": 8}, {"d": 9, "s": 8, "l": 8}, {"d": 11, "s": 16, "l": 16}],
 "chords": [0, 5, 2, 6],
 "tracks": {"bass": {"on": true, "synth": "Slap bass", "pattern": "Funk"}},
 "drums": {"kit": "Studio", "bars": 1, "hits": {"kick": "x.......x.......", "snare": "....x.......x..."}}}
```

A `synth` can be the name of a ready-made sound, or an object with all its settings, as the page saves it. Errors are things the page would
leave out or change. Warnings, such as a name that is not known, do not stop a project from being used.

### Over HTTP

The same is on the port of the page while the program is running:

```sh
curl http://127.0.0.1:8775/api/schema

curl -H "Content-Type: application/json" --data-binary @song.json http://127.0.0.1:8775/api/validate

# The MP3 itself
curl -H "Content-Type: application/json" --data-binary @song.json -o song.mp3 http://127.0.0.1:8775/api/render

# Both files, also saved as a project that the page can open
curl -H "Content-Type: application/json" --data-binary @song.json "http://127.0.0.1:8775/api/render?format=both&save=true"
```

- `validate` answers `{"ok": true}` or `{"ok": false, "errors": [...]}`, and has `warnings` if there are any.
- `render` takes `format`, which is `mp3`, `midi` or `both`, and `save`. One file that is not saved is the answer itself. Otherwise the
  answer is JSON with a `url` for each file, and with `save=true` also the `id` of the project and the `path` of each file.
- Files that are not saved can be fetched until ten newer ones are made, or the program is stopped.
- A project that cannot be used gives the status 422 with `errors`. The header `Content-Type: application/json` is needed.
- A saved song gets an `id` of its own. Send the `id` of a saved project to **replace** it, and its steps for Undo with it.
  Reload the page to see what was saved.
- One song is made at a time. Most take a few seconds, but a long one with many tracks can take a minute or two.

If you change `melody_creator.html`, run `python3 melody_creator.py schema --update` afterwards. It writes `melody_tables.json`, which is
what `schema` and `validate` go by.
