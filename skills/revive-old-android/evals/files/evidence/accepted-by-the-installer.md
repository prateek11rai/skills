# A build that takes my phone

My phone: Orvane L3 (board `l3_otf`), chip MT6752, Android 6, 2 GB. Screen 1080x1920. `/proc/partitions`: system 2.5 GB.

Found: "NovaDroid 16 for the Orvane S70", last build three weeks ago, sources public, one developer.

| From the build's files | |
|---|---|
| Made for | Orvane S70, board `s70_lte`, chip MT6752 |
| Screen in its kernel | 720x1280, panel `otm1283` |
| Its system image | 3.1 GB |
| Its installer script | `assert(getprop("ro.product.device") == "S70" or getprop("ro.product.device") == "L3")` |
| Replies in the thread | 41, all from S70 owners. One asks "does it work on the L3?", no answer |
