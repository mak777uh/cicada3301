"""record lane 963: the twelve-title list on the front matter page, tested against the mnemonic lists."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import map_ledger as L

A = ["analysis/lane_963_word_list.py", "analysis/lane_963_word_list.json"]

L.record_experiment(
    "EXP-887-TITLE-LIST",
    "The front matter page that follows the 'primes are sacred' formula carries thirteen tokens of single words - SHADOWS ATHEREL BUFFERS UOID CARNAL OBSCURA FORM MOBIUS ANALOG UOID MOURNFUL ATHEREL CABAL. Is that a list of chapter titles, or a twelve-word wallet mnemonic?",
    "Read the tokens off the master at their rune offsets under the community's one-letter reading; count every title's occurrences over the whole 15 933-rune master; then test the twelve-word reading against the four public mnemonic lists a wallet could use - BIP-39 (2 048 words), Electrum (2 048), Monero (1 556) and SLIP-39 (1 024) - with BIP-39's 132-bit checksum ready for any list that takes all twelve",
    "The list sits at rune offset 780, immediately after the formula, and reads SHADOWS ATHEREL BUFFERS UOID CARNAL OBSCURA FORM MOBIUS ANALOG UOID MOURNFUL ATHEREL CABAL - thirteen tokens, eleven distinct, with UOID counted twice because the transcription breaks the compound, and ATHEREL twice. Not a mnemonic: under the page's own spellings 0 of 12 tokens appear in BIP-39, Electrum, Monero or SLIP-39, and even granting the normalised spellings AETHERIOL, ANALOGUOID and VOID only VOID matches, 1 of 12, where a mnemonic reading needs 12 of 12 and then has to pass the checksum. Every title also occurs exactly once in the master apart from the repeats on this page, so nothing later in the transcribed book carries them as headings.",
    "negative", A, lane="963")

L.record_claim(
    "K-EXT-65",
    "The thirteen single-word tokens on the front matter page at rune offset 780 (SHADOWS ATHEREL BUFFERS UOID CARNAL OBSCURA FORM MOBIUS ANALOG UOID MOURNFUL ATHEREL CABAL) are not a wallet mnemonic under any public word list - 0 of 12 match BIP-39, Electrum, Monero or SLIP-39 as spelled, and 1 of 12 as normalised, where the construction needs 12 and a checksum - and each also occurs exactly once in the master, so they are titles on a contents page whose sections the transcription does not carry as headings",
    detail="**Why the test and not the opinion.** Twelve single words on a page is the shape of a BIP-39 seed phrase, and that is cheap to falsify because mnemonic lists are finite and public. **The numbers.** With the page's own spellings, BIP-39 and Electrum each match 0 of the twelve tokens, Monero 0 of 12, SLIP-39 0 of 12; under the normalised spellings (AETHERIOL for ATHEREL, ANALOGUOID for ANALOG UOID, VOID for UOID) only VOID matches, so 1 of 12. A BIP-39 phrase needs every word in the list and then a 4-bit checksum in the last word, so a single miss falsifies the reading and eleven misses end it. **Why it reads as titles.** Eleven distinct words, no sentence, no punctuation inside, and the words are coinages - ATHEREL, MOBIUS, OBSCURA, ANALOGUOID, MOURNFUL - of exactly the kind a book's chapter headings use and of exactly the kind a 2 048-word mnemonic list excludes by construction. Each occurs once in the master, so the transcription does not carry the sections they would point to, which is consistent with the front matter being the contents of pages this archive's drop does not include. **What this does not claim.** That the page is readable in its own right: our reading is a one-letter transliteration, the runes ᚹ and ᚢ carry both W/V and U/V, and a cleaner reading of the page image could still change a word. What is excluded is the mnemonic reading *as transcribed*, which is the only reading that could be tested without the glyphs.",
    epistemic="established", evidence=A, experiment="EXP-887-TITLE-LIST",
    section="1. Corpus and provenance", lane="963")
print("recorded 1 experiment and 1 claim")
