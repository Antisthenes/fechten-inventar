---
title: "Django `{# #}` comments are single-line only — use `{% comment %}` for multi-line"
date: 2026-05-23
category: design-patterns
module: templates
problem_type: framework_gotcha
component: templates
severity: medium
applies_when:
  - "Writing multi-line documentation comments inside a Django template"
  - "Documenting how a {% block %} slot is intended to be filled by child templates"
  - "Adding inline notes to base.html or other shared shell templates"
tags: [django, templates, comments, framework-gotcha, design-system-v1]
---

# Django `{# #}` comments are single-line only — use `{% comment %}` for multi-line

## Context

Django's templating language has two comment syntaxes that look interchangeable but are not:

- `{# ... #}` — **single-line only**. The parser scans for the closing `#}` on the same line; a newline inside the comment terminates the comment region in an undefined way.
- `{% comment %} ... {% endcomment %}` — proper block comment, can span any number of lines.

The trap is silent: the template still parses, the page still renders, the tests still mostly pass. What goes wrong is that everything *after* the first newline inside a `{# ... #}` block leaks into the rendered HTML as plain text. So a comment like

```django
{# Sticky-action slot. Child templates fill this with a single
   <div class="fi-sticky-action"><div class="fi-sticky-action-inner">...
   containing one hero CTA. When the block is empty, no element is
   rendered and main's bottom padding stays at the tab-bar baseline. #}
```

renders into the page as a literal text block containing `<div class="fi-sticky-action">...` — including the string `fi-sticky-action`, which causes the `:has(.fi-sticky-action)` CSS rule to mis-reserve bottom padding even on pages that don't actually use the slot. A unit test asserting `"fi-sticky-action" not in rendered` catches it immediately. A status-only test does not.

This was discovered in U5 of the design-system-v1 rollout: an empty sticky-action slot test failed because the comment was leaking the class name.

## Guidance

For any template comment longer than one line, use `{% comment %} ... {% endcomment %}`. Reserve `{# ... #}` for short, single-line notes only.

```django
{# Single-line note — fine. #}

{% comment %}
  Multi-line note explaining how this block is intended to be used.
  Safe across newlines. Stripped from rendered output.
{% endcomment %}
```

A useful rule of thumb when reviewing template diffs: if a `{# ... #}` comment spans a line break, it is broken — replace it.

## Detection

The cheapest detection is a single-line test that loads the template and asserts a known class name from *inside* the comment is absent from rendered output:

```python
def test_no_comment_leakage(user):
    rendered = render_base_template(user)
    assert "fi-sticky-action" not in rendered  # only set by child overrides
```

If you commit a multi-line `{# #}` and have no such assertion, expect the symptom to surface visually as stray text on the page, or invisibly as `:has()` and other content-aware CSS rules firing on phantom matches.

## Related

- Django docs: [Templates → Comments](https://docs.djangoproject.com/en/stable/ref/templates/language/#comments)
- See `app/templates/base.html` for the canonical sticky-action slot pattern this learning was extracted from.
