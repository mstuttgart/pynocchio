These small CBR samples test archive bytes independently of image decoding.

- `rar3.cbr` comes from rarfile's `test/files/seektest.rar` at
  `3d615331621c0153a1a4182341e6581699fb2869`. RAR's rename command changed
  stest1.txt and stest2.txt to page2.jpg and page10.jpg. Both contain
  lines 000 through 511, compressed and stored respectively.
- `comments.cbr` is the same revision's `rar3-comment-plain.rar`.
  See `rar3.LICENSE` for both samples.
- RAR 7.30 created the RAR5 samples from 4096 repeated bytes per member.
  `pages` contains page10.jpg (B) then page2.jpg (C). The variants use
  solid compression, file encryption or header encryption (password
  `test`), or rename page2.jpg to page10.jpg to produce duplicate names.
  `patterns` contains page[2].jpg (A), page2.jpg (B) and -page.jpg (C).
- `collision.cbr` contains a file named `cover.jpg` followed by a directory
  renamed to `cover.jpg/` with RAR 7.30.
