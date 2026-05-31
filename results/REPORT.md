# Broken-Telephone Run Report

- **Model:** `sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2`
- **Sentences:** 6
- **Mean round-trip distance:** 0.2926 (moderate)
- **Best preserved:** `musketeers`
- **Most distorted:** `early-bird`

## Round-trip summary

| Sentence | Round-trip distance | Similarity | Quality |
| --- | --- | --- | --- |
| `musketeers` | 0.0000 | 1.0000 | excellent |
| `early-bird` | 0.8177 | 0.1823 | high |
| `spirit-flesh` | 0.0569 | 0.9431 | excellent |
| `time-arrow` | 0.0601 | 0.9399 | excellent |
| `meeting` | 0.0107 | 0.9893 | excellent |
| `break-a-leg` | 0.8103 | 0.1897 | high |

## Per-stage drift from the original

### `musketeers`

| Step | Lang | Hop | Distance from original | Text |
| --- | --- | --- | --- | --- |
| 0 | en | original | 0.0000 | One for all and all for one |
| 1 | fr | en->fr | 0.0285 | Un pour tous et tous pour un |
| 2 | he | fr->he | 0.0441 | אחד למען כולם וכולם למען אחד |
| 3 | en | he->en | 0.0000 | One for all and all for one |

### `early-bird`

| Step | Lang | Hop | Distance from original | Text |
| --- | --- | --- | --- | --- |
| 0 | en | original | 0.0000 | The early bird catches the worm |
| 1 | fr | en->fr | 0.8003 | L'avenir appartient à ceux qui se lèvent tôt |
| 2 | he | fr->he | 0.8759 | העתיד שייך למשכימי קום |
| 3 | en | he->en | 0.8177 | The future belongs to early risers |

### `spirit-flesh`

| Step | Lang | Hop | Distance from original | Text |
| --- | --- | --- | --- | --- |
| 0 | en | original | 0.0000 | The spirit is willing but the flesh is weak |
| 1 | fr | en->fr | 0.2674 | L'esprit est ardent mais la chair est faible |
| 2 | he | fr->he | 0.1592 | הרוח חפצה אך הבשר חלש |
| 3 | en | he->en | 0.0569 | The spirit desires but the flesh is weak |

### `time-arrow`

| Step | Lang | Hop | Distance from original | Text |
| --- | --- | --- | --- | --- |
| 0 | en | original | 0.0000 | Time flies like an arrow |
| 1 | fr | en->fr | 0.0767 | Le temps file comme une flèche |
| 2 | he | fr->he | 0.0959 | הזמן חולף כמו חץ |
| 3 | en | he->en | 0.0601 | Time passes like an arrow |

### `meeting`

| Step | Lang | Hop | Distance from original | Text |
| --- | --- | --- | --- | --- |
| 0 | en | original | -0.0000 | The meeting is scheduled for three o'clock tomorrow afternoon |
| 1 | fr | en->fr | 0.0317 | La réunion est prévue pour trois heures demain après-midi |
| 2 | he | fr->he | 0.1089 | הפגישה קבועה לשעה שלוש מחר אחר הצהריים |
| 3 | en | he->en | 0.0107 | The meeting is set for three o'clock tomorrow afternoon |

### `break-a-leg`

| Step | Lang | Hop | Distance from original | Text |
| --- | --- | --- | --- | --- |
| 0 | en | original | -0.0000 | Break a leg |
| 1 | fr | en->fr | 0.6753 | Merde ! |
| 2 | he | fr->he | 0.7738 | בהצלחה! |
| 3 | en | he->en | 0.8103 | Good luck! |

