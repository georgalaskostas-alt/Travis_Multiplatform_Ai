# TRAVIS — Master Goals, Implementation & Status Report

**Date:** 2026-10-17  
**Repository:** `georgalaskostas-alt/Travis_Multiplatform_Ai`  
**Development branch reviewed:** `agent/iphone-live-task-control`  
**Assessment type:** Evidence-based engineering estimate, **not** a certified acceptance or production-readiness result.

## 1. North-star objective

Build **TRAVIS Multiplatform AI** as a persistent, capable, personally controlled autonomous AI agent across **macOS and iPhone**. It must accept natural-language goals, turn them into actionable missions, execute tools and multi-step plans, verify evidence, retain context and project memory, recover from interruptions, and keep working on a Mac Always-On worker while the iPhone serves as a secure remote-control surface.

**The target is not merely a chatbot or attractive UI.** It is a reliable execution/orchestration system that can act on a user's behalf with explicit approvals for consequential actions.

### Design commitments
- **Mac is authoritative** for Mac-originated work; iPhone is a connected live control surface.
- Persistent task state, checkpoints, dependencies, retries, pause/resume/cancel, and recovery.
- Local/remote capabilities and integrations, including an **FCC Assistant adapter**; FCC Assistant remains its own specialized system, not absorbed into TRAVIS.
- Project-aware memory, reasoning and verification, with honest evidence/provenance.
- Secure device connection, least-privilege credentials, deterministic controls, and Emergency Stop.
- No unapproved production trading, withdrawals, merges or other high-impact mutations.
- Long-term: robust autonomous workflows and extensible skills, without equating prototypes with production readiness.

## 2. What has been implemented or demonstrated

| Area | Evidence available | Current interpretation |
|---|---|---|
| macOS/iOS apps | `RELEASE_V1.md` records macOS build and iPhone build/install/launch **PASS** as of 2026-09-26 | V1 acceptance **historically passed**; current iPhone build/install has a later signing regression |
| Mission planning & execution | `TaskPlanner.swift`, `AutonomousMissionPlannerV2.swift`, `AutonomousMissionEngineV2.swift`, `AgentTaskExecutor.swift` | Architecture/code exists; some live workflows tested |
| Persistent tasks/recovery | `AgentTaskStore.swift`, `AgentTaskScheduler.swift`, `AgentRuntimeSupervisor.swift`, `AlwaysOnRecoveryPolicy.swift` | Persistence and recovery mechanisms implemented; comprehensive fault-injection not established |
| Always-On worker | `Tools/travis_runtime_worker_v5.py`, headless test scripts; V1 report documents worker v5.1/schema 12 | Historical headless acceptance passed; current Mac worker previously reported healthy, not re-verified during this report |
| iPhone ↔ Mac secure control | V1 acceptance: pairing, Control Plane, remote pause/resume/cancel and Emergency Stop **PASS**; `MissionControlArchitecture.md` | Historical end-to-end control path passed |
| Mission verification | `DeterministicStepVerifier.swift`, `MissionCriticV6.swift`, `RuntimeHealthScanner.swift` | Implemented; recent fix for plain-instruction `runtime_health` is committed but **not device-tested** |
| Memory & orchestration | `ProjectMemoryCoordinator.swift`, `LocalSkillMemory.swift`, `VerifiedRoutingMemory.swift` | Components present; long-horizon quality and retention not comprehensively validated |
| External tools/integrations | `GitHubCodingService.swift`, `FCCAssistantCapability.swift`, speech services, trading testnet services | Multiple adapters exist; not all workflows have end-to-end acceptance |
| Safety | `ApprovalGateService.swift`, `TradingSafetyEnvelope.swift`, `KeychainService.swift`; V1 release security notes | Important guardrails and emergency stop demonstrated; security audit still needed |

**Important distinction:** Existence of source files establishes implementation scope, **not** reliability or completion of a capability. Historical acceptance results are preserved as dated claims, not represented as fresh test runs.

## 3. Recent work and current blocker (October 2026)

1. A requested **10-step runtime diagnostic** previously executed as fewer steps in a live attempt; the planner/verification path was being corrected. A complete fresh 10/10 result has **not** been supplied.
2. The deterministic verifier was changed on branch `agent/iphone-live-task-control` in commit `ea7810505929c902be71b6a17767cc91775ab009` to verify plain-language `runtime_health` results structurally. **Build/device acceptance pending.**
3. Signed iOS build succeeded locally, but `devicectl device install app` failed with `0xe8008015`: *A valid provisioning profile for this executable was not found*.
4. A read-only signing diagnostic was added and fixed in commits `70f299f` and `7fdd105`. The user ran it and confirmed:
   - Signing certificate SHA-1 `2173A873E9D946E8861326A94469E7613A4A9CF1` is included in the embedded profile.
   - Profile UUID `0db08461-c827-4826-83c4-b1d4abf55479`, expires 2027-08-11, contains one registered device.
   - Signed app had **three entitlements absent from the profile**: `com.apple.security.app-sandbox`, `com.apple.security.device.audio-input`, `com.apple.security.network.server`.
5. Source entitlements were split/corrected: iOS file commit `b7abc8acd6d4efa975d346881b14dafb8b6c0377`, macOS file commit `e4a31b6115307d81923b0da8637d9d84b6e476ee`. **No subsequent signed rebuild/installation result was supplied** as of this report.
6. The installation regression is tracked in [Issue #1](https://github.com/georgalaskostas-alt/Travis_Multiplatform_Ai/issues/1).
7. The running local worker should **not** be overwritten with historical worker versions while fixing iOS signing.

## 4. Estimated goal coverage

**How to read the numbers:** Each percentage is an **engineering judgment** about functional coverage and available evidence as of this date, not measured test coverage. Weighted contributions are `weight × completion / 100`. Missing fresh end-to-end evidence lowers confidence. The weights express priorities, not empirical precision.

| Goal | Weight | Estimated coverage | Basis / largest gap |
|---|---:|---:|---|
| Cross-platform app & user control | 15% | 85% | V1 accepted; current iOS install regression |
| Autonomous multi-step planning/execution | 20% | 75% | Functional baseline; 10-step and long-horizon acceptance pending |
| Always-On runtime, persistence & recovery | 15% | 80% | Worker/recovery acceptance recorded; current extended soak test pending |
| Secure iPhone–Mac bridge & safety controls | 15% | 75% | Remote control/E-Stop accepted; fresh security and reconnect tests pending |
| Deterministic verification & trustworthy reports | 10% | 65% | Implemented; current health verifier and 10/10 result unverified |
| Memory, project context & adaptive reasoning | 10% | 55% | Components present; quality/long-horizon evaluation pending |
| Tool integrations and useful real-world workflows | 10% | 50% | Adapters present; broad production-like E2E testing pending |
| Release engineering, security audit & observability | 5% | 45% | V1 hardening documented; current regression, CI/QA evidence gaps |

**Weighted estimate: 70.25% ≈ 70% toward a robust functional TRAVIS platform.**

This is **not** “70% of all conceivable AI capabilities,” **not** “70% production-ready,” and **not** a forecast of delivery date. A stricter production-readiness score cannot be responsibly calculated without defined acceptance gates and fresh tests.

### Milestones

| Milestone | State |
|---|---|
| V1 baseline accepted on 2026-09-26 | **Historically passed** (per `RELEASE_V1.md`) |
| Current iOS signed build installs and launches | **Blocked / not revalidated** |
| Requested 10 separate diagnostic steps with verified final report | **Not yet demonstrated end-to-end** |
| Mac worker executes headless jobs | **Previously demonstrated**, fresh run pending |
| Full resilience/security/production hardening | **Incomplete** |

## 5. Next work in priority order

1. **Unblock current iOS installation:** pull branch; build with automatic signing; run `Tools/diagnose_ios_signing.py` on the **new** .app; verify unexpected macOS entitlements are absent; attempt install. Capture exact failure if still rejected.
2. **Prove the ten-step diagnostic:** each of identity, health, connectivity, worker status, safety, mission state, execution pipeline, verification, memory and final runtime status must be a **separate step**, with independent evidence and final summary.
3. **Verify lifecycle under failures:** disconnect/reconnect, worker restart, persisted checkpoint resume, duplicate command suppression, cancel/pause and Emergency Stop.
4. **Harden reliability:** CI builds/tests, reproducible release artifacts, structured logs, actionable errors, disk-space and resource monitoring.
5. **Benchmark autonomy and integrations:** multi-hour missions, approval gates, tool success rates, evidence quality, project memory retrieval and FCC adapter integration.

## 6. Acceptance gates for declaring completion

- iPhone and Mac builds/install/launch succeed on the intended devices.
- A real **10/10** diagnostic produces ten independently executed, verified steps and a correct consolidated report.
- Mac Always-On worker survives application closure and recovers safely from interruption without duplicate side effects.
- iPhone controls produce acknowledged and observable pause/resume/cancel/stop outcomes across reconnects.
- High-impact actions require approval; Emergency Stop is effective end-to-end.
- Representative workflows involving memory and external tools succeed repeatedly with traceable evidence.
- Automated regression suite, security review and operational monitoring are documented and green.

**Report provenance:** inspected GitHub branch source tree, `RELEASE_V1.md`, `MissionControlArchitecture.md`, `Tools/test_travis_runtime_v5.sh`, `Tools/test_travis_headless_runtime.sh`; supplemented by user-provided local build/install/diagnostic logs and previous project objectives. No fresh Xcode build, physical-device installation, full CI run, or live worker execution was performed in preparing this report.


---

## 7. Progress addendum — 2026-12-20

**Provenance:** This addendum summarizes owner-provided local development and acceptance logs. The original October report and its estimates remain a historical snapshot. Local runtime changes have not been independently built or tested from this repository for this addendum; this documentation commit does not publish or deploy those changes.

### Confirmed local milestones

- The local Core development regression suite reported **907/907 tests passing**.
- A scoped, authorized memory-retrieval canary and a subsequent real memory-to-cognition canary passed. Default-deny was verified after the sessions.
- Real protected local inference and scheduled cognitive canaries passed, including correlation of execution identifiers and durable completion.
- A protected text-analysis supervisor was installed and passed integrity, isolation and preflight checks.
- The first real general text-analysis canary remains **pending**: resource admission deferred execution safely, before loading the model. Post-session policy and integrity checks passed.

These results apply to the particular exercised workflows, not general semantic correctness, full production autonomy or refreshed iOS acceptance. No new overall completion percentage is asserted.

### Parallel workstreams

1. **Cognitive engine:** complete the real text-analysis canary, expand verified typed capabilities, controlled memory retrieval and writing, project workflows, and ultimately supervised multi-agent operation and learning.
2. **Adaptive Resource Intelligence (ARI):** instrument current resource admission; collect bounded historical telemetry per node, estimate short-term resource trends, and evaluate a dynamic budget in shadow mode. Do not relax production protection or bypass admission to make a test pass. Validate availability, fail-closed behavior, resource revocation and recovery before authorization to deploy.
3. **Distributed infrastructure:** extend the original storage/memory node role with isolated, explicitly authorized computational workers. Treat per-node CPU, memory, capacity leases, task identity, data locality and audit as separate constraints; remote RAM does not become local GPU memory. Preserve existing memory and service isolation.
4. **iPhone/Mac integration:** retain the original independent device and live mission acceptance gates; revalidate them before claiming end-to-end production readiness.

### Continuity and next checkpoint

Maintain a dated progress record after each verified milestone, distinguishing implemented code, verified local behavior, blocked work and unverified assumptions. Before migrating a development session, record the current source/version, tests, decisions, open issues and next actionable step; retain private deployment details outside the public repository.

Immediate next: read-only resource diagnostics, bounded historical telemetry in development, and comparison of the existing admission policy with a shadow candidate. The general-analysis canary remains deferred until the existing or separately approved safe admission policy permits it.

**North-star objective and acceptance gates are unchanged.**


### ARI telemetry checkpoint — 2026-12-20

Owner-provided local logs confirm the development-only historical resource collector passed 18 targeted tests and the full local regression suite now reports **925/925 tests passing**. Its three-observation live pilot completed successfully; all three measurements were recorded, with no unavailable samples. Existing development source files remained unchanged. The brief pilot is insufficient for a representative daily estimate.

The collector operates in observation mode, measures the existing admission calculation, and does not change production resource limits or issue AI authorization. Next: an initial bounded 24-hour observation run, then evaluate the candidate budget in shadow mode and resume the protected general-analysis canary when resources permit. A read-only inventory of the prospective secondary computing node will proceed independently. These are local results reported by the owner, not CI results from this documentation-only repository update.


### Secondary computing node inventory — 2026-12-20

Owner-provided logs confirm the Mac development collector was started in bounded observation mode (2,880 observations at 30-second intervals); only startup and the first observation have been confirmed so far. The initial 24-hour report is pending.

Read-only inventory of the NAS succeeded over an authenticated management session. The node has an x86-64 processor with six logical CPUs, approximately 8 GB installed RAM (7.5 GiB visible), and about 5.5 GiB available memory at the inspection point, with no swap in use. The three existing containers (database, backup and private connectivity) were running, and the database container reported healthy. Their combined instantaneous reported memory usage was approximately 128 MiB; container limits and host-available memory are not interchangeable. No containers were created, restarted or reconfigured, and no database records were queried. A single snapshot does not establish a safe execution budget; host-key provenance and persistent telemetry still require appropriate verification.

Next: confirm host pressure and cgroup measurements, establish a separate read-only NAS telemetry pilot, then develop and test a bounded per-node admission policy in shadow mode. Worker deployment and task routing must remain separately approved; keep the existing database and backup services protected. General text-analysis acceptance remains deferred, and the latest reported regression count remains 925/925. No new test or production deployment is claimed by this documentation update.


### NAS ARI observation pilot — 2026-12-20

The owner-provided read-only host probe confirms PSI metrics are available and Docker uses cgroup v2 with a systemd driver. Existing production containers have finite memory limits. Six host observations across 26 seconds succeeded; available memory ranged from 5.411 to 5.413 GiB, and all samples reported zero swap usage and zero displayed memory pressure. CPU and I/O PSI averages also displayed zero throughout the short pilot. These rounded measurements do not establish a safe sustained workload size.

A development-only Linux procfs observation module and 22 targeted fixture tests have been prepared and passed in a separate test environment. It emits bounded, typed observations without authorization, does not access the database or Docker socket, and reports unavailable if required PSI inputs are missing (observed in the test environment). The installation wrapper passed a disposable-development-workspace test. It has not yet been installed or run on the owner's Mac or NAS. The next steps are the owner's local full regression, then an isolated NAS collector test that compares its procfs readings to the host before bounded historical collection. No production service or policy has been changed. The previous owner-reported full regression remains 925/925.


### NAS ARI development validation — 2026-12-20

The owner ran the checksum-verified additive installer on the Mac development workspace. All 22 NAS-specific telemetry tests and the full **947/947 regression suite** passed. Two new Python artifacts were installed; the 129 existing Python artifacts remained unchanged. No production files were targeted, no NAS deployment occurred, no model was loaded or NAS memory records queried by the new tests, and no execution authority was issued. Next: inspect existing runtime images and available container security controls, select a separately pinned runtime, perform a bounded isolated collector test, cross-check host/container procfs scope, and only then start a historical observation run. The Mac 24-hour report and real protected general-analysis acceptance are still pending.


### NAS isolated runtime foundation — 2026-12-20

Owner-provided logs confirm the official Python slim image was downloaded and an immutable local image identity and registry digest were recorded privately. The temporary, non-root runtime probe passed network isolation, zero effective capabilities, no-new-privileges, Seccomp, enforcing AppArmor, absence of protected storage and Docker socket paths, a 128 MiB memory limit with zero swap, read-only filesystem, and Linux pressure metric availability. The temporary probe completed successfully. These checks are scoped to this probe, not a complete container security audit. An isolated collector validation wrapper has been prepared, with nine comparison tests passing in the separate development environment. The wrapper checks the pinned runtime and exact collector bytes, then compares three bounded container readings with surrounding host measurements before removing the temporary container. It has not yet been executed on the owner's NAS; the 24-hour NAS collector has not been started. The last owner's full suite remains 947/947. No permanent worker authorization or modification of the existing production containers is claimed.


### NAS isolated collector acceptance — 2026-12-20

The owner ran the checksum-verified pilot from the Mac. The collector source and pinned runtime integrity checks, restricted execution, host capacity and cumulative PSI correlation, and temporary container removal all passed. Three collector observations reported 5.352–5.360 GiB available with zero swap and zero displayed memory PSI. The host before and after the probe reported 5.403 and 5.406 GiB; the predefined 256 MiB available-memory comparison tolerance passed. This corroborates the tested procfs metrics at that time, not continuing scope attestation or sustained workload capacity. The Mac collector was alive at the same check, with observation 110/2880 recorded; the daily report is still pending.

A bounded observation-only NAS history start wrapper has been prepared; 13 additional configuration and sample-validation fixture tests passed in the separate development environment (not added to the owner's Core regression suite). The wrapper rechecks source/image identity, existing protected service status, runtime isolation and first host-correlated measurement, uses a fixed-name no-restart container with capped Docker logs and a maximum 24-hour collection, and preserves the logs after exit. It has not yet been executed on the owner's NAS. The verified Core regression remains 947/947. No production authorization or database access is granted. Next: verify observation startup, then analyze both histories and develop resource admission in shadow mode; real protected general-analysis acceptance remains deferred.


### Dual-node historical telemetry startup — 2026-12-20

The initial NAS history wrapper rejected the optional health field on containers without configured healthchecks before startup. A corrected wrapper explicitly distinguishes Docker's healthy and no-healthcheck states, retaining mandatory database health, running-state and identity checks. The corrected owner-run wrapper passed source/runtime integrity, protected service pre/post checks, resource/isolation controls and first host-correlated measurement. The bounded NAS observation container started with 2,880 intended samples at 30-second intervals, a 128 MiB memory limit and no restart/production authority. The first available-memory observation was 5.400 GiB. The Mac collector was separately observed alive at sample 650/2880, with its latest idle-equivalent baseline 2.145 GiB. Both historical runs are now started but not yet complete. No database records were queried, and no existing production container changes were reported.

A development-only Mac ARI shadow candidate module is prepared. It evaluates a current safe baseline against the daily mean and lower-tail historical budget, recent minimum and downward trend; an initial 256 MiB extra shadow margin is a tunable experiment, not an accepted production policy. It gates on historical coverage and recent freshness/availability, never increases the current baseline, and emits no authorization. Twenty-two targeted tests, including read-only SQLite access and inadequate/unsafe/stale observations, passed in the separate environment, along with a disposable-workspace installer test. It is not yet installed on the owner's Mac. The last owner's full regression remains 947/947. Next: install and revalidate the shadow code, gather complete histories, define NAS-side budget evidence independently, and then evaluate admission candidates before any approved production change. The general protected text-analysis canary remains deferred.


### Mac ARI shadow validation and NAS offline analysis preparation — 2026-12-20

Owner logs confirm the checksum-verified Mac ARI shadow development installer added two new artifacts while preserving all 131 existing Python artifacts. All 22 targeted tests and the full **969/969 regression suite** passed. The first actual Mac shadow observation recorded 662/2880 valid time buckets (22.986% coverage), daily mean 2,774,116,296 bytes, lower-tail p10 2,357,223,424 bytes and live baseline 2,261,155,840 bytes. The 6 GiB request was not admitted; the candidate reported INSUFFICIENT_HISTORY and zero shadow budget with production authority false. These are idle-equivalent admission estimates, not physical free RAM or evidence of active reservations. No production changes, NAS deployment or model execution occurred in this step.

A separate offline NAS JSONL history validator/report is prepared. It checks single-run identity, bounded size, exact schemas, monotonic sequence and time, counter consistency, capacity ranges, and unavailable samples; reports available-memory mean, p10, range, coverage, swap and memory pressure; and deliberately reports zero admitted capacity because the logs have unknown protected-service health and do not establish a safe workload reserve. Twenty-five targeted fixture tests and a disposable installer regression passed separately; compatibility with the current collector's emitted schema was checked using a synthetic procfs fixture. The real NAS history has not yet been exported or analyzed. A 5-second wall-clock versus monotonic difference tolerance and 80%/19-hour historical review threshold are preliminary validation settings, not production admission policy. Next: install and revalidate the report module on the Mac (expected 994 tests if unchanged), preserve both active collectors, then read the finished histories without altering production or automatically granting execution. The protected general text analysis remains deferred.


### NAS history report validation and dual-node snapshot preparation — 2026-12-20

Owner logs confirm the checksum-verified NAS history report development installation on the Mac: two Python artifacts added, 133 existing Python artifacts unchanged, 25/25 targeted and **994/994 full regression tests passed**. No production modification, NAS deployment, model load, NAS database record query or execution authorization occurred. Real NAS log analysis is still pending.

A one-shot read-only dual-node review wrapper has been prepared, with 14 separate fixture checks passing (not counted in the Core suite). It reports the existing Mac shadow measurement, then uses a fixed SSH destination and the existing NAS history container's identity prefix, run UUID, immutable runtime identity, command/source hashes and isolation configuration to inspect and read a bounded log snapshot. It compares current protected service health/identity before and after the read and uses the installed NAS JSONL report module with its exact digest. It does not start, stop, restart or modify the collectors, does not query database records, and does not issue authorization. Actual owner NAS execution is pending; fixture tests are not a live security audit. An incomplete history remains observation-only; even full NAS availability history alone does not establish a safe workload reserve. Next: verify current real histories, repeat after both bounded collections finish, and evaluate resource decisions before any production policy changes.


### Dual-node real historical snapshot acceptance — 2026-12-20

Owner logs confirm the checksum-verified dual-node review completed successfully. Both collectors remained active. The Mac collector was observed alive at elapsed 05:55:27; its shadow report had 712/2880 valid buckets (24.722% coverage), daily mean 2,743,369,797 bytes, p10 2,279,374,848 bytes and live baseline 2,426,273,792 bytes. The 6 GiB request remained unadmitted with INSUFFICIENT_HISTORY and zero shadow budget.

The NAS collector identity, pinned runtime configuration, run identity and before/after protected service snapshot checks passed. Its first real log analysis counted 62/2880 measured samples (2.153% coverage), 0.508 hours, zero unavailable samples, zero observed swap samples and zero displayed memory PSI avg10. Total memory was 8,087,216,128 bytes, mean available 5,779,113,917 bytes, p10 5,767,172,096 bytes, range 5,754,175,488–5,798,723,584 bytes. PostgreSQL was healthy; backup and Tailscale were running without configured healthchecks. This is snapshot evidence only, not a continuous service-health attestation. NAS history remained insufficient and the report issued zero admitted memory/production authority. Mac idle-equivalent admission estimates and NAS Linux available memory are not directly interchangeable or additive. The review did not stop/restart collectors, query NAS database records or change production admission. Core regression remains **994/994**.

Next: allow both existing bounded collectors to finish without restart, then rerun the same verified review. Preserve the existing default-deny policies. Evaluate NAS reserve/service-health evidence and Mac historical shadow decisions before proposing any execution authorization. The full 24-hour results are not yet known; the protected general-analysis canary remains deferred.


### Offline ARI workload placement foundation — 2026-12-20

Parallel development while the two bounded collectors continue: a development-only deterministic placement planner was prepared with a fixed workload catalog, typed per-node report adapters and a single-node capacity comparison. Protected text analysis remains Mac-only with the existing 6 GiB admission requirement; a hypothetical synthetic CPU probe can prefer NAS over Mac in qualified shadow scenarios, with an explicitly unvalidated 128 MiB estimate. The current NAS report adapter always denies positive admission capacity because Linux availability measurements do not establish qualified reserve/health evidence. Mac shadow reports are checked for consistency, coverage and budget formula; offline report inputs are not authenticated fresh attestations or reservations. The planner does not pool memory, accept arbitrary commands, access data, transfer payloads, dispatch or authorize execution.

Twenty-three fixture tests passed separately, including future NAS preference using synthetic internal capacity, Mac-only capability restriction, no budget pooling, invalid evidence rejection and no authorization. A disposable installer test and non-live replay of the last real Mac/NAS report snapshot passed: both workloads were deferred, no node selected. No real workload, model, NAS deployment or collector access was performed by the new module. The owner has not yet installed it. Core remains verified at 994/994; expected 1017 tests after additive installation if unchanged. Next: owner local validation, complete historical observations and independent NAS reserve/health evidence, then a separately approved bounded worker canary before any real scheduling.


### Offline placement acceptance and synthetic worker protocol preparation — 2026-12-20

Owner logs confirm the checksum-verified offline placement installer added two Python artifacts without modifying 135 existing Python artifacts. All 23 targeted and **1017/1017 full regression tests passed**. The non-live replay of the previously verified real snapshot deferred both workloads with no advisory node, no data transfer, dispatch, execution or production authority. Live collectors were not queried or modified.

A fixed, development-only synthetic worker protocol has been prepared for the future bounded NAS worker canary. It accepts a strict bounded single JSON request for the synthetic CPU probe only, with distinct canonical job and attempt UUIDs and a random challenge. It performs a fixed deterministic 4096-round hash-chain calculation and returns a bounded correlated result. The local verifier checks the request digest, independently computed expected result and one-use in-memory response acceptance. It rejects unexpected input fields, altered results, authority claims, excessive output, errors and timeouts. Its development supervisor launches a fixed local Python subprocess as the ordinary user, not under the future NAS sandbox; subprocess cleanup and timeout/output rejection were exercised. Deterministic output correlation is not authentication, hardware/node attestation, a durable replay ledger, or production authorization.

Twenty-nine targeted tests, a real local synthetic exchange and a disposable installer regression passed in the separate environment. Owner installation and real Mac execution remain pending (expected 1046 tests if unchanged). No NAS worker deployment, model loading, protected data access or collector modification was performed. Both existing telemetry collectors should continue to completion; independent NAS reserve/health evidence, explicit authorization and isolated runtime validation remain prerequisites for a real NAS worker canary.

### Synthetic worker protocol acceptance — 2026-12-20

Owner logs confirm the checksum-verified installer added two Python artifacts without modifying 137 existing Python artifacts. All 29 targeted tests and **1046/1046 full regression tests passed**. The real local synthetic worker subprocess exchange passed with verified request/result correlation, no node attestation, no execution grant, and no production authority. This validates the local development protocol, not a deployed NAS worker or an authenticated remote execution channel.

No production files were targeted, no model loaded, no NAS worker deployed, no NAS records queried, and no live collectors accessed or modified by this installation. Next: read-only review of the existing durable scheduler interfaces before any integration, preserving scoped authorization, existing leases, UUID binding, interruption semantics and default-deny policies. Complete the existing historical telemetry collection and qualify independent NAS resource reserve and service-health evidence before proceeding to an explicitly approved and isolated NAS synthetic worker canary.


### ARI durable scheduler read-only advice preparation — 2026-12-20

Owner supplied a source-only review of the current submission, claim, capacity, completion, interruption and scoped execution interfaces. The existing scheduler already has durable single-attempt, role/capability-scoped claims, attempt identity and leases, and interruption semantics; these remain authoritative. No second scheduler or execution ledger is proposed.

A new additive development module maps an explicitly selected existing pending `ai.local.analyze` job to the existing Mac-only text-analysis placement profile. A single query-only SQLite metadata snapshot screens obvious blockers (runtime mode, job/step state, pause, cancellation, previous attempts, dependencies, timing, concurrency). It selects no source/payload, result, request key, worker identity or lease token. The result is only offline advice, never permission to claim, dispatch, authorize, transfer data, or execute. No existing Core file or protected production component is changed. This is not a full scheduler eligibility check and cannot establish fresh admission or node identity.

25 new fixture tests and all 23 existing placement tests passed in the separate environment. Installer syntax and embedded bytes verified. A mandatory integration test against the actual Core store, migration and submission interfaces, using a fresh temporary database and verifying no job/attempt/worker changes, is included but has not yet been executed on the owner's Mac. Expected total is 1072 tests if unchanged. Latest owner-verified baseline remains 1046. The installer checks the reviewed source hashes and adds only two new files. No live collectors, real databases, models or NAS workers were touched in preparation. Next: owner checksum install and test, then continue NAS resource and identity qualification and historical review before any approved remote canary.


### ARI scheduler advice acceptance and NAS live resource-envelope review preparation — 2026-12-20

Owner logs confirm the checksum-verified installer passed all four reviewed-source checks, added two development artifacts without replacing the existing scheduler or other 139 Python artifacts, and passed all 26 targeted tests including the actual Core store/submission read-only SQLite integration. **1072/1072 full regression tests passed**. No production authorization, dispatch, deployment, collector change or additional execution ledger was introduced.

A one-shot, read-only NAS live resource-envelope review is prepared for the next stage. It reuses the already validated collector source over an existing host-key-checked SSH connection, verifies the pinned runtime image and Docker resource-control configuration, checks the allowlisted running containers, their configured memory limits and available healthcheck status, and compares identities, start/restart state and limits before and after a bounded pair of procfs observations. It exposes no database records, container environment, credentials, or raw inspection output. It does not create, stop or restart containers or modify the telemetry run. Twenty-three local fixture tests and script/embedded-source syntax checks passed; real NAS execution remains pending.

The illustrative instantaneous estimate is max(0, minimum observed MemAvailable minus the full configured limits of the running protected containers and history collector, minus a provisional 1 GiB host margin and 256 MiB additional margin), or zero if the observed swap/memory/I/O pressure checks fail. This intentionally double-counts some resident usage for conservatism and is not a validated reserve, historical admission budget, actual reservation or authorization. Backup and connectivity services without healthchecks are reported as such, not asserted functionally healthy. Output always has zero admitted memory, no node attestation, no dispatch or production authority. The historical qualification and explicitly approved isolated NAS worker canary remain pending.


### NAS live resource envelope acceptance and manual synthetic worker preparation — 2026-12-20

Owner logs confirm the checksum-verified read-only live NAS review passed. Minimum observed MemAvailable was 5,734,772,736 bytes; total memory 8,087,216,128 bytes. Configured running container limits summed to 3,355,443,200 bytes. After the previously specified provisional margins, the instantaneous illustrative headroom was 1,037,152,256 bytes (approximately 0.966 GiB), with clear observed swap/memory/I/O pressure and stable protected container identities/limits. PostgreSQL's healthcheck was healthy; backup and connectivity services had no healthcheck. The 128 MiB proposed probe fit the instantaneous estimate, but admitted bytes remained zero, history and node attestation were not qualified, and no execution authorization, container changes or NAS data query occurred.

A standalone manual synthetic-worker canary wrapper has been prepared, with read-only preflight as the default. It requires the already pinned NAS collector to have completed successfully with all 2,880 samples, sufficient coverage, a recent consistent timeline, no observed swap or memory PSI, matching physical memory, sufficient independent historical and fresh live conservative headroom including an additional transient 128 MiB margin, and stable service identities/limits. The history is not proof of functional service health. With missing or insufficient evidence it defers before launch. The execution mode additionally requires explicit operator approval, including awareness of absent service healthchecks. It is not production scheduling.

Only one fixed synthetic hash-chain request is sent using an existing host-key-checked SSH connection, not protected payload or memory records. The designed launch uses an immutable previously validated image and exact container name, fixed nonroot identity, no network/mounts, readonly filesystem, no capabilities, enforced runtime checks, 128 MiB memory, no swap, 0.25 CPU, bounded PID/output/time, no restart and a fixed in-container alarm. The design checks configuration before starting, validates the correlated result and exit state, removes only the newly created ID, and independently verifies the synthetic result on the Mac after post-execution resource and service checks. A failed or ambiguous run withholds success; no automatic retry. Any unconfirmed leftover container requires review. This does not constitute hardware/node attestation, a durable remote worker, a scheduler lease or production authorization.

Twenty-seven local tests passed, including mocked container configuration/lifecycle decisions and real local subprocess bounded-output/reaping tests; shell syntax, embedded content and remote command-size checks passed. The wrapper has not been run on the NAS. The owner-verified Core suite remains 1072/1072. Both historical collectors remain independent and were not altered in preparation. Next: complete the NAS historical observation, execute read-only preflight, and proceed to a separately approved diagnostic only if the preflight qualifies.


### Manual NAS canary preflight — expected fail-closed deferral observed, 2026-12-20

Owner logs confirm the wrapper and all three source pins passed. An initial SSH connection was refused. After the owner temporarily enabled SSH, the remote read-only preflight returned `HISTORY_COLLECTOR_NOT_FINISHED` with exit 75. No worker container was launched. This is the intended behavior while the NAS history collection is in progress; the completed-history path, real isolated worker execution, and production authorization remain unverified. Do not retry automatically or bypass the gate.

While the independent collectors continue, resume the blocked Mac general-cognition track with a read-only model/profile inventory and admission-contract review. Consider a separately validated smaller local inference profile if appropriate, preserving the existing protected 8B model, default-deny policies and live admission requirements. No model download, model replacement, resource-policy relaxation or inference is authorized by this review. Latest verified Core regression remains 1072/1072.


### Adaptive cognition — smaller model candidate preparation, 2026-12-20

Owner read-only inventory confirms the sole installed model profile is the existing Qwen3 8B 4-bit (approximately 4.3 GiB directory; not an inference-memory measurement). The verified protocol fixes that model and a 6 GiB admission contract. At 785 valid Mac historical buckets (27.257% coverage), the live baseline was about 2.11 GiB, day mean 2.52 GiB and p10 2.12 GiB; the shadow budget remained zero with insufficient history. No admission change, authorization or model loading occurred. The NAS worker preflight remains deferred until the independent NAS history run finishes.

Prepare a distinct development-only Qwen3 1.7B MLX 4-bit candidate, upstream repository mlx-community/Qwen3-1.7B-4bit, immutable revision 3b1b1768f8f8cf8351c712464f906e86c2b8269e. Upstream files total approximately 984 MB, not runtime RAM; no runtime compatibility, memory peak or semantic quality has been established. A standalone staging wrapper has been prepared with read-only metadata preflight, explicit operator approval before download, pinned weight/tokenizer SHA-256, per-file upstream digest/size validation, fixed file set, structural checks, bounded transfer and private development-only staging. Thirteen local fixture tests and syntax checks passed; live upstream API/download on the owner's Mac remains unverified. It does not import the model or alter existing registries, production limits, policies, supervisors, scheduler or protected services. No execution grant. Core verified baseline remains 1072/1072.

Next: validate upstream metadata and stage only with operator approval, then design separately approved bounded memory/quality calibration and a versioned per-model admission contract. Continue both history collectors independently. Do not select or execute the smaller model in production until runtime, watchdog, resource, integrity and authorization gates have been independently verified. Do not sum node memory or bypass NAS history qualification.


### Qwen3 1.7B candidate staging — owner verification, 2026-12-20

Owner logs confirm the staging wrapper checksum and immutable upstream revision, the required nine-file set (984,013,244 bytes), published weight/tokenizer SHA-256 pins, every downloaded file digest and staged content/structure checks. Explicit operator staging approval was given. The 8B registry remained unchanged, and no production file, model execution, authorization or NAS record access occurred. This resolves the prior live download/metadata uncertainty; the candidate is staged only, not registered or ready for inference. No new Core regression run; latest confirmed baseline 1072/1072.

Next, inspect the existing protected execution supervisor, resource admission and worker interfaces before building an independent calibration path. Calibration must use synthetic inputs, existing global reservation/AEGIS safety gates, an isolated identity, explicit one-shot approval and a measured peak with margin. Do not treat file sizes or a provisional RAM guess as an admitted budget. Do not run until the calibration's independent preflight qualifies.


### ARI model calibration contract — development preparation, 2026-12-20

Owner source-only review confirms the existing protected 8B worker verifies an inherited reservation and denied network, checks live host/local resources, configures MLX memory/cache targets, records peak and elapsed time, and uses the existing benchmark estimator (peak times 1.25, rounded upward to GiB; fixed 8B identity and exact-test requirements). The current supervisor uses bounded exchanges, periodic safety checks and a deadline. The review did not execute a model or change production. The existing 8B contract remains untouched.

Prepared an additive development-only synthetic calibration contract with the separate staged 1.7B revision and manifest pin. Four fixed test cases (three exact answers and one bounded stress case); limits 512 input/64 generated tokens, stress requires at least 384 input tokens and length-limited 64 output tokens. A provisional experimental envelope of 3 GiB with MLX target 2 GiB is a proposed test constraint, not measured memory or permission. The future worker must record cumulative MLX and process RSS peaks from before load, timing, actual token counts and completion reasons. Contract verifies scope, run UUID, request digest, exact answers, stress coverage, bounds and monotonic counters; outputs metadata only. For conservative screening it adds separately reported peak MLX and RSS (may overlap; not a measured physical footprint or proven upper bound), applies 25% margin and rounds up; even passing reports remain unattested and carry zero admitted bytes and no authority, dispatch or execution. No semantic-quality guarantee. No runtime, watchdog or actual operating-system memory limit implemented by this contract.

33 standalone fixture tests passed; shell/embedded source syntax and disposable installer integration passed (34 tests in synthetic workspace). Mac installation and actual model runtime remain unverified; latest owner-confirmed Core suite 1072/1072, expected 1105 if additive tests pass. Next: install only the two development artifacts, inspect remaining protected lifecycle/interlock/watchdog interfaces, implement separately sandboxed calibration runner with independently verified controls, resource preflight and explicit one-shot approval. Both historical collectors remain independent. No production modification or model/NAS execution is requested.


### ARI calibration contract verified; worker development prepared, 2026-12-20

Owner logs confirm staged candidate manifest pin, 33/33 new tests and 1105/1105 full Core regression passed. All 141 pre-existing Python artifacts remained unchanged; two new development artifacts. No real model load, runtime memory measurement, production change, NAS record access or execution authorization. Read-only integration review confirms existing fixed protected identity, global reservation identity, pipe direction validation, process-group cleanup, preflight/safety controls and fixed protocol token limits.

Prepared separate candidate-worker development source. It is not deployed or usable as a development-directory inference shortcut: fixed future protected path/identity, inherited reservation validation, parent monitor, denied-network probe, exact protected candidate manifest/file set and per-file SHA-256, local capacity checks before model loading. Lazy MLX adapter uses the existing runtime's style, explicit token lists, thinking disabled, 128 MiB cache target, proposed 2 GiB MLX target and 3 GiB experimental envelope, actual stream metadata, four fixed synthetic cases and cumulative MLX/RSS recording. Exact responses, stress coverage, bounds, temporal safety callback, deadlines and contract validation are checked; results are returned to a future protected parent for independent validation, not published as admission authority. These proposed targets are not an OS hard cap. Runtime compatibility with the actual installed MLX-LM version, sandbox policy, protected staging, global supervisor integration and real peak remain unverified.

29 worker fixture tests passed; shell/embedded source syntax and disposable installer integration passed (62 tests including contract fixtures). No actual worker inference was performed. Next owner install only two development artifacts, expected 1134 full Core tests if unchanged. Review actual installed sandbox policy and MLX generation interface read-only before preparing a distinct pinned sandbox and administrator supervisor. No production activation; full host safety and explicit one-shot approval required before a real synthetic calibration.


### ARI calibration worker development — owner verification, 2026-12-20

Owner logs confirm both dependency pins, 29/29 worker tests and 1134/1134 full Core regression passed (12.352 seconds). All 143 pre-existing Python artifacts remained unchanged; two new development artifacts were installed. No protected candidate copy, production edit, real MLX model load, runtime memory measurement, NAS record access or execution grant. Next: read-only review of the actual protected cognitive sandbox and installed MLX-LM generation interface, which was not included in this latest output. Proceed to the separate protected supervisor/sandbox only after that review; do not activate or run the model yet.


### ARI independent calibration supervisor — development prepared, 2026-12-21 (Athens)

Owner read-only review confirms the existing cognitive sandbox denies network and writes, limits data reads and executable mapping, and uses the fixed protected Python interpreter. Installed MLX-LM GenerationResponse exposes prompt_tokens, generation_tokens and optional finish_reason, with nonterminal None and terminal stop/length. No model was loaded. The latest owner-confirmed full Core regression remains 1134/1134.

Prepared a separate development-only calibration administrator supervisor, test suite and distinct sandbox policy. The candidate path is separate from the existing 8B registry; the new sandbox excludes the old model directory and retains the network/write restrictions. The supervisor design requires fixed paths/identities, pinned existing components and policies, independent candidate checks, existing global reservations, fresh live safety checks, a provisional 3 GiB experimental memory admission envelope, explicit one-shot approval, bounded exchange/cleanup and independently validated metadata-only persistence. The 3 GiB envelope is not a hard system memory cap. Actual protected macOS deployment, sandbox behavior, live inference and runtime memory/quality validation remain pending.

28 new supervisor unit/fixture tests and 90 combined calibration fixture tests passed locally in a disposable installer integration (synthetic candidate manifest pin for the fixture only). Installer syntax and embedded bytes verified. Owner must run the additive development installer; projected full Core count 1162, not yet observed on Mac mini. No protected files modified, production activation, real inference or NAS record access. Automatic model selection is intended for ARI after qualification of model quality/resources, and remains unimplemented; no pooling of node RAM or circumvention of existing authorization. Next: verify owner development installation, separately review and install protected calibration components, then preflight and explicitly authorize a synthetic calibration only if live admission permits.


### ARI calibration supervisor development — owner verification, 2026-12-21 (Athens)

Owner terminal confirms script checksum and all three dependency pins; 28/28 supervisor tests and 1162/1162 full Core tests passed (12.097 s). Three additive development artifacts were installed, with all 145 pre-existing source artifacts unchanged. Protected deployment, sandbox probes, real MLX load, runtime memory measurement, NAS record access and execution authorization were not performed. The unit test admission values are fixtures, not real live Mac capacity. Next gate: read-only inventory of actual protected directory ownership, manifest locations and pinned component API signatures before drafting an additive root-only protected installer; do not activate the model or alter existing policies. Automatic model selection remains unimplemented pending qualification.


### ARI protected deployment inventory and runner binding correction — 2026-12-21 (Athens)

Owner read-only inventory confirms the root-owned protected directory modes, dedicated uid/gid 452, eight current baseline hashes and four vacant calibration destination paths. The old protected supervisor filename is not present in the worker Code directory (it is not a worker-side component). Prior captured scheduled supervisor source shows the modern bounded runner is the pinned ScheduledCode/travis_cognitive_scheduled_runner.py; the original authorized loader may return a legacy cognitive component. Do not rely on that legacy component for ExecutionControl or bounded exchange.

Prepared a development-only supervisor correction that binds the existing pinned ScheduledCode runner, verifies exact origin and API signature and calls verified code integrity before use. The original loader is retained for fixed/authorized policy integration only; there is no legacy fallback. Six new mock binding tests and 96 combined calibration fixture tests passed, including repeated disposable installer execution. Wrapper verifies previous source pins, backs up the replaced development supervisor, adds one targeted test file, runs regressions and retains existing unrelated sources. A separate read-only privileged review within the wrapper checks all eight owner-observed hashes, existing manifest entries/ownership, default-deny through the original authorized loader, modern scheduled runner origin and actual callable interfaces, and destination absence. The root review has not yet been executed on the Mac; no protected installation, sandbox probe or inference. Latest owner-confirmed full regression 1162; projected new count 1168. Next owner run wrapper, confirm actual read-only runner review, then stage the separate protected candidate and code with unchanged baseline and one-shot preflight/approval.


### ARI bounded runner integration verified; protected staging prepared — 2026-12-21 (Athens)

Owner Mac mini logs confirm 6/6 new runner binding tests and 1168/1168 Core regression (12.218 s) with unrelated development files unchanged. Actual privileged read-only review passed all baseline and manifest checks, original authorized default-deny, modern ScheduledCode runner origin/API, and vacant destinations. Legacy runner explicitly lacks ExecutionControl; modern runner supports exchange(process, payload, *, deadline, safety, maximum). No protected modification, inference or authorization occurred.

Prepared a separate explicit data-and-code staging wrapper. After full development regression and interactive staging-only approval it revalidates observed baseline and runner/registry/source pins, candidate manifest and file set, reserves the existing global AI and memory locks, checks live watchdog and disk headroom, copies the nine fixed candidate files (984,013,244 bytes) into separate protected directories with streamed size/digest checks and independent reread verification, installs fixed admin/worker files and manifests, verifies intended service read/write permissions and unchanged baseline/default-deny, and releases reservations. On caught failure, only newly created directories are rolled back; an abrupt process or host termination can leave partial directories and the installer refuses occupied destinations. No existing production artifact is replaced and no model inference, sandbox execution, NAS request, or execution grant is performed. 15 local staging-helper tests and embedded shell/source validation passed; the actual privileged installation has not been run on macOS, and these are not proof of actual sandbox isolation. Next owner execute staging wrapper, review real output, then independent protected preflight (including sandbox probes, subject to resource admission) and explicitly authorized one-shot synthetic calibration. Automatic selection remains pending.


### ARI protected staging attempt — interpreter compatibility correction, 2026-12-21 (Athens)

Owner checksum and 1168/1168 regression (12.245 s) passed. Interactive staging-only approval and actual root baseline/manifest/default-deny/modern runner/destination review passed. Staging then stopped when system Python 3.9 imported existing protected travis_adaptive.py (PEP 604 type union annotation), before the new directory creation and copy block. No model execution or production activation; destination absence will be rechecked rather than assumed.

Prepared v2 wrapper preserving the original staging guards and copy logic. System Python is used only as a read-only bootstrap of the existing pinned authorized loader/runner. It checks that existing component/runtime verifiers were invoked or runs their known no-argument interface, rejects unknown or failing verification, verifies the fixed root-owned protected interpreter and ancestor permissions, and starts the embedded staging payload via the existing isolated Python 3.12 with a clean environment. The payload additionally requires exact protected executable and Python 3.12 before staging. This also establishes which interpreter should be used for future calibration supervisor preflight. No software or model downloads, production code changes, security relaxation, or inference. 22 local fixture tests (15 staging helpers + 7 runtime bootstrap) passed, and embedded source/shell/bootstrap Python 3.9 syntax verified. Actual protected-runtime transition and staging on macOS remain unverified. Next owner download checksum-verified v2, repeat staging-only approval, review output, then separate protected preflight. Do not retry the v1 wrapper.


### ARI protected calibration staging VERIFIED — 2026-12-21 (Athens)

Owner Mac mini v2 log confirms checksum, 1168/1168 regression (12.285 s), explicit staging-only approval, existing baseline and runtime verifiers, and transition to the exact isolated protected Python 3.12.16. All nine pinned candidate data files (984,013,244 bytes) copied and independently verified; protected calibration bundle and intended read/write access checks for dedicated service identities and owner passed. Existing 8B registry and security baseline unchanged, no prior production component replaced, global reservations released. No model load, inference, sandbox execution, execution authorization, NAS record access or production authority. Staging is complete; do not rerun installer.

Next: verify the staged supervisor SHA256 (7abe0b81c7cd0cb38c72db4ce19dcd16819640923fb81a790233e482ba3df1d8), invoke its fixed protected Python 3.12 entrypoint with -I -S -B and --preflight only. Its existing global interlocks, live safety and admission checks (provisional 3 GiB experimental envelope, not measured model requirement), candidate verification and actual sandbox probes must pass. Exit 75 is a resource deferral, not permission to bypass limits. Only after owner-confirmed successful preflight consider explicitly authorized one-shot synthetic calibration. No automatic selection or production dispatch yet; dual-node history qualification remains pending.


### ARI protected calibration preflight VERIFIED — 2026-12-21 (Athens)

Owner Mac mini logs confirm staged supervisor SHA256 integrity, actual protected preflight exit 0, live admitted AI memory 4.344 and 4.346 GiB against 3.0 GiB provisional experimental envelope, protected candidate verification and actual sandbox probes PASS. No model was loaded. The reported admission is a point-in-time budget, not measured 1.7B RAM use or authorization to launch production work. Existing supervisor rechecks all baseline and worker pins, default-deny, watchdog and locks. Next: invoke the same fixed isolated protected Python 3.12 and checksum-pinned supervisor with --execute, explicitly approve AUTHORIZE SYNTHETIC CALIBRATION once at its own TTY prompt only after fresh preflight. It reacquires global AI/memory interlocks and repeats all gates before launch. The fixed synthetic suite comprises three exact tasks and one bounded stress case; execution deadline 180 s, supervised dedicated worker and cleanup; retain only verified metadata. No NAS records, network-enabled inference or production capability activation intended. Exit 75 means deferred; other nonzero means rejected/incomplete, no automatic retry or weakened safety checks. This single run is not yet a qualified production model profile or general quality proof. Review actual MLX/RSS cumulative peaks, case results and conservative proposed reservation before any repeated calibration or model-selection integration.


### ARI first explicitly authorized calibration attempt REJECTED; no-model diagnostic prepared

Owner Mac mini logs: fresh supervisor checksum and preflight, then manual AUTHORIZE SYNTHETIC CALIBRATION, second admission (4.346/4.344 GiB against 3 GiB provisional envelope) and candidate/sandbox probes all passed. Subsequent execution returned PROTECTED CALIBRATION REJECTED, exit 1. No validated calibration result was printed; exact cause, whether model loaded, teardown status and state contents are not established by the redacted log. No production authorization or qualification. Do not retry inference or lower protections blindly.

Prepared a separate no-inference diagnostic wrapper, SHA256 9a19ac81b42a634f24cc70d16f5bfce467906b3efe9192befe704ec4cf594163. It invokes only the fixed verified protected Python, checks existing supervisor and manifests, verifies empty calibration state under both existing global interlocks, checks baseline/default-deny/live admission and original sandbox, and runs a bounded fixed diagnostic child as UID/GID 452 with existing sandbox, inherited parent and reservation descriptors, offline environment, original runner exchange/cleanup and parent watchdog/RSS checks. Child checks protected module origins/identity, channels, reservation, network denial, request, local admission, candidate validation and imports/availability of MLX APIs; does not call model load, generate or GPU operations. Fixed exit-code stage mapping, no raw worker exceptions/answers; postchecks baseline and calibration state. No persistent protected change. Five local fixture tests (including real benign subprocesses, not macOS sandbox or real MLX) and shell/source syntax passed. Next owner download checksum and run diagnostic once. If it passes, further instrument separately before any newly authorized inference; this diagnostic cannot establish causes inside actual model load/generation/quality validation. Keep original protections and production authority disabled.


### ARI no-model diagnostic VERIFIED; one-shot execution-stage diagnosis prepared

Owner Mac mini logs confirm SHA-verified diagnostic passed empty calibration state (0 completed / 0 pending), live budget 4.413 GiB vs 3 GiB provisional envelope, baseline/default-deny and sandbox preflight, actual worker identity, inherited channels/reservation, network denial, local admission, candidate validation, MLX library imports/required callable API, bounded exchange, process cleanup and released reservations. Empty state and security baseline unchanged. No model load/generation requested and no production authority. This proves the separate prerequisite probe succeeded; it does not prove which stage the previous execution reached.

Prepared separate fixed supervised execution diagnostic SHA256 af4112caed1db60d94d0c41965d24450874615d2ff0285a775f0d7d08af433bb. Original pinned supervisor preflight, explicit new TTY approval AUTHORIZE ONE CALIBRATION DIAGNOSTIC, reacquire both reservations, recheck manifests, watchdog/default-deny, candidate/dedicated sandbox and 3 GiB admission before child. Child invokes original checksum-pinned worker main() under original sandbox, UID/GID, inherited descriptors, offline environment, same 180-second scheduled runner, same request/limits and parent watchdog/RSS; wrapper imports rather than runs worker as script, catches exceptions and emits only fixed exit codes based on pinned source frames (no raw traceback or answers). Parent checks independently validated response, cleanup and baseline/empty state, prints advisory metadata only if successful, no persistence, no production authority or NAS access intended. 11 local fixture tests including benign subprocess success/invalid/failure/native exit/RSS/guard and failure classification passed; embedded shell/Python syntax verified. Actual macOS execution diagnostic not yet performed; native abort or parent interruption may leave stage unidentified. Next download/checksum/execute once with explicit fresh approval, review stage or sample; do not lower limits or retry automatically. Automatic selection and production qualification remain pending.


### ARI execution diagnostic VERIFIED: exact arithmetic contract rejected; observation v2 prepared (2026-12-22)

Owner Mac mini logs: SHA-verified execution diagnostic, fresh explicit authorization, admission 4.227/4.229 GiB before approval and 4.238/4.235 GiB after, against provisional 3 GiB. Protected candidate/sandbox and baseline/policy/reservations PASS. Parent BOUNDED_EXCHANGE / WORKER_EXECUTION, 4.009 s; worker exit 51 EXACT_ARITHMETIC_CONTRACT (pinned worker measure exact check after echo). Evidence indicates model load and echo completed; arithmetic output or terminal status failed the fixed contract. Actual number/text/finish not recorded, so no claim of mathematical error or memory failure. Cleanup, default-deny, baseline and empty calibration state unchanged; reservations released; zero completed/pending records and no persisted calibration metadata or production authority.

Prepared additive development-only `travis-ari-calibration-observation-development.sh`, SHA256 c37aaeff07714d2b4bf8a014da49da7f8c096226ab8bd52c07a523859bd1fe2b. Separate schema v2 observation and dependency-injected measurement adapter plus tests; old v1 contract/worker unchanged and pinned. Exact text/termination checks remain strict; valid bounded nonconforming answers become failed quality observations, not qualified success. All four cases must remain structurally valid with original fixed token/time/memory limits and safety checks. Early stress EOS records incomplete stress and no proposed reservation; over-envelope screening also has no proposed reservation. Screening uses conservative MLX + RSS proxy with 25% margin and GiB rounding (potential unified-memory overlap; not actual distinct RAM nor production admission). Metadata contains no raw answers; no runtime provenance, semantic quality qualification, authorization, dispatch or production admission. No installed entrypoint or protected integration yet. 34 new fixture tests passed; actual installer run in disposable local tree with pinned v1 dependencies, 96 tests combined PASS, source immutability and shell syntax verified. No native model loaded in these tests. Actual Mac development regression pending (anticipated 1202 if baseline 1168 unchanged). Next download/verify/run installer in unprivileged Mac mini development workspace, then review results before separate protected v2 supervisor binding and separately authorized experiment. No retry or lowering existing guard. NAS qualification, automatic model selection and actual completed 1.7B resource calibration remain pending.


### ARI observation v2 development VERIFIED; protected integration development prepared (2026-12-22)

Owner Mac mini logs for SHA c37aaeff07714d2b4bf8a014da49da7f8c096226ab8bd52c07a523859bd1fe2b: both dependency pins PASS, 148 existing Python artifacts, 3 new additive files, 34/34 targeted tests and 1202/1202 full regression tests PASS (12.152 s). Existing source integrity PASS; no protected files changed, v1 replaced, real model loaded by new tests, runtime memory measured, production authority, or NAS records queried. Prior explicitly authorized calculation diagnostic remains worker exit 51, not a completed calibration.

Prepared additive development installer `travis-ari-observation-integration-development.sh`, SHA256 bca8fbe98b3c022af875f86bc9c6fcbf233a6aed559b3118367d0695b2a96b40. Adds separate v2 supervisor, worker entrypoint, sandbox and tests. Proposed protected paths: TRAVIS-Cognitive/CalibrationObservationCode (root:_travis_ai, 0750) and Supervisor/CalibrationObservationCode (root:wheel, 0700); no new state directory for first observation. New sandbox is exact original policy with only the calibration worker-code directory redirected, same candidate read access, network/file-write/exec restrictions; independent negative probes check original worker code and new root supervisor as well as previous prohibited targets. Reuse exact original v1 supervisor, pinned baseline/worker/manifest and verified scheduled runner, same identity/descriptor/network/candidate/3 GiB admission/2 GiB MLX target/180 s/refreshed watchdog and parent RSS controls; fresh operator approval AUTHORIZE ONE SYNTHETIC OBSERVATION after preflight and reacquired reservations. Independent v2 request and result validation; metadata only stdout after cleanup and release; no raw answer publication, persistence, execution grant, dispatch, or production admission. No installed entrypoint yet. 40 targeted fixture tests and combined local installer regression 170 PASS; shell syntax/source integrity verified in disposable tree including pinned v1/v2 dependencies. Real macOS regression pending (expected 1242 if baseline unchanged). Actual protected installation and real observation need separate staging, verified root origins, access checks and explicitly authorized run; no native MLX model loaded in these new tests. First experiment intentionally does not write state, so no claimed durable sampling or model qualification. Next owner download/checksum/execute development installer and send logs. Once passed, separately stage the two new code directories without altering v1, no recopy of existing candidate; protected preflight before any observation.


### ARI observation integration development VERIFIED; protected stage prepared (2026-12-22)

Owner Mac mini logs for SHA bca8fbe98b3c022af875f86bc9c6fcbf233a6aed559b3118367d0695b2a96b40: all six dependency pins PASS, 152 existing Python/sandbox artifacts, four additive artifacts, 40/40 targeted tests and 1242/1242 full tests PASS (12.169 s), existing source integrity PASS. Protected files/v1 unchanged; no real MLX load, measured runtime memory, production authority, or NAS record query by new tests.

Prepared `travis-ari-protected-observation-stage.sh`, SHA256 b7c870ca7c632ac5a9fb9c8ecf60831a906eb29d6ef492e5df6f0309f8ce31a1. Explicit --stage only, reruns full unprivileged regression first, then interactive STAGE PROTECTED OBSERVATION approval and sudo. Uses previously proven pinned authorized loader/runtime verifier bootstrap with /usr/bin/python3 before switching to verified protected Python 3.12. Verifies original baseline, scheduled/authorized/analysis/cognitive bundles, original v1 supervisor and worker pins, original 8B registry, candidate manifest and all candidate file hashes under both reservations; stages only two previously absent directories (worker root:452 0750 files 0640; admin root:wheel 0700 files 0600, exact manifest); copies pinned old helper/contract from installed v1 and new code from pinned owner development source. Sandbox exact v1 modification is only worker code directory redirect. No candidate weights copied or re-downloaded, no state directory or existing file replacement. Validates root-only manifest, cross-service read/write isolation, original baseline/v1 state shape unchanged, policy and candidate checks; rollback only newly created directories on installation error. Once staging completes and locks are released, separately calls pinned new supervisor --preflight (no inference). If preflight fails/deferred, staged code remains; no automatic retry/execution. 23 local installer/bootstrap fixture tests PASS, embedded Python and bash syntax/payload verified, absent/--execute arguments denied. Actual macOS installation/preflight unverified until owner logs. Next download/checksum/execute --stage, approve staging only; send full output. Only after successful protected preflight give separate one-shot observation command and fresh execution confirmation. Memory thresholds/model selection/NAS authority unchanged; still no completed 1.7B runtime calibration.


### ARI protected observation v2 staging and preflight VERIFIED (2026-12-22)

Owner Mac mini logs for installer SHA256 b7c870ca7c632ac5a9fb9c8ecf60831a906eb29d6ef492e5df6f0309f8ce31a1: explicit staging approved; 1242/1242 full regression PASS (12.100 s). Original protected baseline, authorized loader/runtime verifier, scheduled runner, original calibration code/state, candidate manifest and security baseline unchanged. Candidate integrity PASS, no model data copied; new bundles and four cross-service access checks PASS, reservations released. Protected observation preflight status 0, admission 4.201 and 4.208 GiB against 3 GiB provisional envelope; candidate and sandbox probes PASS. No model loaded/inference requested, no production authority. Next: one explicitly authorized synthetic observation using installed protected Python 3.12 and `/Library/Application Support/TRAVIS-Cognitive/Supervisor/CalibrationObservationCode/travis_ari_observation_supervisor.py` (SHA256 73045cc9db853bd2434b08db5bb95b71a2c8d1bde33b7b592f8bc9c14f723fb1), isolated `-I -S -B`, `--execute`, approval phrase `AUTHORIZE ONE SYNTHETIC OBSERVATION`. Fresh resource and integrity checks, bounded execution and cleanup, metadata-only output with quality separate from resource observation. No automatic retry; report exit status and full output. No completed runtime calibration, quality qualification, automatic model selection, production authorization or NAS offload claimed yet.


### First real protected Qwen3 1.7B observation completed; NOT qualified (2026-12-22)

Owner Mac mini logs for protected supervisor SHA256 73045cc9db853bd2434b08db5bb95b71a2c8d1bde33b7b592f8bc9c14f723fb1: explicit AUTHORIZE ONE SYNTHETIC OBSERVATION, admission 4.212/4.216 GiB pre-approval, 4.285/4.298 GiB post-approval against provisional 3 GiB; candidate and sandbox probes PASS. Run 04987766-384b-472a-a927-f9149b1da67c, candidate revision 3b1b1768f8f8cf8351c712464f906e86c2b8269e, manifest SHA256 05174cf5100f6fdca5fda7c848bb0fa5d60c6d1e55ea42125a4ace862e093db6. Structurally valid observation, protected completion exit 0. Load 1207 ms, elapsed 3842 ms. Echo 28/6 tokens, 2034 ms, exact PASS; arithmetic 27/17 tokens, 108 ms, exact text FAIL but terminal stop PASS; extract 29/2 tokens, 37 ms, exact PASS; stress 392/64 tokens, 381 ms, length termination PASS. Quality 2/3 FAILED_FIXED_EXACT_CASES; no raw output retained in report, cannot determine wrong numeric value vs output formatting. Stress scope 392 input/64 output, not proof for all possible workloads or full 512-token input limit. Worker-reported (unattested) peak MLX 1495159064 bytes (~1.392 GiB), peak RSS 1343094784 bytes (~1.251 GiB). Conservative sum 2838253848 bytes (~2.643 GiB), 25% margin and whole-GiB ceiling => 4294967296 bytes (4 GiB) screening estimate vs 3221225472-byte experiment envelope. MLX/RSS may overlap on unified memory; 4 GiB is not measured actual unique memory or qualified reservation. Resource status SCREEN_EXCEEDS_EXPERIMENT_ENVELOPE; proposed reservation null, admitted_memory_bytes 0, runtime provenance and semantic quality unverified, dispatch/execution/production authority false; no calibration metadata persisted by supervisor. Do not equate exit 0 with resource or quality qualification, do not relax production guards or repeat automatically.

Next: read-only review of existing Mac and NAS history using previously verified travis-ari-dual-history-review.sh SHA256 87ad1e510e401f0f1e9853437ccb1a36ca3b21d030d52ad3845d9c1406d7b351. Report actual collector completion and coverage/freshness, current admission and NAS service state, without restart/offload. Historical samples may now be stale or no longer cover the current rolling window; distinguish completed collection from usable history. In parallel design independent parent/OS memory observation and repeated bounded quality/resource calibration under unchanged safety controls; deterministic arithmetic belongs to verified tools rather than relying solely on model output. No automatic model selection, production activation or NAS worker authorization until independently qualified.


### Dual-node historical review: NAS full capture verified, Mac rolling history insufficient (2026-12-22)

Owner Mac mini logs for travis-ari-dual-history-review.sh SHA256 87ad1e510e401f0f1e9853437ccb1a36ca3b21d030d52ad3845d9c1406d7b351: both report/shadow source checks PASS. Mac original PID 57609 no longer listed; no trailing log output in provided review, cannot infer original collector finished normally. Rolling 24h shadow: 1651 valid buckets/2880, 57.326% coverage, mean effective idle-equivalent admission 2953853452 bytes (~2.751 GiB), P10 2694561792 (~2.510 GiB), current baseline 5607096320 (~5.222 GiB), margin 268435456 bytes, requested 6442450944 bytes (6 GiB). INSUFFICIENT_HISTORY, zero shadow budget, would_fit false, no changes to production admission or authorization. Mac baseline is already safety-adjusted; do not treat as raw free memory or verified model footprint.

NAS collector identity/runtime/run identity PASS; observed exited before and after with exit 0, complete_capture=true, 2880/2880 measured, 100% coverage, 23.993 h span, unavailable/swap/memory PSI nonzero samples all 0. Total 8087216128 bytes; available min 5690830848, mean 5734357750 (~5.341 GiB), P10 5712326656 (~5.320 GiB), max 5798723584. HISTORY_SUFFICIENT_FOR_OFFLINE_REVIEW, scope procfs_unverified, protected_service_health unknown historically; current postgres healthy and backup/Tailscale running without healthchecks, unchanged snapshots. No collector restart/stop, database record access, admitted budget or production authority. Complete capture does not establish current freshness or historical service health; raw NAS availability cannot be added to Mac admission as shared RAM.

Next: resume another bounded 2880-sample/30s Mac collector in existing .ari-telemetry SQLite state, verified original source SHA256 dc90f240e6c29af978db2ed83a0bce3985a306d8afa52e7e15811a6cdf2282f3, exclusive writer lock and existing 7-day/21600-row retention, new private log, unprivileged nohup/caffeinate. Do not truncate or reset database, no root service install or automatic execution. No guarantee of continuous history yet; design bounded recurring collection with retention and health checking next, independent from authorization. While Mac collects, rerun existing NAS synthetic canary --preflight only (SHA256 721d1e885a433be791866b7105ddf521ec0005428b6a1d6701fb3ba09d9542dc) to verify last sample age <=24h, current health/pressure/capacity and independent headroom; defer if checks fail. Do not run --execute until successful preflight and separate explicit manual authorization. Keep completed NAS container/logs intact. No qualified model or production dispatch; independent Mac memory evidence and repeated workload qualification still pending.
