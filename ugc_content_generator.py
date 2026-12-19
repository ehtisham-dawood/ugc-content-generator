#!/usr/bin/env python3
"""Generate UGC hooks, scripts, captions and hashtags from a product brief.

Example:
    python ugc_content_generator.py \
        --product "Glow Serum" \
        --niche skincare \
        --pain "dull, tired-looking skin" \
        --benefit "brighter skin in two weeks"
"""

from __future__ import annotations

import argparse
import re
from dataclasses import dataclass


@dataclass(frozen=True)
class ContentBrief:
    """The product details every piece of content is built from."""

    product: str
    niche: str
    pain: str
    benefit: str
    audience: str = "anyone"


def generate_hooks(brief: ContentBrief, count: int = 5) -> list[str]:
    """Return scroll-stopping opening lines for short-form video."""
    hooks = [
        f"Stop scrolling if you struggle with {brief.pain}.",
        f"I tried {brief.product} for 14 days - here is what happened.",
        f"POV: you finally found a {brief.niche} product that works.",
        f"Nobody talks about this {brief.niche} mistake...",
        f"Three reasons {brief.audience} are switching to {brief.product}.",
        f"If {brief.pain} sounds familiar, watch this.",
        f"I was sceptical about {brief.product} - until I saw the results.",
        f"What I wish I knew before buying {brief.product}.",
        f"This is your sign to fix {brief.pain} for good.",
        f"Rating {brief.product} so you do not have to guess.",
    ]
    return hooks[: max(1, min(count, len(hooks)))]


def generate_scripts(brief: ContentBrief) -> dict[str, list[str]]:
    """Return review, tutorial and story scripts as ordered lines."""
    return {
        "Review": [
            f"Hook: I tested {brief.product} so you do not have to.",
            f"Problem: I was dealing with {brief.pain} every day.",
            f"First impression: It felt simple to add to my {brief.niche} routine.",
            f"Result: The biggest change was {brief.benefit}.",
            "Verdict: Worth trying if the problem sounds familiar.",
            "Call to action: Link in bio if you want to try it.",
        ],
        "Tutorial": [
            f"Hook: Here is how I use {brief.product} in under a minute.",
            "Step 1: Start with a clean, dry base and read the label.",
            "Step 2: Apply a small amount - a little goes a long way.",
            "Step 3: Use it consistently and track your progress weekly.",
            f"Payoff: That routine is how I got {brief.benefit}.",
            "Call to action: Save this for your next routine.",
        ],
        "Story": [
            f"Hook: A month ago, {brief.pain} was ruining my confidence.",
            "Turning point: A friend recommended trying something new.",
            f"Discovery: That is when I found {brief.product}.",
            f"Change: Week by week, I noticed {brief.benefit}.",
            f"Lesson: The right {brief.niche} choice makes all the difference.",
            "Call to action: Follow for the full journey.",
        ],
    }


def generate_captions(brief: ContentBrief) -> list[str]:
    """Return ready-to-post captions in different tones."""
    return [
        f"From {brief.pain} to {brief.benefit} - {brief.product} changed my {brief.niche} game.",
        f"Honest review: would I buy {brief.product} again? Watch to the end.",
        f"Saving you the trial and error. This is what finally worked for {brief.pain}.",
        f"Day one vs today. The difference speaks for itself.",
    ]


def _hashtag(text: str) -> str:
    """Turn a phrase into a single hashtag, e.g. 'glow serum' -> '#GlowSerum'."""
    words = re.findall(r"[A-Za-z0-9]+", text)
    return "#" + "".join(word.capitalize() for word in words)


def generate_hashtags(brief: ContentBrief) -> list[str]:
    """Return deduplicated hashtags mixing niche, product and UGC tags."""
    tags = [
        _hashtag(brief.niche),
        _hashtag(brief.product),
        _hashtag(f"{brief.niche} tips"),
        _hashtag(f"{brief.niche} routine"),
        "#UGC",
        "#UGCCreator",
        "#ProductReview",
        "#HonestReview",
        "#MustHave",
        "#TikTokMadeMeBuyIt",
    ]
    return list(dict.fromkeys(tag for tag in tags if len(tag) > 1))


def render(brief: ContentBrief, hook_count: int = 5) -> str:
    """Render all generated content as a plain-text report."""
    lines = [f"UGC content for {brief.product} ({brief.niche})", "", "Hooks"]
    lines += [f"{i}. {hook}" for i, hook in enumerate(generate_hooks(brief, hook_count), 1)]
    for title, script in generate_scripts(brief).items():
        lines += ["", f"{title} script"]
        lines += [f"- {line}" for line in script]
    lines += ["", "Captions"]
    lines += [f"{i}. {caption}" for i, caption in enumerate(generate_captions(brief), 1)]
    lines += ["", "Hashtags", " ".join(generate_hashtags(brief))]
    return "\n".join(lines)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--product", required=True, help="Product name, e.g. 'Glow Serum'")
    parser.add_argument("--niche", default="lifestyle", help="Niche, e.g. skincare")
    parser.add_argument("--pain", default="the usual frustrations", help="Customer pain point")
    parser.add_argument("--benefit", default="visible results", help="Main benefit")
    parser.add_argument("--audience", default="anyone", help="Target audience")
    parser.add_argument("--hooks", type=int, default=5, help="Number of hooks (1-10)")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    brief = ContentBrief(
        product=args.product,
        niche=args.niche,
        pain=args.pain,
        benefit=args.benefit,
        audience=args.audience,
    )
    print(render(brief, hook_count=args.hooks))


if __name__ == "__main__":
    main()
