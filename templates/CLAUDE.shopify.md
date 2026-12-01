# [PROJECT] — Shopify theme / Liquid

## Map
- Sections: `sections/`; snippets: `snippets/`; assets: `assets/`; templates: `templates/`; config: `config/`.
- Theme settings schema changes affect merchant configuration and must be reviewed.

## Verify before done
```bash
shopify theme check
shopify theme dev --store [development-store]
```

## Rules
1. Use Liquid escaping appropriate to context; never inject raw customer or metafield HTML without approval.
2. Preserve storefront accessibility, responsive layout, and no-JavaScript fallback for purchase paths.
3. Keep editable merchant copy in schema/settings rather than hardcoding it.
4. Do not edit checkout, app embeds, analytics, tracking, or production theme deployment without explicit approval.
5. Avoid breaking changes to section settings or blocks. Document any schema migration for the merchant.
6. Test an empty state and a populated state for each changed section.
7. Report theme-check output and the templates/sections manually previewed.
