# Reproduce: every experiment, its artifacts and their hashes

Generated from `analysis/map-ledger.jsonl` by `analysis/build_reproduce.py`. Do not edit by hand.

Each entry lists the artifacts the registry pins (with sha256, so `sha256sum -c` checks them in place), the lane script the row names when it names one, and the claims that rest on it. A row marked **no script named** is not missing its artifact - the file is there and hashable - it simply does not tell the reader what produced it; those are listed in `docs/VERIFICATION-DEBT.md`.
---

461 experiments: 165 name an existing script (36 %), 52 more pin one as an artifact (47 % together), 244 carry neither.

## EXP-205-SEGMENTATION

- verdict: **pass**  ·  lane lane_205
- run: `python3 analysis/lane_205_corpus_segmentation.py` (pinned as an artifact, not named in the text)
- artifacts:
    - `analysis/lane_205_corpus_segmentation.py` — sha256 `5be842caa53e8cb0edab3ebc8a2d22a99f2a7e3698f40a76329e298b1aa3ec24`
    - `analysis/LANE-205-SEGMENTATION.md` — sha256 `1d14bb0501ef2cbdf8c5ca34e7e3075c7c6f8293b5a43c2ed394a10d6d779a5c`

## EXP-206-FLAG-DECODE

- verdict: **negative**  ·  lane lane_206
- run: `python3 analysis/lane_206_flag_decode.py` (pinned as an artifact, not named in the text)
- artifacts:
    - `analysis/lane_206_flag_decode.py` — sha256 `1d2e3c6c88fce7baa4427c76627f0375bf4efd2d348d6b2871d7c870da720b71`
    - `analysis/lane_206_flag_decode.json` — sha256 `f7451ffa96e1dbd09a7d4f2b6db491fe46d0ce0fd8247e307b330bdab6216640`

## EXP-208-ALPHABET

- verdict: **pass**  ·  lane lane_208
- run: `python3 analysis/lane_205_corpus_segmentation.py` (pinned as an artifact, not named in the text)
- artifacts:
    - `analysis/lane_205_corpus_segmentation.py` — sha256 `5be842caa53e8cb0edab3ebc8a2d22a99f2a7e3698f40a76329e298b1aa3ec24`
    - `analysis/lane_208_consensus_tokenisation.py` — sha256 `776099976c28389792d70e57fed60d782724db99ab736a948260c829fbbbb684`

## EXP-209-WORD-STATS

- verdict: **negative**  ·  lane lane_207
- run: `python3 analysis/lane_207_word_stats.py` (pinned as an artifact, not named in the text)
- artifacts:
    - `analysis/lane_207_word_stats.py` — sha256 `95ac9810b593a0e28a6234613050fe53e1d000e598756d63ac904c450a85303c`
    - `analysis/lane_207_word_stats.json` — sha256 `cb4bdba9251f12f27d7e62004e03ab54304fd1af8260e6488470fd381ac0beb1`

## EXP-211-PHP-SWEEP

- verdict: **negative**  ·  lane php_php
- run: **no script in this row or among its artifacts**
- artifacts:
    - `analysis/lane_driver_php_php.log` — sha256 `4e74731c46b538a4…`
    - `analysis/lane_specs_php_php.json` — sha256 `5aa59e38faacea4fb1951923b7ec21230b937c9eb9dca52f79a8b19d4f35c2f9`

## EXP-212-MONOGRAM-BOUND

- verdict: **pass**  ·  lane lane_211
- run: `python3 analysis/lane_211_monogram_bound.py` (pinned as an artifact, not named in the text)
- artifacts:
    - `analysis/lane_211_monogram_bound.py` — sha256 `4cbba41542cf08eca8792836889e1398f8e32beb0b154ae86d9958d5d32d9db7`
    - `analysis/lane_211_monogram_bound.json` — sha256 `c450913c03e31c74f6141123a3dc836bca5d8da1895e4c08fbaf33ae5bca9052`

## EXP-213-PAGE-UNIFORMITY

- verdict: **negative**  ·  lane lane_212
- run: `python3 analysis/lane_212_page_uniformity.py` (pinned as an artifact, not named in the text)
- artifacts:
    - `analysis/lane_212_page_uniformity.py` — sha256 `2129be413c0d2972ab0d7ac0d9ef0a5e592838777bee388c441d9cd5da942b8d`
    - `analysis/lane_212_page_uniformity.json` — sha256 `031445ef2f263e19246316ac3967e5d566ae5f575578f3d5fa2a12d2c1083a30`

## EXP-213-REPEATS

- verdict: **negative**  ·  lane lane_213
- run: `python3 analysis/lane_213_repeats.py` (pinned as an artifact, not named in the text)
- artifacts:
    - `analysis/lane_213_repeats.py` — sha256 `af3c63616f477e5adb6689336e3da2c55856a16186119b582ec5f8f916b19f59`
    - `analysis/lane_213_repeats.json` — sha256 `6cf4946d23d8d209f9f57391df6d2e45524146cd0e85e32a51fe5330d1268780`

## EXP-214-T7-VERDICT

- verdict: **negative**  ·  lane lane_195
- run: `python3 analysis/lane_195_t7_ordering.py` (pinned as an artifact, not named in the text)
- artifacts:
    - `analysis/lane_195_t7_ordering.py` — sha256 `bc9c0fe52351d91b0676b65c58872c3fe93e87942f51298da05e2e85eddf5e17`
    - `analysis/lane_195_t7_ordering.json` — sha256 `8542a46f7515e7cd…`

## EXP-215-ARITHMETIC

- verdict: **negative**  ·  lane lane_214
- run: `python3 analysis/lane_214_arithmetic_streams.py` (pinned as an artifact, not named in the text)
- artifacts:
    - `analysis/lane_214_arithmetic_streams.py` — sha256 `b243690908f57e47592688cf3f67305c46cebe327d7c5ba5664a6a73c74a81b7`
    - `analysis/lane_214_arithmetic_streams.json` — sha256 `488786974c61b18e1dd29aa6076d8c436d95b1dfde07bd25c760b53473227c2f`

## EXP-216-INTERRUPTERS

- verdict: **negative**  ·  lane lane_216
- run: `python3 analysis/lane_216_interrupters.py` (pinned as an artifact, not named in the text)
- artifacts:
    - `analysis/lane_216_interrupters.py` — sha256 `69b56fa12b7f3c6b2d936d6064d6a9657f63ac8f8b6640e08c34587f7a6c2208`
    - `analysis/lane_216_interrupters.json` — sha256 `7b847e17ee0ab8b5ced208fdfdfdb7e9a214b0b4f843017ab96bf6ab01027a61`

## EXP-217-SHARED-KEY

- verdict: **negative**  ·  lane lane_215
- run: `python3 analysis/lane_215_shared_key.py` (pinned as an artifact, not named in the text)
- artifacts:
    - `analysis/lane_215_shared_key.py` — sha256 `61a3a3d7fa95afb57f0d636dd8f93c50137d14f631ead914fd61f1b8e742ed8c`
    - `analysis/lane_215_shared_key.json` — sha256 `62cf84a0da3b6e3f7d22877f406fe018238f3b6f4a39072ca91c637c926200f6`

## EXP-218-BEAM

- verdict: **negative**  ·  lane lane_217
- run: `python3 analysis/lane_217_interrupter_beam.py` (pinned as an artifact, not named in the text)
- artifacts:
    - `analysis/lane_217_interrupter_beam.py` — sha256 `baf2e14d681004fc87ff50d0a2f5cda9518d5bff0d5b062d1251a4daf602d05e`
    - `analysis/lane_217_interrupter_beam.json` — sha256 `3612d36448595e19cc6a4b7826fb903b10a76e16edc08cd7035cee32707e90a7`

## EXP-219-DOUBLETS

- verdict: **pass**  ·  lane 219
- run: `python3 analysis/lane_219_doublets.py` (pinned as an artifact, not named in the text)
- artifacts:
    - `analysis/lane_219_doublets.py` — sha256 `90a19265996fbffd7417d877610cb50fae05e5f2573c70ebc0b16d68ad30bca4`

## EXP-219-HASH

- verdict: **negative**  ·  lane lane_218
- run: `python3 analysis/lane_218_hash_streams.py` (pinned as an artifact, not named in the text)
- artifacts:
    - `analysis/lane_218_hash_streams.py` — sha256 `1ffe22c63f0b947ada8e45425b7041efe8c3d55120b1533e6878b1a5b679c32b`
    - `analysis/lane_218_hash_streams.json` — sha256 `3f05169321549e6a1523a78364d24e86df14b6dceb5d5cbe7ca07f3d17e5d9f0`

## EXP-220-ABA

- verdict: **fail**  ·  lane 220
- run: `python3 analysis/lane_220_aba.py` (pinned as an artifact, not named in the text)
- artifacts:
    - `analysis/lane_220_aba.py` — sha256 `5341c125d38586ccd69a8adde4d2e088b600142e455daa5c8fb40b37d64e382c`

## EXP-221-TRANSITIONS

- verdict: **pass**  ·  lane 221
- run: `python3 analysis/lane_221_transitions.py` (pinned as an artifact, not named in the text)
- artifacts:
    - `analysis/lane_221_transitions.py` — sha256 `d92a7c66074a528ec7b6148ac3d592f829d1ec0f25791886ef5644c7c20319c7`

## EXP-222-CHAIN

- verdict: **negative**  ·  lane 222
- run: `python3 analysis/lane_222_chain.py` (pinned as an artifact, not named in the text)
- artifacts:
    - `analysis/lane_222_chain.py` — sha256 `be34c4e999fa6ed1f5416cfe77dc75c8bd7d6a0313ed11cbba2045844df77533`

## EXP-223-BOUNDARY

- verdict: **fail**  ·  lane 223
- run: `python3 analysis/lane_223_boundary.py` (pinned as an artifact, not named in the text)
- artifacts:
    - `analysis/lane_223_boundary.py` — sha256 `a1d5b93e99101ecd69b0456fac04ca1aa39badbdd2ef3230d3569b8db3eb06d1`

## EXP-224-SCHEDULE

- verdict: **negative**  ·  lane 224
- run: `python3 analysis/lane_224_doublet_positions.py` (pinned as an artifact, not named in the text)
- artifacts:
    - `analysis/lane_224_doublet_positions.py` — sha256 `033ed7a1629f2645e6c5f00e244c160727b0d0f5f648ee58cc94932466037cbc`

## EXP-225-SYMBOLS

- verdict: **fail**  ·  lane 225
- run: `python3 analysis/lane_225_self_transitions.py` (pinned as an artifact, not named in the text)
- artifacts:
    - `analysis/lane_225_self_transitions.py` — sha256 `ad9e370901421940133c1cd304aa035dddde8399c72822c2fb786f4de410a45c`

## EXP-226-ARITH

- verdict: **negative**  ·  lane 226
- run: **no script in this row or among its artifacts**
- artifacts:
    - `analysis/lane_226.json` — sha256 `683b46b57302c791d780bc24d4429a2ba56465e7ea65f309beebe0f183d623a3`

## EXP-226-CONTROL

- verdict: **pass**  ·  lane 226
- run: `python3 analysis/lane_226_skip_strict.py` (pinned as an artifact, not named in the text)
- artifacts:
    - `analysis/lane_226_skip_strict.py` — sha256 `b1c344fb1aad6e24ecfe8833e147dca901c07cc3fb4743a6e09dcf8c426ee157`

## EXP-226-HASH

- verdict: **negative**  ·  lane 226
- run: **no script in this row or among its artifacts**
- artifacts:
    - `analysis/lane_226_hash.json` — sha256 `653cf2475ffdd2be87f2c85f58b2d392db13165758ff9b0abf309e40831b5456`

## EXP-226-HASH-ALL

- verdict: **negative**  ·  lane 226
- run: **no script in this row or among its artifacts**
- artifacts:
    - `analysis/lane_226_hash_counter.json` — sha256 `528fa0e9ad16575dd6bd96703cee37fe0f40d7ddd363c3ae294d7c98a7a4a184`

## EXP-227-PARABLE

- verdict: **pass**  ·  lane 227
- run: `python3 analysis/lane_227_parable.py` (pinned as an artifact, not named in the text)
- artifacts:
    - `analysis/lane_227_parable.py` — sha256 `9e4fd82e0053af8c97e7b941fc8713eb71dd722924f3f34d6163f3a4cbf5f1e9`

## EXP-228-DECODE

- verdict: **negative**  ·  lane 228
- run: **no script in this row or among its artifacts**
- artifacts:
    - `analysis/lane_228.json` — sha256 `b2e27e78da2dde0e07a0784bf28254dac8757578b4efa9ec74475b17fe20ebba`

## EXP-228B-DOUBLETS

- verdict: **fail**  ·  lane 228
- run: **no script in this row or among its artifacts**
- artifacts:
    - `analysis/lane_228b.json` — sha256 `b5ecb24ae27ff05101c88e7a4e2b244e101b57275a3cefc24d4235b6373f5b85`

## EXP-230-PRIMES

- verdict: **negative**  ·  lane 230
- run: **no script in this row or among its artifacts**
- artifacts:
    - `analysis/lane_230.json` — sha256 `5153db22f2780dc8e65ac5639109595e4121206b470c73f7c8f6907d74c5623f`
    - `analysis/lane_230b.json` — sha256 `536a97238f2d3fc88900f699d2f0b5caf390879eaa9f8ec90bb744876c0b1c15`

## EXP-231-CODES

- verdict: **pass**  ·  lane 231
- run: `python3 analysis/lane_231_code_table.py` (pinned as an artifact, not named in the text)
- artifacts:
    - `analysis/lane_231c.json` — sha256 `1ee4e95263bf16a562f80de5bb39cdd10aa9bb3a50ab97a34a5400e23db1f7d2`
    - `analysis/lane_231_code_table.py` — sha256 `5e2fef7642561004fce6511cf729e22305abebc754de47a3d3cac57046f54150`

## EXP-232-PAYLOAD

- verdict: **pass**  ·  lane 232
- run: **no script in this row or among its artifacts**
- artifacts:
    - `analysis/lane_232.json` — sha256 `4fb1d4337c1510b2c46139ce7322ca67213bd0b6aa559f9f5cc1e15c611103b4`
    - `analysis/lane_233.json` — sha256 `bb68c141a401cc1dcb3c6f3738c4b786a2ec3c214ce97d626fe704e76593fdc6`

## EXP-235-PAYLOADID

- verdict: **pass**  ·  lane 235
- run: **no script in this row or among its artifacts**
- artifacts:
    - `analysis/lane_235.json` — sha256 `c4b2c31bb3cdf72cf3d60b691ca6cab38e6998473caaaac8010f5cd3a1a1916e`

## EXP-236-CORRECTED

- verdict: **negative**  ·  lane 236
- run: **no script in this row or among its artifacts**
- artifacts:
    - `analysis/lane_236.json` — sha256 `0c139da5c5e6433b566f86e4e038357edb27777082a668a8a3a1867d7438e863`

## EXP-237-ARBITER

- verdict: **pass**  ·  lane 237
- run: **no script in this row or among its artifacts**
- artifacts:
    - `analysis/lane_237.json` — sha256 `e63441cf4d092f25d8ce4a9abc124f0e02970696a8e8aa8bb54b778526285076`

## EXP-238-PROVENANCE

- verdict: **negative**  ·  lane 238
- run: **no script in this row or among its artifacts**
- artifacts:
    - `analysis/lane_238.json` — sha256 `e3b6cf26b6b388a17566c874a25541cab82e62e9fa4d3bb945fcee51f8575d6d`

## EXP-239-AMBIGUITY

- verdict: **inconclusive**  ·  lane 239
- run: **no script in this row or among its artifacts**
- artifacts:
    - `analysis/lane_239.json` — sha256 `7ec9a0d6a0bfa66fec58807639c6862ed02a95796477b0bf1157cf1529dbbb8a`

## EXP-240-FOOT

- verdict: **pass**  ·  lane 240
- run: **no script in this row or among its artifacts**
- artifacts:
    - `analysis/pageimg/z_r03.png` — sha256 `4f09fa23907da36b5121efc6def6d59472845e68cf93185f9f6b072ffb0a137a`
    - `analysis/pageimg/q_b8.png` — sha256 `ea179729765aa2e40163a4bb0d1f22bbb74f8f3fb412a020b1070e548cdb4f28`

## EXP-241-INDEX

- verdict: **negative**  ·  lane 241
- run: **no script in this row or among its artifacts**
- artifacts:
    - `analysis/lane_241.json` — sha256 `1e93051184107811121625c9e1062ba8dad2ae7908d19baaa754edb238118b21`
    - `analysis/pageimg/p058_top.png` — sha256 `ac0fcbee78170221519842d94c3002f9cb61f7500954be4a4df75cf21bea80eb`

## EXP-242-GLYPH

- verdict: **negative**  ·  lane 242
- run: `python3 analysis/lane_242_glyph_count.py` (pinned as an artifact, not named in the text)
- artifacts:
    - `analysis/lane_242_243.json` — sha256 `ee17522bfbf833b7428fc41917201e062a62f934e52e384877a92e03c03b6af4`
    - `analysis/lane_242_glyph_count.py` — sha256 `196bbcdec7c18eebc4d3ea5e5a352d8383450f3f3704fbb56901b064106be0ce`

## EXP-243-SOURCES

- verdict: **pass**  ·  lane 243
- run: `python3 analysis/lane_243_crosstext.py` (pinned as an artifact, not named in the text)
- artifacts:
    - `analysis/lane_242_243.json` — sha256 `ee17522bfbf833b7428fc41917201e062a62f934e52e384877a92e03c03b6af4`
    - `analysis/lane_243_crosstext.py` — sha256 `7ba08b3676685d548fb1d05e4ba89e5fa0ea2cfd7e58f3f9e0bcbe7db3a6d02b`

## EXP-243B-CLEARTEXT

- verdict: **pass**  ·  lane 243
- run: `python3 analysis/lane_243c_cleartext.py` (pinned as an artifact, not named in the text)
- artifacts:
    - `analysis/lane_242_243.json` — sha256 `ee17522bfbf833b7428fc41917201e062a62f934e52e384877a92e03c03b6af4`
    - `analysis/lane_243c_cleartext.py` — sha256 `17318f2f9969aca7ca05ecd7eaef5260a0de6b73008917ac9bee581efd4b5463`

## EXP-244-FINGERPRINT

- verdict: **negative**  ·  lane 244
- run: `python3 analysis/lane_244_pageindex.py` (pinned as an artifact, not named in the text)
- artifacts:
    - `analysis/lane_244_pageindex.py` — sha256 `70994d921beb59e383fbe0dc635e358a6cd1cd50ae16f6f6da8b1015b43e71ef`
    - `analysis/lane_245c_structure.py` — sha256 `5517ac3ab69e0285350c0b85d3c1ccb294c310915358de1ca280222e9a2ee0fa`

## EXP-245-INDEX

- verdict: **pass**  ·  lane 245
- run: `python3 analysis/lane_245_pageindex.py` (pinned as an artifact, not named in the text)
- artifacts:
    - `analysis/lane_245_pageindex.json` — sha256 `8ed402a948a925e1efac93b8bd4a2e0b347b8c8c5d9764f2d1b81ae91d8f3a77`
    - `analysis/lane_245_pageindex.py` — sha256 `3754771f774a89e2ca1b72246159733940a3de201decc8421be11de9d34e0283`

## EXP-246-LINES

- verdict: **negative**  ·  lane 246
- run: `python3 analysis/lane_246_linecheck.py` (pinned as an artifact, not named in the text)
- artifacts:
    - `analysis/lane_246_linecheck.py` — sha256 `0f904bb74a381c92c7de89d4b2ebf24f977357409163424fae8461db987ba355`
    - `analysis/lane_246b_peaks.py` — sha256 `75d1701155d680ff6d4655e7f976462524913a37b72a5ecc24298b6280f3f43b`

## EXP-247-GLYPH300

- verdict: **negative**  ·  lane 247
- run: `python3 analysis/lane_247_counter.py` (pinned as an artifact, not named in the text)
- artifacts:
    - `analysis/lane_247_counter.py` — sha256 `ad2e0111ba68a684dfb4860d908597bb8567346c865889ab949641d000934702`
    - `analysis/lane_247_pitch.py` — sha256 `795f1fa9e970d29cb311de0974d5e0b30cfd7b5af91c34c8ea3c30dddf9694a6`

## EXP-248-MARKERS

- verdict: **inconclusive**  ·  lane 248
- run: `python3 analysis/lane_248_markers.py` (pinned as an artifact, not named in the text)
- artifacts:
    - `analysis/lane_248_markers.py` — sha256 `c577f3750fa951603c057bdb29aa4ef0c4a3f00f8755cb67d0f8d53c65bc8413`
    - `analysis/pageimg/native_45_L1.png` — sha256 `bab3159909bf29d3678213bd61300a4ba777ea0df31d8a93397b660fca22093b`

## EXP-249-PRINTDOUBLETS

- verdict: **pass**  ·  lane 249
- run: `python3 analysis/lane_249b_pairs_null.py` (pinned as an artifact, not named in the text)
- artifacts:
    - `analysis/lane_249b_pairs_null.py` — sha256 `884d855487b3e3071687d792c388e13e91d5747cd4f8fa638b1829b868e6b738`
    - `analysis/lane_249c_control.py` — sha256 `751e47240d68d0dba6825e25dbb109a2e3a726d25a851ecba72bcd2d12bffff2`

## EXP-250-GLYPHREAD

- verdict: **negative**  ·  lane 250
- run: `python3 analysis/lane_250_glyphs.py` (pinned as an artifact, not named in the text)
- artifacts:
    - `analysis/lane_250_glyphs.py` — sha256 `4a0706c40da98bc3d01e1b0578d5a4334c98edb5f61a66ea55a59c46a4ebf38b`
    - `analysis/pageimg/clusters_45.png` — sha256 `91cebac962381bf0ecff49efae0a25b5cf8a936f2bf06758e5b7fb7e8a479cf4`

## EXP-252-MARKERADJ

- verdict: **inconclusive**  ·  lane 252
- run: `python3 analysis/lane_252_marker_pairs.py` (pinned as an artifact, not named in the text)
- artifacts:
    - `analysis/lane_252_marker_pairs.py` — sha256 `618d4406550c66969c922e41b1cf3b9cba2792a93165f242fcaf6bb7d18f722b`
    - `analysis/pageimg/hits_11_lines.png` — sha256 `8e716b152fbe91dd81b1e779679adb9363ed32d288ba39b2fff5ef25556b0272`

## EXP-253-STALL

- verdict: **pass**  ·  lane 253
- run: **no script in this row or among its artifacts**
- artifacts:
    - `analysis/gl_vdelete_hi.log` — sha256 `06e6a01e11b9901c4af85be8391fd1119438a38f15c8ae04f5b08622627e044f`
    - `analysis/gl_vdelete_hi.json` — sha256 `542c40e6e3396b812a11fa90073e4b58dc79bcbf93d2c28d5bda198929ac2ca6`

## EXP-254-LAGS

- verdict: **pass**  ·  lane 254
- run: `python3 analysis/lane_254_word_lags.py` (pinned as an artifact, not named in the text)
- artifacts:
    - `analysis/lane_254_word_lags.py` — sha256 `e467516ca6fb46b5a1526f03631759d42be8050fbe09ea5da249abc47e6fb792`
    - `analysis/lane_254b_lagscan.py` — sha256 `14590e92c0545fa41f81fdfcd9d79ed640e210ce3cda54cfec73bf07206ba1a7`

## EXP-256-PERIOD

- verdict: **negative**  ·  lane 256
- run: `python3 analysis/lane_256_payload_period.py` (pinned as an artifact, not named in the text)
- artifacts:
    - `analysis/lane_256_payload_period.py` — sha256 `3b0c1a8414168099783a92eee68917878a66764ff65cc31c464d596555a7c737`
    - `analysis/lane_256_period.json` — sha256 `652acf59582ca198a75beeb83ee7bda13b5b120564999d372425f49667eec7f1`

## EXP-257-WIDE

- verdict: **pass**  ·  lane 257
- run: `python3 analysis/lane_257_wide.py` (pinned as an artifact, not named in the text)
- artifacts:
    - `analysis/lane_257_wide.py` — sha256 `0c9b1f34cf82982cc7d74285d43b195ebbaedece2c0324d8e0861aab9c00f9ef`
    - `analysis/lane_252_pairs.json` — sha256 `c888d998d8cfab5d87577deec73c82267482de02e249452c2074004c76c65f9f`

## EXP-259-TOTIENT

- verdict: **pass**  ·  lane 259
- run: `python3 analysis/lane_259c_align.py`
- artifacts:
    - `analysis/lane_263_anend_std.py` — sha256 `1848bbbe70597265ee2e8871c112fafbd5ed724a5f94c3b2a9aa7e77acc542bb`
    - `analysis/lane_259c_align.py` — sha256 `3b10d14d07147532c4cec26ee63c96d80581342e303e1923176bc3241ccd97fe`
    - `analysis/lane_260_prime_minus_one.py` — sha256 `011abc7b22d05e3423535e9b8325cdad891c149d6391581396dae7475b626422`
    - `analysis/lane_261_anend_decrypt.py` — sha256 `a016afea3b39488941cb5ecd382ea3853f56a67016f2537b66982f2c4f68c54b`

## EXP-264-PRIMESTREAM-LP2

- verdict: **negative**  ·  lane 264
- run: `python3 analysis/lane_264_lp2_prime_scan.py`
- artifacts:
    - `analysis/lane_264_lp2_prime_scan.py` — sha256 `f3fba4ed5ae139748342d8dd60ed3f9da480aae4628a159689a8991e1dbf8263`

## EXP-265-PLANTED-PRIME

- verdict: **pass**  ·  lane 265
- run: `python3 analysis/lane_265_planted_control.py`
- artifacts:
    - `analysis/lane_265_planted_control.py` — sha256 `de25343c8e8522d198de64ee7923d820c39be686a4d261d2b265e257ae0f8bc2`

## EXP-266-PRIME-FAMILY

- verdict: **negative**  ·  lane 266
- run: `python3 analysis/lane_266_prime_family_scan.py`
- artifacts:
    - `analysis/lane_266_prime_family_scan.py` — sha256 `58b0882c8daf0a15d6655cf984d9ef3e73ef48a1cc4b8b185fcc34c9608355a4`

## EXP-267-ARITH-STREAMS

- verdict: **negative**  ·  lane 267
- run: `python3 analysis/lane_267_arith_scan.py`
- artifacts:
    - `analysis/lane_267_arith_scan.py` — sha256 `24dc3f985234d3b93094de0a58277c163989acefb8c9b71366a790b4e82061df`

## EXP-268-PAYLOADROT

- verdict: **negative**  ·  lane 268
- run: `python3 analysis/lane_268_payload_key_scan.py`
- artifacts:
    - `analysis/lane_268_payload_key_scan.py` — sha256 `84a0ae5b5a73d942841a2275593f360998a2863f1e87c38296239137a5051ded`

## EXP-269-KEYLESS-CONST

- verdict: **negative**  ·  lane 269
- run: `python3 analysis/lane_269_keyless_constants.py`
- artifacts:
    - `analysis/lane_269_keyless_constants.py` — sha256 `d2df8b4e6e6e90d234db33fa1559df1853460825fdac06da015572e309e789ca`

## EXP-270-ANEND-FILTER

- verdict: **negative**  ·  lane 270
- run: `python3 analysis/lane_270_anend_filter.py`
- artifacts:
    - `analysis/lane_270_anend_filter.py` — sha256 `a0e58a6a5e18b560ee7b5fd06eaf5e372b12696193884168e5be03e68bf9efb4`

## EXP-271-DOTS

- verdict: **negative**  ·  lane 271
- run: `python3 analysis/lane_271_dots.py`
- artifacts:
    - `analysis/lane_271_dots.py` — sha256 `a33ab605e6e11968a7f785f27ea6a02b045f7096b24e7ea85d542fa5823b6eec`

## EXP-272-ESCAPE-LP2

- verdict: **negative**  ·  lane 272
- run: `python3 analysis/lane_272_escape_lp2.py`
- artifacts:
    - `analysis/lane_272_escape_lp2.py` — sha256 `a9720e67d7ca3b91e3e09299e19bf0ea2baa89886a0107e0f0792c0f77fe4998`

## EXP-273-ESCAPE-CTRL

- verdict: **pass**  ·  lane 273
- run: `python3 analysis/lane_273_escape_control.py`
- artifacts:
    - `analysis/lane_273_escape_control.py` — sha256 `2d5dd894f7677c69971d4306af2a16605712714aee9f16cba8f5acc1995e8d04`

## EXP-274-ESCAPE-SWEEP

- verdict: **negative**  ·  lane 274
- run: `python3 analysis/lane_274_escape_sweep.py`
- artifacts:
    - `analysis/lane_274_escape_sweep.py` — sha256 `466d22b3c2e2f86b4dedecaaf1a623c31a0557bffa748481aabf4806bfa45aa4`

## EXP-275-ESCAPE-FINGERPRINT

- verdict: **negative**  ·  lane 275
- run: `python3 analysis/lane_275_escape_fingerprint.py`
- artifacts:
    - `analysis/lane_275_escape_fingerprint.py` — sha256 `c168e84cf3d360329e2c32c5ae8971050734a8d56cc0111c4a0725d44f81e58d`

## EXP-276-MAGICSQUARE

- verdict: **negative**  ·  lane 276
- run: `python3 analysis/lane_276_magic_square.py`
- artifacts:
    - `analysis/lane_276_magic_square.py` — sha256 `0f4a312ebceb45543d0daccbd590e2c42f66238abcb4d71412b19339af9ff4ca`

## EXP-277-MASTER-GPOS

- verdict: **pass**  ·  lane 277
- run: `python3 analysis/lane_277_master_gpos.py`
- artifacts:
    - `analysis/lane_277_master_gpos.py` — sha256 `2ccf42b485d3877b62ca5e712af2da7ea63e8b8125a09485c196ab65c5c025bf`

## EXP-278-TRANSCRIPTION

- verdict: **pass**  ·  lane 278
- run: `python3 analysis/lane_278_transcription_diff.py`
- artifacts:
    - `analysis/lane_278_transcription_diff.py` — sha256 `7eccd124aeb021a516ba9ea2cfc5373bf43576bc2be640be42216295d2fa3eec`

## EXP-279-DVM

- verdict: **pass**  ·  lane 279
- run: `python3 analysis/lane_279_dvm_rune.py`
- artifacts:
    - `analysis/lane_279_dvm_rune.py` — sha256 `716c3477ea37b8330dea48fe243e99fe35121441a0f479d187a4355446bc49ca`

## EXP-280-BOOKKEYS

- verdict: **negative**  ·  lane 280
- run: `python3 analysis/lane_280_book_keys.py`
- artifacts:
    - `analysis/lane_280_book_keys.py` — sha256 `24c8f0e482aed9cc04ee4242df5e21430f273c4193cab13722d812b76f9de680`

## EXP-282-PAGECENSUS

- verdict: **pass**  ·  lane 282
- run: `python3 analysis/lane_282_page_census.py`
- artifacts:
    - `analysis/lane_282_page_census.py` — sha256 `fcce31388459b47245f457127511b8f0b645a048046c0cf74acf7ffa6b118ca2`

## EXP-283-REPEATS

- verdict: **pass**  ·  lane 283
- run: `python3 analysis/lane_283_repeats.py`
- artifacts:
    - `analysis/lane_283_repeats.py` — sha256 `a05755256c170cfc01aa3f60a13e5883171ee89358fad8b958ab3f696ca6cfa0`

## EXP-284-GRIDMIRROR

- verdict: **negative**  ·  lane 284
- run: `python3 analysis/lane_284_grids_mirror.py`
- artifacts:
    - `analysis/lane_284_grids_mirror.py` — sha256 `4a2e61c72757dfe3f6b4ad0370bfe96e00110f5527b8ab6a11742b8d7a71496a`

## EXP-285-VIGENERE-CHECK

- verdict: **pass**  ·  lane 285
- run: `python3 analysis/lane_285_vigenere_check.py`
- artifacts:
    - `analysis/lane_285_vigenere_check.py` — sha256 `5e2f2d93505a5586ee70a717df9fadf871b5a963fd4242a38425196043f63a69`

## EXP-286-VIGENERE-DECODE

- verdict: **pass**  ·  lane 286
- run: `python3 analysis/lane_286_vigenere_decode.py`
- artifacts:
    - `analysis/lane_286_vigenere_decode.py` — sha256 `4c7222e86ba2e24d161bf5d4e8903f819ff06851f4084059a7ef624220a0738b`

## EXP-287-KEYWORD-SWEEP

- verdict: **negative**  ·  lane 287
- run: `python3 analysis/lane_287_keyword_sweep.py`
- artifacts:
    - `analysis/lane_287_keyword_sweep.py` — sha256 `1c8a5bfdb87b5ca14c094d49dc152d63134757e07b82727e3d5885bf2bd89458`

## EXP-288-KEY-RECOVERY

- verdict: **negative**  ·  lane 288
- run: `python3 analysis/lane_288_key_recovery.py`
- artifacts:
    - `analysis/lane_288_key_recovery.py` — sha256 `2d9e7f84de2c5fd47ea68ceb35c612da4e9dc0c77271c8d8f6e42fe5fa7f65c4`

## EXP-289-KEY-SEARCH-CLIMB

- verdict: **negative**  ·  lane 289
- run: `python3 analysis/lane_289_key_search.py`
- artifacts:
    - `analysis/lane_289_key_search.py` — sha256 `4d4c8ef5f1109f37b7bf7f43dab9dfb7756fb0cf43b8d9304bd5d8d3effa9bc3`

## EXP-290-SEARCH-DEPTH

- verdict: **pass**  ·  lane 290
- run: `python3 analysis/lane_290_search_depth.py`
- artifacts:
    - `analysis/lane_290_search_depth.py` — sha256 `c260dca3b45ff142f4d34824cb6b0d3f09b2a8d8172d7e63cc519101a13a6df3`

## EXP-291-PAGE-SEARCH

- verdict: **pass**  ·  lane 291
- run: `python3 analysis/lane_291_page_search.py`
- artifacts:
    - `analysis/lane_291_page_search.py` — sha256 `f8cc5ddf42dcd9c63d08bd4331c6e5c4f9073b18d373e88dd4a3eafdd09600ae`

## EXP-292-DEEP-CHECK

- verdict: **pass**  ·  lane 292
- run: `python3 analysis/lane_292_deep_check.py`
- artifacts:
    - `analysis/lane_292_deep_check.py` — sha256 `79478d8c733fb1e9b097117a8345e8c6c5173511eaea4412dc0c219d366ef786`

## EXP-293-CERT-LEXICON

- verdict: **negative**  ·  lane 293
- run: `python3 analysis/lane_293_certificate.py`
- artifacts:
    - `analysis/lane_293_certificate.py` — sha256 `944fb5c5c064b50957b8d04295e5bcd99536d85bf3545a404c396927ab1453c7`

## EXP-294-CERT-NGRAM

- verdict: **negative**  ·  lane 294
- run: `python3 analysis/lane_294_certificate_ngram.py`
- artifacts:
    - `analysis/lane_294_certificate_ngram.py` — sha256 `699374686989549112b1b01ca0cb0850025e124c5cc2cac7d06e0bd758d224df`

## EXP-295-CERT-WORDS

- verdict: **pass**  ·  lane 295
- run: `python3 analysis/lane_295_word_certificate.py`
- artifacts:
    - `analysis/lane_295_word_certificate.py` — sha256 `63568161cc8f7b90435c98644be360ff9a07323fe446c068c331b17a6854af35`

## EXP-296-AUTOKEY

- verdict: **negative**  ·  lane 296
- run: `python3 analysis/lane_296_autokey.py`
- artifacts:
    - `analysis/lane_296_autokey.py` — sha256 `e322ff4627deaf91fc7458297f37207b782581cc0368295f6f92cf31da3e0f86`

## EXP-297-LAGPROFILE

- verdict: **pass**  ·  lane 297
- run: `python3 analysis/lane_297_lagprofile.py`
- artifacts:
    - `analysis/lane_297_lagprofile.py` — sha256 `9596c56a5dfd2c2e566b76067641e905f63ce24ee4828aab53c9bb266e88b31f`

## EXP-298-REPAIR-SIM

- verdict: **pass**  ·  lane 298
- run: `python3 analysis/lane_298_repair_simulation.py`
- artifacts:
    - `analysis/lane_298_repair_simulation.py` — sha256 `80bb6c717e15df7f4147053af09ad10e50295945812734897ca847976bca5f57`

## EXP-299-REPAIR-DECODER

- verdict: **pass**  ·  lane 299
- run: `python3 analysis/lane_299_repair_decoder.py`
- artifacts:
    - `analysis/lane_299_repair_decoder.py` — sha256 `fd6812bfa0b5ef1c2b5eb8c5fdf9e34d23f99af90d1cf3e0cae44fa8e01eb353`

## EXP-300-REPAIR-SEARCH

- verdict: **negative**  ·  lane 300
- run: `python3 analysis/lane_300_repair_search.py`
- artifacts:
    - `analysis/lane_300_repair_search.py` — sha256 `2fbb7f3ee786aa6f09aff2cf865c20265f7d26dc6865b809f8d2f194e0730d10`

## EXP-301-PHRASE-CERT

- verdict: **pass**  ·  lane 301
- run: `python3 analysis/lane_301_phrase_certificate.py`
- artifacts:
    - `analysis/lane_301_phrase_certificate.py` — sha256 `13236a339aa97ab41a94f7b0ffccaeed810331792c5e69b88fcf37979183771f`

## EXP-302-TWO-DRAWS

- verdict: **negative**  ·  lane 302
- run: `python3 analysis/lane_302_two_draws.py`
- artifacts:
    - `analysis/lane_302_two_draws.py` — sha256 `4eb9ea9a4bf4e3b529fc3119c0060af37e31a80d24c755295f2d053e48046038`

## EXP-303-DRAW-MODELS

- verdict: **negative**  ·  lane 303
- run: `python3 analysis/lane_303_draw_models.py`
- artifacts:
    - `analysis/lane_303_draw_models.py` — sha256 `ebf6dead039841a1a5e793a44b659a08bacd11f101d4f4e53de192038de34255`

## EXP-304-KEY-TWO-STEP

- verdict: **inconclusive**  ·  lane 304
- run: `python3 analysis/lane_304_key_two_step.py`
- artifacts:
    - `analysis/lane_304_key_two_step.py` — sha256 `3044455f4231bab3c1841f4dab9ee2f28288e6f3eb2e1db00e8d6240df8db677`

## EXP-305-POWER

- verdict: **pass**  ·  lane 305
- run: `python3 analysis/lane_305_power.py`
- artifacts:
    - `analysis/lane_305_power.py` — sha256 `f56a42d7b6307327e41135d7f16d11a026ba7fe32915453c7ac28a9f7efdbbd2`

## EXP-306-PRIOR

- verdict: **pass**  ·  lane 306
- run: `python3 analysis/lane_306_prior.py`
- artifacts:
    - `analysis/lane_306_prior.py` — sha256 `a93c04c39ca6774ca6c082dc3b328c8d7b2f5b54a7d496bf4d0c3264db989cea`

## EXP-307-STAGED

- verdict: **negative**  ·  lane 307
- run: `python3 analysis/lane_307_staged.py`
- artifacts:
    - `analysis/lane_307_staged.py` — sha256 `5011b91e69234b21b1d0b198321e73058fc312937067a2909275fb00dc7a69ab`

## EXP-308-PREFIX-EM

- verdict: **negative**  ·  lane 308
- run: `python3 analysis/lane_308_prefix_em.py`
- artifacts:
    - `analysis/lane_308_prefix_em.py` — sha256 `253b0faa11eb7a6899669056f63b05d1f29cc0d5ee15cff8705c722e32aa47e6`

## EXP-309-EM

- verdict: **negative**  ·  lane 309
- run: `python3 analysis/lane_309_em.py`
- artifacts:
    - `analysis/lane_309_em.py` — sha256 `57e28731c8d1f0b179403887b7ccc0c31088e425a507680c3e296376c83b7736`

## EXP-310-EM-INIT

- verdict: **negative**  ·  lane 310
- run: `python3 analysis/lane_310_em_init.py`
- artifacts:
    - `analysis/lane_310_em_init.py` — sha256 `3bf3036ef936c0959ed3c9f30902ed2f52947cadac7b50cddadada3d97e01d7c`

## EXP-311-COLUMN-REPAIR

- verdict: **negative**  ·  lane 311
- run: `python3 analysis/lane_311_column_repair.py`
- artifacts:
    - `analysis/lane_311_column_repair.py` — sha256 `79e322c4f3bcaceea63d87cdda726a4023369d3ab03aa5ca025ae67ec9e272e9`

## EXP-312-EM-EXACT

- verdict: **negative**  ·  lane 312
- run: `python3 analysis/lane_312_em_exact.py`
- artifacts:
    - `analysis/lane_312_em_exact.py` — sha256 `f36c596d883a225f095088824b44bf731ff8463db74293e74c856bc8a1f1b50d`

## EXP-313-CLOCK-TWO-DRAWS

- verdict: **negative**  ·  lane 313
- run: `python3 analysis/lane_313_clock_two_draws.py`
- artifacts:
    - `analysis/lane_313_clock_two_draws.py` — sha256 `16360f7c783cb4fa74672548db4927a0326323c4faa8adbfcbd0ec0481f86705`

## EXP-314-MERGE-MODEL

- verdict: **negative**  ·  lane 314
- run: `python3 analysis/lane_314_merge_model.py`
- artifacts:
    - `analysis/lane_314_merge_model.py` — sha256 `33986109ad0b386dfe485df292f9e80985895aae02250cbd6074832f1a1c33ab`

## EXP-315-WINDOW

- verdict: **inconclusive**  ·  lane 315
- run: `python3 analysis/lane_315_window.py`
- artifacts:
    - `analysis/lane_315_window.py` — sha256 `146c4bdd55b15159f981fa53772e3f8fb004c630241031de3b987fc347a507a7`

## EXP-316-WINDOW-PIECEWISE

- verdict: **negative**  ·  lane 316
- run: `python3 analysis/lane_316_window_screen.py`
- artifacts:
    - `analysis/lane_316_window_screen.py` — sha256 `36a94f1f544e73304bcde16a5b97df5f1dcd7c59f1603b1bb6e15cca829ca55b`

## EXP-317-GLYPH-WIDTHS

- verdict: **negative**  ·  lane 317
- run: `python3 analysis/lane_317_glyph_widths.py`
- artifacts:
    - `analysis/lane_317_glyph_widths.py` — sha256 `0948c329db0853fe4d81687ad5ef492a7cc3a10eb2dc7194bc31bce2c791730b`

## EXP-318-FOUR-KEYS

- verdict: **negative**  ·  lane 318
- run: `python3 analysis/lane_318_four_keys.py`
- artifacts:
    - `analysis/lane_318_four_keys.py` — sha256 `8f97c9e7de417f5f07f4643aa310c2ed15e9ab874ea3e6450c0e6ff08fd82bf2`

## EXP-319-FIVEKEYS

- verdict: **negative**  ·  lane 319
- run: `python3 analysis/lane_319_five_keys.py`
- artifacts:
    - `analysis/lane_319_five_keys.py` — sha256 `8b6d7c836c07bb51ed3c472c7d38162a0c529a614bb23db8f3122e0ede593db0`

## EXP-320-SHORT-KEYS

- verdict: **negative**  ·  lane 320
- run: `python3 analysis/lane_320_short_keys.py`
- artifacts:
    - `analysis/lane_320_short_keys.py` — sha256 `a75edadc8c2f541c88b04dffde6b698eddfaaa4b0b6b745569e9f65b282fc4c5`

## EXP-321-FIRST-LINE-KEY

- verdict: **negative**  ·  lane 321
- run: `python3 analysis/lane_321_first_line_key.py`
- artifacts:
    - `analysis/lane_321_first_line_key.py` — sha256 `87d7e5d492d1e4cfd6e1751085f38bf1312128b95b702b5106b815a380e5becd`

## EXP-322-SELFPAD

- verdict: **negative**  ·  lane 322
- run: `python3 analysis/lane_322_self_pad.py`
- artifacts:
    - `analysis/lane_322_self_pad.py` — sha256 `e4e73c6cbce7a6edbb45ca0a0a237932cebcf909de35e556f458e3c928eceef2`

## EXP-323-IMAGE-PAD

- verdict: **negative**  ·  lane 323
- run: `python3 analysis/lane_323_image_pad.py`
- artifacts:
    - `analysis/lane_323_image_pad.py` — sha256 `a7a0188e56b8c86ae3be6e92f3ecf4984773ef7a7b973197e6434268712bda91`

## EXP-324-ANATOMY

- verdict: **pass**  ·  lane 324
- run: `python3 analysis/lane_324_repeat_anatomy.py`
- artifacts:
    - `analysis/lane_324_repeat_anatomy.py` — sha256 `0ed01c527a1f13c053eb7939e05e1dcaffead6a9963a5c1fc4ea0fa2da69aa08`

## EXP-325-DIFFSPEC

- verdict: **negative**  ·  lane 325
- run: `python3 analysis/lane_325_difference_spectrum.py`
- artifacts:
    - `analysis/lane_325_difference_spectrum.py` — sha256 `47a6cba50e6ed24b8ebff9e94272ee586ba488fca6875893bb64742b00821771`

## EXP-326-SIXCOST

- verdict: **inconclusive**  ·  lane 326
- run: `python3 analysis/lane_326_six_keys.py`
- artifacts:
    - `analysis/lane_326_six_keys.py` — sha256 `23357c7f17d95ae5ac147735a8e629f8d7eafa4f83bf3c4e16724e1c0e3b6e88`

## EXP-328-CRIB-REPRO

- verdict: **negative**  ·  lane 328
- run: `python3 analysis/lane_328_crib_align.py` (pinned as an artifact, not named in the text)
- artifacts:
    - `analysis/lane_328_crib_align.py` — sha256 `49bf4804f2ebcdc8ac3793c50996c54a8f0788e40a731fd213415b96c673c3e7`

## EXP-335-CRIB-DECODE

- verdict: **pass**  ·  lane 335
- run: `python3 analysis/lane_335_crib_decode.py`
- artifacts:
    - `analysis/lane_335_crib_decode.py` — sha256 `30087b8fb0df2db4961e4bcaa836c8077577723db48dcf6d2e60c8aef3a6cfad`

## EXP-336-VDELETE-PLANT

- verdict: **pass**  ·  lane 336
- run: `python3 analysis/lane_gpu_twooffset.py`
- artifacts:
    - `analysis/lane_gpu_twooffset.py` — sha256 `0b1b576e7a4285e721fec1de46c54e548833e61bc9b0f81732156068b9ec1699`

## EXP-336-VDELETE-RATE

- verdict: **inconclusive**  ·  lane 336
- run: **no script in this row or among its artifacts**
- artifacts:
    - `analysis/gl_vdelete.json` — sha256 `be4a47fc4b0cb73c1c2155d4231def8d049f61218631ed8609ce411ab5549585`

## EXP-337-VDELETE-GATES

- verdict: **pass**  ·  lane 337
- run: `python3 analysis/lane_gpu_twooffset.py`
- artifacts:
    - `analysis/sweep_queue.py` — sha256 `a8d5fb017209277276e0bfc58fdd8dc2f0d1f48d463d74843ac2bebce840dafe`

## EXP-340-RATE

- verdict: **pass**  ·  lane 340
- run: `python3 analysis/probe_340_rate.py`
- artifacts:
    - `analysis/lane_340_six_keys.py` — sha256 `04c3de4bbe5310125c5133962532804f84b752fe043c8cc9c448d91fcb546dd2`

## EXP-341-SIXGATE

- verdict: **pass**  ·  lane 341
- run: `python3 analysis/probe_340_power.py`
- artifacts:
    - `analysis/probe_340_power.py` — sha256 `878dadc228af9a3b9bb315b975e273bf246b1e72fc17c064f7dbf83837757457`

## EXP-342-QROBUST

- verdict: **pass**  ·  lane 342
- run: `python3 analysis/lane_342_qrobust.py`
- artifacts:
    - `analysis/lane_342_qrobust.py` — sha256 `a2a33346a908e95f07e653b8d2261786a62205f11069a71589155d3d76e75b88`

## EXP-343-SHIFTMARGIN

- verdict: **pass**  ·  lane 343
- run: `python3 analysis/probe_340_shifts.py`
- artifacts:
    - `analysis/probe_340_shifts.py` — sha256 `e122e01eb20279714a0b1dc5b10db6df2434d047b128ac986b8f8a8f3240be66`

## EXP-344-WEDGE

- verdict: **negative**  ·  lane 344
- run: `python3 analysis/repair_gl_ckpt.py`
- artifacts:
    - `analysis/repair_gl_ckpt.py` — sha256 `2a4841c4c8839aaac48ac99e026edae8eafc8346b4f22f603a37819a53d94aba`

## EXP-345-SIXCONTROL

- verdict: **pass**  ·  lane 345
- run: `python3 analysis/lane_340_six_keys.py`
- artifacts:
    - `analysis/lane_340_six_keys.py` — sha256 `04c3de4bbe5310125c5133962532804f84b752fe043c8cc9c448d91fcb546dd2`

## EXP-346-NONPROSE

- verdict: **negative**  ·  lane 346
- run: `python3 analysis/lane_173_nonprose_power.py`
- artifacts:
    - `analysis/lane_173_power.txt` — sha256 `d2df11d016c621047705e4e8025c9ebea530914e8098a3fc0705f31f84f6f737`

## EXP-347-REGISTER

- verdict: **negative**  ·  lane 347
- run: `python3 analysis/lane_347_register.py`
- artifacts:
    - `analysis/lane_347_register.py` — sha256 `8acff267122b82970a9e53cb8388c12031103e67a72ef5a5bb805fa2af1cc26f`

## EXP-348-SEVENCOST

- verdict: **inconclusive**  ·  lane 348
- run: `python3 analysis/probe_348_seven_cost.py`
- artifacts:
    - `analysis/probe_348_seven_cost.py` — sha256 `fdb329c3899203b8d51609026b3c2e93ae617d31be833719d2186e4b60681e17`

## EXP-349-PAGESWEEP

- verdict: **pass**  ·  lane 349
- run: `python3 analysis/lane_349_page_anomaly.py`
- artifacts:
    - `analysis/lane_350_page2.py` — sha256 `386bef5cdd43e89e4df65e339736d86946eecb52e32bc0accc7dbb9db32659a5`

## EXP-353-UNITS

- verdict: **pass**  ·  lane 353
- run: `python3 analysis/lane_353_page_alignment.py`
- artifacts:
    - `analysis/lane_353_page_alignment.py` — sha256 `e7e671c9bd2e5d19c6675b8fad0d812fafb93136b603c14172b63d1c1cd2886e`

## EXP-355-SKEWSCREEN

- verdict: **pass**  ·  lane 355
- run: `python3 analysis/lane_355_image_unit_sweep.py`
- artifacts:
    - `analysis/lane_356_monogram_calibration.py` — sha256 `cc3d98b45082f8ee54688151052be7d71d85413ef462ed384e455c34f3f17510`

## EXP-357-03DIVINITY

- verdict: **pass**  ·  lane 357
- run: `python3 analysis/lane_357_divinity.py`
- artifacts:
    - `analysis/lane_361_03_shifts.py` — sha256 `3559f0d2f6113649d50759e85a7562448b16e61ea7f4df5655cb341701777b1a`

## EXP-364-SKIPRULE

- verdict: **pass**  ·  lane 364
- run: `python3 analysis/lane_364_interrupters.py`
- artifacts:
    - `analysis/lane_364_interrupters.py` — sha256 `2a212c370d265428010b16ff65385047009daeb55f08151a0584e24b5ae2e77e`

## EXP-365-REALDEC

- verdict: **pass**  ·  lane 365
- run: `python3 analysis/lane_365_decoder_on_real.py`
- artifacts:
    - `analysis/lane_365_decoder_on_real.py` — sha256 `bc2f9fe7ee9782734b1a20df17d565e2b38d92ab897a79e27a6cfc426b02bdab`

## EXP-366-FPOSITIONS

- verdict: **negative**  ·  lane 366
- run: `python3 analysis/lane_366_f_positions.py`
- artifacts:
    - `analysis/lane_366_f_positions.py` — sha256 `b1747811a4ecdbf08af517d5b0d9fe4bec92ec54104629b3b9324ffca0431d8b`

## EXP-367-FIDENTITY

- verdict: **pass**  ·  lane 367
- run: `python3 analysis/lane_367_interrupter_context.py`
- artifacts:
    - `analysis/lane_367_interrupter_context.py` — sha256 `56f0ef5b433cb170639da4138cd03145d62ebf1d9c2245a3f02d4a9f529f7c48`

## EXP-368-FRATE

- verdict: **negative**  ·  lane 368
- run: `python3 analysis/lane_368_f_rate.py`
- artifacts:
    - `analysis/lane_368_f_rate.py` — sha256 `cad80150b4fba728eee385b4824503c6ed8bd22d25a1868fbe76a33a98bce4c9`

## EXP-369-RESTORE

- verdict: **pass**  ·  lane 369
- run: `python3 analysis/lane_369_restore_f.py`
- artifacts:
    - `analysis/lane_369_restore_f.py` — sha256 `3711efba57a4249cce253f8597fbc20520425547501620ccb74d11f843339479`

## EXP-370-DOUBLETS

- verdict: **pass**  ·  lane 370
- run: `python3 analysis/lane_370_bookwide_doublets.py`
- artifacts:
    - `analysis/lane_370_bookwide_doublets.py` — sha256 `35b62c0463dac3db2269ab76e71fb2b64438fe6e025f1210c7e7ec2feb568a26`

## EXP-371-QUADSCREEN

- verdict: **pass**  ·  lane 371
- run: `python3 analysis/lane_371_quadgram_screen.py`
- artifacts:
    - `analysis/lane_371_quadgram_screen.py` — sha256 `750cf1f6f6994f421906c9ecaee95fc67ecd2fdb03bca002cdbdaf72c0380503`

## EXP-373-SCREENPOWER

- verdict: **pass**  ·  lane 373
- run: `python3 analysis/qscreen.py`
- artifacts:
    - `analysis/lane_373_screen_power.py` — sha256 `3e01740d135f3adfd07dc36a89a108dd02c839361d4d62c1c4309bb41b8b89ae`

## EXP-375-REBASE

- verdict: **pass**  ·  lane 375
- run: `python3 analysis/lane_374_screen_sanity.py`
- artifacts:
    - `analysis/lane_375_pipeline_smoke.py` — sha256 `3abbce285458b7714ebf45b636ed741267046785069d0f0a35be7879da94a863`

## EXP-376-SEVENCTL

- verdict: **pass**  ·  lane 376
- run: `python3 analysis/lane_376_seven_keys.py`
- artifacts:
    - `analysis/lane_376_seven_keys.py` — sha256 `562e6303f5ce405c3ec4228bbb03245a22871a293d8578f21e0331244c1c076c`

## EXP-377-SCREENSPEED

- verdict: **pass**  ·  lane 377
- run: `python3 analysis/lane_377_screen_speed.py`
- artifacts:
    - `analysis/lane_377_screen_speed.py` — sha256 `76e280a10a8c7258e8f59f5de36e9e72036d4b7dbfca03475d2eb58282f28a11`

## EXP-378-PAYLOADPAD

- verdict: **negative**  ·  lane 378
- run: `python3 analysis/lane_378_payload_pad.py`
- artifacts:
    - `analysis/lane_378_payload_pad.py` — sha256 `c8b13ad78614c851dc1c633f6e0b0692ce8a495f72332ad6ca34094bb6cc4512`

## EXP-379-DIFFHIST

- verdict: **pass**  ·  lane 379
- run: `python3 analysis/lane_379_diff_histogram.py`
- artifacts:
    - `analysis/lane_379_diff_histogram.py` — sha256 `efac1db81792b9d3b2caa9f12108ce39d5cdacb18c4f4d9ad77cf09cf7fdf007`

## EXP-380-SHARDS

- verdict: **negative**  ·  lane 340
- run: `python3 analysis/lane_340_six_keys.py`
- artifacts:
    - `analysis/lane_379_diff_histogram.py` — sha256 `efac1db81792b9d3b2caa9f12108ce39d5cdacb18c4f4d9ad77cf09cf7fdf007`

## EXP-381-RESTART

- verdict: **negative**  ·  lane 381
- run: `python3 analysis/lane_381_restart_columns.py`
- artifacts:
    - `analysis/lane_381_restart_columns.py` — sha256 `955d7322e6f3ebb73a598985a600a21a353455e449cf91fb51b059712fafacf1`

## EXP-384-PHRASEKEYS

- verdict: **negative**  ·  lane 384
- run: `python3 analysis/lane_384_phrase_keys.py`
- artifacts:
    - `analysis/lane_384_phrase_keys.py` — sha256 `d68e6d2d53be3af9c700f943c5b4b02da4354cb4277d40948f561bedd0f55709`

## EXP-388-INTPAT

- verdict: **pass**  ·  lane 388
- run: `python3 analysis/lane_388_interrupters.py`
- artifacts:
    - `analysis/lane_388_interrupters.py` — sha256 `64b25b36193ea6f18e5050b3aba66d53cefc36457599ba41247da1d4b5557630`

## EXP-391-ATTRIB

- verdict: **pass**  ·  lane 391
- run: `python3 analysis/lane_391_attribution.py`
- artifacts:
    - `analysis/lane_391_attribution.py` — sha256 `5798ff2420493bbf07fd5ae8788213d04587583b999cfa755ecda75dba77fc5d`

## EXP-392-RESYNC

- verdict: **negative**  ·  lane 392
- run: `python3 analysis/lane_392_resync.py`
- artifacts:
    - `analysis/lane_392_resync.py` — sha256 `69198b78b85d61b7b146319b6c566fde5c0143d5eb23b918540d713a47d5ab7e`

## EXP-393-DENSITY

- verdict: **pass**  ·  lane 393
- run: `python3 analysis/lane_393_density.py`
- artifacts:
    - `analysis/lane_393_density.py` — sha256 `41ea50d165d09c7578e8333c94fe7e1f2ca9f19ff082befd0eb2295d63f72564`

## EXP-394-DRIFT

- verdict: **pass**  ·  lane 394
- run: `python3 analysis/lane_394_drift_screen.py`
- artifacts:
    - `analysis/lane_394_drift_screen.py` — sha256 `8b876e0936b47c25120fe756ba67280942d883b7823764e5e116de00c26cfd2d`

## EXP-395-FRATE

- verdict: **inconclusive**  ·  lane 395
- run: `python3 analysis/lane_395_frate.py`
- artifacts:
    - `analysis/lane_395_frate.py` — sha256 `cf79202c845e9dbfac0640ac2698019ba9e553dd145dd3028004c5d71a3a345b`

## EXP-397-CORPORAKEYS

- verdict: **negative**  ·  lane 397
- run: `python3 analysis/lane_397_corpora_keys.py`
- artifacts:
    - `analysis/lane_397_corpora_keys.py` — sha256 `196e2554db019d9e3845ce4542c137850dff69375a4736b9f5ce7dbf97f74e42`

## EXP-398-INTPOS

- verdict: **negative**  ·  lane 398
- run: `python3 analysis/lane_398_interrupter_words.py`
- artifacts:
    - `analysis/lane_398_interrupter_words.py` — sha256 `4aab118822111b8de498e40c68eb8ea54bd1ca168d877ad66051bf97a204f910`

## EXP-399-FORWARD

- verdict: **pass**  ·  lane 399
- run: `python3 analysis/lane_399_forward.py`
- artifacts:
    - `analysis/lane_399_forward.py` — sha256 `ec81fab85a3ae046503b7fb7249c431ce74603dc61b26a874ee4847aed7bff20`

## EXP-400-QUADFWD

- verdict: **pass**  ·  lane 400
- run: `python3 analysis/lane_400_quad_forward.py`
- artifacts:
    - `analysis/lane_400_quad_forward.py` — sha256 `4c3b26959cec5da32254b143ebdb8dc241702cafb52560da66bcb4f94038526c`

## EXP-401-QFSIX

- verdict: **pass**  ·  lane 401
- run: `python3 analysis/lane_401_qforward_six.py`
- artifacts:
    - `analysis/lane_401_qforward_six.py` — sha256 `bc106fdda81e3e80e4324a2f6460f8bde453d53f8a2f092a27c25b94e87c16d1`

## EXP-402-REGISTER

- verdict: **pass**  ·  lane 402
- run: `python3 analysis/lane_402_register.py`
- artifacts:
    - `analysis/lane_402_register.py` — sha256 `8b7a64f615f3b35838006cdddf1bdac8520fa83164fce5324295729a157301e5`

## EXP-403-POOL

- verdict: **pass**  ·  lane 403
- run: `python3 analysis/lane_403_pool.py`
- artifacts:
    - `analysis/lane_403_pool.py` — sha256 `3aa96107f1a4e3a20429dd99ced62d0e82370cd29540bc10491ca5d20268aff2`

## EXP-404-PHASESCREEN

- verdict: **pass**  ·  lane 404
- run: `python3 analysis/lane_404_phasescreen.py`
- artifacts:
    - `analysis/lane_404_phasescreen.py` — sha256 `a55e0185ea0b22f5cabc7d18f9513ead694cde6a30f7106d75299c5ea166be5e`

## EXP-405-TWOSTAGE

- verdict: **pass**  ·  lane 405
- run: `python3 analysis/lane_405_twostage.py`
- artifacts:
    - `analysis/lane_405_twostage.py` — sha256 `28fe001d237e585103b1f4106ca07de76fdc5d5bc2531a98fb486e0b745cd766`

## EXP-406-SCREENCOST

- verdict: **pass**  ·  lane 406
- run: `python3 analysis/lane_406_screen_cost.py`
- artifacts:
    - `analysis/lane_406_screen_cost.py` — sha256 `ba0f85f484b04a059907ff54eb75e024de3b0ebe36b215ab24d21875b6d08c7c`

## EXP-407-PSCREEN

- verdict: **pass**  ·  lane 407
- run: `python3 analysis/lane_407_pscreen.py`
- artifacts:
    - `analysis/lane_407_pscreen.py` — sha256 `19bb777ec5bc4a210f5d2ade9cfeec0665c8ba103f34fa2fb7ea9acc4288b665`

## EXP-408-PSCREENS

- verdict: **pass**  ·  lane 408
- run: `python3 analysis/lane_408_pscreen_sweep.py`
- artifacts:
    - `analysis/lane_408_pscreen_sweep.py` — sha256 `40b50e6f59fd0f7de2ab3510ebf6d198bc3eec3eaa2afd057e94a0fba6ab993a`

## EXP-409-DELETIONS

- verdict: **pass**  ·  lane 409
- run: `python3 analysis/lane_409_deletions.py`
- artifacts:
    - `analysis/lane_409_deletions.py` — sha256 `d6eb2b439a37e412a16b4422f9f118810b5d80004a7e31828d2c9ee603ae8a7c`

## EXP-410-WORDPAIRS

- verdict: **negative**  ·  lane 410
- run: `python3 analysis/lane_410_wordpairs.py`
- artifacts:
    - `analysis/lane_410_wordpairs.py` — sha256 `9aa56e654ded66fa6085b72fa32ba2adcb942ea8bf1723f3bb809500cc406cf4`

## EXP-411-REPORT

- verdict: **pass**  ·  lane 411
- run: `python3 analysis/lane_411_report.py`
- artifacts:
    - `analysis/lane_411_report.py` — sha256 `2f84697d4084d126f065a0960369d48a72e1fef3061985cb7b447dd61cb0e05a`

## EXP-412-STRADDLE

- verdict: **pass**  ·  lane 412
- run: `python3 analysis/lane_412_straddle.py`
- artifacts:
    - `analysis/lane_412_straddle.py` — sha256 `50f1de641a621690cc847b80214ab3848f0949c4b772f1e736b4bc1736647705`

## EXP-414-SPANS

- verdict: **pass**  ·  lane 414
- run: `python3 analysis/lane_413_orderstats.py`
- artifacts:
    - `analysis/lane_414_spans.py` — sha256 `7f19f31f0a4504b5d126112f0d38d684cbd3ce7ec1d0a617bb7cce514ebb226e`

## EXP-415-CRIBS

- verdict: **negative**  ·  lane 415
- run: `python3 analysis/lane_415_cribdrag.py`
- artifacts:
    - `analysis/lane_415_cribdrag.py` — sha256 `2a8777a367eaac5caf7276731a2fdf5c1143021a8be0bbb11847f891ce7e968f`

## EXP-416-SELFCRIBS

- verdict: **negative**  ·  lane 416
- run: `python3 analysis/lane_416_selfcribs.py`
- artifacts:
    - `analysis/lane_416_selfcribs.py` — sha256 `921b35147eb9f958bc906f8c36cc8bfa87ad750f92a7cf81379c2623a3b2fb35`

## EXP-417-CSCREEN

- verdict: **pass**  ·  lane 417
- run: `python3 analysis/cscreen.py`
- artifacts:
    - `analysis/bench_coarse3.py` — sha256 `552ca2f55bea0076a8d29055a0a4b4faca090107e3f476091eb99eacbd03842b`

## EXP-418-PLANT

- verdict: **pass**  ·  lane 418
- run: `python3 analysis/cscreen.py`
- artifacts:
    - `analysis/lane_417_page999_shard99.json` — sha256 `0acd2be3010854a816deb11069d622c5455c4892069e5eb14b78090c838fb42f`

## EXP-419-ROTREPAIR

- verdict: **pass**  ·  lane 419
- run: `python3 analysis/lane_420_identify.py`
- artifacts:
    - `analysis/repair.py` — sha256 `6484b042ed2813b808800d88f6a3d6d3dbe7befd0b750217c3dd0d0a92ff6812`

## EXP-420-IDENTIFY

- verdict: **pass**  ·  lane 420
- run: `python3 analysis/lane_420_identify.py`
- artifacts:
    - `analysis/lane_420_identify.json` — sha256 `6f75525ce24422c5127312d62a22b575b97db27a4fdbf474e5a4fe2550298143`

## EXP-421-JOINT

- verdict: **pass**  ·  lane 421
- run: `python3 analysis/lane_421_joint.py`
- artifacts:
    - `analysis/lane_421_joint.py` — sha256 `2977d8de128e0de05ba745ebeb3281f3710ad37099bd1c3aa851a7dac03dada5`

## EXP-422-CALIBRATION

- verdict: **pass**  ·  lane 422
- run: `python3 analysis/lane_422_page_table.py`
- artifacts:
    - `analysis/lane_422_page_table.json` — sha256 `67b3712358866c6875e89e2972f36cde615980a430a2e3bf03577f5d9c3c13ee`
    - `analysis/lane_422_page_table_snapshot.json` — sha256 `67b3712358866c6875e89e2972f36cde615980a430a2e3bf03577f5d9c3c13ee`

## EXP-423-POWER

- verdict: **pass**  ·  lane 423
- run: `python3 analysis/lane_423_power.py`
- artifacts:
    - `analysis/lane_423_power.json` — sha256 `e31ff3d784a5f7b2e9610c5734f6e37372ddea5a324135422f361a2036c38a7a`

## EXP-424-WINDOWLADDER

- verdict: **pass**  ·  lane 423
- run: `python3 analysis/lane_423_power.py`
- artifacts:
    - `analysis/lane_423_power.json` — sha256 `e31ff3d784a5f7b2e9610c5734f6e37372ddea5a324135422f361a2036c38a7a`

## EXP-426-EXTREMAL

- verdict: **pass**  ·  lane 426
- run: `python3 analysis/lane_426_extremal.py`
- artifacts:
    - `analysis/lane_426_extremal.py` — sha256 `b601bb0cf00bdc0d925904d52190c058e3f6cd92dc9788d4b7bb41a7c48a9baa`

## EXP-427-WINDOWPOWER

- verdict: **negative**  ·  lane 427
- run: `python3 analysis/lane_427_windowpower.py`
- artifacts:
    - `analysis/lane_427_windowpower.json` — sha256 `0c3cb59edbd3eba5de592c512303a6c5bd68fa7f7571fd6c469f18cb94cf1ca7`

## EXP-428-MINAGG

- verdict: **negative**  ·  lane 428
- run: `python3 analysis/lane_428_minagg.py`
- artifacts:
    - `analysis/lane_428_minagg.json` — sha256 `db234bef14e7d59ac0ed684c245bc57feeda89d6747ad92d1b63ad865324719f`

## EXP-429-POOLLEXICAL

- verdict: **pass**  ·  lane 429
- run: `python3 analysis/lane_429_pool_lexical.py`
- artifacts:
    - `analysis/lane_429_pool_lexical.json` — sha256 `4d9eda057155f797bda19d666ead79866951556c11bb1acbd80eb985c477d1e2`

## EXP-430-PATHPHASE

- verdict: **inconclusive**  ·  lane 430
- run: `python3 analysis/lane_430_path.py`
- artifacts:
    - `analysis/lane_430b_slack.json` — sha256 `2bae035ea607c8dcd73e5677b4c7ce398cefff169af2a016feb7868d20344581`

## EXP-431-WORDKEYS

- verdict: **negative**  ·  lane 431
- run: `python3 analysis/lane_431_words.py`
- artifacts:
    - `analysis/lane_431_words.json` — sha256 `ecf4cdf640dae5a8482ac9aec7e814c70d102a5c5d0e9acbdc175628c01b825f`

## EXP-433-CONSENSUS

- verdict: **negative**  ·  lane 433
- run: `python3 analysis/lane_433_consensus.py`
- artifacts:
    - `analysis/lane_433_consensus.json` — sha256 `e9ab8a751465604158bdc3370dd918e575f86e48d3596a9901fda003e0b722c3`

## EXP-434-MONOTONE

- verdict: **inconclusive**  ·  lane 434
- run: `python3 analysis/lane_434_monotone.py`
- artifacts:
    - `analysis/lane_434_monotone.json` — sha256 `8a72f02414590294919ce21bbca2bdf024f4e91da8e298662f8ff5fda4e41313`

## EXP-435-CAMPAIGN

- verdict: **negative**  ·  lane 417
- run: `python3 analysis/lane_422_page_table.py`
- artifacts:
    - `analysis/lane_422_page_table.json` — sha256 `67b3712358866c6875e89e2972f36cde615980a430a2e3bf03577f5d9c3c13ee`

## EXP-436-JOINS

- verdict: **negative**  ·  lane 435
- run: `python3 analysis/lane_435_joins.py`
- artifacts:
    - `analysis/lane_435_joins.json` — sha256 `b62c47e00fbebd3e960c13ac83dd0628bb4d2fcf64557ebf64f999180f5a8167`

## EXP-437-CLIMB

- verdict: **negative**  ·  lane 437
- run: `python3 analysis/lane_437_climb.py`
- artifacts:
    - `analysis/lane_437_climb.json` — sha256 `d81f97cec3769ca51da2a0a51cf854ca12799f6e6bc543a0536150b0e8e9cbcc`

## EXP-438-CORPUSCLIMB

- verdict: **pass**  ·  lane 438
- run: `python3 analysis/lane_438_climb_corpus.py`
- artifacts:
    - `analysis/lane_438_climb_corpus.json` — sha256 `7f42d982b30660775d53a26ce66472ef74d48d6dcbde07b1d43822fa354a17dd`

## EXP-439-CORPUSCLIMB2

- verdict: **pass**  ·  lane 438
- run: `python3 analysis/lane_439_deep55.py`
- artifacts:
    - `analysis/lane_438_climb_corpus.json` — sha256 `7f42d982b30660775d53a26ce66472ef74d48d6dcbde07b1d43822fa354a17dd`

## EXP-440-WINDOWLEN

- verdict: **negative**  ·  lane 440
- run: `python3 analysis/lane_440_windowlen.py`
- artifacts:
    - `analysis/lane_440_windowlen.json` — sha256 `c3bfb3e344b49f0636227b58af4d570146018d3c97189bd5d4664ccfd6d1976f`

## EXP-441-W8CLIMB

- verdict: **negative**  ·  lane 441
- run: `python3 analysis/lane_441_climb_w8.py`
- artifacts:
    - `analysis/lane_441_climb_w8.json` — sha256 `9b88e7864b283969b8c5a7593bc55ab97645a0343322e97a2137e1e5cc0b02c7`

## EXP-442-LEN5-CORPUS

- verdict: **negative**  ·  lane 432
- run: `python3 analysis/lane_432_len5.py`
- artifacts:
    - `analysis/lane_432_len5.json` — sha256 `b5ca1b26623445a5d0938dcb3e757cefb8f1d630ba63ae61fe78980072b571d1`

## EXP-443-LEDGER-CLEAN

- verdict: **pass**  ·  lane 443
- run: `python3 analysis/amend_055.py`
- artifacts:
    - `analysis/map-ledger.jsonl` — sha256 `6a1b629864914d4b…`

## EXP-444-ALPHABET-COLLAPSE

- verdict: **pass**  ·  lane 449
- run: **no script in this row or among its artifacts**
- artifacts:
    - `analysis/lane_449_collapse.json` — sha256 `b35e908ce9e925fec096db5921044f5aae5e512dc20497a32c23aabe2194f0d0`

## EXP-445-UNIGRAM-LONGKEY

- verdict: **negative**  ·  lane 450
- run: **no script in this row or among its artifacts**
- artifacts:
    - `analysis/lane_450_unigram_key.json` — sha256 `830769c12c9c9f3a58333f647e21c442c2ad9b2fb0aec30cf95c9968c967d3de`

## EXP-446-SHARED-KEY-EM

- verdict: **negative**  ·  lane 451
- run: **no script in this row or among its artifacts**
- artifacts:
    - `analysis/lane_451d_null.json` — sha256 `037f950e81620bb837f0e80d0315bc2ce42e8dca8b98eb217fa4d3153fcb475c`

## EXP-447-SHARED-KEY-MID

- verdict: **negative**  ·  lane 452
- run: **no script in this row or among its artifacts**
- artifacts:
    - `analysis/lane_452c_corpus.json` — sha256 `6cd6ea41f15dfe8068e78ea151e76ee7457fc65a018eecb45adb4717323857ba`

## EXP-448-ALIGNED-KEY

- verdict: **negative**  ·  lane 454
- run: **no script in this row or among its artifacts**
- artifacts:
    - `analysis/lane_454_aligned_key.json` — sha256 `72179f6d508ba036d7cefba593aa75b9fadfcf9f7fb3d84fa9b329ce123cc135`

## EXP-449-BIGRAM-PHASE

- verdict: **negative**  ·  lane 453
- run: **no script in this row or among its artifacts**
- artifacts:
    - `analysis/lane_453_bigram_phase.json` — sha256 `5c6dbf7babbb59666789f6aebf767e635e97121ebaed6338384be30658d9da1b`

## EXP-450-SMALL-OFFSET-KEY

- verdict: **negative**  ·  lane 455
- run: **no script in this row or among its artifacts**
- artifacts:
    - `analysis/lane_455_small_offset.json` — sha256 `e7a31323f863aed898a644094aac46378106b07da60936f36bfd2f7b5f1e3378`

## EXP-451-LINEAR-FILTER

- verdict: **negative**  ·  lane 456
- run: **no script in this row or among its artifacts**
- artifacts:
    - `analysis/lane_456_linear_filter.json` — sha256 `e99787ecdfb5bea1001cbfe1e88d8cc3a503932e1e8fc5407090ad5fd5bb829b`

## EXP-452-MIXED-FEEDBACK

- verdict: **negative**  ·  lane 457
- run: **no script in this row or among its artifacts**
- artifacts:
    - `analysis/lane_457_mixed_feedback.json` — sha256 `5a8104d63aa60682910ff80c6302c6ec4f38a7e6154f7ebf609177d366c72d1b`

## EXP-453-PAGE65-NULL

- verdict: **negative**  ·  lane 458
- run: **no script in this row or among its artifacts**
- artifacts:
    - `analysis/lane_458_page65_null.json` — sha256 `78a45eca8cb57d8df8ba583ff0a742b9a3d0351fbba57bdb0f552732475f8ae7`

## EXP-454-SHORT-PAGE-STRUCTURE

- verdict: **negative**  ·  lane 459
- run: **no script in this row or among its artifacts**
- artifacts:
    - `analysis/lane_459_structure_null.json` — sha256 `ee7d6169948858bc9b805c7bc748a2dea793674b6f2c8f1070e6b7a2682b0012`

## EXP-455-ORDER4-FILTER

- verdict: **pass**  ·  lane 460
- run: **no script in this row or among its artifacts**
- artifacts:
    - `analysis/lane_460_order4_filter.json` — sha256 `94cf68895618af5751e3c754a93ed2966e28811f4aa7527622329733dc0891e8`

## EXP-456-POOL-REGISTER

- verdict: **negative**  ·  lane 461
- run: **no script in this row or among its artifacts**
- artifacts:
    - `analysis/lane_461_pool_register.json` — sha256 `d48a8212dc0a410bf75a3dd99c9c6ecd6f93a177392ffdaa416df3c4b3284670`

## EXP-457-TRANSPOSITION-DETECTOR

- verdict: **negative**  ·  lane 462
- run: **no script in this row or among its artifacts**
- artifacts:
    - `analysis/lane_462_freq_match.json` — sha256 `20b0af39af203c46509a3eaa129147567f4e281724ccb88e0114e658daf8703b`

## EXP-458-TRANSPOSITION-SEARCH

- verdict: **negative**  ·  lane 463
- run: **no script in this row or among its artifacts**
- artifacts:
    - `analysis/lane_463_transposition_search.json` — sha256 `980f3224189d83b1bb822bc084d1030400854afcdc0ed14630445efd627edb32`

## EXP-459-TRANSPOSITION-LAGS

- verdict: **pass**  ·  lane 464
- run: **no script in this row or among its artifacts**
- artifacts:
    - `analysis/lane_465_transposition_refined.json` — sha256 `850840208f573f677e103dde1985e35145e9c6b3e8155a1bb71fc2986297aff8`

## EXP-460-ORDER4-CORPUS

- verdict: **negative**  ·  lane 460
- run: **no script in this row or among its artifacts**
- artifacts:
    - `analysis/lane_460_order4_filter.json` — sha256 `94cf68895618af5751e3c754a93ed2966e28811f4aa7527622329733dc0891e8`

## EXP-461-ROUTE-TRANSPOSITIONS

- verdict: **negative**  ·  lane 466
- run: **no script in this row or among its artifacts**
- artifacts:
    - `analysis/lane_466_route_transpositions.json` — sha256 `1330666fc2cb38cba8fd0e0389109803c54032f9f4efac2d23747f1fceb01a44`

## EXP-462-PERIOD20-POWER

- verdict: **negative**  ·  lane 467
- run: **no script in this row or among its artifacts**
- artifacts:
    - `analysis/lane_467_period20.json` — sha256 `194f7dc1c7a663cea62555444a63c2e142f1df80fa60d8e9d375b24d390a2655`

## EXP-463-SEGMENT-IOC

- verdict: **negative**  ·  lane 468
- run: **no script in this row or among its artifacts**
- artifacts:
    - `analysis/lane_468_segment_ioc.json` — sha256 `08841d1168f929b8e69e57aa41eb0db5fa9d8212a6ede8064d8eb370b2a59950`

## EXP-464-TRANSPOSITION-345

- verdict: **negative**  ·  lane 469
- run: **no script in this row or among its artifacts**
- artifacts:
    - `analysis/lane_469_widths345.json` — sha256 `0122d21c41ca5666650ac91c1d01ca8968fdec985277e4fe32489287471266ca`

## EXP-465-FIXTURE-AUDIT

- verdict: **pass**  ·  lane 470
- run: **no script in this row or among its artifacts**
- artifacts:
    - `analysis/lane_470_fixture_audit_snapshot.json` — sha256 `fa45eca99ff002b9a07ebc71d66d0ab311f22eb352140663016be150169f4151`

## EXP-466-DROP-MARGIN

- verdict: **pass**  ·  lane 471
- run: **no script in this row or among its artifacts**
- artifacts:
    - `analysis/lane_471_drop_margin_snapshot.json` — sha256 `00557127a40a200ea29b3664cfdb41761953891b3dc22fc834116a03a5556554`

## EXP-467-SCREEN-LADDER

- verdict: **pass**  ·  lane 472
- run: **no script in this row or among its artifacts**
- artifacts:
    - `analysis/lane_472_screen_ladder.json` — sha256 `057eeb2cf4dd3fdcb6a4c287d8f29ea7101c981c06935fc278fdb316083d78f1`

## EXP-468-PATH8-CORPUS

- verdict: **negative**  ·  lane 473
- run: **no script in this row or among its artifacts**
- artifacts:
    - `analysis/lane_473_path8_corpus.json` — sha256 `5f0ffa1e25f911c6bce7905fd8c5519ec837ef576273488ab9838cd6138557c5`

## EXP-469-CANDIDATE-NULLS

- verdict: **negative**  ·  lane 474
- run: **no script in this row or among its artifacts**
- artifacts:
    - `analysis/lane_474_candidate_nulls.json` — sha256 `e07ac3f53a45e7565de231cd2652d63682318f425d8d99546da3765967ea572f`

## EXP-470-PATH8-LENGTHS

- verdict: **negative**  ·  lane 475
- run: **no script in this row or among its artifacts**
- artifacts:
    - `analysis/lane_475_path8_lengths.json` — sha256 `c7f5dd4705d45bf4cdd16cd8208560381b0c69b37091a6eaa9e538c28dbff8ed`

## EXP-471-LENGTH-CANDIDATES

- verdict: **negative**  ·  lane 476
- run: **no script in this row or among its artifacts**
- artifacts:
    - `analysis/lane_476_length_candidates.json` — sha256 `f3d77146676a0144b2ab8bda07093da108f70ab5389bc237f03f28629748441a`

## EXP-472-DRIFT-DECODE

- verdict: **pass**  ·  lane 477
- run: **no script in this row or among its artifacts**
- artifacts:
    - `analysis/lane_477_drift_decode.json` — sha256 `e75dcccc1640f750a58d83b407da0ed5e17f70bad69cda0e6871d02f515774ba`

## EXP-473-DRIFT-PRIOR

- verdict: **inconclusive**  ·  lane 477b
- run: **no script in this row or among its artifacts**
- artifacts:
    - `analysis/lane_477b_drift_prior.json` — sha256 `27bee8b4db2fbf57872d1f9d971b74d3cf6b10062791474bbd45fcae3af35042`

## EXP-474-DRIFT-GAIN

- verdict: **negative**  ·  lane 478
- run: **no script in this row or among its artifacts**
- artifacts:
    - `analysis/lane_478_drift_gain.json` — sha256 `b0993745a4613af259d3680886ef792297b9db7570be0bda9e0e3e20ccf66ab0`

## EXP-475-DP-OBJECTIVE

- verdict: **pass**  ·  lane 479
- run: **no script in this row or among its artifacts**
- artifacts:
    - `analysis/lane_479_dp_objective.json` — sha256 `bd79cec77c82ca7ed11359cd8df805672516cc45cd80400ac56908163698fc29`

## EXP-476-DP-RESTARTS

- verdict: **pass**  ·  lane 479b
- run: **no script in this row or among its artifacts**
- artifacts:
    - `analysis/lane_479b_restarts.json` — sha256 `cce35edde19fed769f87cda030304de37c15096015b8c5a097d140fd0530ae4f`

## EXP-477-REAL-CONTROL

- verdict: **pass**  ·  lane 481
- run: **no script in this row or among its artifacts**
- artifacts:
    - `analysis/lane_481_real_control.json` — sha256 `370d2105c5b80acc9167284c74ba70777141c6be0e190d3f17f69cba39545198`

## EXP-478-CHANNEL-SPLIT

- verdict: **pass**  ·  lane 482
- run: **no script in this row or among its artifacts**
- artifacts:
    - `analysis/lane_482_zero_step.json` — sha256 `120388ebe342103fc1688e741d7ba3a5a186b31bdd3153e036b011c6576a2dc7`

## EXP-479-OBJECTIVE-MARGIN

- verdict: **pass**  ·  lane 483
- run: **no script in this row or among its artifacts**
- artifacts:
    - `analysis/lane_483_objective_margin.json` — sha256 `5d8a3c186870cf29ac345f0eb5b7eecc24365ec7b4a43b228a450721d072d285`

## EXP-480-ZERO-CORPUS

- verdict: **negative**  ·  lane 484
- run: **no script in this row or among its artifacts**
- artifacts:
    - `analysis/lane_484_zero_corpus.json` — sha256 `a2f696b69ac38a2b3ca66e01a7fefc5fa708db256321e4baaacb02d1d7376da7`

## EXP-481-LONG-KEYS

- verdict: **inconclusive**  ·  lane 486
- run: **no script in this row or among its artifacts**
- artifacts:
    - `analysis/lane_486_long_keys.json` — sha256 `2ccb6d384df02415aea3fa93c639d8576d2eb67f9ec542856062149c353e2133`

## EXP-482-CLIMB-POWER

- verdict: **pass**  ·  lane 486b
- run: **no script in this row or among its artifacts**
- artifacts:
    - `analysis/lane_486b_power.json` — sha256 `08f9519d00dc0834ae82e6be7bce18921d4bcf9fed28e9729114c5a284a417b4`

## EXP-483-THIRTEEN-POWERED

- verdict: **negative**  ·  lane 487
- run: **no script in this row or among its artifacts**
- artifacts:
    - `analysis/lane_487_thirteen.json` — sha256 `ff30de400a1f70de5bc4881480f59d03501c2063b4dd3bdea6ab0c37602ca1a1`

## EXP-484-SIXTEEN

- verdict: **pass**  ·  lane 488
- run: **no script in this row or among its artifacts**
- artifacts:
    - `analysis/lane_488_sixteen.json` — sha256 `104a80319c3c115da438fd56d3f33d9cc980ebfd3f3bbbed4c3d81c1aa3f3c10`

## EXP-485-BLOCK-CONSENSUS

- verdict: **negative**  ·  lane 490
- run: **no script in this row or among its artifacts**
- artifacts:
    - `analysis/lane_490_consensus_blocks.json` — sha256 `7f685934ba782a5d80373eb055451514833d38ca467e09411e7d6a90fa67cb91`

## EXP-486-SKIP-STRUCTURE

- verdict: **pass**  ·  lane 491
- run: **no script in this row or among its artifacts**
- artifacts:
    - `analysis/lane_491_skip_structure.json` — sha256 `cfab243b8f531eee3cde7d7531ed283c9173d68986991dc6bc38701526116ee8`

## EXP-487-FBARE

- verdict: **pass**  ·  lane 492
- run: **no script in this row or among its artifacts**
- artifacts:
    - `analysis/lane_492_fbare.json` — sha256 `59e306e67a85a40feed7695112e9bb8af0dad7243eee8d3f6d8f755b1cb793e3`

## EXP-488-FBARE-MARGIN

- verdict: **pass**  ·  lane 493
- run: **no script in this row or among its artifacts**
- artifacts:
    - `analysis/lane_493_fbare_margin.json` — sha256 `7e6f4d96eaa7715fe52179db74a1e253819779f92b60df40be1c22b92a7b17c7`

## EXP-489-FBARE-CORPUS

- verdict: **negative**  ·  lane 494
- run: **no script in this row or among its artifacts**
- artifacts:
    - `analysis/lane_494_fbare_corpus.json` — sha256 `b3fb0b1548047ac10a95b2f39cac4911c411c9c2786223d61422e4992b7ad75d`

## EXP-490-F-RULE

- verdict: **pass**  ·  lane 495
- run: **no script in this row or among its artifacts**
- artifacts:
    - `analysis/lane_495_frule.json` — sha256 `b1c5e146487a75aff9f0ae604c4280b5e8a44f1c3953efcdb7c5173e29380f19`

## EXP-491-SWEEP-COMPLETE

- verdict: **negative**  ·  lane 417
- run: **no script in this row or among its artifacts**
- artifacts:
    - `analysis/lane_417_page67_shard0.json` — sha256 `d6eb9bf0537fdc372fba54703c21ec32d2ba7437d1f3a9e82f15d4028cfb9722`

## EXP-492-FBARE-LENGTHS

- verdict: **negative**  ·  lane 496
- run: **no script in this row or among its artifacts**
- artifacts:
    - `analysis/lane_496_fbare_lengths.json` — sha256 `900b4fa37138442714464ba91c1ad871b183214e25bcc394961fbee562e3de5a`

## EXP-493-PIPELINE-PLANT

- verdict: **pass**  ·  lane 497
- run: **no script in this row or among its artifacts**
- artifacts:
    - `analysis/lane_497_pipeline_plant.json` — sha256 `6cec549dc36c2f03e3d2780d7413bed6b8e2570d1cb6065d71eb5d63c2059084`

## EXP-494-POWER-GAPS

- verdict: **pass**  ·  lane 498
- run: **no script in this row or among its artifacts**
- artifacts:
    - `analysis/lane_498_power_gaps.json` — sha256 `160f3fc6d4e613de83b5a20b0fdc69f6c965bd0f0b8350128be48cf62bac55f1`

## EXP-495-PUBLISHED

- verdict: **pass**  ·  lane 500
- run: **no script in this row or among its artifacts**
- artifacts:
    - `analysis/lane_500_published.json` — sha256 `159c58335c67686885143ce3cd8b229f303f052f430727bec30f5e5133096dae`

## EXP-496-POOL-RERANK

- verdict: **negative**  ·  lane 501
- run: **no script in this row or among its artifacts**
- artifacts:
    - `analysis/lane_501_pool_rerank.json` — sha256 `d9d423895d093df9f86045c44b1d14090ee45fa83a3d4851df6ad8e925084d93`

## EXP-497-GAPS-CORPUS

- verdict: **negative**  ·  lane 499
- run: **no script in this row or among its artifacts**
- artifacts:
    - `analysis/lane_499_gaps_corpus.json` — sha256 `6fa4f6373637ff1296c714cb481611c751cdba2f7bc6ec89b216d2bfc27cfec7`

## EXP-498-SIXTEEN-CORPUS

- verdict: **negative**  ·  lane 489
- run: **no script in this row or among its artifacts**
- artifacts:
    - `analysis/lane_489_sixteen_corpus.json` — sha256 `0f5f7c17715eef72500481ff05cca2cea62f982b3dbbdb8d30d7147b6cc43bd0`

## EXP-499-SWEEP-RESUME

- verdict: **inconclusive**  ·  lane 502
- run: `python3 analysis/sweep_queue.py`
- artifacts:
    - `analysis/gl_vdelete.json` — sha256 `be4a47fc4b0cb73c1c2155d4231def8d049f61218631ed8609ce411ab5549585`

## EXP-500-EM-CLIMB

- verdict: **pass**  ·  lane 503
- run: **no script in this row or among its artifacts**
- artifacts:
    - `analysis/lane_503_em_climb.json` — sha256 `98956f95895a983d282ff13f2ec8ae56d3ea13632ec858a9dbdf57cdc5e43e8c`

## EXP-501-HYBRID

- verdict: **pass**  ·  lane 503
- run: **no script in this row or among its artifacts**
- artifacts:
    - `analysis/lane_503d_hybrid.json` — sha256 `ff1d9300fa495fe6f4032cc4d52d6f7e2ff82803224a495cb79ed3610e56223e`

## EXP-502-SELFKEY

- verdict: **negative**  ·  lane 504
- run: **no script in this row or among its artifacts**
- artifacts:
    - `analysis/lane_504_selfkey.json` — sha256 `8d50ed7f3b4fdf93475f5b1923a4216b9904c668317b24251d7215f0d1e9c951`

## EXP-503-REGISTER

- verdict: **negative**  ·  lane 505
- run: **no script in this row or among its artifacts**
- artifacts:
    - `analysis/lane_505_register.json` — sha256 `88b963e96ab9a4db064fe1a413c4c2192a74f9eb7c4e4d97d3850aa0e3331416`

## EXP-504-REACH-17

- verdict: **pass**  ·  lane 503
- run: **no script in this row or among its artifacts**
- artifacts:
    - `analysis/lane_503_em_climb.json` — sha256 `98956f95895a983d282ff13f2ec8ae56d3ea13632ec858a9dbdf57cdc5e43e8c`

## EXP-505-NEARMISS

- verdict: **negative**  ·  lane 507
- run: **no script in this row or among its artifacts**
- artifacts:
    - `analysis/lane_507_wordscreen.json` — sha256 `bc551fd4b9b3a10b7f9e1d96627412f81208b465b5fb21499a6128d49c34bbe9`

## EXP-506-GAPS-READ

- verdict: **negative**  ·  lane 503
- run: **no script in this row or among its artifacts**
- artifacts:
    - `analysis/lane_503_corpus.json` — sha256 `be23dc4a89e74a4b0fcbc2c3077c1ad6f336521efd7bff8d30fda6d7c5b8980d`

## EXP-507-ALIGN-SOLVED

- verdict: **pass**  ·  lane 508
- run: **no script in this row or among its artifacts**
- artifacts:
    - `analysis/lane_508_skip_rule.json` — sha256 `7f0e4a20376c6c88135790dafd1705b1f92c7882779cbef2896834c739f1d91b`

## EXP-508-DOUBLETS

- verdict: **pass**  ·  lane 509
- run: **no script in this row or among its artifacts**
- artifacts:
    - `analysis/lane_509_doublets.json` — sha256 `3a2a7ee6ed19d8b59da3862617f538d341dfdca6a7a2886dfad2b73ccc584a2c`

## EXP-509-DETERMINISTIC

- verdict: **negative**  ·  lane 510
- run: **no script in this row or among its artifacts**
- artifacts:
    - `analysis/lane_510_gated.json` — sha256 `b39933693e964f4b8b29ec8e8284e0f9ac1b3c336fefaf1a5a90ea7fbd1cf754`

## EXP-510-GATED-SEARCH

- verdict: **negative**  ·  lane 511
- run: **no script in this row or among its artifacts**
- artifacts:
    - `analysis/lane_511_gated_search.json` — sha256 `859b934755842d630e5a2fa0304135653f921e71bca5e390352f6bbf0de71852`

## EXP-511-PAYLOAD-CRIB

- verdict: **negative**  ·  lane 512
- run: `python3 analysis/lane_512b_payload_stability.py` (pinned as an artifact, not named in the text)
- artifacts:
    - `analysis/lane_512b_payload_stability.py` — sha256 `bf3fd6a27a35ff21cbfe27bf59813f83272436ffd2b339f9070c73eb53b7b367`

## EXP-512-GATE-FIXTURE

- verdict: **negative**  ·  lane 513
- run: `python3 analysis/lane_513_gate_fixture.py` (pinned as an artifact, not named in the text)
- artifacts:
    - `analysis/lane_513_gate_fixture.py` — sha256 `ee62393f69bdca6ff63ac295c1c9dcf18623d1ab2c52fc6d48f61c8ba5c342a3`

## EXP-513-REPAIR-HMM

- verdict: **inconclusive**  ·  lane 514
- run: **no script in this row or among its artifacts**
- artifacts:
    - `analysis/lane_514_repair_hmm.json` — sha256 `ead2c12dfc533829d5a4871638a5dbc29cacbdbc3ffe4b4f7b431411c181f902`

## EXP-514-REPAIR-INVERTED

- verdict: **pass**  ·  lane 514
- run: **no script in this row or among its artifacts**
- artifacts:
    - `analysis/lane_514_repair_hmm.json` — sha256 `ead2c12dfc533829d5a4871638a5dbc29cacbdbc3ffe4b4f7b431411c181f902`

## EXP-515-REPAIR-SEARCH

- verdict: **pass**  ·  lane 515
- run: `python3 analysis/lane_515_repair_search.py` (pinned as an artifact, not named in the text)
- artifacts:
    - `analysis/lane_515_repair_search.py` — sha256 `91855041a35faad8d889b61f195395f51c6cf7cdded88b7711333cb920a3fab9`

## EXP-516-COINCIDENCE

- verdict: **negative**  ·  lane 516
- run: **no script in this row or among its artifacts**
- artifacts:
    - `analysis/lane_516_coincidence.json` — sha256 `0863ee6cef41959f0c81edfcb57efdd431b66d0c74e12ba5138cefa684ea3b5d`

## EXP-517-MATCHED-NULL

- verdict: **pass**  ·  lane 517
- run: **no script in this row or among its artifacts**
- artifacts:
    - `analysis/lane_517_matched_null.json` — sha256 `6d47d52f1140f69ee87adedada8902c745e20e337217da47f4acd371fcbf7c83`

## EXP-518-RETENTION

- verdict: **pass**  ·  lane 518
- run: **no script in this row or among its artifacts**
- artifacts:
    - `analysis/lane_518_retention.json` — sha256 `0dbb4c910e8f16a9cfb104fdd278ba7925f0786338d914e2c43586a755b1ad3c`

## EXP-519-STREAM-REPAIR

- verdict: **inconclusive**  ·  lane 519
- run: `python3 analysis/lane_519_stream_repair.py` (pinned as an artifact, not named in the text)
- artifacts:
    - `analysis/lane_519_stream_repair.py` — sha256 `98e8278c881a1f8126d4339fa8ce91f048d4fc785bf2fb8d677a6b9911de5de1`

## EXP-519B-PACKING

- verdict: **pass**  ·  lane 519b
- run: `python3 analysis/lane_519b_stream.py` (pinned as an artifact, not named in the text)
- artifacts:
    - `analysis/lane_519b_stream.py` — sha256 `353668daa2a47bdd0d808eac048ea0647744ccfaf0cd7687f5056bc0fefa7e0c`

## EXP-520-ANSI

- verdict: **negative**  ·  lane 520
- run: **no script in this row or among its artifacts**
- artifacts:
    - `analysis/lane_520_families.json` — sha256 `6a6603c2fe5146efa6f58a1f0757772d77de1e0edf679d53172b21d2ab557b24`

## EXP-520-GRID648

- verdict: **negative**  ·  lane 520
- run: **no script in this row or among its artifacts**
- artifacts:
    - `analysis/lane_520_families.json` — sha256 `6a6603c2fe5146efa6f58a1f0757772d77de1e0edf679d53172b21d2ab557b24`

## EXP-520-STREAM-REPAIR-2

- verdict: **pass**  ·  lane 519
- run: `python3 analysis/lane_519b_stream.py` (pinned as an artifact, not named in the text)
- artifacts:
    - `analysis/lane_519b_stream.py` — sha256 `353668daa2a47bdd0d808eac048ea0647744ccfaf0cd7687f5056bc0fefa7e0c`

## EXP-521-STREAM-ORDER

- verdict: **pass**  ·  lane 519c
- run: **no script in this row or among its artifacts**
- artifacts:
    - `analysis/lane_519c_diag.json` — sha256 `b115ccbf324bb0095f59489bcf10ddf9bf518ddb92132fe337f5f70f8e74b570`

## EXP-522-STREAM-EXACT

- verdict: **pass**  ·  lane 519b
- run: **no script in this row or among its artifacts**
- artifacts:
    - `analysis/lane_519b_stream.json` — sha256 `9771934d87048927ebcebf48aaa9523257782b5d2dc6cb1229df4f98946a951e`

## EXP-523-PERIODIC-CLEAN

- verdict: **pass**  ·  lane 519e
- run: **no script in this row or among its artifacts**
- artifacts:
    - `analysis/lane_519e_diag.json` — sha256 `428c20a086398e8da5e5028b4caaf5dbff5c93a2695b1fca788f2290920ab439`

## EXP-524-FAMILY-FIDELITY

- verdict: **pass**  ·  lane 520b
- run: `python3 analysis/seed_sweep/ref.py`
- artifacts:
    - `analysis/lane_520b_familycheck.json` — sha256 `b81c2b5bb61e008c5978b6e2c770537e7c85b43fc0a3caf94e116df171f5e342`

## EXP-525-STREAM-POWER

- verdict: **pass**  ·  lane 520
- run: **no script in this row or among its artifacts**
- artifacts:
    - `analysis/lane_520_families.json` — sha256 `6a6603c2fe5146efa6f58a1f0757772d77de1e0edf679d53172b21d2ab557b24`

## EXP-526-PRIOR-CALIBRATION

- verdict: **pass**  ·  lane 522
- run: **no script in this row or among its artifacts**
- artifacts:
    - `analysis/lane_522_prior.json` — sha256 `6e8fb4a940047200b09e512c6d7352e7e4c6c21d800d78ae4f79c9a9e9c94dda`

## EXP-527-C2-REPRODUCED

- verdict: **pass**  ·  lane 523
- run: **no script in this row or among its artifacts**
- artifacts:
    - `docs/UPSTREAM-SYNC-2026-12-13.md` — sha256 `57a0f6050bb1cb2ec98bc015bf880dd70b260b487274f6ced3b33439a0fcb285`

## EXP-528-PAGE-SCREEN

- verdict: **negative**  ·  lane 523
- run: **no script in this row or among its artifacts**
- artifacts:
    - `analysis/lane_523_pagescreen.json` — sha256 `ad025b06acb9eeee25f49e707c9bf8021cf5a7bbca6b4c013474c7f7fb13a710`

## EXP-529-KAPPA-POWER

- verdict: **pass**  ·  lane 524
- run: **no script in this row or among its artifacts**
- artifacts:
    - `analysis/lane_524_repair_kappa.json` — sha256 `14b14d7aba72d9e5fd8dc6de068096c664e101e00053fdaac9671d066b1ddf97`

## EXP-530-MODEL-GAP

- verdict: **pass**  ·  lane 525
- run: **no script in this row or among its artifacts**
- artifacts:
    - `analysis/lane_525_model_gap.json` — sha256 `89f4189634883ed6acf6f241e462d5b175ced6365c113f25054f7bb08a5f30c1`

## EXP-531-MASKED-CORPUS

- verdict: **negative**  ·  lane 526
- run: **no script in this row or among its artifacts**
- artifacts:
    - `analysis/lane_526_masked_corpus.json` — sha256 `02fa509b456d3a428a5c71503de7da48a013f596be821e4d2d3d489da925514d`

## EXP-532-DECODE-GATE

- verdict: **pass**  ·  lane 527
- run: `python3 analysis/gate_decode.py`
- artifacts:
    - `analysis/gate_decode.py` — sha256 `3747d5d77c62b43597047b01b0530c7b355d70b542d0f882b4542860aee59863`

## EXP-533-ALIGN-COST

- verdict: **negative**  ·  lane 533
- run: **no script in this row or among its artifacts**
- artifacts:
    - `analysis/lane_533_sparse_align.json` — sha256 `26800ee1166f8b8627f2ee0ba9326e6b0c0e579e6724cf340567fff8366d78c0`

## EXP-533-BATCH-CLIMB

- verdict: **pass**  ·  lane 533
- run: **no script in this row or among its artifacts**
- artifacts:
    - `analysis/lane_533_sparse_align.json` — sha256 `26800ee1166f8b8627f2ee0ba9326e6b0c0e579e6724cf340567fff8366d78c0`

## EXP-533-FCONVENTION

- verdict: **negative**  ·  lane 533
- run: **no script in this row or among its artifacts**
- artifacts:
    - `analysis/lane_533_sparse_align.json` — sha256 `26800ee1166f8b8627f2ee0ba9326e6b0c0e579e6724cf340567fff8366d78c0`

## EXP-533-PAGE-INVENTORY

- verdict: **negative**  ·  lane 527
- run: **no script in this row or among its artifacts**
- artifacts:
    - `analysis/lane_527_inventory.json` — sha256 `265e43f77056aa8ec9a5600a745b6417a7e0d896c0d052d961d4359949a45ac6`

## EXP-533-REPRO-161

- verdict: **pass**  ·  lane 533
- run: **no script in this row or among its artifacts**
- artifacts:
    - `analysis/lane_533_repro_gaps.json` — sha256 `1d123e0fa3bf94288590b5cb825deb1e4c2c6cf032f4799c463c0389051dfa9a`

## EXP-534-BEAUFORT-CORPUS

- verdict: **negative**  ·  lane 534
- run: **no script in this row or among its artifacts**
- artifacts:
    - `analysis/lane_503_corpus12_beaufort.json` — sha256 `eb2178bc326342de33ca25355654c168a4fcfeaed91704e3dec58fce3cb9eafa`

## EXP-534-CEILING

- verdict: **negative**  ·  lane 534
- run: **no script in this row or among its artifacts**
- artifacts:
    - `analysis/lane_534_ceiling.json` — sha256 `dedc8116eb6e3203486ba17d77033c8dc371a037895416e62347672ba8ae3107`

## EXP-534-INTERIOR

- verdict: **negative**  ·  lane 503
- run: **no script in this row or among its artifacts**
- artifacts:
    - `analysis/lane_503_corpus10.json` — sha256 `f3fe27d9e3488ec3f9fb7694847940932b43c67c8b4d54bb27f57ccf8bafa212`

## EXP-534-LADDER

- verdict: **negative**  ·  lane 534
- run: **no script in this row or among its artifacts**
- artifacts:
    - `analysis/lane_534_ladder.json` — sha256 `ae8dea1cd2ec8644351fb184d051ba257f858fceafdd8ce456e5a123c3d75345`

## EXP-534-ONEBLOCK

- verdict: **negative**  ·  lane 534
- run: **no script in this row or among its artifacts**
- artifacts:
    - `analysis/lane_534_ceiling.json` — sha256 `dedc8116eb6e3203486ba17d77033c8dc371a037895416e62347672ba8ae3107`

## EXP-534-REACH-16

- verdict: **pass**  ·  lane 528
- run: **no script in this row or among its artifacts**
- artifacts:
    - `analysis/lane_503_gaps.log` — sha256 `15039e43c14c10c95534e1e1bac686462341d6bf3eb9cfda566e7d09ce2dd5ef`

## EXP-535-LINTPRECISION

- verdict: **negative**  ·  lane 518
- run: `python3 analysis/null_choice_lint.py`
- artifacts:
    - `analysis/null_choice_lint.json` — sha256 `69bd2329f42129d9bb0a1e95874a0f26ea20ea86e1b17614c7e3f3a54e5a408a`

## EXP-535-NULLCHOICE

- verdict: **negative**  ·  lane 518
- run: **no script in this row or among its artifacts**
- artifacts:
    - `analysis/lane_518_retention.json` — sha256 `0dbb4c910e8f16a9cfb104fdd278ba7925f0786338d914e2c43586a755b1ad3c`

## EXP-535-REACH-16-LADDER

- verdict: **negative**  ·  lane 528
- run: **no script in this row or among its artifacts**
- artifacts:
    - `analysis/lane_503_gaps.log` — sha256 `15039e43c14c10c95534e1e1bac686462341d6bf3eb9cfda566e7d09ce2dd5ef`

## EXP-536-GENERATOR-GRID

- verdict: **negative**  ·  lane 520
- run: **no script in this row or among its artifacts**
- artifacts:
    - `analysis/lane_520_families.json` — sha256 `6a6603c2fe5146efa6f58a1f0757772d77de1e0edf679d53172b21d2ab557b24`

## EXP-536-KEYEQ

- verdict: **negative**  ·  lane 536
- run: **no script in this row or among its artifacts**
- artifacts:
    - `analysis/lane_536_offset_phase.json` — sha256 `9f276cd63b5c86aecc8de52aef9912bc643c62b3534873cf65e1eee66cb0f236`

## EXP-536-OFFSET

- verdict: **negative**  ·  lane 536
- run: **no script in this row or among its artifacts**
- artifacts:
    - `analysis/lane_536_offset_phase.json` — sha256 `9f276cd63b5c86aecc8de52aef9912bc643c62b3534873cf65e1eee66cb0f236`

## EXP-536-POWER

- verdict: **pass**  ·  lane 536
- run: **no script in this row or among its artifacts**
- artifacts:
    - `analysis/lane_536_offset_phase.json` — sha256 `9f276cd63b5c86aecc8de52aef9912bc643c62b3534873cf65e1eee66cb0f236`

## EXP-537-BANDS

- verdict: **negative**  ·  lane 531
- run: **no script in this row or among its artifacts**
- artifacts:
    - `analysis/lane_531_bands.json` — sha256 `708b8c22568bdfff053189cc2a6e357e42d549cb5d84da678b68bb20ded06a50`

## EXP-537-REDRAW

- verdict: **pass**  ·  lane 537
- run: **no script in this row or among its artifacts**
- artifacts:
    - `analysis/lane_537_redraw_subsume.json` — sha256 `6517ed597b710f72038f9cc73b006c87d56a7b7601b1d67d4fc58c891cbbbd08`

## EXP-538-BEAUFORT-PLANT

- verdict: **pass**  ·  lane 532
- run: **no script in this row or among its artifacts**
- artifacts:
    - `analysis/lane_532_beaufort.json` — sha256 `48c21bf454f822b09fbe9b034b4b7e75a1c8d988a37a16062c086598fca08021`

## EXP-538-PLANT

- verdict: **pass**  ·  lane 538
- run: **no script in this row or among its artifacts**
- artifacts:
    - `analysis/lane_538_vnull_read.json` — sha256 `26c99e63e34172ada5223177751541926464f90fea367b1fe440c7db9edbf7f2`

## EXP-538-REPRO519D

- verdict: **pass**  ·  lane 519d
- run: **no script in this row or among its artifacts**
- artifacts:
    - `analysis/lane_519d_diag.json` — sha256 `f5d480549a0920dd212c1034049a4bda0ac62b2fb8e774c1223dd4190df1d97b`

## EXP-538-VNULL

- verdict: **inconclusive**  ·  lane 538
- run: **no script in this row or among its artifacts**
- artifacts:
    - `analysis/lane_538_vnull_read.json` — sha256 `26c99e63e34172ada5223177751541926464f90fea367b1fe440c7db9edbf7f2`

## EXP-538-VNULL-DONE

- verdict: **negative**  ·  lane 538
- run: **no script in this row or among its artifacts**
- artifacts:
    - `analysis/lane_538_vnull_read.json` — sha256 `26c99e63e34172ada5223177751541926464f90fea367b1fe440c7db9edbf7f2`

## EXP-539-CONTINUOUS

- verdict: **negative**  ·  lane 539
- run: **no script in this row or among its artifacts**
- artifacts:
    - `analysis/lane_539_continuous_offset.json` — sha256 `b88a91a000bd70a52be23b888a6f21cff209494e5c301400ca80ba91b40051fb`

## EXP-540-RETENTION-POWER

- verdict: **negative**  ·  lane 540
- run: **no script in this row or among its artifacts**
- artifacts:
    - `analysis/lane_540_retention_power.json` — sha256 `fb2490d135f7b8af651dae3f50157a7e637b6a03e682570883f1fb619fff2cde`

## EXP-541-CATALOGUE

- verdict: **inconclusive**  ·  lane 541
- run: **no script in this row or among its artifacts**
- artifacts:
    - `analysis/lane_541_seeds.json` — sha256 `000920b0823ec88407743aeb452cb440153658a070be1ea2ad05ef9c92fc82ac`

## EXP-541-READ

- verdict: **negative**  ·  lane 541
- run: **no script in this row or among its artifacts**
- artifacts:
    - `analysis/lane_541_read.json` — sha256 `ee9831eaba561e4d…`

## EXP-541-READ-89

- verdict: **negative**  ·  lane 541
- run: **no script in this row or among its artifacts**
- artifacts:
    - `analysis/lane_541_read.json` — sha256 `ee9831eaba561e4d…`

## EXP-542-SIX-REPAIR

- verdict: **negative**  ·  lane 542
- run: **no script in this row or among its artifacts**
- artifacts:
    - `analysis/lane_542_six_repair.json` — sha256 `3c0500441dfc6ce2f0c192cd3595ab5d675b76b56858cd8908a58c6f69826837`

## EXP-543-GATE

- verdict: **fail**  ·  lane 543
- run: **no script in this row or among its artifacts**
- artifacts:
    - `analysis/lane_543_joint_cursor.json` — sha256 `4a0c786652427043588c5900ff7e5b4b67fdf445fb3b58dc81eec53628049c0e`

## EXP-543-GATE-FIXED

- verdict: **pass**  ·  lane 543
- run: **no script in this row or among its artifacts**
- artifacts:
    - `analysis/lane_543_joint_cursor.json` — sha256 `4a0c786652427043588c5900ff7e5b4b67fdf445fb3b58dc81eec53628049c0e`

## EXP-543-READ

- verdict: **negative**  ·  lane 543
- run: **no script in this row or among its artifacts**
- artifacts:
    - `analysis/lane_543_joint_cursor.json` — sha256 `4a0c786652427043588c5900ff7e5b4b67fdf445fb3b58dc81eec53628049c0e`

## EXP-544-R28L3-VERDICT

- verdict: **negative**  ·  lane R28-L3
- run: **no script in this row or among its artifacts**
- artifacts:
    - `analysis/round28/L3/RESULTS.md` — sha256 `818bfdf7b403ca99d26216577cd4e8e63b465127f6ddbec18bea2cd5f8ad28b9`

## EXP-545-DOUBLET-FINGERPRINT

- verdict: **pass**  ·  lane 545
- run: **no script in this row or among its artifacts**
- artifacts:
    - `analysis/lane_545_doublet_fingerprint.json` — sha256 `1e837a58e3381e0bc7b3e6b05485c583dd9538e3cacea015a5397c5cfa053e5a`

## EXP-546-REPAIR-VALUE

- verdict: **pass**  ·  lane 546
- run: **no script in this row or among its artifacts**
- artifacts:
    - `analysis/lane_546_repair_value.json` — sha256 `71818d948813896250344f6f362e007afc18af5f2938af9aba84ad01954f7d08`

## EXP-547-S2-FLAG-ADJUDICATED

- verdict: **pass**  ·  lane R27-S2
- run: **no script in this row or among its artifacts**
- artifacts:
    - `analysis/round27/ORACLE-35563892.md` — sha256 `d1be6fe6a3a7a87fe5633060af7657d2c9b5f6d6d250be7f3fcc1f3635f9f847`

## EXP-548-GLIBC-SEED-COLLAPSE

- verdict: **pass**  ·  lane 548
- run: **no script in this row or among its artifacts**
- artifacts:
    - `analysis/lane_544_solved_doublets.json` — sha256 `6b623fbe34ad76c315db2fe3771c83919e8062063c4d58558a6f968e5a12954d`

## EXP-549-AUTOKEY-PRIMER

- verdict: **negative**  ·  lane 547
- run: **no script in this row or among its artifacts**
- artifacts:
    - `analysis/lane_547_autokey_read.json` — sha256 `3d0cf5cb6d02d38c9120f524e674f3568c392354aa0f0cb8a637ce79674c2f61`

## EXP-550-SELFKEY-RUNNING

- verdict: **negative**  ·  lane 548
- run: **no script in this row or among its artifacts**
- artifacts:
    - `analysis/lane_548_selfkey.json` — sha256 `01f674d65e41cf5936fabeb92d7df3f3fb5b0809b5aafb961c55c7c78a8e7937`

## EXP-551-PROSE-POOL-KEY

- verdict: **negative**  ·  lane 548c
- run: **no script in this row or among its artifacts**
- artifacts:
    - `analysis/lane_548c_prose_pool.json` — sha256 `63eaada983f1bb8aa782504147a4b988b35ea135b450e8ed5ca1a72208cfbb49`

## EXP-552-GENERATOR-COVERAGE-TABLE

- verdict: **pass**  ·  lane 549
- run: **no script in this row or among its artifacts**
- artifacts:
    - `docs/GENERATOR-COVERAGE.md` — sha256 `497da82f7b39648aac38a625c6ad7ee4b30ba546402ad184f550b1bfd5f11e73`

## EXP-553-GLIBC-SCOPE-CORRECTION

- verdict: **pass**  ·  lane 549
- run: **no script in this row or among its artifacts**
- artifacts:
    - `analysis/lane_520_families.json` — sha256 `6a6603c2fe5146efa6f58a1f0757772d77de1e0edf679d53172b21d2ab557b24`

## EXP-554-SOLITAIRE

- verdict: **negative**  ·  lane 550
- run: **no script in this row or among its artifacts**
- artifacts:
    - `analysis/lane_550_solitaire.json` — sha256 `89366ca5018453db113fdff0152fdf9408a25e943d07c67e4d981df238620ec3`

## EXP-555-LENGTH18-COMPLETE

- verdict: **inconclusive**  ·  lane 534
- run: **no script in this row or among its artifacts**
- artifacts:
    - `analysis/lane_534_corpus_batch.json` — sha256 `3c9df46a42955f249c5df17d39696420bdc68778be146810ddaa6f7aac05297b`

## EXP-556-INTERRUPTER-SKIP

- verdict: **pass**  ·  lane 551
- run: **no script in this row or among its artifacts**
- artifacts:
    - `analysis/lane_551_interrupter_skip.json` — sha256 `5b79bef4bab366ad0d5b119b5a5bd9247598bed36261ef30083673679b459c04`

## EXP-557-LIBRARY-SKIP-GATE

- verdict: **pass**  ·  lane 552
- run: `python3 analysis/lane_553_library_skip_sweep.py`
- artifacts:
    - `analysis/lane_552_library_skip_gate.json` — sha256 `62f4a425e580c0b2ca9992ebcefc3c996c3175e86698c4436ec5db7c49827f50`

## EXP-558-INTAKE11-VERIFY

- verdict: **pass**  ·  lane 558
- run: **no script in this row or among its artifacts**
- artifacts:
    - `analysis/pp49_51/canon_256.bin` — sha256 `4c8dc85531d256793a6d0d318b8845869b4983e672077b094ed955bde92226d5`

## EXP-559-SKIP-THREE-FAMILIES

- verdict: **negative**  ·  lane 554
- run: **no script in this row or among its artifacts**
- artifacts:
    - `analysis/lane_554_skip_other_families.json` — sha256 `36d9aa348ea0d4e86c848ed7bc571037b2119f1f710597559ee7eb350e4dc2f8`

## EXP-560-AUTOKEY-SKIP

- verdict: **negative**  ·  lane 555
- run: **no script in this row or among its artifacts**
- artifacts:
    - `analysis/lane_555_autokey_skip.json` — sha256 `6a52bd118047fe09c781551a5d5eb3e2e0960926eb0466ae9b5946686c1be46d`

## EXP-561-CLICK

- verdict: **negative**  ·  lane 556
- run: **no script in this row or among its artifacts**
- artifacts:
    - `analysis/lane_556_click.json` — sha256 `0c9543a9c392044eb71c0a3b4bb5f6a551d0001db2d3ca164815734ab1b98f94`

## EXP-562-ADDITIVE-FLOOR

- verdict: **pass**  ·  lane 557/558/559/560
- run: **no script in this row or among its artifacts**
- artifacts:
    - `analysis/lane_560_floor_scale.json` — sha256 `f9b1d5bf1fc0a7690926d0a85e6584a67f4f5bcbeb85381e436050a82009d2ee`

## EXP-563-MODEL-SCREEN

- verdict: **pass**  ·  lane 561
- run: **no script in this row or among its artifacts**
- artifacts:
    - `analysis/lane_561_mechanism_models.json` — sha256 `983163c7e44545bcce0f348ae0535556e371a67727df6a298c43ffd926a8770a`

## EXP-564-RESIDUE-MARKER

- verdict: **negative**  ·  lane 562
- run: **no script in this row or among its artifacts**
- artifacts:
    - `analysis/lane_562_f_doubles.json` — sha256 `c293cb1ce76ead5d9733d2fc3e13d831e40df868690265ee7af8bfeadb2a100d`

## EXP-565-LAG-PROFILE

- verdict: **pass**  ·  lane 563
- run: **no script in this row or among its artifacts**
- artifacts:
    - `analysis/lane_563_lag_profile.json` — sha256 `2ff32207598329675c3c70cd16e0572507237b53f6066ff80f45372ee86271c5`

## EXP-566-CITATION-LINT

- verdict: **pass**  ·  lane lint
- run: `python3 analysis/lint_citations.py`
- artifacts:
    - `analysis/lint_citations.py` — sha256 `3ae2ccca7a83f9a03a2d074f6fc300b3de067bafcf17ff85fac1978aa574e11e`

## EXP-567-LIBRARY-ASIS

- verdict: **negative**  ·  lane 529
- run: **no script in this row or among its artifacts**
- artifacts:
    - `analysis/lane_529_texts.json` — sha256 `9e4f2b4e85170b5bbcbdd61b35acd5e72ea00b823c4ac63dfd3b863dfd3e83ee`

## EXP-568-SIGN-CLOSURE

- verdict: **pass**  ·  lane 566
- run: **no script in this row or among its artifacts**
- artifacts:
    - `analysis/lane_566_sign_closure.json` — sha256 `829039e1399d9dae65b4b2a8007a8e75f7e359cf2b913e3e5091486d8494e716`

## EXP-569-C9-PERBLOCK

- verdict: **negative**  ·  lane 567
- run: **no script in this row or among its artifacts**
- artifacts:
    - `analysis/lane_567_perblock_plant.json` — sha256 `3a41cecbcebc2ea15fb7fbc4c1540531e5e1f8619f4ec3074c968a82b2afba8a`

## EXP-570-PAIRWISE-REUSE

- verdict: **inconclusive**  ·  lane 568/569
- run: **no script in this row or among its artifacts**
- artifacts:
    - `analysis/lane_569_reuse_power.json` — sha256 `317f298c049b80229dfd2aed666aa13cea639276002fde8e90127748079def57`

## EXP-571-POOLED-REUSE

- verdict: **negative**  ·  lane 570
- run: **no script in this row or among its artifacts**
- artifacts:
    - `analysis/lane_570_reuse_pooled.json` — sha256 `9d5f74887624356f890873ff98be6332a50de3c053b2f52cf200c774c36d7fd7`

## EXP-572-C9-SIGN-PLANT

- verdict: **pass**  ·  lane 572
- run: **no script in this row or among its artifacts**
- artifacts:
    - `analysis/lane_572_c9_sign.json` — sha256 `c692f6ba0f29a59a97a157fe26d58b257695a71f41fdd270993fe986937bbebb`

## EXP-573-C9-PERBLOCK-FINAL

- verdict: **negative**  ·  lane 573
- run: **no script in this row or among its artifacts**
- artifacts:
    - `analysis/lane_573_perblock_final.json` — sha256 `1bb6d8bbf5948d50f67148fed8e4206d485869186e02afb5991b47f13297e183`

## EXP-574-CONVENTION-MATRIX

- verdict: **pass**  ·  lane 574
- run: **no script in this row or among its artifacts**
- artifacts:
    - `analysis/lane_574_conventions.json` — sha256 `cd4d152305dadbe05825de4dbe150ecf34cdb32d283463f14c88847186d56fb7`

## EXP-575-C9-FSKIP

- verdict: **negative**  ·  lane 575
- run: **no script in this row or among its artifacts**
- artifacts:
    - `analysis/lane_575_c9_fskip.json` — sha256 `8f340b3218386cd246d01fecabd37fad5aacf6428caafde3d6dec77caaee2caa`

## EXP-576-LADDER-CONVENTION

- verdict: **pass**  ·  lane 576
- run: **no script in this row or among its artifacts**
- artifacts:
    - `analysis/lane_576_ladder_convention.json` — sha256 `0efa50b81146ffeb20d47d20e46fbe8dca84094d7c75c9062e013ede4a8f9ebf`

## EXP-577-LADDER-FSKIP

- verdict: **negative**  ·  lane 577
- run: **no script in this row or among its artifacts**
- artifacts:
    - `analysis/lane_577_ladder_fskip.json` — sha256 `348ad7c3dc81d01d56e78a2c826a008287005811f2d104d7584de5b2c2241749`

## EXP-578-LADDER-FSKIP-WIDE

- verdict: **negative**  ·  lane 577/578
- run: **no script in this row or among its artifacts**
- artifacts:
    - `analysis/lane_578_ladder_fskip.json` — sha256 `8b94230078e0edf0c8f45e2a5878657f368815830318440c82c414407166dafe`

## EXP-579-LIBRARY-FSKIP

- verdict: **negative**  ·  lane 553
- run: **no script in this row or among its artifacts**
- artifacts:
    - `analysis/lane_553_library_skip.json` — sha256 `8501637435d70684b22a6b837e539f78a6615349f91816e4b28916ffb1ea4036`

## EXP-580-LADDER-13-18

- verdict: **negative**  ·  lane 577/579
- run: **no script in this row or among its artifacts**
- artifacts:
    - `analysis/lane_579_ladder_fskip.json` — sha256 `6851e143ec4406553bc8f8861bb7ea5a326286173235d0ab9b41b96c759717e9`

## EXP-581-LADDER-19-22

- verdict: **negative**  ·  lane 577/580
- run: **no script in this row or among its artifacts**
- artifacts:
    - `analysis/lane_580_ladder_fskip_19_22.json` — sha256 `a132ce22fe9e90b4697126ff201560e3d31e6bdc308583e6b10a6119fb0eb9e4`

## EXP-582-LAGSCREEN

- verdict: **negative**  ·  lane 583/584/585
- run: **no script in this row or among its artifacts**
- artifacts:
    - `analysis/lane_583_lagscreen.json` — sha256 `129f4d5e21d418673a16858e6b30a2192bcecbb810d3f660091db406237fa3f1`

## EXP-583-LAG365

- verdict: **negative**  ·  lane 586/587/588
- run: **no script in this row or among its artifacts**
- artifacts:
    - `analysis/lane_588_shuffle_null.json` — sha256 `57c2b2e6cd4334e0882b7e8ac5aeb40735b2ae2502be3cf867b58fb5c2fbe928`

## EXP-584-LADDER-REACH

- verdict: **negative**  ·  lane 581/582
- run: **no script in this row or among its artifacts**
- artifacts:
    - `analysis/lane_581_reach_L19.json` — sha256 `14ac7b9d1f0a429b817e8bb8a740b7c800f78a8dd412d93bb5fcac583d592a37`

## EXP-585-CONTINUOUS-PERIODIC

- verdict: **negative**  ·  lane 589
- run: **no script in this row or among its artifacts**
- artifacts:
    - `analysis/lane_589_cont_a.json` — sha256 `d18d7588e5525f2b23f380dcbc4f90e46dad2c6abdcacd3c0ca5a86501ff1656`

## EXP-586-CONTINUITY-PAIR

- verdict: **negative**  ·  lane 591
- run: **no script in this row or among its artifacts**
- artifacts:
    - `analysis/lane_591_continuity_pair.json` — sha256 `3ce25f343710b5aa52339ad016c1da94b89bff081e8d6f05a3840a71cf61872d`

## EXP-588-INTERRUPTER-POSITION

- verdict: **negative**  ·  lane 593
- run: **no script in this row or among its artifacts**
- artifacts:
    - `analysis/lane_593_filtered_plant.json` — sha256 `fee11137f989148e137828f4a2c657e24a753c3b4ab395d458ac8b63b71b649c`

## EXP-589-C20-TIER1

- verdict: **negative**  ·  lane 592
- run: **no script in this row or among its artifacts**
- artifacts:
    - `analysis/lane_592_c20_tier1.json` — sha256 `a65b9ab00f05cc83b82cd5071d5208a1d3a55439a3b6685fc90274a6c93d537b`

## EXP-590-CLIMB-REACH

- verdict: **negative**  ·  lane 593
- run: **no script in this row or among its artifacts**
- artifacts:
    - `analysis/lane_593_filtered_plant.json` — sha256 `fee11137f989148e137828f4a2c657e24a753c3b4ab395d458ac8b63b71b649c`

## EXP-591-C20-TIER1-READ

- verdict: **inconclusive**  ·  lane 592/594/595
- run: **no script in this row or among its artifacts**
- artifacts:
    - `analysis/lane_592_c20_tier1_r1024.json` — sha256 `8381076816ce584e94bfa9757ca2b3adef8204f799fae15b423b8d9ed81f4050`

## EXP-592-C20-WELLS-CRIB

- verdict: **inconclusive**  ·  lane 600-612
- run: **no script in this row or among its artifacts**
- artifacts:
    - `analysis/lane_600_wells_crib.json` — sha256 `cb0edf74a412eb796e87f83785a9a4049d15c040bc6345642b0f80b8d25a5b51`

## EXP-593-C20-TIER1-COLLAGE

- verdict: **inconclusive**  ·  lane 613-616
- run: **no script in this row or among its artifacts**
- artifacts:
    - `analysis/lane_616_pages_collage.json` — sha256 `11c950d248590e38511aa2e72324f923097d52d5b4fc564a91945def558db8c4`

## EXP-594-C20-TIERS-ALL

- verdict: **inconclusive**  ·  lane 618
- run: **no script in this row or among its artifacts**
- artifacts:
    - `analysis/lane_618.log` — sha256 `58b4726ab7e911829d5ff8e49ca0d94e801f5add22d44bc889a24ac59191bcb8`

## EXP-595-C20-STRICT-FILTER

- verdict: **negative**  ·  lane 620
- run: **no script in this row or among its artifacts**
- artifacts:
    - `analysis/lane_620_strict_filter.json` — sha256 `05a14870a7a6183061c456df4a558875691e06cd67d569e8818a7d11ddb94fa6`

## EXP-596-C20-BLOCK-CREDIT

- verdict: **pass**  ·  lane 623-631
- run: **no script in this row or among its artifacts**
- artifacts:
    - `analysis/lane_631_wide2.json` — sha256 `0a127f5b98af2da843de5bb9e89d45fe9bf2d09554a2c30a82a5b260d919cce6`

## EXP-597-C20-FOUR-BLOCKS

- verdict: **negative**  ·  lane 632-638
- run: `python3 analysis/lane_638_block_text.py` (pinned as an artifact, not named in the text)
- artifacts:
    - `analysis/lane_638_block_text.py` — sha256 `be562ef7f7a55c9915d15a5b47bee917ab5ac9477408239fc009d5aa3757141d`

## EXP-598-C20-EXHAUSTIVE

- verdict: **negative**  ·  lane 639-645
- run: **no script in this row or among its artifacts**
- artifacts:
    - `analysis/lane_645_edit_values.json` — sha256 `6ec850580c49aa2052225b79f655c42d38c03a58075279d8a05e294ea6922d2b`

## EXP-599-C20-KEYSKIP

- verdict: **pass**  ·  lane 647-654
- run: **no script in this row or among its artifacts**
- artifacts:
    - `analysis/c20/tier1_read_lane652.txt` — sha256 `3415078aad2f9b2c0d3c90fc5d078335e701ff72e4ef6dce50a1b5dab53fd7e7`

## EXP-600-C20-RESIDUE-CLOSED

- verdict: **negative**  ·  lane 647-656
- run: **no script in this row or among its artifacts**
- artifacts:
    - `analysis/lane_651_rotation.json` — sha256 `57e06e22304f639981a4ee61bb21fe52b94b4fc13836f4ebfc053509c5de81d9`

## EXP-601-C20-EIGHTEEN

- verdict: **pass**  ·  lane 657-660
- run: **no script in this row or among its artifacts**
- artifacts:
    - `analysis/c20/tier1_read_lane660.txt` — sha256 `396a316ea7a7cad198d1c360046121c23868c266945813be8eb79ed38742cd0a`

## EXP-602-BASH42-CYCLE

- verdict: **pass**  ·  lane 665
- run: **no script in this row or among its artifacts**
- artifacts:
    - `analysis/lane_665_brent_check.json` — sha256 `7bf35ee1ebc5e4924ad2b40a1d8092d6e8c56920017c1f107b38808fe782bf63`

## EXP-603-C20-TAIL

- verdict: **negative**  ·  lane 661-670
- run: **no script in this row or among its artifacts**
- artifacts:
    - `analysis/lane_670_tail_keysteps.json` — sha256 `00dda653a2275cd3a2fdd3d46941c54c53b1921dcbbb4e287907142bc39ee390`

## EXP-604-C20-REPRO

- verdict: **pass**  ·  lane 680
- run: `python3 analysis/c20/read_tier1.py`
- artifacts:
    - `analysis/c20/read_tier1.py` — sha256 `29f59fd71500ad13f91c8dcb50c3e17ca0366c5701c4878c119eaf3617cf88c7`

## EXP-605-C20-TAIL-BOOK

- verdict: **negative**  ·  lane 673-678
- run: **no script in this row or among its artifacts**
- artifacts:
    - `analysis/lane_678_tail_subseq.json` — sha256 `38500e5cdcd898524235460f986de040adda743c8e9c410ea45fff702f239833`

## EXP-606-C20-TIER-KEY

- verdict: **negative**  ·  lane 681
- run: **no script in this row or among its artifacts**
- artifacts:
    - `analysis/lane_681_tiers_share_key.json` — sha256 `72abe87aae209196b389cb118290ca150ec2d133b97b2bd72f9deb00cd1fea0d`

## EXP-607-C20-TAIL-BEAM

- verdict: **inconclusive**  ·  lane 682
- run: **no script in this row or among its artifacts**
- artifacts:
    - `analysis/lane_682_tail_beam.json` — sha256 `25a83612d44c060c1bf88f0cebef54a1bcea7a1481326ef32b33ae4ee605d34c`

## EXP-608-C20-CLUSTER-QUADS

- verdict: **negative**  ·  lane 683
- run: **no script in this row or among its artifacts**
- artifacts:
    - `analysis/lane_683_tail_cluster_quads.json` — sha256 `1e47e927df0540e2da24b1a76b5b46d02c5dcd5c6d25bbad5b2d6c20d22e65f6`

## EXP-609-C20-EDIT-SCRIPT

- verdict: **negative**  ·  lane 684
- run: **no script in this row or among its artifacts**
- artifacts:
    - `analysis/lane_684_edit_script.json` — sha256 `fc5926e5c515ce49a34e1049d36c3023ce260199c4a922b93913115821a0db42`

## EXP-610-TIER-CLIMB

- verdict: **negative**  ·  lane 686-687
- run: **no script in this row or among its artifacts**
- artifacts:
    - `analysis/lane_687_tier_longkey.json` — sha256 `4cde0718e60400619fe92413b5c730b3b10a01b1944dfd4c990d7a372c01eb95`

## EXP-611-C20-TIER1-SOLVED

- verdict: **pass**  ·  lane 688-691
- run: **no script in this row or among its artifacts**
- artifacts:
    - `analysis/c20/tier1_read_full.txt` — sha256 `28c51f62043c264394c2a83a6ef42daaf1bbf3fe4b7b578ec3036d801aa2f50d`

## EXP-612-C20-SEARCH-CALIBRATION

- verdict: **pass**  ·  lane 694
- run: `python3 analysis/lane_694_calibrate.py` (pinned as an artifact, not named in the text)
- artifacts:
    - `analysis/lane_694_calibrate.py` — sha256 `84d4bfe467cf1ce35b5e7417671277db825a92e400cd360b3a6e9cfc9a7ed440`

## EXP-613-C20-TIER23-PERIODIC-KEYSKIP

- verdict: **negative**  ·  lane 695,696
- run: **no script in this row or among its artifacts**
- artifacts:
    - `analysis/lane_695_span.json` — sha256 `e9515964f6755b4ba25d2d3e487b7cd6b3289e456331606732090eb8b93bdbb6`

## EXP-614-DRIFT-DECODER-POWER

- verdict: **fail**  ·  lane 696,697
- run: **no script in this row or among its artifacts**
- artifacts:
    - `analysis/lane_697_drift.jsonl` — sha256 `482c647cedc8cacaf73025539b076dabec0680a6a44cd2c801a125203c0aa706`

## EXP-615-C20-WORD-LEVEL-CLIMB

- verdict: **negative**  ·  lane 698,699
- run: **no script in this row or among its artifacts**
- artifacts:
    - `analysis/lane_699_word_climb.json` — sha256 `ef9996e63c508d55aea78a79f864f6634557e5871b8449eae2bcaab68f8c4b63`

## EXP-616-C20-TRIE-DRIFT-POWER

- verdict: **negative**  ·  lane 700,701,702
- run: **no script in this row or among its artifacts**
- artifacts:
    - `analysis/lane_702_trie.jsonl` — sha256 `77ede59af0ee36d84a807e0a1bc3538c4d28e3edf649cc63d04f9ab78219de43`

## EXP-617-C20-CRIB-DRAG-FILTER

- verdict: **fail**  ·  lane 704,705
- run: `python3 analysis/lane_705_crib_filter.py` (pinned as an artifact, not named in the text)
- artifacts:
    - `analysis/lane_705_crib_filter.py` — sha256 `5f0a774f40d22d0a28404088105d6283b2d68c12445a760ef12806bf11482dfe`

## EXP-618-C20-BOOK-ANCHOR-STRICT-LIMIT

- verdict: **fail**  ·  lane 706
- run: `python3 analysis/lane_706_skip_aware_drag.py` (pinned as an artifact, not named in the text)
- artifacts:
    - `analysis/lane_706_skip_aware_drag.py` — sha256 `abc3105a3a929ef1b994acbca3b762d47b0bc24d6d571de198d877276f402776`

## EXP-619-C20-TIER1-STEP-RULE

- verdict: **pass**  ·  lane 707
- run: **no script in this row or among its artifacts**
- artifacts:
    - `analysis/lane_707_step_rule.json` — sha256 `d22464634ae7d0a87791f23912e2a7d1996803e337f207d5b9974be8c3b36be7`

## EXP-620-C20-TIER1-KEY-MARIGOLD

- verdict: **pass**  ·  lane 708,709
- run: **no script in this row or among its artifacts**
- artifacts:
    - `analysis/lane_708_key_stream.json` — sha256 `968784d5c4ec66ebf7abaf797c43fb4f23fd2928e679b1f9d7967125e75c06fb`

## EXP-621-C20-KEYWORD-SWEEP-TIER23

- verdict: **negative**  ·  lane 709
- run: **no script in this row or among its artifacts**
- artifacts:
    - `analysis/lane_709_keyword_sweep.json` — sha256 `4c76e09e9e676d8c7e4a74722074a9af0646c82f842572aab82a4620cfd0a31d`

## EXP-622-C20-EXTRA-ADVANCE-SOURCE

- verdict: **fail**  ·  lane 710
- run: **no script in this row or among its artifacts**
- artifacts:
    - `analysis/lane_710_punct_test.json` — sha256 `e43716bfd4f4033213a77b0b65adaed7069a0e2995b9def3208c7541e0400fbe`

## EXP-623-LEDGER-GATE-PROBES

- verdict: **pass**  ·  lane apparatus
- run: **no script in this row or among its artifacts**
- artifacts:
    - `analysis/gate_probes.json` — sha256 `b7533df2c6c41157372a7c1073cdf5ce1e71072b6f138a2cf2b2d0447cafbb03`

## EXP-624-C20-EXTRA-TRIGGER-SWEEP

- verdict: **negative**  ·  lane 711
- run: **no script in this row or among its artifacts**
- artifacts:
    - `analysis/lane_711_trigger_sweep.json` — sha256 `25f28fc0efe6a471e35c8188885e3cd257966e391d78b0b1045b420976456f32`

## EXP-625-C20-EXTRA-TRIGGER-DEPTH2

- verdict: **negative**  ·  lane 712
- run: **no script in this row or among its artifacts**
- artifacts:
    - `analysis/lane_712_depth_two.json` — sha256 `c8d44bacdfdabea88c223fba1980c9ef19538d1e17a213203388f32916af17e6`

## EXP-626-C20-KEYWORD-REPRODUCTION

- verdict: **pass**  ·  lane 713,714
- run: **no script in this row or among its artifacts**
- artifacts:
    - `analysis/lane_713_keyword_gate_tier1.json` — sha256 `0e6529cdb1922409dfdb28a4b7bc6f16ceec62e37b195295a59852f4338226c6`

## EXP-627-C20-BOOK-MODEL-TAIL

- verdict: **pass**  ·  lane 715,716,717
- run: **no script in this row or among its artifacts**
- artifacts:
    - `analysis/lane_717_tail_from_state.json` — sha256 `d5dc79e3f032b4081115edf856eb71d6ae11c6669d294bb624302fc1d9d4f2b9`

## EXP-628-C20-RANKING-REPAIRS

- verdict: **negative**  ·  lane 718,719
- run: **no script in this row or among its artifacts**
- artifacts:
    - `analysis/lane_719_word_rank.json` — sha256 `ba439e6a39b2ab65c5525502d97fc7d6c64cadb152c520df2b9a1138626b667e`

## EXP-629-C20-TRIE-STATE-SEARCH

- verdict: **negative**  ·  lane 720
- run: **no script in this row or among its artifacts**
- artifacts:
    - `analysis/lane_720_trie_state.json` — sha256 `d4ae4914870218a38ed419677c71aa7c18ee28e8269536bec038ac850e69bd0d`

## EXP-630-C20-WITHIN-WORD-BIGRAM-BLIND

- verdict: **negative**  ·  lane 723
- run: **no script in this row or among its artifacts**
- artifacts:
    - `analysis/lane_723_separation.json` — sha256 `9e2b13718d734fd3311590349d53e8a895a5309a9fa730ca217b723b9a28920d`

## EXP-631-C20-PREFIX-COUNT-SEPARATION

- verdict: **pass**  ·  lane 724
- run: **no script in this row or among its artifacts**
- artifacts:
    - `analysis/lane_724_prefix_separation.json` — sha256 `d0f02778c14618d59e966e3ddb5bd458883a4e3f1d90d2b667c6575a483f8a63`

## EXP-632-C20-PREFIX-BEAM-FRAGMENT-EXPLOIT

- verdict: **negative**  ·  lane 725
- run: **no script in this row or among its artifacts**
- artifacts:
    - `analysis/lane_725_prefix_beam.json` — sha256 `83c62ec1d909d2faf54cd867337473f7c121310206350bba48e6309d4da88169`

## EXP-633-C20-WORD-END-MODEL

- verdict: **inconclusive**  ·  lane 727
- run: `python3 analysis/lane_726_word_end_beam.py`
- artifacts:
    - `analysis/lane_727_word_end_paths.json` — sha256 `8b420db75e0a1a9e09431649d79226ddcdb973c2e5315d4a115fe166e75fd177`

## EXP-634-C20-COMBINED-REWARDS

- verdict: **negative**  ·  lane 728
- run: **no script in this row or among its artifacts**
- artifacts:
    - `analysis/lane_728_combined.json` — sha256 `1958d212c47b13dfdce379d13aa62baaf56b359b7571a15281e672a6e410fab0`

## EXP-635-C20-KEYWORD-SCREEN-SEPARATION

- verdict: **pass**  ·  lane 729
- run: **no script in this row or among its artifacts**
- artifacts:
    - `analysis/lane_729_keyword_screen.json` — sha256 `ef006df904d2bbd7a3080c3565f705d5614d4400cc0ee917b22ea44aa1c75140`

## EXP-636-C20-SCREEN-CHEAP-SETTINGS

- verdict: **pass**  ·  lane 731
- run: **no script in this row or among its artifacts**
- artifacts:
    - `analysis/lane_731_screen_settings.json` — sha256 `4cc4789de56eea531358372429f2ab1accb135b242f26a2208ad1cc7764873ff`

## EXP-637-C20-TIER2-KEYWORD-SWEEP

- verdict: **negative**  ·  lane 735
- run: **no script in this row or among its artifacts**
- artifacts:
    - `analysis/lane_735_tier2.json` — sha256 `e54f0f879753dacb93012e8c15c42e6a83ef2ea03b9c7cc4f41b24b770cead8d`

## EXP-638-C20-TIER3-KEYWORD-SWEEP

- verdict: **negative**  ·  lane 735
- run: **no script in this row or among its artifacts**
- artifacts:
    - `analysis/lane_735_tier3.json` — sha256 `9033de375f3e6c81ce40a07e249a6c7a8963eff83cb58f759d57fb15bfe0b43e`

## EXP-639-C20-FORK-EQUIVALENCE

- verdict: **pass**  ·  lane 736
- run: `python3 analysis/parallel.py`
- artifacts:
    - `analysis/lane_736_fork_equivalence.json` — sha256 `56adcaeadde354804a3fb6ceb098985f808dac428038f872b0730387defdc40b`

## EXP-640-C20-AUDIT-F1-GATE-CONTAMINATION

- verdict: **pass**  ·  lane 739
- run: `python3 analysis/gate_probes.py`
- artifacts:
    - `analysis/lane_739_contamination_probe.json` — sha256 `090ec6e5cf977202087c130b4527a99f0bed8e6ec0173a18fc074ee62d00ee9b`

## EXP-641-C20-NULL-LENGTH-LAW

- verdict: **pass**  ·  lane 737
- run: **no script in this row or among its artifacts**
- artifacts:
    - `analysis/lane_737_null_bars.json` — sha256 `39df1503789ebc62a8204703bf7b8f5480648f4254c7ea10e641eb5d13bbc48f`

## EXP-642-C20-ORACLE-NULL-SYMMETRY

- verdict: **pass**  ·  lane 738
- run: **no script in this row or among its artifacts**
- artifacts:
    - `analysis/lane_738_oracle_symmetry.json` — sha256 `521f0325a0c2ac1fdbf9d7406b9f7573cca54db695fb456548863f2e04bdbcba`

## EXP-643-C20-KEY-MODULE-ISOLATION

- verdict: **pass**  ·  lane 740
- run: **no script in this row or among its artifacts**
- artifacts:
    - `analysis/lane_739_contamination_probe.json` — sha256 `090ec6e5cf977202087c130b4527a99f0bed8e6ec0173a18fc074ee62d00ee9b`

## EXP-644-C20-PREFLIGHT-RIG-COVERAGE

- verdict: **pass**  ·  lane 735
- run: `python3 analysis/run_bench.py`
- artifacts:
    - `analysis/preflight.sh` — sha256 `3ad85fe252ab4ebd338282bce09515e8a44d2d199c1cae5a06c9239b827ca478`

## EXP-645-C20-FORK-DELTA

- verdict: **pass**  ·  lane 741
- run: **no script in this row or among its artifacts**
- artifacts:
    - `FORK-DELTA.md` — sha256 `4afc50d8dc8f38c74700c200a073dd83ac826bd77f5da251ff10d4ef54449f55`

## EXP-646-ROUND27-EXACT-RESCORE

- verdict: **pass**  ·  lane 742
- run: **no script in this row or among its artifacts**
- artifacts:
    - `analysis/round27/ROUND27-S2-FLAG-RESOLUTION.md` — sha256 `bfc023cddaca3a2ae577bb7d3aabe449f8d168ecfb900cc46c6ae13912707ef6`

## EXP-647-GRIND27-HITS-PERSISTENCE

- verdict: **inconclusive**  ·  lane 743
- run: **no script in this row or among its artifacts**
- artifacts:
    - `analysis/lane_745_grind_compile.json` — sha256 `3b7174834507bfe896b552faf8153ce836dae118942e96d353d995333ef26aa7`

## EXP-648-ROUND27-PANEL-PIN

- verdict: **pass**  ·  lane 744
- run: **no script in this row or among its artifacts**
- artifacts:
    - `analysis/lane_744_panel_pin.json` — sha256 `2b7168dc2e4a35d2a0732b4cc3ef174aadfbada82090e1ba37fad3b4bba5f78f`

## EXP-649-FRONT-DOOR-LEGIBILITY

- verdict: **pass**  ·  lane 746
- run: `python3 analysis/check_status_consistency.py`
- artifacts:
    - `analysis/check_status_consistency.py` — sha256 `fbab372a4a75dec817be1bfaead10f08db00a8b0ad064a1c4b53e72acbfd9e70`

## EXP-650-FORK-DEFAULT-BRANCH-CURRENT

- verdict: **negative**  ·  lane 747
- run: **no script in this row or among its artifacts**
- artifacts:
    - `FORK-DELTA.md` — sha256 `4afc50d8dc8f38c74700c200a073dd83ac826bd77f5da251ff10d4ef54449f55`

## EXP-651-FRONT-DOOR-ROUND-AND-CLAIM-CORRECTIONS

- verdict: **pass**  ·  lane 748
- run: `python3 analysis/check_status_consistency.py`
- artifacts:
    - `liber-primus/docs/FRONT-DOOR-CORRECTIONS.md` — sha256 `fea36ccb3d72aae86d55c670c3becf7ca67cd22d116c2ad3eef471c3d6877228`

## EXP-652-DOUBLET-CHANNEL-MDE

- verdict: **pass**  ·  lane 747
- run: **no script in this row or among its artifacts**
- artifacts:
    - `analysis/lane_747_doublet_mde.json` — sha256 `b61d7561a3e9853b9576476e780fba6b896ace2678402c71f20738390d9e3cac`

## EXP-653-SOLVED-PAGE-DOUBLET-CONTROL

- verdict: **pass**  ·  lane 748
- run: **no script in this row or among its artifacts**
- artifacts:
    - `analysis/lane_748_solved_control.json` — sha256 `0d7897728a11c9904808d2b4729cc1174a3f85f382c46c5048dce44bfb475810`

## EXP-654-PROBLEM-FLOOR-UPDATE

- verdict: **pass**  ·  lane 749
- run: `python3 analysis/handoff/build_problem.py`
- artifacts:
    - `PROBLEM.json` — sha256 `db3576299a92d86614e16a1691de250a51db8afd73bd4f58aa535997884f2660`

## EXP-655-MARSAGLIA-STATE-AUDIT

- verdict: **inconclusive**  ·  lane 750
- run: **no script in this row or among its artifacts**
- artifacts:
    - `analysis/round19/C2/MARSAGLIA-STATE.md` — sha256 `af6ce403b3a088ae2bf43c09c499d421f52f5b55b3ddfbc6001e075d92d6556e`

## EXP-656-DOUBLET-ORDERING-ROBUSTNESS

- verdict: **inconclusive**  ·  lane 751
- run: **no script in this row or among its artifacts**
- artifacts:
    - `analysis/lane_751_doublet_ordering_controls.json` — sha256 `85f46a0658b330205c273549035fdf54a5e28e2a7238f32e8c5e06a2197df66f`

## EXP-657-DOUBLET-CHANGE-POINT-POWER

- verdict: **negative**  ·  lane 753
- run: **no script in this row or among its artifacts**
- artifacts:
    - `analysis/lane_753_change_point_power_curve.json` — sha256 `9099f8a9ceea228f7be9416ffea94ca27f1bb836d4b30e0d136ab741640b298f`

## EXP-658-DOUBLET-F-COVARIATE-TEST

- verdict: **negative**  ·  lane 754
- run: **no script in this row or among its artifacts**
- artifacts:
    - `analysis/lane_754_doublet_F_covariate.json` — sha256 `365c6f4fd7238267a94b752be74a9a4e0eb34977607857e87383356793c6e8f3`

## EXP-659-INTEGRATION-DEBT-MEASURED

- verdict: **pass**  ·  lane 755
- run: **no script in this row or among its artifacts**
- artifacts:
    - `analysis/lane_755_integration_debt.json` — sha256 `3ac44fea9a688b77b321dd9cdb0821b2bb283fd155eb4172c0b40ed2f498fd35`

## EXP-660-LEAN-CORE-RECHECK

- verdict: **pass**  ·  lane 756
- run: **no script in this row or among its artifacts**
- artifacts:
    - `lean/lp2/AXIOMS.txt` — sha256 `73133bc6251833697193b8e70f2bd3309405ecc5b515a407b207341c20b214a4`

## EXP-661-AUDIT-FINDINGS-REGISTER

- verdict: **pass**  ·  lane 757
- run: `python3 analysis/check_audit_findings.py`
- artifacts:
    - `analysis/audit-findings.jsonl` — sha256 `3ce962c46f9f34996a01bf2d6e81ad91ac126e9429d602cb9209828f0be889b6`

## EXP-662-SCORE-ANCHORS

- verdict: **pass**  ·  lane 757
- run: `python3 src/lp/score.py` (pinned as an artifact, not named in the text)
- artifacts:
    - `src/lp/score.py` — sha256 `7a258bd96cd2e1fa0d14ad34abd3b433d21b8b2d431b47642e9d3b005cfbd31e`

## EXP-663-PLAN-BY-IMPACT

- verdict: **pass**  ·  lane 758
- run: **no script in this row or among its artifacts**
- artifacts:
    - `analysis/plan-by-impact.jsonl` — sha256 `916cabc8849c6ca47f110fcd2602c9643e79e656d0fb3b67e0936d8e4ebee1b6`

## EXP-664-TREE-INDEXES

- verdict: **pass**  ·  lane 758
- run: `python3 analysis/build_indexes.py`
- artifacts:
    - `docs/ROUNDS.md` — sha256 `95cc0682e44e4004be946f3073170122d27fcf081684f5bb7d1babf6971ceff9`

## EXP-665-PLAN-FUNNEL

- verdict: **pass**  ·  lane 759
- run: `python3 analysis/intake.py`
- artifacts:
    - `analysis/intake.py` — sha256 `77f441fff24025dca03159ef4557e4342bb685cac1d26db44a97a61d83b491f7`

## EXP-666-BEAM-RANKING-MEASURED

- verdict: **negative**  ·  lane 757
- run: **no script in this row or among its artifacts**
- artifacts:
    - `analysis/lane_757_beam_ranking.json` — sha256 `264b503789816dd03c21826ed819fb9e7c7e2e24f20093ce30d485445a186f03`

## EXP-667-PROBE-GATE

- verdict: **pass**  ·  lane 758
- run: `python3 analysis/build_plan.py`
- artifacts:
    - `tests/test_probe_gate.py` — sha256 `20b28c1d49524e8994efd6d762cfb21cefc4254d136aa3f2140c510445b1a500`

## EXP-668-OPTIMIZATION-CATALOGUE

- verdict: **pass**  ·  lane 758
- run: **no script in this row or among its artifacts**
- artifacts:
    - `docs/OPTIMIZATIONS.md` — sha256 `b80bde6db49447e082b89d446369af60874148c5087d9fe4c91ac7543d870685`

## EXP-669-VDELETE-IDENTIFIABILITY

- verdict: **pass**  ·  lane 759
- run: **no script in this row or among its artifacts**
- artifacts:
    - `analysis/lane_759_vdelete_identifiability.json` — sha256 `62e0b2ba9a921dc0b56f95fc366b049bcd4ebadec3980a98cd3f2324a8f51de7`

## EXP-670-DELETION-DOUBLETS

- verdict: **pass**  ·  lane 760
- run: **no script in this row or among its artifacts**
- artifacts:
    - `analysis/lane_760_deletion_doublets.json` — sha256 `77285de1b4c95a0b1884450ddf5f0302d00aa7b299b4bd628f51d1c488210522`

## EXP-671-DEVICE-MATRIX

- verdict: **pass**  ·  lane 761
- run: **no script in this row or among its artifacts**
- artifacts:
    - `docs/DEVICE-MATRIX.md` — sha256 `9ecb570bf8b1f8d944565778ff451e3232717cd7842eeacb53ede9aef67e8865`

## EXP-672-LEAN-COVERAGE-GATE

- verdict: **pass**  ·  lane 762
- run: `python3 analysis/lane_756_lean_axioms.py`
- artifacts:
    - `docs/LEAN-AUDIT.md` — sha256 `b04e7fcbd161608f2c1aa229a00a59779c13458f36fef9d3be02d015a95d34bf`

## EXP-673-LEAN-STRICT-OUTER

- verdict: **pass**  ·  lane 763
- run: **no script in this row or among its artifacts**
- artifacts:
    - `lean/lp2/LP2/StrictOuter.lean` — sha256 `02d65247867c938c9dfc356c7d704dd9f00c90049059cd4a71e6f2235ecd000a`

## EXP-674-LEAN-CERTIFICATE

- verdict: **pass**  ·  lane 763
- run: **no script in this row or among its artifacts**
- artifacts:
    - `lean/lp2/LP2/Certificate.lean` — sha256 `fd1ef684c9d363b1939125e3d6a86b8e18298c2867d565a0606345ee3b515009`

## EXP-675-UPSTREAM-TIER1-ADJUDICATION

- verdict: **pass**  ·  lane 764
- run: **no script in this row or among its artifacts**
- artifacts:
    - `docs/C20-TIER1-ISSUE.md` — sha256 `3f41b3977b13c9095808ecad14daa198e7000115bddfe332268b965e97da7d62`

## EXP-AUDIT-1

- verdict: **pass**  ·  lane audit
- run: `python3 analysis/audit_unverified.py` (pinned as an artifact, not named in the text)
- artifacts:
    - `analysis/audit_unverified.py` — sha256 `cab5f9dbcd644d33a786f8e7ae2f387bc29aa5fc74e39519ec7fd9878005b6ea`

## EXP-AUDIT-2

- verdict: **pass**  ·  lane audit
- run: `python3 analysis/audit_pass2.py` (pinned as an artifact, not named in the text)
- artifacts:
    - `analysis/audit_pass2.py` — sha256 `b82d01f0c0f0dfb58d4c727f1b15966042a3c15dfc44d5906338c5b807a16deb`

## EXP-AUDIT-3

- verdict: **pass**  ·  lane audit
- run: `python3 analysis/calibrate_scorer.py` (pinned as an artifact, not named in the text)
- artifacts:
    - `analysis/calibrate_scorer.py` — sha256 `f01174771f8b6a22551dcd606572959aa0c39f17246edd29591f815fd65298fd`
