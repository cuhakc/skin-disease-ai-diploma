# PA2 — Standards check

Reference numbers follow the PA2 report.


The check records what was used and what was left out. Clause numbers were taken from the published tables of contents; the team does not claim conformity with either standard.

## 2.1 ISO/IEC/IEEE 29148:2018 \[20\]

| **Clause**                                       | **Applied to**                                            | **Applicable** | **Result**                                                                                                                                         |
|--------------------------------------------------|-----------------------------------------------------------|----------------|----------------------------------------------------------------------------------------------------------------------------------------------------|
| 5.2.5 Characteristics of individual requirements | FR-02, FR-16, NFR-01                                      | Yes            | Each has one capability, a number and a test. NFR-04 had no numeric target in v1.0; 0.80 from PA1 objective O2 was added.                          |
| 5.2.2 Stakeholders                               | App user, supervisor, team; specialist outside the system | Yes            | No specialist was interviewed; recorded as a gap (R-04).                                                                                           |
| 9.6 SRS content                                  | docs/05                                                   | Partly         | Scope, functions, performance, constraints and verification are covered. Separate StRS and SyRS documents are not needed for one software product. |
| 6.6.2 Change management                          | Requirements v1.0 → v1.1                                  | Yes, light     | Change table in docs/05 plus Git history; no change board for a team of three.                                                                     |

## 2.2 ISO/IEC/IEEE 42010:2022 \[21\]

| **Clause**                         | **Applied to**                                                                                                        | **Applicable** | **Result**                                                                                                                                                              |
|------------------------------------|-----------------------------------------------------------------------------------------------------------------------|----------------|-------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| 6.2, 6.4 Stakeholders and concerns | User: privacy, clear result. Supervisor: evidence, safety. Team: testability, one deployable. Operator: updates, cost | Yes            | Each view in Section 3 states its purpose for these stakeholders.                                                                                                       |
| 6.6, 6.7 Viewpoints and views      | Context, functional, component, data, runtime, deployment views (UML, ER)                                             | Yes            | 10 diagrams; notation is PlantUML UML.                                                                                                                                  |
| 6.9 Correspondences                | View consistency rules                                                                                                | Yes            | Checked on 22 Dec: component names equal package names; ER tables equal Alembic revision 0001; the use-case view still said deletion timing was open and was corrected. |
| 6.10 Decisions and rationale       | ADR-1…ADR-8                                                                                                           | Yes            | Section 4.                                                                                                                                                              |
| Architecture frameworks            | –                                                                                                                     | No             | One product, no enterprise framework needed.                                                                                                                            |

## 2.3 National requirements of Kazakhstan

This is a student reading of the law, not legal advice. The list still has to be confirmed with the supervisor.

| **Act**                                                    | **What matters for the project**                                                                                                                                 | **Applicability**                                                                                                | **Effect**                                        |
|------------------------------------------------------------|------------------------------------------------------------------------------------------------------------------------------------------------------------------|------------------------------------------------------------------------------------------------------------------|---------------------------------------------------|
| Law No. 94-V on personal data \[12\], \[24\], Art. 12      | Personal data are kept in a database or digital object located in Kazakhstan (wording in force from 25 Aug 2026)                                                 | Applies: e-mail, photo and result belong to an account                                                           | NFR-08, ADR-8, R-08                               |
| Law No. 94-V, Art. 19-1 \[24\]                             | Automated processing that affects a person’s rights needs consent or a legal basis; the process must be explained; objections are answered within 3 working days | Probably applies in part: the result is advice, not a decision. Implemented as a precaution                      | FR-01, FR-17                                      |
| Law No. 230-VIII on artificial intelligence \[22\], \[23\] | In force since 18 Jan 2026. Users are told they deal with AI; the owner sets the risk class, manages risks and keeps technical documentation                     | Applies to public use. Risk class not yet determined                                                             | NFR-09, PB-03                                     |
| Code No. 360-VI on public health \[29\]                    | Medical devices need state registration                                                                                                                          | Open: whether decision-support software is a medical device must be checked before any release beyond the course | Out of scope for the capstone; no clinical claims |
| National editions of standards (ST RK, GOST)               | Possible department rules for document format                                                                                                                    | Not identified yet                                                                                               | Question to the supervisor                        |
