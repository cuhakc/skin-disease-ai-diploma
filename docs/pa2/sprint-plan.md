# PA2 — Sprint plan

## 8.2 Schedule and milestones

Week 4 is the week of 21 December 2026. The plan covers weeks 5–15 and assumes a 15-week course; if the calendar is shorter, Sprint 5 is removed.

![Schedule](gantt.png)

Figure 8. Schedule by backlog item and owner, with milestones M1–M7

| **Milestone** | **Date**    | **Result**                                                       | **Items**    |
|---------------|-------------|------------------------------------------------------------------|--------------|
| M1            | 10 Jan 2027 | Evaluation protocol and data list frozen; PA2 sent to supervisor | PB-01, PB-02 |
| M2            | 15 Jan 2027 | Language review and usability test complete (DIP-36)             | PB-05, PB-08 |
| M3            | 20 Jan 2027 | Clinical-photo and skin-tone results reported (DIP-30)           | PB-06        |
| M4            | 24 Jan 2027 | HTTPS demo on a host in Kazakhstan (DIP-40, due 31 Jan)          | PB-07        |
| M5            | 21 Feb 2027 | Feature freeze: FR-16, FR-17, NFR-08, NFR-09 pass                | PB-13…PB-16  |
| M6            | 7 Mar 2027  | Release candidate tagged                                         | PB-20, PB-21 |
| M7            | 14 Mar 2027 | Final report and rehearsed demo                                  | PB-22        |

## 8.3 Sprint plan

| **Sprint**            | **Dates**       | **Goal**                                                                         | **Arman**    | **Sultan**   | **Almukhammed** |
|-----------------------|-----------------|----------------------------------------------------------------------------------|--------------|--------------|-----------------|
| Sprint 1, weeks 5–6   | 28 Dec – 10 Jan | Approvals requested, evaluation data frozen, texts reviewed                      | PB-02        | PB-03, PB-04 | PB-01, PB-05    |
| Sprint 2, weeks 7–8   | 11 – 24 Jan     | Honest accuracy on non-dermatoscopic photos; HTTPS demo in Kazakhstan; user test | PB-06        | PB-07        | PB-08           |
| Sprint 3, weeks 9–10  | 25 Jan – 7 Feb  | Model adapted to clinical photos; findings fixed; monitoring runs                | PB-09        | PB-10, PB-11 | PB-12           |
| Sprint 4, weeks 11–12 | 8 – 21 Feb      | Unsafe inputs handled; security closed; phone test                               | PB-13, PB-17 | PB-14        | PB-15, PB-16    |
| Sprint 5, weeks 13–14 | 22 Feb – 7 Mar  | On-device prototype (first item to cut); release                                 | PB-18        | PB-21        | PB-19, PB-20    |
| Closing week, week 15 | 8 – 14 Mar      | Final report and defence rehearsal                                               | PB-22        | PB-22        | PB-22           |

**Dependencies and critical chain.** PB-02 → PB-06 → PB-09 → PB-17 / PB-18 → PB-19 decides when the model part ends. Hosting waits for the compliance file (PB-03 → PB-07 → PB-11, PB-14, PB-16). PB-15 shares Sprint 4 with PB-13, so both owners fix the response format on the first day of the sprint. External dependencies: supervisor reply, dataset access, hosting provider. On-device work is proposed to move from 15 February to 7 March, because results on clinical photos matter more.

**Definition of done:** merged pull request with one review, tests and linters pass, requirement status updated in docs/05, evidence link in YouTrack.
