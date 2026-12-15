# Diagrams

Editable PlantUML sources are in source/. Exported PNG and SVG files belong in exports/.

## Sources

- source/system-context.puml
- source/use-case.puml
- source/component.puml
- source/deployment.puml
- source/sequence-analyze.puml, source/sequence-auth.puml
- source/class-backend.puml, source/er-diagram.puml
- source/state-diagnosis.puml
- source/activity-ml-pipeline.puml

The diagrams describe the system implemented in the readiness stage (December 2026); see docs/06-architecture.md for the purpose of each diagram.

## Export

Install a Java runtime and the PlantUML command-line tool, then run this from the repository root:

    make -C diagrams export

The Makefile renders both PNG and SVG outputs into exports/. To choose a different PlantUML executable, pass PLANTUML=/path/to/plantuml to make. Do not edit exported files as the only source; update the PlantUML files and regenerate the exports.
