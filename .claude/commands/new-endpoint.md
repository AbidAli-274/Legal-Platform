---
description: Add a DRF endpoint following the repo's api/ layout
argument-hint: <app> <Model>
allowed-tools: Read, Grep, Glob, Edit, Write
---

Add an API for: $ARGUMENTS

Use the api-designer subagent's rules: list and detail serializers, a FilterSet, a ViewSet with `IsAdminUser` and
`StandardPagination`, exports, a route, and API tests for permissions, filtering and validation.
