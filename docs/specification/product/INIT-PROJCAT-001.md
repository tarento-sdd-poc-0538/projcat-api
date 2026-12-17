# INIT-PROJCAT-001 — spec slice for projcat-api

| Field | Value |
|-------|-------|
| Initiative | INIT-PROJCAT-001 |
| PRD | `projcat-meta/prd/INIT-PROJCAT-001.md` |
| PRD digest (H1) | `sha256:dbb5484d75a655e5a847e987bd357858366fcecf90bcebfb4982546874e0c789` |
| Meta PR | https://github.com/tarento-sdd-poc-0538/projcat-meta/pull/2 (merged to `develop` as `6bbada17270085d67b5e690a3503aed5ee094fe2`) |
| Meta PR approved head (G1) | `a614c99907068c4ec2c8df6735ebf67ee99fbbc7` |
| Impact map | `projcat-meta/prd/reports/Impact-Map-INIT-PROJCAT-001.md` |
| Impact-map revision (H3) | `3` |
| Repo scope digest (H2) | `sha256:d358ec27359660bd8ede2caee7d50b767a22367fb74b42b0daaa21f20b760fa2` (recomputed from the map's canonical payload: match) |
| Tech-lead approval | Review `PRR_kwDOWUo4tM8AAAABe4PnXw` by `devendra-tarento`, APPROVED, submitted 2026-12-16T08:21:12Z, `commit_id` = `a614c99…` (equals approved head); body attests map_revision 3 and the H1 digest |
| Repo | tarento-sdd-poc-0538/projcat-api |
| Date | 2026-12-17 |
| Status | Draft — dev review required before Forge publish |

> **H4 citations:** The H1–H3 (and G1) rows above are the durable authority
> carrier for mid-lane freshness. Feas / TDD / plan digests are walk-time only
> and may be purged at initiative closure — see
> `prayog-skills/references/artifact-write-contract.md`.

## Overview

projcat-api is the system of record for the Project Catalogue and the **only**
place where visibility tiers, confidential-client masking and role rules are
enforced. It delivers: project records and their lifecycle; membership, team
history and final team; closure and roll-off handovers, ownership handover,
reassignment and custodians; tier-respecting search; review, stale, overdue and
coverage measures; maintained value lists and requests; leadership role and
Commercial-access approvals; audit and denied-access logging; and employee
identity and exit status taken from the organization SSO/directory. It is the
provider of CTR-01.

Out of scope: every screen, rendering and session UI (projcat-web); the SSO/
directory itself (external dependency); outbound notifications; resourcing/CRM/
finance sync; document hosting (PRD §3 non-goals). Ownership: this spec states
observable behavior only. Storage, framework, transport and module layout are
routed to feasibility / technical review and are not decided here.

PRD requirement ids are carried **unchanged** (`REQ-01`…`REQ-35`) so traceability
is one-to-one. Three engineering-minted rows (`REQ-36`…`REQ-38`) make PRD §7 and
§9 behavior testable and name their PRD source.

## Access and field model (field meaning)

Tiers are cumulative: Commercial ⊇ Team ⊇ Basic. Each viewer receives, per project,
the highest tier they are entitled to (PRD §4).

| Viewer (per project) | Basic | Team | Commercial |
|----------------------|:-----:|:----:|:----------:|
| Any current employee | ✓ | — | — |
| Active member; final-team member of a closed project | ✓ | ✓ | — |
| Ops/PMO admin | ✓ | ✓ (all projects) | — |
| Owner (PM or custodian) | ✓ | ✓ | ✓ — except an admin without leadership, until approved (REQ-29) |
| Leadership | ✓ | ✓ (all) | ✓ (all) |

An admin who also holds leadership is treated as leadership.

| Tier | Fields delivered |
|------|------------------|
| Basic | name; client (or descriptor if confidential); domain, industry, tech stack; start date; status; owner; planned end date; actual end date (past); approximate/unknown date markers; stale flag; last-confirmed date; overdue-for-closure flag; "reusable as reference"; confidential flag |
| Team | members with roles and optional responsibilities; optional architecture summary; team history; final team; closure and roll-off handover content; links; planned-end-date history; last planned end date kept at closure; last-edited-by and time; approval state of Commercial access for an admin owner/custodian |
| Commercial | contract type, contract value band (not exact value), billing model, commercial contact (PRD OQ-06 default; see Q-04) |
| Outside tiers | next review due date — delivered only to the project's owner and to admins |

## Functional requirements

Evidence layer: *unit* = isolated behavior test; *live* = verify against a running
service per `tests/README.md`, citing the capability/journey; *inspection* = review.

| ID | Requirement | PRD source | Condition / event | Observable result | Evidence layer |
|----|-------------|-----------|-------------------|-------------------|----------------|
| REQ-01 | An admin can create a project record with mandatory Basic fields and an owner. | PRD REQ-01, CAP-01 | Admin saves a record with name, client (or descriptor), domain, industry, tech stack (from maintained lists, REQ-25), start date, status, owner and — for an active project — planned end date | Record exists and is listed to all employees at Basic tier. An optional Team-tier architecture summary may be recorded; it is not checked by REQ-02 nor by the closure gate (REQ-12) | unit; live CAP-01, J-01 |
| REQ-02 | A record cannot be saved with a mandatory field missing. | PRD REQ-02, CAP-01 | Save with a mandatory field missing | Save rejected and each missing field identified; a date marked approximate/unknown counts as present (REQ-04) | unit |
| REQ-03 | The owner can edit their project at all tiers, including after closure. | PRD REQ-03, CAP-01 | Owner edits own project | Change visible to entitled viewers; last-edited-by and time recorded; post-closure changes to membership, final team or team history are audit-logged (who, when, before/after); closure-handover edits are limited per REQ-12 | unit; live CAP-01 |
| REQ-04 | An admin can back-fill a past project with an owner, Basic and Team fields. | PRD REQ-04, CAP-01 | Admin creates a record with status past | Record listed as past with end date and owner; final team recorded; any date may be marked *approximate* or *unknown* and the marker satisfies REQ-02; closure-handover fields (incl. "reusable as reference") optional; not subject to the closure gate (REQ-12); an actual end date before the start date is rejected | unit; live J-01 |
| REQ-05 | The owner can change the planned end date of an active project; every change is kept. | PRD REQ-05, CAP-01 | Owner sets a new planned end date | New date delivered; each previous date, who changed it and when delivered at Team tier (members, owner, admin, leadership). A date before the start date is rejected; a date already in the past is accepted | unit; live CAP-01, J-08 |
| REQ-06 | Each viewer receives exactly the fields of the highest tier they are entitled to for that project, and of every lower tier, and no field of a higher tier. | PRD REQ-06, CAP-02 | Any authenticated employee reads any project through any read surface (record read, list, search result) | Only fields of the viewer's tier and below are present in the response; higher-tier fields are absent, not blanked or hidden | unit; live CAP-02, J-02, J-09 |
| REQ-07 | Entitlement is evaluated per project on every read. | PRD REQ-07, CAP-02 | User is a member of project A and not of project B | A delivered at Team tier, B at Basic tier; a change in membership, role, ownership or leadership takes effect on the user's next request, not at session expiry | unit; live CAP-02, J-03 |
| REQ-08 | Only current employees can use the catalogue. | PRD REQ-08, CAP-02 | Unauthenticated person or an exited employee makes any call | Call denied; no project data returned; exit status from the directory applies on the next request | unit; live CAP-02 |
| REQ-09 | When a project closes, its active members become the final team and keep Team-tier access for as long as they are employed. | PRD REQ-09, CAP-02, CAP-04 | Owner closes a project with active members; or after closure the owner/admin adds or removes a final-team member | Final team members still receive Team tier after closure; adding grants Team access, removing revokes it on the person's next request; each change is audit-logged (REQ-03, REQ-24); exit ends all access (REQ-08) | unit; live CAP-02, J-04 |
| REQ-10 | The owner can add a member with a role (and optional responsibilities) to an active project. | PRD REQ-10, CAP-03 | Owner adds a person with a role | Person is an active member with role and any responsibilities; receives Team tier on their next request | unit; live CAP-03, J-03 |
| REQ-11 | Rolling a member off an active project records their history and revokes Team access. | PRD REQ-11, CAP-03, CAP-04 | Owner rolls off a member | Member appears in team history with role and start/end dates; the member's next read is at the tier the matrix still gives them | unit; live CAP-04, J-05 |
| REQ-12 | A project cannot be closed without a completed closure handover. | PRD REQ-12, CAP-04 | Owner closes a project | Close succeeds only when all closure-handover fields are present (PRD OQ-11 default: outcome summary, confirmed tech stack, confirmed final team, reusable as reference yes/no/ask client); status becomes past with an actual end date; last planned end date kept alongside it; project stays listed and searchable. After submission the owner or an admin may edit handover fields but no mandatory field may be emptied; every edit is audit-logged (who, when, before/after). A handover cannot be deleted. An actual end date before the start date is rejected | unit; live CAP-04, J-04 |
| REQ-13 | An owner cannot leave ownership without naming a successor. | PRD REQ-13, CAP-04 | Owner hands over ownership | Successor (must be a current employee) is shown as owner; previous owner kept in team history; previous owner loses Commercial, keeps Team only while an active member, and on a closed project loses Team unless in the final team | unit; live CAP-04, J-06 |
| REQ-14 | An admin can assign a custodian and complete a closure or roll-off handover for a person who exited without doing it. | PRD REQ-14, CAP-04 | Owner or member exited; or the owner of a closed project exited | Handover recorded as completed by the admin on that person's behalf; the record always has an owner (custodian assigned); an admin custodian receives Commercial only after leadership approval (REQ-29) | unit; live J-06 |
| REQ-15 | Users can search by free text and filter by domain, industry, tech stack, status and date range. | PRD REQ-15, CAP-05 | User submits a query and/or filter values from the maintained lists | Matching projects listed. Values within one filter combine with OR; different filters combine with AND. Date range matches projects whose active span (start to actual end, or to today if active) overlaps the range; a project with unknown start or actual end date never matches a date range; approximate dates match as recorded. A tech-stack filter matches projects that include the value | unit; live CAP-05, J-02 |
| REQ-16 | Search never matches on, or returns, content above the viewer's tier. | PRD REQ-16, CAP-05, CAP-02 | Viewer searches a term that occurs only in fields above their tier for a project, or only in a masked client name | That project is not returned for that term; no snippet or highlight derived from hidden content is returned; result counts and facets reveal nothing above the viewer's tier | unit; live CAP-05, J-02 |
| REQ-17 | Each active record has a review due date per the review cycle. | PRD REQ-17, CAP-06 | Record created or confirmed current | Next review due date = confirmation (or creation) date + review cycle (PRD OQ-01 default: 90 days); delivered only to the owner and admins | unit |
| REQ-18 | The owner can confirm the record is current. | PRD REQ-18, CAP-06 | Owner confirms | Last-confirmed date updated, stale flag cleared, due date recomputed (REQ-17) | unit; live J-07 |
| REQ-19 | Active records past their review due date are flagged stale to every viewer. | PRD REQ-19, CAP-06 | Review due date passes unconfirmed | Stale indicator with last-confirmed date present on the record and on its search result for every viewer; record remains visible | unit; live CAP-06, J-07 |
| REQ-20 | Active projects past their planned end date are flagged overdue for closure. | PRD REQ-20, CAP-06 | From the day after the planned end date while the project is not closed | Overdue-for-closure indicator on the record and search result for every viewer and in the coverage view; clears only while the planned end date is today or later; independent of the kill-measure grace period | unit; live CAP-06, J-08 |
| REQ-21 | Admins can see the two kill-criterion measures for a chosen period. | PRD REQ-21, CAP-06 | Admin opens the coverage view and picks a period | **(a)** Of projects whose planned end date falls in the period — taken as recorded at the **start** of the period (rescheduling in-period does not remove a project; a project with none at period start uses its first date recorded in-period; one moved earlier into the period in-period counts at its new date) — the % closed with a completed closure handover on or before the end of the grace period after that date (PRD OQ-01 default: 30 days; early closure counts as on time). Projects whose grace period has not ended by period end are excluded from the denominator and listed as *pending*. Back-filled records are excluded. **(b)** % of active records stale at period end. Each measure lists the projects behind it. Thresholds (75% / 40%) are reported against, not enforced | unit; live CAP-06, J-08 |
| REQ-22 | An admin can mark a project confidential with a generic client descriptor. | PRD REQ-22, CAP-07 | Admin sets the confidential flag | Saved only when a descriptor is provided; otherwise rejected | unit |
| REQ-23 | Viewers at Basic tier see only the descriptor of a confidential project, never the client name. | PRD REQ-23, CAP-07 | Basic-only viewer lists, reads or searches a confidential project | Descriptor delivered; the real client name is absent from every response, including search results and any derived text | unit; live CAP-07, J-02 |
| REQ-24 | An admin can edit Basic and Team fields of any project, active or past. | PRD REQ-24, CAP-01 | Admin edits a project they do not own | Change saved and visible to entitled viewers; last-edited-by and time recorded; post-closure membership/final-team/team-history changes audit-logged; handover edits limited per REQ-12; Commercial fields are not delivered to or editable by the admin unless leadership or approved under REQ-29 | unit; live CAP-01 |
| REQ-25 | Domain, industry and tech stack take values only from the admin-maintained lists. | PRD REQ-25, CAP-08 | Admin or owner sets these fields | Only current-list values accepted; cardinality per PRD OQ-15 default: industry exactly one; domain and tech stack one or more | unit; live CAP-08 |
| REQ-26 | An admin can add, rename, retire and merge list values. | PRD REQ-26, CAP-08 | Admin changes a list | Added value becomes choosable; a renamed value shows its new name on every project using it; a duplicate name is rejected and the existing value identified | unit; live CAP-08, J-10 |
| REQ-27 | Retiring or merging a value in use moves its projects to a replacement value. | PRD REQ-27, CAP-08 | Admin retires or merges a value used by projects | Admin must name a replacement, else rejected; every affected project carries the replacement (once, if it already had it); filtering by the replacement returns them; the retired value can no longer be chosen | unit; live CAP-08 |
| REQ-28 | An owner can request a missing value; an admin approves or rejects it. | PRD REQ-28, CAP-08 | Owner submits a value request | Request visible to admins with requester; on approval the value is added; the requester can read the request's status (pending / approved / rejected); on rejection the project keeps its existing value | unit; live CAP-08, J-10 |
| REQ-29 | An owner or custodian who is an admin without leadership has Team-tier rights only on that project until leadership approves Commercial access. | PRD REQ-29, CAP-02 | Such an admin is assigned owner/custodian (REQ-14, REQ-30); or an owner/custodian becomes an admin (REQ-33); or an admin owner/custodian loses leadership (REQ-32) | Commercial fields are not delivered to that admin from their next request until a leadership user approves; approval, denial are audit-logged (who, when); while pending or after denial, leadership may edit that project's Commercial fields; a denied request can be raised again by the admin owner; the restriction follows current admin status and lifts when they stop being an admin | unit; live CAP-02, J-06 |
| REQ-30 | An owner or an admin can reassign ownership at any time to a current employee. | PRD REQ-30, CAP-04 | Owner or admin names a new owner | New owner shown; only current employees accepted; change audit-logged; REQ-29 applies if the new owner is a non-leadership admin; previous owner loses Commercial, keeps Team only while an active member, and is kept in team history (as REQ-13) | unit; live CAP-04, J-06 |
| REQ-31 | The owner or an admin can add, edit and remove labelled links (wiki, repository, CRM). | PRD REQ-31, CAP-01 | Owner or admin saves, changes or removes a link | Link delivered at Team tier; only the link is stored; access to the target is governed by the target system | unit |
| REQ-32 | An admin can grant and revoke the leadership role. | PRD REQ-32, CAP-02 | Admin grants or revokes leadership for a user | The user's next request reflects the new tier; each change audit-logged (who, when); revoking from an admin owner/custodian triggers REQ-29 and raises a request (REQ-35) | unit |
| REQ-33 | Admin rights follow membership of the admin SSO group; there is no in-app grant or removal. | PRD REQ-33, CAP-02 | A user is added to or removed from the admin SSO group | Admin capabilities follow the group on the user's next request; no operation grants or removes admin rights | unit |
| REQ-34 | Records whose owner exited, and active members who exited without roll-off, are surfaced in the coverage view. | PRD REQ-34, CAP-04, CAP-06 | Owner or an active member exits the company | Record listed until a custodian is assigned; an exited active member listed until rolled off | unit; live CAP-06, J-06 |
| REQ-35 | Leadership can list pending Commercial-access requests and approve or deny them. | PRD REQ-35, CAP-02 | Trigger events of REQ-29, or an admin owner re-raises a denied request | Pending requests listed to leadership with project and requesting admin; each approved or denied per REQ-29. A pending request is withdrawn — audit-logged (who, when, reason) and removed from the list, and cannot then be approved — when the admin stops being owner/custodian (REQ-30 or exit), stops being an admin (REQ-33) or gains leadership (REQ-32) | unit; live CAP-02, J-06 |
| REQ-36 | A concurrent edit never silently overwrites another edit. *(Engineering-minted; source PRD §7 last row.)* | PRD §7 (REQ-03 / REQ-24 concurrent-edit row) | Two people save changes to the same record based on the same prior state | The second save is rejected with an explicit conflict indication; stored data is the first save; the saver can re-read the current state and re-submit | unit; live CAP-01 |
| REQ-37 | Every audited event is recorded durably with who, when and what. *(Engineering-minted; source PRD §9 Security.)* | PRD §9 Security | Any of: Commercial field change; confidential flag change; leadership grant/revoke; owner reassignment; leadership approval, denial, withdrawal; planned-end-date change; post-closure membership/final-team change; closure-handover edit; list retirement or merge; admin-completed handover | An audit entry exists with actor, time, event type, project/subject, and before/after where the PRD requires it; entries cannot be edited or deleted through the service; audit content is readable only by admins | unit; live CAP-02 |
| REQ-38 | Denied attempts to reach Team or Commercial content are logged for review. *(Engineering-minted; source PRD §9 Observability.)* | PRD §9 Observability | A request would have returned Team or Commercial data above the caller's tier, or an exited/unauthenticated caller is rejected | A denial entry exists with caller identity (if any), project, requested tier and time; the response itself leaks nothing above the caller's tier | unit |

> **Id convention:** `REQ-*` is canonical (`prayog-skills/references/id-conventions.md`).
> REQ-01…35 reuse the PRD ids one-for-one. REQ-36…38 are minted here, not in the PRD.

## Capabilities (carried from PRD)

| ID | Capability | Journeys | Notes |
|----|------------|----------|-------|
| CAP-01 | Maintain project records (create, edit, back-fill, planned end date) | J-01, J-04, J-08 | REQ-01–05, 24, 31, 36. API owns data and write rules |
| CAP-02 | Per-project cumulative tiered visibility | J-02, J-03, J-04, J-05, J-06, J-09 | REQ-06–09, 29, 32, 33, 35, 37, 38. All enforcement lives here |
| CAP-03 | Team membership management | J-03, J-05 | REQ-10, 11 |
| CAP-04 | Handover capture at closure and roll-off | J-04, J-05, J-06 | REQ-09, 11–14, 30, 34 |
| CAP-05 | Search and filter the register | J-02 | REQ-15, 16 |
| CAP-06 | Freshness and overdue-closure tracking | J-06, J-07, J-08 | REQ-17–21, 34. In-app flags are data fields here; indicators render in projcat-web |
| CAP-07 | Confidential-client masking | J-02 | REQ-22, 23 |
| CAP-08 | Maintained value lists for domain, industry, tech stack | J-01, J-10 | REQ-25–28 |

## Journeys (carried from PRD)

The API serves the data and rules for every journey; screens are projcat-web's.

| ID | Actor | Trigger | Main flow | Primary edge | Abandon | Caps |
|----|-------|---------|-----------|--------------|---------|------|
| J-01 | Ops/PMO admin | Project won, or past project to back-fill | Create record → fill Basic (and Team for back-fill) picking list values → assign owner → listed | Original PM left → custodian assigned (REQ-14) | Mandatory field missing → not saved | CAP-01, CAP-08 |
| J-02 | Employee / pre-sales | Wants to know what the company has done in a domain/tech | Search + filters → open project → own tier | Confidential project → descriptor instead of client | No match → the response lets the user tell which filters produced no results | CAP-02, CAP-05, CAP-07 |
| J-03 | Joiner + owner | Person joins a project | Owner adds person with role → person reads project at Team tier | Member of two projects → Team on both, Basic elsewhere | Owner never adds them → stays Basic | CAP-02, CAP-03 |
| J-04 | Owner + final team | Project ends | Owner fills closure handover → closes → status past; active members become final team and keep Team | Handover incomplete → close rejected | Owner leaves before closing → J-06 | CAP-01, CAP-02, CAP-04 |
| J-05 | Owner + rolling-off member | Member leaves an active project | Owner rolls member off → history recorded → member's next read at Basic | Member exits company → all access ends (REQ-08) | — | CAP-02, CAP-03, CAP-04 |
| J-06 | Outgoing owner / admin | Owner moves on or exits | Outgoing owner names successor → successor owns | Exited without handover → admin assigns custodian and completes handover (REQ-14); admin custodian without leadership → Commercial withheld until approved (REQ-29); exited owner listed in coverage view (REQ-34) | — | CAP-02, CAP-04, CAP-06 |
| J-07 | Owner | Review due date reached | Owner reviews → updates → confirms current | Owner ignores → stale flag to everyone | — | CAP-06 |
| J-08 | Owner / admin | Planned end date passes | Project flagged overdue → owner closes (J-04) or sets new planned end date | Owner keeps moving date → each change visible at Team tier | Nobody acts → stays overdue; counts against measure (a) | CAP-01, CAP-06 |
| J-09 | Leadership / admin | Needs a view of a project they are not on | Opens project → leadership gets all tiers; admin Basic + Team | Admin without leadership requests Commercial → not delivered | — | CAP-02 |
| J-10 | Owner + admin | Owner needs a value not on a list | Saves with closest value, requests new value → admin approves → value added → owner updates | Admin rejects → owner sees rejected; project keeps value | Admin never decides → request stays pending, visible to admins | CAP-08 |

## Negative and failure paths

| REQ | Condition | Required behavior | Why it matters | Evidence |
|-----|-----------|-------------------|-----------------|----------|
| REQ-06 | Viewer reads a project directly (e.g. via a shared link) above their tier | Only their tier's fields and lower are returned | Commercial leakage is the highest-impact failure | unit; live J-09 |
| REQ-16 / REQ-23 | Search term matches only hidden fields or a masked client name | No result on that term, no snippet, no leaking count/facet | Search is the most likely leak route | unit; live J-02 |
| REQ-07 / REQ-11 | Member rolled off while their session is open | Next request returns the remaining tier | Revocation must take effect, not wait for session expiry | unit; live J-05 |
| REQ-08 / REQ-09 | Final-team member exits the company | All access ends whatever final-team status says | Final-team access lasts only while employed | unit |
| REQ-08 | Directory cannot be reached to resolve identity or exit status | Request denied (fail closed); no project data; condition logged. Default pending Q-02 | Failing open would let exited people read NDA-bound data | unit |
| REQ-12 | Owner closes without a complete handover | Close rejected; missing fields identified; status unchanged | Closure is the moment knowledge leaves | unit; live J-04 |
| REQ-13 / REQ-14 | Owner exits without handing over | Admin assigns custodian and completes handover; record never ownerless | Otherwise the record dies with the owner | unit; live J-06 |
| REQ-05 / REQ-20 | Owner keeps pushing the planned end date | Allowed; every change kept and visible at Team tier; in-period changes do not remove the project from measure (a) | Extensions are real; gaming must be visible, not blocked | unit |
| REQ-05 | New planned end date already in the past | Accepted; project stays overdue | Owners can record the true date without clearing the flag | unit |
| REQ-05 / REQ-01 | Planned end date before start date | Rejected | A date before the project began cannot be real | unit |
| REQ-04 / REQ-12 | Actual end date before start date | Rejected | Same | unit |
| REQ-20 | Project ended but nobody closed it | Flagged overdue; counts against measure (a) | The failure the handover approach exists to catch | unit; live J-08 |
| REQ-19 | Owner never confirms a long-running record | Stays visible, flagged stale | Hiding stale records would hide the problem | unit |
| REQ-22 | Confidential flag without descriptor | Save rejected | Prevents a blank or real client label | unit |
| REQ-03 / REQ-24 | Non-owner, non-admin attempts an edit | Rejected; record unchanged; denial logged (REQ-38 where a tier is involved) | Only owners and admins change records | unit |
| REQ-03 / REQ-24 / REQ-09 | Membership, final team or team history of a closed project changed | Allowed; audit-logged (who, when, before/after); add grants / remove revokes Team on next request | Corrections must be possible; audit trail keeps access grants visible | unit |
| REQ-36 | Two people edit the same record at once | Second save rejected with conflict; first save kept | Silent overwrites would lose captured knowledge | unit |
| REQ-28 | Owner needs a value not on the list | Owner may save with the closest existing value and file a request | The list must never block entering a project | unit |
| REQ-28 | Admin rejects a value request | Request reads rejected; project keeps existing value | Owner knows the outcome without asking | unit |
| REQ-27 | Retire a value in use without a replacement | Rejected | Prevents projects silently dropping out of filters | unit |
| REQ-26 | Add a value with an existing name | Rejected; existing value identified | Duplicates are what the lists exist to prevent | unit |
| REQ-29 / REQ-35 | Admin made owner/custodian, or owner made admin | Commercial withheld until approval; pending request withdrawn when admin stops being owner/custodian, stops being admin or gains leadership; withdrawn request cannot be approved | Admin custody must not become a Commercial leak | unit; live J-06 |
| REQ-32 | Leadership revoked | User's next request drops to matrix tier; admin owner/custodian falls under REQ-29 and a request is raised | Revocation must take effect immediately | unit |
| REQ-33 | Attempt to grant/remove admin rights through the API | No such operation exists; rights follow the SSO group only | Prevents privilege escalation outside the SSO group | unit; inspection |
| REQ-13 / REQ-30 | Successor/new owner is not a current employee | Rejected | A record must never be owned by someone without access | unit |
| REQ-37 | Audit write cannot be completed | The audited operation is not committed; caller receives an error | An unaudited access grant or Commercial change is worse than a failed save | unit |

## Out of scope for this repo

- All screens, forms, indicators, session handling and rendering of the delivered descriptor, flags and request status — **projcat-web**.
- SSO/directory administration, SSO group membership management, employee exit processing — **external** (org SSO/directory).
- Outbound notifications and reminders (PRD non-goal 7, OQ-12).
- Bulk import and membership sync from resourcing/CRM/finance (PRD non-goal 3, OQ-05).
- Hosting documents or wiki pages; case-study collateral; resource allocation/billing (PRD non-goals 2, 5, 6).
- Joiner checklists and induction (PRD non-goal 1).
- Measuring whether every real project was entered (PRD non-goal 8, lock 12).
- Reopening closed projects (PRD OQ-13 default: not in v1).
- Per-field configurable permission matrix (PRD non-goal 4).

## Cross-service contracts

| Contract ID | Provider / owner | Consumer / owner | Entry point | Input shape | Output shape | Invariants | Errors | Compatibility / versioning | Contract-test location |
|-------------|------------------|------------------|-------------|-------------|--------------|------------|--------|----------------------------|------------------------|
| CTR-01 | projcat-api / @tarento-sdd-poc-0538/pe-team | projcat-web / @tarento-sdd-poc-0538/pe-team | Logical operations of the Catalogue API, authenticated as the viewer's SSO identity: **read** project (record, list), **search** with filters; **write** records, membership, handovers, ownership and custodians, links; **value lists** and requests; **coverage view** and kill measures; **leadership** role grants and Commercial-access approvals; planned-end-date change. Concrete routes and schemas are decided in technical review | Caller identity (SSO); project reference; query text and filter values (domain, industry, tech stack, status, date range); field values for writes; the prior-state marker needed for conflict detection (REQ-36) | Per project: only the fields of the caller's tier and lower (field model above); flags (stale, overdue, confidential); descriptor in place of masked client; request statuses; conflict indication; structured validation errors naming each missing/invalid field | The API never returns a field above the caller's tier for that project — including in search hits, snippets, counts, facets and masked client names; revocations apply on the next request; exited employees are denied on every call; every write by a non-owner/non-admin is refused | Unauthenticated / exited → denied, no data; above-tier access → tier-limited response and a denial log (REQ-38); validation failure → rejected with field detail; conflict → explicit conflict; directory unavailable → denied (Q-02) | New contract. Additive field changes are backward compatible; removing or changing a field's meaning, or moving a field between tiers, is a breaking change requiring a projcat-web spec update first. Versioning mechanism: technical review | planned: `tests/verify/` (live) and `tests/unit/` contract tests; exact paths set at planning |

> Entry point is a **semantic** boundary: logical operations and field meaning only.
> Transport, framework and module realization belong to technical review.

## Non-functional requirements

| Area | Requirement or N/A rationale | Acceptance / evidence |
|------|------------------------------|-----------------------|
| Security | Tier enforcement on every read and search surface (REQ-06, 07, 16, 23); current employees only (REQ-08); audit of the events listed in REQ-37; denied-access logging (REQ-38); admin rights only from the SSO group (REQ-33); no endpoint returns a field above the caller's tier. Link targets are not accessed by the service (REQ-31) | unit and live tests per REQ; negative live probes by a Basic-only identity for every read/search surface; inspection that no surface bypasses the tier filter |
| Reliability | Internal business-hours tool; standard internal-app availability. Specific target PRD OQ-08, routed to technical review (non-blocking, Q-07). Fail closed on identity/directory failure; writes are all-or-nothing together with their audit entry | unit for fail-closed and atomic audit; target recorded at technical review |
| Performance / capacity | Search returns at **p95 ≤ 2 s** with **10,000 projects** and **100 concurrent users**, with tier and masking rules applied (PRD proposal; engineering may challenge in feasibility — Q-08) | live load check against `tests/verify` with a seeded 10k-project dataset |
| Observability | Kill-criterion measures (REQ-21) are product metrics; denied attempts logged (REQ-38); audit log (REQ-37); directory-unavailable events logged | unit; inspection of log content |
| Privacy / data handling | Team tier and team history hold employee names and roles (internal personal data); Commercial fields are confidential business data; client names are NDA-bound and masked per CAP-07; former members remain in team history; retention default: keep indefinitely (PRD OQ-09) | unit for masking/tier; retention revisit trigger in Q-06 |
| Migration / compatibility | Greenfield; no data to migrate. Back-fill is manual admin entry (REQ-04); no bulk import in v1 (OQ-05). Starting value lists are seeded by Ops/PMO before launch (OQ-14); the service must accept an empty list state | inspection; live seed-and-use check on J-01 |
| Rollback / recovery | Last-edited-by/time kept; planned-end-date history kept (REQ-05); submitted handovers cannot be deleted and mandatory handover fields cannot be emptied (REQ-12); a value merge cannot be undone automatically in v1 (admin re-adds a value and reassigns); no full version history in v1 (PRD OQ-10). Data backup/restore strategy: technical review | unit; backup/restore target set at technical review |
| Operations / support | Ops/PMO owns the register, value lists, value requests, the leadership role and the overdue lists in the coverage view. Service operations (deploy, config, secrets, alerting) are decided in technical review | inspection at technical review |

## Assumptions

| ID | Assumption | Evidence | Owner | Status | Invalidated when |
|----|------------|----------|-------|--------|------------------|
| A-1 | One SSO/directory identifies employees, exposes exit status and an admin group (PRD assumption 1) | unverified | @tarento-sdd-poc-0538/pe-team | open | The directory cannot supply exit status or group membership at per-request freshness → fallback: admin-maintained user list; exits become a manual admin step |
| A-2 | Owners accept a short mandatory handover (PRD assumption 2) | unverified (kill measure (a) tests it) | PM | open | Closure rates under 75% → reduce handover field set |
| A-3 | Owners set realistic planned end dates and update them on extension (PRD assumption 3) | unverified | PM | open | Overdue list diverges from delivery heads' list |
| A-4 | Ops/PMO back-fills recent past projects around launch (PRD assumption 4) | unverified | Ops/PMO | open | Back-fill lags → tracked outside the kill criterion |
| A-5 | Three fixed cumulative tiers fit the personas (PRD assumption 5) | accepted in PRD grill | PM | confirmed | Follow-up per-field matrix request |
| A-6 | Owners are a reliable source of membership (PRD assumption 6) | unverified | PM | open | Membership drift → pursue resourcing sync (OQ-05) |
| A-7 | Ops/PMO enters every new project when won; coverage is not measured in v1 (PRD assumption 7) | accepted risk | PM | confirmed | Unentered projects are common → follow-up reference-count measure |
| A-8 | Admins decide value requests promptly (PRD assumption 8) | unverified | Ops/PMO | open | Requests age → add pending-request queue to coverage view |
| A-9 | Directory data (employee list, exit status, group membership) is available to the service on every request with an acceptable delay (spec-level, derived from REQ-07/08/33) | unverified | @tarento-sdd-poc-0538/pe-team | open | Directory latency or freshness cannot meet "next request" semantics → revisit REQ-08 wording at feasibility |

## Spec questions (ambiguities — need PM or domain confirmation before feasibility)

Material questions (block acceptance or scope): **none**. Every question below is non-blocking with a stated default; each default is already reflected in the owning REQ/NFR row.

| ID | Lane | Question | Owner | Blocking | Required by | Default if deferred | Status | Resolution link |
|----|------|----------|-------|----------|-------------|---------------------|--------|-----------------|
| Q-01 | PM | Final kill thresholds, closure grace period and review cycle length (PRD OQ-01) | PM | no | feasibility | 75% / 40% at 90 days; 30-day grace; 90-day review cycle (in REQ-17, REQ-21) | open | pending |
| Q-02 | PE | What does the service do when the directory is unavailable? PRD REQ-08 is silent | PE | no | technical review | Fail closed: deny all calls and log (negative-path row under REQ-08) | open | pending |
| Q-03 | PM | Can members (not only the owner) edit Team-tier fields? (PRD OQ-03) | PM | no | feasibility | No — owner and admin only (REQ-03, REQ-24) | open | pending |
| Q-04 | PM / finance | Exact Commercial-tier field list (PRD OQ-06) | PM / finance | no | feasibility | Contract type, contract value band, billing model, commercial contact (field model above) | open | pending |
| Q-05 | PM | Exact closure and roll-off handover field sets (PRD OQ-11), and approximate/unknown date marker scope (OQ-07), list cardinality (OQ-15), closed-project reopen (OQ-13) | PM | no | feasibility | PRD defaults as written in REQ-04, 12, 25 and out-of-scope list | open | pending |
| Q-06 | PM / Legal | Retention of past projects and former members' names (PRD OQ-09) | PM / Legal | no | later | Keep indefinitely. Revisit before launch if Legal sets a limit | open | pending |
| Q-07 | PE | Availability target (PRD OQ-08) | PE | no | technical review | Standard internal-app target | open | pending |
| Q-08 | PE | Is p95 ≤ 2 s at 10k projects / 100 concurrent users achievable with per-viewer tier filtering and masking inside search? | PE | no | feasibility | Keep the PRD target; feasibility may propose a revised target via PM | open | pending |
| Q-09 | PM | PRD §8 says "None — no cross-repo boundary", but the approved impact map (rev 3, §6) defines CTR-01 projcat-api → projcat-web and asks the PRD seed to be re-checked once app repos exist. PRD §8 is outdated | PM | no | feasibility | The approved impact map prevails; CTR-01 is specified here. PM refreshes PRD §8 on next PRD revision | open | pending |
| Q-10 | PM | Bulk back-fill import and resourcing membership sync (PRD OQ-05) | PM / PE | no | feasibility | Neither in v1 | open | pending |
| Q-11 | PM | Outbound reminders (PRD OQ-12), full version history (OQ-10) | PM | no | later | None in v1 | open | pending |

## Draft check summary (D1–D12)

| Check | Status | Evidence / findings |
|-------|--------|---------------------|
| D1 Approved handoff current | PASS | Approved review `commit_id` = meta PR #2 head `a614c99…`; PRD sha256 recomputed = H1; map rev 3; H2 recomputed from canonical payload = `d358ec27…0fa2`; repo `affected`, not deferred/blocked; PR merged to `develop` with no later `prd/` changes. Label `impact-map-lgtm` present, consistent |
| D1b No open blocking IM-* | PASS | Impact map §10: IM-01, IM-02 resolved; OQ-02, OQ-04 resolved; "Open now: none" |
| D2 Complete PRD traceability | PASS | CAP-01…08 all mapped; PRD REQ-01…35 carried 1:1; REQ-36…38 cite PRD §7 / §9 |
| D2b Journeys carried | PASS | J-01…J-10 in the Journeys table; live REQs cite `CAP-*` / `J-*` |
| D3 Repo-bounded scope | PASS | Scope matches the H2 payload (CAP-01…08, CTR-01, no `depends_on`); web-only concerns listed as out of scope |
| D4 Observable acceptance | PASS | Each REQ has condition, observable result and evidence layer; no module, storage or transport named |
| D5 Negative/failure paths | PASS | PRD §7 rows carried with why-it-matters, plus directory-down, audit-failure, admin-rights and non-employee-owner paths |
| D6 Assumptions/questions | PASS | A-1…A-9 with evidence/status; Q-01…Q-11 with lane, owner, blocking, required-by, default, status |
| D7 Cross-repository contracts | PASS | CTR-01 semantic, with invariants, errors, compatibility; contract-test location planned |
| D8 NFR applicability | PASS | All eight areas specified; none N/A |
| D9 As-built alignment | PASS | As-built is empty (greenfield); `src/` does not exist. Every REQ is **new** behavior. Nothing is existing or changed |
| D10 Dependency order | PASS | projcat-api has no dependencies and is the provider; order api → web agrees with map §7. PRD §8 discrepancy recorded as Q-09 (non-blocking, map prevails) |
| D11 Zero unresolved blockers | PASS | No question is blocking; all carry safe defaults |
| D12 Output completeness | PASS | Header, tables, check summary, outcome, PR readiness handoff and dev-review status present. `Spec PR` and Gate 2 values are `pending` by design |

**Draft verdict:** PASS

**Selected workflow outcome:** `pass`
**Outcome reason:** D1–D12 PASS, Gate 1 current on all of H1–H3 and G1, and no material question remains, so the pinned workflow routes to `spec-pr-action`.

Do not advance to `/initiative-feasibility` unless the workflow outcome is
`pass`, the draft verdict is PASS, and the developer review below is complete.

## PR readiness handoff

| Item | Value |
|------|-------|
| Workflow outcome | `pass` — D1–D12 PASS, handoff current, no material question |
| Verdict | PR READY |
| Existing spec PR | none |
| Proposed branch | `chore/INIT-PROJCAT-001-spec-projcat-api` (current local branch) |
| Proposed base | `develop` |
| Proposed title | `[INIT-PROJCAT-001] Spec — projcat-api` |
| PR type | **Draft** (entire spec lifecycle) |
| Local artifacts to publish | `docs/specification/product/INIT-PROJCAT-001.md`, `docs/specification/README.md` (new) |
| Forge readiness | `handoff.forge` filled below for `open_draft_pr`; recommend `/commit-workspace` then `/open-draft-pr` — nothing was committed, pushed or opened by this skill |
| Reviewer | @tarento-sdd-poc-0538/pe-team |
| Initial Gate 2 label | `spec-pending` |
| Additional invalidation label | none |
| Blocking items | none |

**No GitHub side effects have occurred.**

### Proposed Draft PR body

```markdown
## Initiative

INIT-PROJCAT-001 — Project Catalogue register (projcat-api spec slice)

## Meta handoff

- Meta PRD PR: https://github.com/tarento-sdd-poc-0538/projcat-meta/pull/2
- Approved meta head: `a614c99907068c4ec2c8df6735ebf67ee99fbbc7`
- Impact-map revision: 3
- PRD digest: `sha256:dbb5484d75a655e5a847e987bd357858366fcecf90bcebfb4982546874e0c789`
- Repo scope digest: `sha256:d358ec27359660bd8ede2caee7d50b767a22367fb74b42b0daaa21f20b760fa2`

## Spec path

`docs/specification/product/INIT-PROJCAT-001.md`

## Summary

- 38 REQs (35 carried from the PRD, 3 minted from PRD §7/§9), 8 capabilities, 10 journeys, one contract (CTR-01, provider)
- All tier enforcement and confidential masking owned here; no architecture decisions
- Open engineering questions (all non-blocking, with defaults): Q-01…Q-11

## Gate 2 — spec package readiness

Initial label: `spec-pending`

- [ ] Spec slice published on this PR head (via Forge `/commit-workspace` / `/open-draft-pr`)
- [ ] Feasibility report (later Forge publish)
- [ ] Technical design + ADRs (later Forge publish)
- [ ] Implementation plan §9 (later Forge publish)
- [ ] PE sets `spec-lgtm` on exact final head before merge

Requested reviewer: @tarento-sdd-poc-0538/pe-team
```

## Developer review

- [x] Scope matches the approved impact-map repo scope digest
- [x] REQs have condition/event, observable result, and evidence layer
- [x] Contracts are semantic (logical operation); no architecture decisions in REQs
- [x] No blocking question remains
- [x] Developer confirmed draft is ready for feasibility

## After Draft PR creation

PE controls Gate 2 labels on the spec PR. Never infer approval from labels
alone — `spec-lgtm` requires matching artifacts on the exact PR head.

| PE action | Remove | Add |
|-----------|--------|-----|
| Pending/new revision | `spec-lgtm`, `spec-blocked` | `spec-pending` |
| Request changes/hold | `spec-pending`, `spec-lgtm` | `spec-blocked` |
| Approve full package | `spec-pending`, `spec-blocked`, `spec-revised`, `spec-stale` | `spec-lgtm` |

## References

- PRD: `projcat-meta/prd/INIT-PROJCAT-001.md`
- Meta PRD PR: https://github.com/tarento-sdd-poc-0538/projcat-meta/pull/2
- Spec PR: pending (not opened)
- Service profile: none yet (`docs/specification/product/00-service-profile.md` absent; greenfield)

---

```yaml
handoff:
  contract: sdd-delivery/v2
  stage: spec-draft
  outcome: pass
  artifact:
    path: docs/specification/product/INIT-PROJCAT-001.md
  blockers: []
  signals:
    pr_ready: true
    draft_verdict: PASS
    prd_digest: sha256:dbb5484d75a655e5a847e987bd357858366fcecf90bcebfb4982546874e0c789
    map_revision: 3
    scope_digest: sha256:d358ec27359660bd8ede2caee7d50b767a22367fb74b42b0daaa21f20b760fa2
    meta_pr_head: a614c99907068c4ec2c8df6735ebf67ee99fbbc7
    req_count: 38
    contracts: [CTR-01]
    open_questions_nonblocking: [Q-01, Q-02, Q-03, Q-04, Q-05, Q-06, Q-07, Q-08, Q-09, Q-10, Q-11]
    d_checks: "D1-D12 PASS (D1b, D2b PASS)"
    source_freshness: CURRENT
    codegraph: unavailable (greenfield, no src/)
  next_candidates:
    - spec-pr-action
  human_checkpoint: false
  external_action: true
  forge:
    action: open_draft_pr
    draft: true
    apply_labels:
      - spec-pending
    title: "[INIT-PROJCAT-001] Spec — projcat-api"
    body_path: docs/specification/product/INIT-PROJCAT-001.md
    head: chore/INIT-PROJCAT-001-spec-projcat-api
    base: develop
    reviewers:
      - tarento-sdd-poc-0538/pe-team
    commit_paths:
      - docs/specification/product/INIT-PROJCAT-001.md
      - docs/specification/README.md
```
