## v0.2.0 (2026-04-25)

### Feat

- **ui**: add ButtonGroup
- **ui**: add Button ABC + 2 concrete subclasses
- add optional alpha_tracker to TrackedAnimationMixin
- add animations utilities
- add code highlighting utility
- add `is_clip_static` property
- **stencil**: add Stencil utility

### Fix

- **stencil**: use match_points instead of set_points
- call the updater initially
- add missing imports in __init__.py
- add clip to Stencil so that it moves around with it

### Refactor

- **animations**: TrackedAnimation turned into a Mixin
