# R18 • placement against Goal V1.2

[Front comparison](../../reports/kagari_r18/natural-relaxed.jpg).
Approximate visual picks on the model and art panels, **not**
pixel correspondences. Use the 1,110 px-high picture areas, ignoring
the title and footer. No rotation or local warping. The model uses
a temporary arm/hand pose. The owner sketch has its own camera and pose.

Scale from the top of the hood to the soles. R18: y = 35 to 1080.
Goal: y = 14 to 1058. The normalized position is
`100 * (y - top) / (sole - top)`. A positive difference indicates
a lower point on the model. A few pixels of picking uncertainty and
the pose difference matter; the table is a guide for visual review.

| Visible cue | R18 y | Goal y | R18 % | Goal % | Difference (pp) |
|---|---:|---:|---:|---:|---:|
| Eye line | 123 | 95 | 8.4 | 7.8 | 0.7 |
| Chin | 183 | 153 | 14.2 | 13.3 | 0.8 |
| Clasp disks | 229 | 193 | 18.6 | 17.1 | 1.4 |
| Lowest outside shoulder hem | 292 | 281 | 24.6 | 25.6 | -1.0 |
| Start of linen | 405 | 370 | 35.4 | 34.1 | 1.3 |
| Central belt buckle | 450 | 403 | 39.7 | 37.3 | 2.5 |
| Lower glove fingertip | 631 | 566 | 57.0 | 52.9 | 4.2 |
| Upper thigh buckle | 607 | 519 | 54.7 | 48.4 | 6.4 |
| Lower thigh buckle | 664 | 564 | 60.2 | 52.7 | 7.5 |
| Top of boot shaft | 779 | 741 | 71.2 | 69.6 | 1.6 |
| Center of ankle buckle | 951 | 945 | 87.7 | 89.2 | -1.5 |
| Middle of cape hem | 842 | 850 | 77.2 | 80.1 | -2.9 |

Absolute vertical deviation: around **1.5 percentage points** median,
**2.6 points** mean. Nine of the twelve cues are within three points.
The greatest offset is the lower thigh buckle, followed by the upper
buckle and the lower fingertip. Horizontal widths are not captured
here; compare the wider cape and more substantial forearm wraps in
the images. These checks cannot be converted to a likeness percentage
and do not score color, surface finish, expression or motion.
