# ugc-content-generator

A Python CLI that generates UGC hooks, scripts, captions and hashtags from product details.

Give it a product, niche, customer pain point and main benefit, and it produces ready-to-film ideas for short-form video platforms such as TikTok, Reels and Shorts. No dependencies - just Python 3.10 or newer.

## Features

- **Hooks** - up to 10 scroll-stopping opening lines
- **Scripts** - structured review, tutorial and story scripts with calls to action
- **Captions** - ready-to-post captions in different tones
- **Hashtags** - deduplicated tags built from your niche and product

## Usage

```bash
python ugc_content_generator.py \
    --product "Glow Serum" \
    --niche skincare \
    --pain "dull, tired-looking skin" \
    --benefit "brighter skin in two weeks"
```

### Example output

```text
UGC content for Glow Serum (skincare)

Hooks
1. Stop scrolling if you struggle with dull, tired-looking skin.
2. I tried Glow Serum for 14 days - here is what happened.
...

Review script
- Hook: I tested Glow Serum so you do not have to.
...

Hashtags
#Skincare #GlowSerum #SkincareTips #SkincareRoutine #UGC #UGCCreator ...
```

## Options

| Option | Description |
| --- | --- |
| `--product` | Product name (required) |
| `--niche` | Niche, e.g. `skincare` (default: `lifestyle`) |
| `--pain` | Customer pain point |
| `--benefit` | Main benefit |
| `--audience` | Target audience (default: `anyone`) |
| `--hooks` | Number of hooks to generate, 1-10 (default: `5`) |

Run `python ugc_content_generator.py --help` for full details.
