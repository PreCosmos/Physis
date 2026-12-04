"""Builds Content/Dialogue/names-gb.txt and names-us.txt: how Kokoro says the game's own words at play time.

Run with the Kokoro venv, after build_people.py:
  Saved/AudioTools/kokoro_venv/bin/python Tools/dialogue/build_lexicon.py

At play time Kokoro runs inside the game without espeak: words are looked up in its two English lexicons
(Content/Dialogue/models/kokoro/lexicon-*.txt) and a word that is not there would be left out. This writes the
missing ones, one "word<TAB>phonemes" per line and per accent, phonemized here by espeak exactly as the authored
voices were (Tools/build_physis_voice.py): every name the author respelt for speech (the *SPOKEN tables there), said
as respelt, and every other word of the people's lines that the lexicons lack.
"""
import ast
import json
import os
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent.parent
DIALOGUE = ROOT / 'Content/Dialogue'
KOKORO = DIALOGUE / 'models/kokoro'

from kokoro_onnx import EspeakConfig  # noqa: E402
from kokoro_onnx.tokenizer import Tokenizer  # noqa: E402


MISAKI = (('aɪ', 'I'), ('eɪ', 'A'), ('ɔɪ', 'Y'), ('aʊ', 'W'), ('əʊ', 'Q'), ('oʊ', 'O'), ('dʒ', 'ʤ'), ('tʃ', 'ʧ'))


def lexicon(name):
    return {line.split(' ', 1)[0] for line in (KOKORO / name).read_text(encoding='utf-8').split('\n') if line}


def main():
    allowed = {line.rsplit(' ', 1)[0] for line in (KOKORO / 'tokens.txt').read_text(encoding='utf-8').split('\n') if line.strip()}
    allowed.add(' ')
    speech = EspeakConfig(lib_path=os.environ.get('ESPEAK_LIB', '/usr/lib64/libespeak-ng.so.1'),
                          data_path=os.environ.get('ESPEAK_DATA'))
    if not pathlib.Path(speech.lib_path).exists():
        speech = None
    tokenizer = Tokenizer(speech)
    # The author's respellings: one word said as another spelling. Later tables repeat earlier ones; all agree.
    respelt = {}
    # Read from the source: that script runs on import.
    for node in ast.walk(ast.parse((ROOT / 'Tools/build_physis_voice.py').read_text(encoding='utf-8'))):
        if isinstance(node, ast.Assign) and any(isinstance(t, ast.Name) and t.id.endswith('SPOKEN') for t in node.targets):
            for pair in ast.walk(node.value):
                if (isinstance(pair, ast.Tuple) and len(pair.elts) == 2
                        and all(isinstance(e, ast.Constant) and isinstance(e.value, str) for e in pair.elts)):
                    old, new = pair.elts[0].value.strip(), pair.elts[1].value.strip()
                    if re.fullmatch(r"[A-Za-z']+", old) and old != new:
                        respelt[old.lower()] = new
    data = json.loads((DIALOGUE / 'people.json').read_text(encoding='utf-8'))
    text = ' '.join([data['world'], data['physis']] + list(data['places'].values()) + [p['prompt'] for p in data['people'].values()])
    words = {w.lower().strip("'") for w in re.findall(r"[A-Za-z][A-Za-z']*", text)}
    words |= {p['speaker'].split()[0].lower() for p in data['people'].values()}
    for accent, lang, base in (('gb', 'en-gb', 'lexicon-gb-en.txt'), ('us', 'en-us', 'lexicon-us-en.txt')):
        known = lexicon(base)
        rows = []
        for word in sorted(words | set(respelt)):
            if not word or (word in known and word not in respelt):
                continue
            said = respelt.get(word, word)
            phonemes = tokenizer.phonemize(said, lang)
            # espeak's diphthongs and affricates as the single letters Kokoro was trained on (as in its lexicons).
            for ipa, letter in MISAKI:
                phonemes = phonemes.replace(ipa, letter)
            phonemes = ''.join(c for c in phonemes if c in allowed and c not in '.,;:!?').strip()
            if phonemes:
                rows.append('%s\t%s' % (word, phonemes))
        (DIALOGUE / ('names-%s.txt' % accent)).write_text('\n'.join(rows) + '\n', encoding='utf-8')
        print('%s: %d words (%d respelt)' % (accent, len(rows), len(respelt)))


if __name__ == '__main__':
    main()
