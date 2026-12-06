# Strategy — Draw the Cutest Puppy

## What wins this bounty
An AI judge compares images in pairs and picks the cuter one at first
glance. The first-glance "aww" matters more than anything else, then craft,
then originality. Only 1st place pays ($2), and the top 500 on the dev board
go to the final heat, so the image must read as an adorable puppy instantly,
even as a small thumbnail.

## Design choices
- Baby-schema proportions: a huge round head, enormous glossy eyes with two
  white sparkles each, a short cream muzzle, floppy ears in a darker brown.
- Warm golden fur with a cream belly and paws, pink blush, a pink tongue,
  and a red collar with a gold heart tag for a focal accent.
- Composition: the puppy fills most of the frame, centred, on a soft warm
  gradient with a pastel halo behind it and three small floating hearts.
  No text, no clutter.
- Craft: the program renders at 2x (1600x1600) and downsamples to 800x800,
  so every edge is smooth. The PNG writer is hand-rolled with zlib and
  struct (pure stdlib), keeping the file small (about 22 KB, far under the
  1 MiB gate).
