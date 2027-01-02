#!/usr/bin/env python3
"""What a project of the melody creator may look like, for programs and AI agents that write them.

Describes the format of project.json as a JSON Schema and checks projects against it. What there is to
choose from, such as the sounds, is read from melody_tables.json, which the page itself makes.
Needs nothing but Python's standard library.
"""

import difflib
import json
import math
import re

# What the page keeps: the times of notes are below this, in sixteenths, and so are their lengths
MOST_TICKS = 256

# How many bars of chords a section has room for
MOST_BARS = 16

# The most errors that are told at once
MOST_ERRORS = 50

# The settings that a project must have. The page would fill them in with its own
REQUIRED = ["title", "root", "scale", "tempo", "meter", "bars"]

EXAMPLE = {
    "title": "Example",
    "root": 9,
    "scale": "minor",
    "tempo": 100,
    "meter": "4/4",
    "bars": 4,
    "notes": [
        {"d": 7, "s": 0, "l": 4}, {"d": 9, "s": 4, "l": 4}, {"d": 11, "s": 8, "l": 6}, {"d": 10, "s": 14, "l": 2},
        {"d": 9, "s": 16, "l": 8}, {"d": 7, "s": 24, "l": 8},
        {"d": 9, "s": 32, "l": 4}, {"d": 8, "s": 36, "l": 4}, {"d": 6, "s": 40, "l": 8},
        {"d": 8, "s": 48, "l": 4}, {"d": 6, "s": 52, "l": 4}, {"d": 7, "s": 56, "l": 8},
    ],
    "chords": [0, 5, 2, 6],
    "tracks": {
        "melody": {"on": True, "volume": 70, "synth": "Soft lead"},
        "chords": {"on": True, "volume": 60, "synth": "Warm pad"},
        "arp": {"on": False},
        "bass": {"on": True, "volume": 80, "synth": "Finger bass", "pattern": "Pop"},
    },
    "drums": {"on": True, "volume": 75, "kit": "Studio", "bars": 1, "hits": {
        "hat": "x.o.x.o.x.o.x.o.",
        "snare": "....x.......x...",
        "kick": "x......xx.......",
    }},
}

EXAMPLE_SONG = {
    **EXAMPLE,
    "title": "Example song",
    "section": "1",
    "sections": [
        {"id": "1", "name": "Verse", "content": None},
        {"id": "2", "name": "Chorus", "content": {
            "bars": 4,
            "notes": [
                {"d": 11, "s": 0, "l": 8}, {"d": 12, "s": 8, "l": 8}, {"d": 13, "s": 16, "l": 8}, {"d": 11, "s": 24, "l": 8},
                {"d": 9, "s": 32, "l": 8}, {"d": 10, "s": 40, "l": 8}, {"d": 9, "s": 48, "l": 16},
            ],
            "chords": [5, 6, 0, 0],
            "drums": {"on": True, "bars": 1, "hits": {
                "openhat": "..x...x...x...x.",
                "clap": "....x.......x...",
                "kick": "x...x...x...x...",
            }},
            "tracks": {
                "melody": {"on": True},
                "chords": {"on": True},
                "arp": {"on": True, "pattern": "up", "rate": 2},
                "bass": {"on": True, "pattern": "Eighths"},
            },
        }},
    ],
    "song": ["1", "2", "1", "2"],
}


def described(text, **schema):
    """A schema with a description."""

    return {"description": text, **schema}


def choice(values, text=None):
    """A schema for one of some values."""

    return {**({"description": text} if text else {}), "enum": list(values)}


def between(low, high, text=None, kind="number"):
    """A schema for a number from the lowest to the highest."""

    return {**({"description": text} if text else {}), "type": kind, "minimum": low, "maximum": high}


def or_null(schema, text=None):
    """A schema for something that may also be null."""

    return {**({"description": text} if text else {}), "anyOf": [{"type": "null"}, schema]}


def controls(table):
    """The schemas of the controls of a synthesizer or a modulator."""

    made = {}

    for name, about in table.items():

        if "choices" in about:
            values = list(about["choices"])

            # The page takes numbers for those that are numbers in a text
            made[name] = choice(values + [int(v) for v in values if re.fullmatch(r"-?\d+", v)])
        else:
            made[name] = between(about["low"], about["high"], about["unit"])

    return made


def notes_schema(rows, text):
    """The schema of a list of notes on some rows."""

    return described(text, type="array", items={"type": "object", "required": ["d", "s", "l"], "properties": {
        "d": between(*rows, "row: steps of the scale above the lowest note, 7 to an octave", "integer"),
        "s": described("start in ticks (sixteenth notes) from the beginning of the section. Parts of a tick are allowed",
                       type="number", minimum=0, exclusiveMaximum=MOST_TICKS),
        "l": described("length in ticks", type="number", exclusiveMinimum=0, maximum=MOST_TICKS),
    }})


def track_schemas(t):
    """The schema of a track of each kind."""

    loop = choice(t["loops"], "how many bars the track has before they are repeated, 0 for all of them")
    drawn = or_null({"$ref": "#/$defs/drawnNotes"}, "notes of the track's own, in place of those made from the chords. null follows the chords")
    follows = described("the chord track it plays the chords of", type="string", pattern="^chords[2-%d]?$" % t["mostOfKind"])
    own = {
        "melody": {
            "notes": {"$ref": "#/$defs/notes"},
        },
        "chords": {
            "chords": or_null({"$ref": "#/$defs/chords"}, "chords of an added track's own (chords2 and on). null plays those of the project"),
            "rhythm": choice(t["stabRhythms"], "how the chords are struck: \"\" holds them, \"mine\" uses stabs"),
            "stabs": or_null({"type": "array", "items": {"type": "string", "pattern": "^[x.-]{1,16}$"}},
                             "the rhythm for \"mine\": 1, 2, 4, 8 or 16 texts, one for each bar, of 16 letters. "
                             "x begins a stab, - holds it, . is silence"),
            "stabChords": described("other chords for single stabs. The key is the bar times 16 plus the letter of the stab",
                                    type="object", patternProperties={r"^\d+$": {"anyOf": [
                                        {"$ref": "#/$defs/chord"},
                                        {"type": "object", "required": ["chord", "top"], "properties": {
                                            "chord": {"$ref": "#/$defs/chord"},
                                            "top": between(*t["stabTops"], "MIDI pitch of the highest note", "integer")}},
                                    ]}}),
            "moves": choice(t["moves"], "where the pitch goes from chord to chord"),
            "drawn": drawn,
        },
        "arp": {
            "pattern": choice(t["arpPatterns"]),
            "rate": choice([1, 2, 4], "ticks between the notes"),
            "length": choice(t["arpLengths"], "notes before the pattern repeats, 0 for the usual"),
            "follows": follows,
            "drawn": drawn,
        },
        "bass": {
            "pattern": choice(t["bassPatterns"], "the line it plays from the chords"),
            "follows": follows,
            "drawn": drawn,
        },
    }

    return {kind + "Track": {"type": "object", "properties": {
        "on": described("whether it plays in this section", type="boolean"),
        "volume": between(5, 100),
        "synth": {"$ref": "#/$defs/synth"},
        "name": described("a name to show in place of the usual", type="string", maxLength=30),
        "octave": between(*t["octaves"][kind], "octaves up or down. That of the track \"melody\" is \"octave\" of the project", "integer"),
        "loop": loop,
        **own[kind],
    }} for kind in t["trackKinds"]}


def project_schema(t):
    """The JSON Schema of project.json."""

    many = t["mostOfKind"]
    tracks = {}

    for kind in t["trackKinds"]:
        tracks["^%s[2-%d]?$" % (kind, many)] = {"$ref": "#/$defs/%sTrack" % kind}

    # What each section has of its own
    content = {
        "bars": choice([4, 8, 16], "length of the section"),
        "step": choice([0.25, 0.5, 1, 2], "the squares of the grid in the page, in ticks. Not heard"),
        "octave": between(*t["octaves"]["melody"], "octaves up or down for the track \"melody\"", "integer"),
        "notes": described("the notes of the track \"melody\"", **{"$ref": "#/$defs/notes"}),
        "chords": described("the chords of the track \"chords\"", **{"$ref": "#/$defs/chords"}),
        "rise": described("a noise that rises through the section. In the MP3 only", type="boolean"),
        "drums": {"$ref": "#/$defs/drums"},
        "tracks": described("by name: %s, and a number from 2 to %d after it for more of a kind, such as melody2. "
                            "In \"content\" of a section only what differs between sections is used: on, notes, octave of a "
                            "melody, chords, rhythm, stabs, stabChords, moves, pattern, rate, length, drawn and loop"
                            % (", ".join(t["trackKinds"]), many), type="object", patternProperties=tracks),
    }
    names = described("names of tracks, and \"drums\"", type="array", items={"type": "string"})

    return {
        "$schema": "https://json-schema.org/draft/2020-12/schema",
        "title": "Melody creator project (project.json)",
        "type": "object",
        "required": REQUIRED,
        "properties": {
            "id": described("12 hexadecimal digits, set by the program. Leave it out for a new project", type="string"),
            "title": described("name of the song", type="string"),
            "root": between(0, 11, "root note as semitones above C, 0 is C and 9 is A", "integer"),
            "scale": choice(t["scales"]),
            "tempo": between(40, 220, "beats a minute, whole numbers. In 6/8 a beat is three eighths"),
            "feel": choice(t["feels"], "human feel: the most milliseconds that a note may be late, by chance. 0 is exactly on the beat, "
                                       "20 is natural. The drums stay on the beat"),
            "meter": choice(t["meters"]),
            **content,
            "sections": described("the parts of a song. Leave it out for one section", type="array", maxItems=t["mostSections"], items={
                "type": "object", "required": ["id"], "properties": {
                    "id": described("up to 12 letters, digits or _", type="string", pattern=r"^[A-Za-z0-9_]{1,12}$"),
                    "name": described("such as " + ", ".join(t["sectionNames"]), type="string"),
                    "auto": described("made by Auto arrange, which may then make it anew", type="boolean"),
                    "content": or_null({"type": "object", "properties": content},
                                       "the music of the section, or null for the one named by \"section\""),
                }}),
            "section": described("id of the section whose music is at the top of the project", type="string"),
            "song": described("ids of sections in the order they are played", type="array", items={"type": "string"},
                              maxItems=t["mostPlaces"]),
            "settings": described("how the page is set. All can be left out", type="object", properties={
                "exportWhat": choice(["heard", "melody"], "export all tracks that are heard, or the melody alone"),
                "exportTimes": choice([1, 2, 4], "how many times the music is repeated in the export"),
                "exportPart": choice(["song", "section"], "export the whole song or only the open section"),
                "mute": names,
                "solo": names,
                "shown": names,
                "grid": {"type": "string"},
                "loop": {"type": "boolean"},
                "click": {"type": "boolean"},
                "clickVolume": between(0, 100),
                "quantize": choice([0, 0.25, 0.5, 1, 2, 4]),
                "style": choice(["", *t["melodyStyles"]]),
                "refineStyle": choice(["", *t["melodyStyles"]]),
                "harmony": choice(["light", "some", "full"], "how much harmony the button Add harmony gives a melody"),
                "chordStyle": choice(["", *t["chordStyles"]]),
                "form": choice(["", *t["forms"]]),
                "padKind": between(0, len(t["chordKinds"]) - 1, kind="integer"),
                "padHold": {"type": "boolean"},
                "padTrack": {"type": "string"},
                "humMusic": {"type": "boolean"},
            }),
            "updated": described("when it was changed, in milliseconds since 1970. Set by the program", type="number", minimum=0),
        },
        "$defs": {
            "notes": notes_schema(t["rows"]["melody"], "notes of a melody"),
            "drawnNotes": notes_schema(t["rows"]["drawn"], "notes of chords, an arpeggio or a bass"),
            "chord": described("a chord as a number, see guide.chords. null is silence", anyOf=[{"type": "null"}] + [
                between(t["chordMoved"] * i, t["chordMoved"] * i + 7 * len(t["chordKinds"]) - 1, kind="integer")
                for i in range(len(t["chordOctaves"]))]),
            "chords": described("one entry for each bar, a chord or a list when it changes within the bar", type="array",
                                maxItems=MOST_BARS, items={"anyOf": [
                                    {"$ref": "#/$defs/chord"},
                                    {"type": "array", "items": {"type": "object", "required": ["at", "chord"], "properties": {
                                        "at": between(0, 15, "tick of the bar where it begins, on a beat", "integer"),
                                        "chord": {"$ref": "#/$defs/chord"},
                                        "tied": described("at 0: the chord of the bar before is held", type="boolean")}}},
                                ]}),
            "synth": {"anyOf": [
                choice(t["presets"], "the name of a ready-made sound"),
                {"type": "object", "properties": {
                    **controls(t["synth"]),
                    "mods": {"type": "array", "maxItems": t["modulators"],
                             "items": {"type": "object", "properties": controls(t["modulator"])}},
                }},
            ]},
            "drums": {"type": "object", "properties": {
                "on": {"type": "boolean"},
                "volume": between(5, 100),
                "kit": choice(t["drumKits"], "the same in all sections"),
                "bars": choice(t["drumLengths"], "length of the pattern, which is repeated through the section"),
                "hits": described("a text for each drum with %d letters for each bar of the pattern, in every meter" % t["drumBar"],
                                  type="object", properties={name: described(about["label"], type="string")
                                                             for name, about in t["drums"].items()}),
            }},
            **track_schemas(t),
        },
    }


def description(t, version):
    """Everything somebody needs to write a project, with a small one that works."""

    return {
        "version": version,
        "schema": project_schema(t),
        "guide": {
            "time": "Times are counted in ticks from the beginning of the section. A tick is a sixteenth note. A bar has "
                    + ", ".join("%d in %s" % (about["bar"], name) for name, about in t["meters"].items()) + ".",
            "pitch": "Notes are rows (d) of the scale, so they are never outside the key. MIDI pitch = 48 + root + 12 * octave + "
                     "scales[scale][d mod 7] + 12 * floor(d / 7). For chords, arp and bass it is 12 lower when root is above 6. "
                     "A melody has the rows %d to %d, and \"drawn\" notes %d to %d." % (*t["rows"]["melody"], *t["rows"]["drawn"]),
            "chords": "A chord is a number: step + 7 * kind + %d * octave. step is the note of the scale it is built on, from 0. "
                      "kind is its place in chord_kinds. octave is 0 for normal, 1 for an octave up and 2 for an octave down. So 0 "
                      "is the plain chord on the root, 4 the one on the fifth, and 11 that one with a seventh. A kind the "
                      "scale does not have on that step is played as a plain chord." % t["chordMoved"],
            "sections": "The section named by \"section\" has its music at the top of the project and content null. The others "
                        "have theirs in content. Name every track in content.tracks with \"on\", as one left out is on. root, "
                        "scale, tempo, feel, meter, sounds, volumes and the drum kit are shared. \"song\" is the order they are played in.",
            "tracks": "chords, arp and bass make their notes from \"chords\" unless they have \"drawn\" notes. Left out, melody and "
                      "chords are on, and arp and bass are off.",
            "drums": "Letters: " + ", ".join("%s is %s" % (letter, parts) for letter, parts in t["drumLetters"].items() if letter < "\x7f")
                     + ". The four signs are the quarters of the sixteenth: x a hit, o a soft one, . none.",
            "sounds": "\"synth\" takes a name from instruments.sounds, or an object with every control. The page writes it as an "
                      "object when it saves, so a project that was saved is where to see how a sound is made.",
        },
        "track_types": t["trackKinds"] + ["drums"],
        "instruments": {
            "sounds": t["presetGroups"],
            "drum_kits": t["drumKits"],
            "drums": {name: about["label"] for name, about in t["drums"].items()},
            "drum_templates": t["drumTemplates"],
            "arp_patterns": t["arpPatterns"],
            "bass_patterns": t["bassPatterns"],
            "chord_rhythms": t["stabRhythms"],
        },
        "scales": t["scales"],
        "root_notes": {scale: {str(i): name for i, name in enumerate(names)} for scale, names in t["roots"].items()},
        "chord_kinds": [kind["label"] for kind in t["chordKinds"]],
        "example": EXAMPLE,
        "example_song": EXAMPLE_SONG,
    }


def is_number(value):
    """Whether a value is a number that the page can use. True and false are numbers to Python only."""

    return isinstance(value, (int, float)) and not isinstance(value, bool) and math.isfinite(value)


KINDS = {
    "object": ("an object", lambda v: isinstance(v, dict)),
    "array": ("a list", lambda v: isinstance(v, list)),
    "string": ("a text", lambda v: isinstance(v, str)),
    "boolean": ("true or false", lambda v: isinstance(v, bool)),
    "null": ("null", lambda v: v is None),
    "number": ("a number", is_number),
    "integer": ("a whole number", lambda v: is_number(v) and v == int(v)),
}


def shown(value):
    """A value as it is written in a message."""

    text = json.dumps(value, ensure_ascii=False)

    return text if len(text) <= 60 else text[:57] + "..."


def closest(value, among):
    """A hint about what was meant, or nothing."""

    near = difflib.get_close_matches(str(value).lower(), [str(a).lower() for a in among], 1)

    return next((". Did you mean %s?" % shown(a) for a in among if near and str(a).lower() == near[0]), "")


class Checker:
    """Checks a project and collects what is wrong with it."""

    def __init__(self, tables):
        self.tables = tables
        self.schema = project_schema(tables)
        self.errors = []
        self.warnings = []

    def error(self, path, text):
        """Something that has to be put right."""

        self.errors.append("%s: %s" % (path or "project", text))

    def warn(self, path, text):
        """Something that works, but perhaps not as it was meant."""

        self.warnings.append("%s: %s" % (path or "project", text))

    def resolved(self, schema):
        """A schema with what it refers to."""

        while "$ref" in schema:
            schema = self.schema["$defs"][schema["$ref"].split("/")[-1]]

        return schema

    def fits(self, value, schema):
        """Whether a value is of the kind that a schema is for."""

        schema = self.resolved(schema)

        if "anyOf" in schema:
            return any(self.fits(value, s) for s in schema["anyOf"])

        if "enum" in schema:
            return isinstance(value, type(schema["enum"][0]))

        if not KINDS[schema["type"]][1](value):
            return False

        # Where a number may be in several ranges, only the right one is for it
        return "maximum" not in schema or schema["minimum"] <= value <= schema["maximum"]

    def kinds(self, schema):
        """The kinds of values a schema is for, in words."""

        schema = self.resolved(schema)

        if "anyOf" in schema:
            return [kind for s in schema["anyOf"] for kind in self.kinds(s)]

        if "enum" in schema:
            return ["one of the names"]

        limits = " from %d to %d" % (schema["minimum"], schema["maximum"]) if "maximum" in schema else ""

        return [KINDS[schema["type"]][0] + limits]

    def check(self, value, schema, path=""):
        """Check a value and all that is in it against a schema."""

        schema = self.resolved(schema)

        if "anyOf" in schema:

            for s in schema["anyOf"]:

                if self.fits(value, s):
                    return self.check(value, s, path)

            return self.error(path, "must be %s, not %s" % (" or ".join(dict.fromkeys(self.kinds(schema))), shown(value)))

        if "enum" in schema:

            # True is 1 to Python, but not to the page
            if not any(value == v and isinstance(value, bool) == isinstance(v, bool) for v in schema["enum"]):
                self.error(path, "%s is not one of %s%s" % (
                    shown(value), ", ".join(shown(v) for v in schema["enum"]), closest(value, schema["enum"])))

            return None

        if "type" in schema and not KINDS[schema["type"]][1](value):
            return self.error(path, "must be %s, not %s" % (KINDS[schema["type"]][0], shown(value)))

        if isinstance(value, dict):
            self.check_object(value, schema, path)
        elif isinstance(value, list):

            if len(value) > schema.get("maxItems", len(value)):
                self.error(path, "has %d entries, and %d is the most" % (len(value), schema["maxItems"]))

            for i, item in enumerate(value):
                self.check(item, schema.get("items", {}), "%s[%d]" % (path, i))

        elif isinstance(value, str):

            if not re.search(schema.get("pattern", ""), value):
                self.error(path, "%s does not match %s" % (shown(value), schema["pattern"]))

            if len(value) > schema.get("maxLength", len(value)):
                self.error(path, "is longer than %d letters" % schema["maxLength"])

        elif isinstance(value, (int, float)):
            self.check_number(value, schema, path)

        return None

    def check_number(self, value, schema, path):
        """Check that a number is within its limits."""

        low, high = schema.get("minimum"), schema.get("maximum")
        above, below = schema.get("exclusiveMinimum"), schema.get("exclusiveMaximum")

        if low is not None and value < low or high is not None and value > high \
                or above is not None and value <= above or below is not None and value >= below:
            limits = [("from %s" % low if low is not None else "above %s" % above if above is not None else ""),
                      ("to %s" % high if high is not None else "below %s" % below if below is not None else "")]
            self.error(path, "%s is outside what is allowed, %s" % (shown(value), " ".join(part for part in limits if part)))

    def check_object(self, value, schema, path):
        """Check what is in an object."""

        known = schema.get("properties", {})
        patterns = schema.get("patternProperties", {})
        inside = path + "." if path else ""

        for name in schema.get("required", []):

            if name not in value:
                about = known[name].get("description", "")
                self.error(inside + name, "is missing" + (" (%s)" % about if about else ""))

        for name, item in value.items():
            found = known.get(name) or next((s for p, s in patterns.items() if re.search(p, name)), None)

            if found:
                self.check(item, found, inside + name)
            elif known or patterns:
                names = known or ["melody", "chords", "arp", "bass"]
                self.warn(inside + name, "is not known and is left out" + closest(name, names))

    def check_meaning(self, project):
        """Check what a schema can't tell. The project must fit the schema."""

        self.check_music(project, project, "")
        sections = project.get("sections") or []
        ids = [s["id"] for s in sections]
        at_top = project.get("section", "1")

        for i, section in enumerate(sections):
            path = "sections[%d]" % i
            content = section.get("content")

            if section["id"] in ids[:i]:
                self.error(path + ".id", "%s is used by another section too" % shown(section["id"]))
            elif section["id"] == at_top:

                if content:
                    self.error(path + ".content", "must be null, as this is the section named by \"section\". Its music is at the "
                                                  "top of the project")

            elif content is None:
                self.warn(path + ".content", "is missing, so the section is silent")
            else:
                self.check_music(content, project, path + ".content.")

                for name in ("arp", "bass"):

                    if name not in content.get("tracks", {}):
                        self.warn("%s.content.tracks.%s" % (path, name),
                                  "is missing, and is then on in this section. Add {\"on\": false} to have it off")

        if sections and at_top not in ids:
            self.error("section", "%s is not the id of a section. It names the one whose music is at the top of the project, with "
                                  "content null: %s" % (shown(at_top), ", ".join(ids)))

        for i, one in enumerate(project.get("song", [])):

            if one not in ids and one != at_top:
                self.error("song[%d]" % i, "%s is not the id of a section%s" % (shown(one), closest(one, ids)))

        if len(sections) > 1 and not project.get("song"):
            self.warn("song", "is missing, so only the section %s is in the song" % shown(at_top))

        names = [*self.tables["trackKinds"], *project.get("tracks", {}), "drums"]

        for which in ("mute", "solo"):

            for name in project.get("settings", {}).get(which, []):

                if name not in names:
                    self.error("settings." + which, "there is no track %s%s" % (shown(name), closest(name, names)))

    def check_music(self, music, project, path):
        """Check the music of a section, at the top of the project or in its content."""

        bars = music.get("bars", 8)
        ticks = bars * self.tables["meters"][project["meter"]]["bar"]
        tracks = music.get("tracks", {})
        notes = [("notes", music.get("notes"), tracks.get("melody", {}))]

        for name, track in tracks.items():
            own = "%stracks.%s" % (path, name)
            notes += [("tracks.%s.%s" % (name, key), track.get(key), track) for key in ("notes", "drawn")]

            if name == "melody" and "notes" in track:
                self.error(own + ".notes", "the notes of the first melody belong in \"%snotes\"" % path)

            if name == "melody" and "octave" in track:
                self.error(own + ".octave", "the octave of the first melody belongs in \"%soctave\"" % path)

            if name == "chords" and track.get("chords") is not None:
                self.error(own + ".chords", "the chords of the first chord track belong in \"%schords\"" % path)

            if track.get("rhythm") == "mine" and not track.get("stabs"):
                self.error(own + ".stabs", "is needed when rhythm is \"mine\"")

            if track.get("stabs") is not None and len(track["stabs"]) not in self.tables["stabBars"]:
                self.error(own + ".stabs", "has %d bars, but must have one of %s" % (
                    len(track["stabs"]), ", ".join(str(n) for n in self.tables["stabBars"])))

            if track.get("follows", "chords") not in {"chords", *project.get("tracks", {})}:
                self.warn(own + ".follows", "there is no track %s, so it follows the first chords" % shown(track["follows"]))

        for name, some, track in notes:
            some = some or []
            late = [i for i, note in enumerate(some) if note["s"] >= ticks]
            loop = track.get("loop", 0)

            if late:
                self.warn("%s%s[%d]" % (path, name, late[0]), "begins after the end of the section at tick %d and is silent%s" % (
                    ticks, ", and so are %d more" % (len(late) - 1) if len(late) > 1 else ""))

            if some and 0 < loop < bars and not self.is_repeated(some, ticks * loop // bars, ticks):
                self.warn(path + name, "the bars after the first %d are not the same as those, so \"loop\" is left out. Write "
                                       "the notes of every repeat" % loop)

        self.check_drums(music.get("drums", {}), path + "drums")
        self.check_changes(music.get("chords"), project, path + "chords")

        for name, track in tracks.items():
            self.check_changes(track.get("chords"), project, "%stracks.%s.chords" % (path, name))

    def check_changes(self, chords, project, path):
        """Check that chords change on the beats."""

        meter = self.tables["meters"][project["meter"]]

        for i, entry in enumerate(chords or []):

            for part in entry if isinstance(entry, list) else []:

                if part["at"] >= meter["bar"]:
                    self.warn("%s[%d]" % (path, i), "the chord at %d is after the end of the bar and is left out" % part["at"])
                elif part["at"] % meter["beat"]:
                    self.warn("%s[%d]" % (path, i), "the chord at %d is moved to the nearest beat. A beat is %d ticks" % (
                        part["at"], meter["beat"]))

    @staticmethod
    def is_repeated(notes, long, end):
        """Whether all notes are those of the first ticks again and again."""

        plain = sorted((n["s"], n["d"], min(n["l"], end - n["s"])) for n in notes if n["s"] < end)
        first = [(s, d, min(l, long - s)) for s, d, l in plain if s < long]

        return plain == sorted((s + at, d, min(l, end - s - at)) for at in range(0, end, long) for s, d, l in first if s + at < end)

    def check_drums(self, drums, path):
        """Check the texts of a drum pattern."""

        bars = drums.get("bars", 1)
        long = bars * self.tables["drumBar"]

        for name, row in drums.get("hits", {}).items():

            if name not in self.tables["drums"]:
                continue

            wrong = next((letter for letter in row if letter not in self.tables["drumLetters"]), None)

            if wrong:
                self.error("%s.hits.%s" % (path, name), "%s is not a letter for drums. Use x for a hit, o for a soft one and . for "
                                                        "silence" % shown(wrong))

            if row and len(row) != long:
                self.error("%s.hits.%s" % (path, name), "has %d letters, but must have %d: %d for each of the %d bars in \"bars\"" % (
                    len(row), long, self.tables["drumBar"], bars))


def check_project(project, tables):
    """What is wrong with a project, and what may not be as it was meant."""

    checker = Checker(tables)
    checker.check(project, checker.schema)

    if not checker.errors:
        checker.check_meaning(project)

    more = len(checker.errors) - MOST_ERRORS

    return checker.errors[:MOST_ERRORS] + (["and %d more errors" % more] if more > 0 else []), checker.warnings[:MOST_ERRORS]


def parse_project(text):
    """The value in a text or bytes with JSON. ValueError tells what is wrong with it."""

    def refuse(name):
        raise ValueError("%s is not allowed in JSON" % name)

    try:
        return json.loads(text, parse_constant=refuse)
    except json.JSONDecodeError as e:
        raise ValueError("not JSON: %s at line %d, column %d" % (e.msg, e.lineno, e.colno)) from None
    except UnicodeDecodeError:
        raise ValueError("not JSON: not UTF-8") from None
    except RecursionError:
        raise ValueError("not a project: too many lists within lists") from None
