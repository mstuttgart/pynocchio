These small CBR samples test archive bytes independently of image decoding.

- `rar3.cbr` comes from rarfile's `test/files/seektest.rar` at
  `3d615331621c0153a1a4182341e6581699fb2869`. RAR's rename command changed
  stest1.txt and stest2.txt to page2.jpg and page10.jpg. Both contain
  lines 000 through 511, compressed and stored respectively.
  See `rar3.LICENSE` for this sample.
- RAR 7.30 created the RAR5 samples from 4096 repeated bytes per member.
  `pages` contains page10.jpg (B) then page2.jpg (C). The variants use
  solid compression, file encryption or header encryption (password
  `test`).
  `patterns` contains page[2].jpg (A), page2.jpg (B) and -page.jpg (C).
