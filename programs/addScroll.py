"""Add the morphological parsing of one scroll to a new data version.

Usage (from the repo root):

    python programs/addScroll.py 1QSa 2.0.9 2.0.10

This is `add1QpHab.py` with the scroll and the versions as arguments; it was
first used for 1QSa (version 2.0.10). The input is in `import/<scroll>`:

*   `dss_out`: one graphical word per line, with its index, reference,
    consonants and ETCBC morphological encoding; prefixes are separated by `-`
    and each part belongs to one word node;
*   `mapping.txt`: for each line of `dss_out`, the word node (or range of word
    nodes) it belongs to and its consonants;
*   `dss_lex.csv` (optional): lexemes that are not in the BHSA nor in the
    lexicon files of the other scrolls, with their speech part and
    `voc_lex_utf8`;
*   `note_etcbc.tf` (optional): notes made during the parsing, which are added
    to `note_etcbc`; the other notes are kept.

All features of the words of the scroll are derived from the parsing with the
rules of `add1QpHab.py` (BHSA conventions for stems and participles, as since
2.0.4). The gender of a noun whose lexeme is not in the BHSA is taken from the
other parsed scrolls, as its speech part is. The parsing may contain state markers (`:a`, `:c`); an infinitive with
`:a` is an infinitive absolute. The values of these features for the scroll in
the source version are removed first, so words without a parsing get no
values. Nothing outside the scroll changes, except the metadata of
`note_etcbc`, which can be given with `--note-description` and
`--note-source`.
"""

import argparse
import collections
import os
import sys
from shutil import copy

from tf.fabric import Fabric

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import add1QpHab  # noqa: E402
from add1QpHab import (  # noqa: E402
    FEATURES,
    NA_FEATURES,
    NOMINAL,
    NOMINAL_ENDING,
    ADJ_GENDER,
    analyse,
    readLexicon,
    stem,
    tense,
    verbPgn,
)
from morphemes import MORPHEME_FEATURES, agrees, realise, segment  # noqa: E402

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TF_BASE = f"{BASE}/tf"
IMPORT_BASE = f"{BASE}/import"

# scrolls whose speech parts serve as a fallback for lexemes
# that are neither in the BHSA nor in the lexicon files
PARSED_SCROLLS = (
    "11Q19", "1Qisaa", "1Q8", "4Q55", "4Q56", "4Q57", "4Q58", "4Q59", "4Q60",
    "4Q61", "4Q62", "4Q62a", "4Q63", "4Q64", "4Q65", "4Q66", "4Q67", "4Q68",
    "4Q69", "4Q69a", "4Q69b", "5Q3", "Mur3", "1QpHab", "1QS", "1QM", "1QHa",
)


def readParse(scroll):
    """The parse per word node of the scroll."""
    with open(f"{IMPORT_BASE}/{scroll}/dss_out", encoding="utf8") as fh:
        rows = [line.rstrip("\r\n").split("\t") for line in fh]
    with open(f"{IMPORT_BASE}/{scroll}/mapping.txt", encoding="utf8") as fh:
        mapping = [line.rstrip("\r\n").split("\t") for line in fh]

    if len(rows) != len(mapping):
        raise ValueError(f"{len(rows)} parsed words but {len(mapping)} mapped words")

    parse = {}
    for (row, (nodes, text)) in zip(rows, mapping):
        (i, ref, cons, morph) = row[0:4]
        if text.replace("-", "") != cons:
            raise ValueError(f"line {i} {ref}: {cons} does not match mapping {text}")
        bounds = [int(n) for n in nodes.split("-")]
        nodes = range(bounds[0], bounds[-1] + 1)
        parts = morph.split("-")
        if len(parts) != len(nodes):
            raise ValueError(f"line {i} {ref}: {morph} does not fit nodes {nodes}")
        for (n, part) in zip(nodes, parts):
            parse[n] = part
    return parse


def readNotes(scroll):
    """The notes in a TF feature file, with TF's rules for implicit nodes."""
    path = f"{IMPORT_BASE}/{scroll}/note_etcbc.tf"
    notes = {}
    if not os.path.exists(path):
        return notes
    prev = 0
    with open(path, encoding="utf8") as fh:
        for line in fh:
            line = line.rstrip("\r\n")
            if line.startswith("@") or not line:
                continue
            if "\t" in line:
                (n, value) = line.split("\t", 1)
                n = int(n)
            else:
                (n, value) = (prev + 1, line)
            notes[n] = value
            prev = n
    return notes


def produce(scroll, source, dest, noteMeta):
    sourceDir = f"{TF_BASE}/{source}"
    destDir = f"{TF_BASE}/{dest}"

    TF = Fabric(locations=sourceDir, silent="deep")
    api = TF.load(
        f"scroll type glyphe note_etcbc {' '.join(FEATURES)}", silent="deep"
    )
    F, L = api.F, api.L

    data = {f: dict(TF.features[f].data) for f in (*FEATURES, "note_etcbc")}
    meta = {f: dict(TF.features[f].metaData) for f in (*FEATURES, "note_etcbc")}
    meta["note_etcbc"].update(noteMeta)

    # new lexemes of this scroll may be in its own lexicon file
    if os.path.exists(f"{IMPORT_BASE}/{scroll}/dss_lex.csv"):
        add1QpHab.LEX_FILES = (*add1QpHab.LEX_FILES, scroll)
    (lexSp, lexGn, lexPgn, lexUtf8, fileSp) = readLexicon()

    parsedSp = collections.defaultdict(collections.Counter)
    parsedGn = collections.defaultdict(collections.Counter)
    for s in F.otype.s("scroll"):
        if F.scroll.v(s) in PARSED_SCROLLS and F.scroll.v(s) != scroll:
            for w in L.d(s, otype="word"):
                if F.sp_etcbc.v(w):
                    parsedSp[F.lex_etcbc.v(w)][F.sp_etcbc.v(w)] += 1
                if F.gn_etcbc.v(w) in {"m", "f"}:
                    parsedGn[F.lex_etcbc.v(w)][F.gn_etcbc.v(w)] += 1

    def spOf(a):
        lex = a["lex"]
        if lex in lexSp:
            return lexSp[lex]
        if lex in fileSp:
            return fileSp[lex]
        if lex in parsedSp:
            return parsedSp[lex].most_common(1)[0][0]
        if a["verbal"]:
            return "verb"
        if a["nominal"]:
            return "subs"
        return ""

    parse = readParse(scroll)
    scrollNode = [s for s in F.otype.s("scroll") if F.scroll.v(s) == scroll][0]
    words = L.d(scrollNode, otype="word")
    wordSet = set(words)

    outside = sorted(n for n in parse if n not in wordSet)
    if outside:
        raise ValueError(f"{len(outside)} parsed nodes outside {scroll}: {outside[:10]}")
    notes = readNotes(scroll)
    outside = sorted(n for n in notes if n not in wordSet)
    if outside:
        raise ValueError(f"{len(outside)} notes outside {scroll}: {outside[:10]}")

    unknownPgn = []
    noUtf8 = []
    disagreeing = []
    unparsedWithSigns = []
    stats = collections.Counter()

    for w in words:
        for f in FEATURES:
            data[f].pop(w, None)
        for f in NA_FEATURES:
            data[f][w] = "NA"
        data["sp_etcbc"][w] = ""

    for (i, w) in enumerate(words):
        signs = "".join(
            F.glyphe.v(c).upper() for c in L.d(w, otype="sign") if F.type.v(c) == "cons"
        )
        morph = parse.get(w, "")
        if not morph:
            if signs:
                unparsedWithSigns.append((w, signs))
            continue

        stats["parsed"] += 1
        data["morph_etcbc"][w] = morph

        if morph == "=":
            data["lex_etcbc"][w] = "="
            data["g_cons"][w] = signs
            stats["unknown lexeme"] += 1
            continue

        a = analyse(morph)
        lex = a["lex"]
        data["lex_etcbc"][w] = lex
        sp = spOf(a)
        if a["verbal"]:
            sp = "verb"
        data["sp_etcbc"][w] = sp

        if sp == "verb":
            afterWaw = i > 0 and parse.get(words[i - 1], "").endswith(":n")
            vt = tense(a, afterWaw)
            data["vs_etcbc"][w] = stem(a)
            data["vt_etcbc"][w] = vt
            pgn = verbPgn(a, vt)
        elif sp in NOMINAL:
            (nu, gn) = NOMINAL_ENDING.get(a["nme"], ("unknown", None))
            if sp == "adjv":
                gn = ADJ_GENDER.get(a["nme"], gn)
            elif sp == "nmpr" and a["nme"] == "":
                nu = "NA"
            if sp != "adjv":
                if lex in lexGn:
                    gn = lexGn[lex]
                elif lex in parsedGn:
                    gn = parsedGn[lex].most_common(1)[0][0]
            pgn = ("NA", nu, gn or "unknown")
        else:
            pgn = lexPgn.get(lex, ("NA", "NA", "NA"))

        if "unknown" in pgn[0:2]:
            unknownPgn.append((w, morph, sp, pgn))
        (data["ps_etcbc"][w], data["nu_etcbc"][w], data["gn_etcbc"][w]) = pgn

        if lex in lexUtf8:
            data["lex_utf8_etcbc"][w] = lexUtf8[lex]
        else:
            noUtf8.append((w, lex))

        gCons = realise(morph)
        if not agrees(gCons, signs):
            disagreeing.append((w, morph, gCons, signs))
        data["g_cons"][w] = gCons
        for (k, v) in segment(morph).items():
            if v:
                data[MORPHEME_FEATURES[k]][w] = v

    for (n, note) in notes.items():
        data["note_etcbc"][n] = note

    os.makedirs(destDir, exist_ok=True)
    for name in os.listdir(sourceDir):
        if name.endswith(".tf") and os.path.isfile(f"{sourceDir}/{name}"):
            copy(f"{sourceDir}/{name}", f"{destDir}/{name}")

    saved = (*FEATURES, "note_etcbc")
    TF = Fabric(locations=destDir, silent="deep")
    TF.save(
        nodeFeatures={f: data[f] for f in saved},
        metaData={f: meta[f] for f in saved},
        location=destDir,
        silent="deep",
    )

    print(f"Written {len(saved)} features to {destDir}")
    print(f"{len(words)} words in {scroll}, {stats['parsed']} parsed,"
          f" {stats['unknown lexeme']} with unknown lexeme, {len(notes)} notes")
    print(f"{len(unparsedWithSigns)} words with consonants but without parse:")
    for x in unparsedWithSigns:
        print("\t" + "\t".join(str(y) for y in x))
    print(f"{len(noUtf8)} words without lex_utf8_etcbc:")
    for x in noUtf8:
        print("\t" + "\t".join(str(y) for y in x))
    print(f"{len(disagreeing)} words where g_cons does not agree with the scroll:")
    for x in disagreeing:
        print("\t" + "\t".join(str(y) for y in x))
    print(f"{len(unknownPgn)} words with unknown person or number:")
    for x in unknownPgn:
        print("\t" + "\t".join(str(y) for y in x))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("scroll")
    parser.add_argument("source")
    parser.add_argument("dest")
    parser.add_argument("--note-description")
    parser.add_argument("--note-source")
    args = parser.parse_args()
    noteMeta = {}
    if args.note_description:
        noteMeta["description"] = args.note_description
    if args.note_source:
        noteMeta["source"] = args.note_source
    produce(args.scroll, args.source, args.dest, noteMeta)
