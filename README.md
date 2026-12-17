# Mo Moves website source

This branch holds the generator, not the live site. `main` is the live site (built files only), deployed by Hostinger.

Build: `pip install pillow` then `python3 build.py prod` (writes dist/), copy dist/ contents to the root of `main`. `python3 tools/audit.py dist` checks SEO rules.
