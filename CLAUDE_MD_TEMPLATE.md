# CLAUDE.md template chooser

Start with the smallest template that describes your actual project, then replace every bracketed placeholder with a fact.

| Project | File | Installer flag |
|---|---|---|
| Any repository | templates/CLAUDE.universal.md | universal |
| Next.js / TypeScript | templates/CLAUDE.nextjs.md | nextjs |
| Python / FastAPI | templates/CLAUDE.fastapi.md | fastapi |
| Shopify theme / Liquid | templates/CLAUDE.shopify.md | shopify |
| Node API | templates/CLAUDE.node-api.md | node-api |
| React Native | templates/CLAUDE.react-native.md | react-native |

To install without replacing an existing CLAUDE.md:

    bash install.sh --target /path/to/project --stack nextjs

The installer writes CLAUDE.md.guardrails-new when a CLAUDE.md already exists. Review and merge the project-specific facts; short, accurate instructions beat a giant generic policy.
